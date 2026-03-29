# AI 摄影助手 - 极简后端 API 文档 (JSON 版)

本系统已精简为纯粹的后端服务。不再包含前端页面、静态资源服务或流式输出。所有交互均通过标准的 JSON 请求体完成。

---

## 1. 基础信息
- **Base URL**: `http://localhost:5000`
- **Content-Type**: `application/json`
- **协议**: HTTP/1.1
- **跨域 (CORS)**: 已完全开放 (`*`)，允许任何外部前端直接调用。

---

## 2. 核心接口

### 2.1 发起 AI 构图分析
接收图片的 Base64 编码并返回 AI 建议。

- **Endpoint**: `/api/chat`
- **Method**: `POST`
- **Request Headers**:
  - `Content-Type: application/json`

- **请求体 (Request Body)**:
  ```json
  {
    "image": "data:image/jpeg;base64,/9j/4AAQSkZJRg...", 
    "preset": "人像摄影建议"
  }
  ```
  > 注：`image` 字段可以是带有 `data:image/jpeg;base64,` 前缀的字符串，也可以是纯 Base64 内容。

- **成功响应 (Response)**:
  ```json
  {
    "code": 200,
    "message": "success",
    "data": {
      "advice": "建议稍微把手机往上抬一点哦～拍得超棒！(专业指导：镜头上抬15°)"
    }
  }
  ```

---

## 3. 后端处理逻辑 (内置流程)
为了保证 AI 识别的极速响应，即使你传输的是 Base64，后端依然会自动执行以下优化：
1.  **自动解码与优化**：后端自动将 Base64 转为图像对象。
2.  **极致压缩**：自动缩放至 600px 级别并降低 JPEG 质量，在保证识别率的前提下大幅减小 AI 处理负担。
3.  **智能体分析**：调用字节跳动 ARK 平台的多模态智能体。
4.  **一次性返回**：直接返回分析结果，不再使用流式输出，方便前端处理。

---

## 4. 错误码说明

| 状态码 | 含义 | 场景 |
| :--- | :--- | :--- |
| `200` | 成功 | 请求成功并获取到分析建议 |
| `400` | 参数错误 | 请求体非 JSON、缺失 `image` 或 `preset` 字段 |
| `500` | 服务器异常 | AI 接口超时、Base64 解码失败或其他内部错误 |

---

## 5. 外部前端接入示例 (JavaScript)

```javascript
const requestBody = {
    image: "你的图片Base64字符串",
    preset: "人像摄影，要求高级感"
};

fetch('http://localhost:5000/api/chat', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify(requestBody)
})
.then(res => res.json())
.then(data => {
    if (data.code === 200) {
        console.log("AI 建议:", data.data.advice);
    }
});
```
