import os
import json
import uuid
import urllib.request
import urllib.parse
import websocket  # pip install websocket-client
import fastapi
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="ComfyUI FastAPI API Wrapper", version="1.0")

COMFYUI_ADDRESS = os.getenv("COMFYUI_ADDRESS", "127.0.0.1:8188")
CLIENT_ID = str(uuid.uuid4())

def queue_prompt(prompt, client_id):
    """向 ComfyUI 发送任务队列"""
    p = {"prompt": prompt, "client_id": client_id}
    data = json.dumps(p).encode('utf-8')
    req = urllib.request.Request(f"http://{COMFYUI_ADDRESS}/prompt", data=data)
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def get_history(prompt_id):
    """获取工作流执行历史以提取输出图片文件名"""
    with urllib.request.urlopen(f"http://{COMFYUI_ADDRESS}/history/{prompt_id}") as response:
        return json.loads(response.read().decode('utf-8'))

def get_image(filename, subfolder, folder_type):
    """从 ComfyUI 获取渲染好的图片字节流"""
    data = {"filename": filename, "subfolder": subfolder, "type": folder_type}
    url_values = urllib.parse.urlencode(data)
    with urllib.request.urlopen(f"http://{COMFYUI_ADDRESS}/view?{url_values}") as response:
        return response.read()

def upload_image(image_bytes, filename):
    """上传本地/输入图片到 ComfyUI 临时文件夹"""
    import requests # 用于简单的 multipart 上传
    files = {"image": (filename, image_bytes)}
    data = {"overwrite": "true"}
    resp = requests.post(f"http://{COMFYUI_ADDRESS}/upload/image", files=files, data=data)
    return resp.json()

def run_workflow_blocking(workflow_json, input_text=None, input_image_bytes=None, image_node_id="9", text_node_id="6"):
    """
    修改工作流参数，通过 WebSocket 监听直至任务完成并下载图片
    """
    # 1. 动态注入参数
    if input_text and text_node_id in workflow_json:
        # 修改 Text Prompt 节点的内容（例如 KSampler 的正向提示词）
        workflow_json[text_node_id]["inputs"]["text"] = input_text
        
    if input_image_bytes is not None and image_node_id in workflow_json:
        temp_filename = f"upload_{uuid.uuid4().hex}.png"
        upload_image(input_image_bytes, temp_filename)
        # 修改 LoadImage 节点的图片文件名
        workflow_json[image_node_id]["inputs"]["image"] = temp_filename

    # 2. 建立 WebSocket 监听
    ws = websocket.WebSocket()
    ws.connect(f"ws://{COMFYUI_ADDRESS}/ws?clientId={CLIENT_ID}")
    
    # 3. 提交任务
    prompt_response = queue_prompt(workflow_json, CLIENT_ID)
    prompt_id = prompt_response["prompt_id"]
    
    # 4. 阻塞等待任务完成事件
    try:
        while True:
            out = ws.recv()
            if isinstance(out, str):
                message = json.loads(out)
                # 任务执行结束
                if message["type"] == "executing" and message["data"]["node"] is None and message["data"]["prompt_id"] == prompt_id:
                    break
    finally:
        ws.close()
        
    # 5. 提取并下载生成的图片
    history = get_history(prompt_id)[prompt_id]
    output_images = []
    
    for node_id in history["outputs"]:
        node_output = history["outputs"][node_id]
        if "images" in node_output:
            for image in node_output["images"]:
                image_data = get_image(image["filename"], image["subfolder"], image["type"])
                output_images.append((image["filename"], image_data))
                
    return output_images

# FastAPI 路由定义
@app.post("/generate-image")
async def generate_image(
    prompt: str = Form(...),
    image_file: UploadFile = File(None)
):
    # 读取你本地导出的 ComfyUI API 格式 JSON
    try:
        with open("workflow_api.json", "r") as f:
            workflow = json.load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="workflow_api.json template missing on server")

    input_image_bytes = None
    if image_file:
        input_image_bytes = await image_file.read()

    # 执行工作流（假设 6 是 KSampler 提示词节点，9 是 LoadImage 节点）
    try:
        results = run_workflow_blocking(
            workflow_json=workflow,
            input_text=prompt,
            input_image_bytes=input_image_bytes,
            image_node_id="9",
            text_node_id="6"
        )
        if not results:
            raise HTTPException(status_code=500, detail="No output generated")
        
        # 返回第一张生成的图片
        filename, image_bytes = results[0]
        out_path = f"/tmp/{filename}"
        with open(out_path, "wb") as f:
            f.write(image_bytes)
        return FileResponse(out_path, media_type="image/png", filename=filename)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
