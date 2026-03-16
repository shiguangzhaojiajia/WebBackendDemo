import os
import base64
import io
from PIL import Image
from flask import Flask, request, jsonify, Response, render_template
from flask_cors import CORS
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()
app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10M图片限制

# 初始化OpenAI客户端（字节ARK）
client = OpenAI(
    base_url="https://ark.cn-beijing.volces.com/api/v3/bots",  # 非北京可换：cn-shanghai/cn-guangzhou
    api_key=os.environ.get("ARK_API_KEY")
)

# 替换成你的智能体ID！！！
BOT_ID = "bot-20260316170629-bwbdg"

# 通俗化+极速版提示词
SYSTEM_PROMPT = """你是一位耐心友好的摄影指导老师，专为摄影新手提供简单易懂的拍照建议，严格遵守以下规则：
1. 响应速度：禁止深度思考，仅用最快速度给出核心建议，总回复控制在80字内；
2. 语言风格：温和礼貌、通俗易懂，用大白话指导，避免专业术语，让普通人一眼看懂；
3. 输出格式：
   - 先给通俗建议（比如："可以稍微把手机往上抬一点哦～"）；
   - 若无需调整：先夸赞（比如："拍得超棒！角度完全符合预期😊"），再输出"可以拍照啦～"；
   - 最后括号内附1个简短专业术语（比如："(专业指导：镜头上抬15°)"）；
4. 仅聚焦摄像角度调整，不涉及其他内容，确保最快输出结果。"""

# 【极致压缩】图片压缩函数（核心提速）
def compress_image(image_file, max_size=(600, 600), quality=60):
    try:
        img = Image.open(image_file)
        # 统一转为RGB（避免PNG透明通道导致处理慢）
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        img.thumbnail(max_size)  # 压缩到600x600以内
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='JPEG', quality=quality, optimize=True)
        img_byte_arr = img_byte_arr.getvalue()
        return base64.b64encode(img_byte_arr).decode('utf-8')
    except Exception as e:
        # 压缩失败则用原图片（降级处理）
        image_file.seek(0)
        return base64.b64encode(image_file.read()).decode('utf-8')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        # 1. 解析请求数据
        preset_text = request.form.get('preset', '')
        image_file = request.files.get('image')
        
        if not image_file or not preset_text:
            return jsonify({"error": "请上传图片并填写预设文本"}), 400
        
        # 2. 极致压缩图片（核心提速）
        image_base64 = compress_image(image_file)
        
        # 3. 构建消息体
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}
                    },
                    {"type": "text", "text": f"按照这个要求给建议：{preset_text}"}
                ]
            }
        ]
        
        # 4. 极速参数配置
        def generate_stream():
            try:
                stream = client.chat.completions.create(
                    model=BOT_ID,
                    messages=messages,
                    stream=True,
                    temperature=0.0,      # 0=最快响应
                    max_tokens=80,         # 放宽token避免截断
                    top_p=0.0,             # 最小候选词范围
                    frequency_penalty=0,
                    presence_penalty=0,
                    timeout=10.0           # API超时10秒
                )
                for chunk in stream:
                    if chunk.choices and chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
            except Exception as e:
                yield f"抱歉～分析图片时出了点小问题：{str(e)[:30]}，请重试～"
    
        # 返回流式响应
        return Response(generate_stream(), mimetype='text/plain')
    
    except Exception as e:
        return jsonify({"error": f"服务器错误：{str(e)}"}), 500

if __name__ == '__main__':
    # 开发环境开启debug，提升首次响应速度
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)