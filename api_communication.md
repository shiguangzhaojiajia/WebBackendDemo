# 前后端通信协议文档 (HTTP/3 升级版)

本文档详细描述了 AI 摄影助手前后端基于 **HTTP/3 (QUIC)** 协议的通信规范。

---

## 1. 通信概览
- **协议**: **HTTP/3 (QUIC)** over UDP
- **传输层安全**: **HTTPS** (TLS 1.3 强制)
- **数据交换格式**: 
  - 获取资源: JSON
  - 发送请求: Multipart/Form-Data (支持二进制文件上传)
  - 响应推送: 流式数据输出 (HTTP/3 Streams)
- **Base URL**: `https://localhost:5000` (开发环境，需接受自签名证书)

---

## 2. HTTP/3 关键特性说明
1.  **极速连接**: 基于 UDP 的 QUIC 协议消除了传统 TCP 的握手延迟，AI 对话的流式响应几乎达到物理极限。
2.  **多路复用**: 在同一连接上可以并行加载多张图库图片和进行 AI 聊天，且不会发生 TCP 级别的队头阻塞。
3.  **HTTPS 强制**: 所有的通信必须通过 HTTPS 加密，开发环境下后端会自动生成 `cert.pem` 和 `key.pem` 证书。

---

## 3. 接口详解

### 3.1 获取图库图片列表
- **Endpoint**: `/api/images`
- **Method**: `GET`
- **响应格式 (JSON)**:
  ```json
  [
    { "name": "IMG_1234.jpg", "url": "/image/IMG_1234.jpg" },
    ...
  ]
  ```

### 3.2 发起 AI 构图分析 (流式响应)
- **Endpoint**: `/api/chat`
- **Method**: `POST`
- **请求体 (FormData)**:
  | Key | Type | 描述 |
  | :--- | :--- | :--- |
  | `image` | File (Binary) | 待分析的图片文件 |
  | `preset` | String | 摄影风格预设指令 |

- **响应机制 (HTTP/3 Stream)**:
  - 响应会利用 HTTP/3 的 Stream 特性进行增量推送。
  - **Mime-Type**: `text/plain`
  - 前端仍使用 `ReadableStream` 进行非阻塞式接收。

---

## 4. 异常处理规范

| 状态码 | 类型 | 描述 |
| :--- | :--- | :--- |
| `400` | 参数缺失 | 必填项 `image` 或 `preset` 为空 |
| `413` | 载荷过大 | 超过服务器配置限制 (10MB) |
| `500` | 内部错误 | 后端处理或 AI 调用失败 |

---

## 5. 开发调试建议
- **证书配置**: 访问时若浏览器提示“您的连接不是私密连接”，需点击“高级”并选择“继续前往 localhost”。
- **协议验证**: 在浏览器控制台的 Network 面板中，检查 "Protocol" 栏应显示 `h3`。
- **并发控制**: 后端通过 `hypercorn` 异步驱动，支持极高并发的流式对话。
