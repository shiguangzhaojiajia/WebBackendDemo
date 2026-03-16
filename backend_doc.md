# AI 摄影助手 - 后端技术文档

本文档详细说明了 AI 摄影助手后端的架构设计、核心源码、功能实现以及前后端交互的数据协议。

---

## 1. 项目架构概览

后端采用 **Flask** 框架，遵循工程化的包结构设计：
- `run.py`: 项目启动入口，负责运行开发服务器。
- `app/`: 应用核心包。
    - `__init__.py`: 应用工厂，处理 Flask 初始化、CORS 配置及蓝图注册。
    - `routes.py`: 路由层，定义 API 接口及静态页面服务。
    - `services.py`: 业务逻辑层，封装图片处理、OpenAI (字节 ARK) 流式调用。
- `image/`: 静态图片资源目录，供前端图库调用。

---

## 2. 核心功能说明

1.  **静态页面服务**：提供前端 `index.html` 及相关 CSS/JS 资源的托管。
2.  **图库自动遍历**：自动扫描 `image/` 目录，动态生成图片列表返回给前端。
3.  **图片极致压缩**：在发送给 AI 之前，对图片进行尺寸缩放（600x600）和质量压缩（JPEG 60%），大幅提升上传和 AI 响应速度。
4.  **AI 流式对话**：对接字节跳动 ARK 平台智能体（Vision 能力），支持多模态（图片+文本）输入，并以流式（Streaming）方式推送回复。
5.  **摄影风格预设**：根据前端传入的预设风格（人像、风景等），结合 System Prompt 生成针对性的构图建议。

---

## 3. 前后端交互协议

### 3.1 获取图库列表
-   **接口**: `GET /api/images`
-   **功能**: 获取 `image/` 文件夹下的图片清单。
-   **返回数据 (JSON)**:
    ```json
    [
      { "name": "example.jpg", "url": "/image/example.jpg" },
      ...
    ]
    ```

### 3.2 AI 拍照建议请求
-   **接口**: `POST /api/chat`
-   **功能**: 上传图片并获取 AI 构图建议。
-   **请求数据类型 (Multipart/Form-Data)**:
    | 字段名 | 类型 | 描述 |
    | :--- | :--- | :--- |
    | `image` | File (Binary) | 用户选择或拍摄的图片文件 |
    | `preset` | String | 摄影风格预设文本（如：人像、风景建议） |
-   **响应数据类型 (Stream/Plain-Text)**:
    -   **Mimetype**: `text/plain`
    -   **内容**: 原始文本流。前端通过 `ReadableStream` 逐块接收并实时显示。

---

## 4. 后端核心源码

### 4.1 启动入口 [run.py](file:///c:/Users/Administrator/Desktop/测试后端Demo/run.py)
```python
from app import create_app

app = create_app()

if __name__ == '__main__':
    # 开启线程支持以处理并发流式请求
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
```

### 4.2 应用工厂 [__init__.py](file:///c:/Users/Administrator/Desktop/测试后端Demo/app/__init__.py)
```python
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

def create_app():
    load_dotenv() # 加载 .env 中的 API_KEY
    app = Flask(__name__)
    CORS(app) # 允许跨域请求
    app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024 # 限制上传大小
    
    from app.routes import bp as main_bp
    app.register_blueprint(main_bp)
    return app
```

### 4.3 路由逻辑 [routes.py](file:///c:/Users/Administrator/Desktop/测试后端Demo/app/routes.py)
```python
@bp.route('/api/chat', methods=['POST'])
def chat():
    # 接收 Form-Data 数据
    preset_text = request.form.get('preset', '')
    image_file = request.files.get('image')
    
    # 图片压缩处理
    image_base64 = compress_image(image_file)
    
    # 返回 Flask Response 对象，使用生成器实现流式推送
    return Response(generate_stream_response(image_base64, preset_text), mimetype='text/plain')
```

### 4.4 AI 服务逻辑 [services.py](file:///c:/Users/Administrator/Desktop/测试后端Demo/app/services.py)
```python
# 图片压缩逻辑：将图片缩小至 600px 级别，转为 JPEG 格式并降低质量
def compress_image(image_file, max_size=(600, 600), quality=60):
    img = Image.open(image_file)
    img.thumbnail(max_size)
    # ... 转 Base64 ...

# 流式生成器：调用字节 ARK API 并逐字 yield 结果
def generate_stream_response(image_base64, preset_text):
    stream = client.chat.completions.create(
        model=BOT_ID,
        messages=[...],
        stream=True,
        temperature=0.0 # 设置为0确保回复稳定且快速
    )
    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
```

---

## 5. 关键技术细节

-   **并发处理**：`app.run(threaded=True)` 确保流式输出时不会阻塞其他请求。
-   **图片优化**：`img.convert('RGB')` 解决了 PNG 透明通道处理慢的问题。
-   **提示词工程**：`SYSTEM_PROMPT` 限制了回复长度（80字内）和风格（通俗易懂），保证了极速的用户反馈。
