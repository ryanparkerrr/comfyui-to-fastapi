# ⚡ ComfyUI FastAPI Wrapper

[English](#english) | [中文说明](#中文说明)

---

## English

A lightweight FastAPI microservice that wraps complex ComfyUI API workflows into standard, production-ready RESTful endpoints. Perfect for SaaS integration (like Ourofield) and concurrent image/video generation.

### 🚀 Why Use This?
- **Headless API**: No need to deal with ComfyUI's WebUI.
- **WebSocket State Machine**: Handles blocking HTTP responses by waiting for specific ComfyUI execution socket signals.
- **Dynamic Parameter Injection**: Easily pass text prompts and dynamic image uploads directly via standard multipart forms.

### 📦 Setup & Run

1. Make sure your ComfyUI is running on `http://127.0.0.1:8188`.
2. Save your ComfyUI workflow as **API format** (Enable Developer Mode in ComfyUI settings -> Save API Format) and rename it to `workflow_api.json` in this root directory.
3. Install dependencies:
```bash
pip install -r requirements.txt
```
4. Run the wrapper:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```
*(Or run with Docker)*:
```bash
docker-compose up --build
```
5. Try it out via Swagger UI at `http://localhost:8000/docs`.

---

## 中文说明

一个轻量级的 FastAPI 微服务，将复杂的 ComfyUI API 工作流封装为标准、生产就绪的 RESTful 接口。非常适合 SaaS 应用集成（如 Ourofield）以及高并发的图文/视频生成业务。

### 🚀 核心优势
- **无头 API 服务**：完全脱离 ComfyUI WebUI 界面，直接以 API 形式驱动任务。
- **WebSocket 状态机**：通过监听 ComfyUI 底层的 Socket 信号（如 `executing` 事件）实现任务状态阻塞同步，避免盲目轮询。
- **动态参数注入**：支持通过标准的 Multipart 表单动态传入文本提示词（Prompts）和上传输入图片。

### 📦 快速启动

1. 确保你的 ComfyUI 正在后台运行，默认地址为 `http://127.0.0.1:8188`。
2. 将你的 ComfyUI 工作流保存为 **API 格式**（在 ComfyUI 设置中开启 Developer Mode -> 点击 Save API Format），并将其重命名为 `workflow_api.json` 放置在该项目根目录下。
3. 安装依赖：
```bash
pip install -r requirements.txt
```
4. 运行服务：
```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```
*（或者使用 Docker 启动）*：
```bash
docker-compose up --build
```
5. 打开浏览器访问 `http://localhost:8000/docs` 进入 Swagger UI 即可进行接口调试。
