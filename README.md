# AI 摄影助手 - 纯后端 API 项目

本项目是一个基于 Python Flask 和字节跳动 ARK 平台的高性能 AI 摄影指导后端。它接收图片的 Base64 编码，利用多模态大模型进行分析，并返回专业的摄影构图建议。

---

## 1. 技术栈与架构
- **核心框架**: Flask (Python)
- **AI 引擎**: 字节跳动 ARK 平台 (多模态 Vision 模型)
- **图片处理**: Pillow (自动解码、极致压缩、色彩空间优化)
- **协议支持**: 
  - **HTTP/1.1** (当前测试模式)
  - **CORS 全开放**: 允许任何外部前端跨域调用
- **部署方式**: 模块化包结构 (`app/` 目录隔离逻辑)

---

## 2. 核心技术原理
1.  **极简交互**: 抛弃传统的 Form-Data，采用纯 JSON 传输 (`image` + `preset`)，方便移动端和现代前端接入。
2.  **极致性能优化**:
    *   **后端自动预处理**: 即使前端传输 Base64，后端在调用 AI 前会自动执行解码并进行**双线性插值压缩**。
    *   **尺寸控制**: 统一缩放至 600px 级别，大幅降低 AI 推理延迟。
    *   **并发处理**: 开启多线程模式，支持多个 AI 请求并发执行。
3.  **提示词工程**: 内置 `SYSTEM_PROMPT` 严格控制 AI 回复的字数（80字内）和风格（通俗易懂），确保响应即时且专业。

---

## 3. 项目结构
```text
.
├── app/
│   ├── __init__.py    # Flask 初始化 & CORS 配置
│   ├── routes.py      # API 路由定义
│   └── services.py    # 图片处理 & AI 调用逻辑
├── .env               # 环境变量 (ARK_API_KEY)
├── run.py             # 入口启动文件
├── api_tester.html    # 配套的 API 测试前端 (双击打开即可测试)
└── MINIMAL_API_DOC.md # 详细的 API 接口文档
```

---

## 4. 快速开始
1.  **安装依赖**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **配置 Key**: 在 `.env` 文件中填入您的 `ARK_API_KEY`。
3.  **启动后端**:
    ```bash
    python run.py
    ```
4.  **开始测试**: 双击打开 [api_tester.html](file:///c:/Users/Administrator/Desktop/测试后端Demo/api_tester.html) 进行联调。

---

## 5. 接口摘要
- **POST `/api/chat`**: 核心接口，接收 JSON 体。
- **GET `/`**: 状态检查。

详细接口规范请参阅：**[MINIMAL_API_DOC.md](file:///c:/Users/Administrator/Desktop/测试后端Demo/MINIMAL_API_DOC.md)**。
