雷霆大杠雷
# AI 摄影助手

## 项目介绍
这是一个基于 Flask 的后端工程化重构项目，包含移动端风格的摄影助手前端界面。

## 目录结构
- `run.py`: 项目启动入口
- `app/`: 应用源码
  - `__init__.py`: 应用工厂
  - `routes.py`: 路由定义
  - `services.py`: 业务逻辑（OpenAI调用、图片处理）
  - `templates/`: HTML模板
  - `static/`: 静态资源（CSS, JS）
- `image/`: 图片资源目录

## 如何运行
1. 确保已安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
2. 运行项目：
   ```bash
   python run.py
   ```
3. 打开浏览器访问：`http://localhost:5000` (或手机访问局域网IP)

## 功能说明
- **左侧图库**：展示 `image` 目录下的图片，点击选择。
- **右侧预设**：选择不同的摄影风格建议预设。
- **中间相机**：显示当前图片，点击拍照按钮上传给AI获取建议。
- **AI反馈**：流式输出AI建议，带有平滑的进度条动画。
