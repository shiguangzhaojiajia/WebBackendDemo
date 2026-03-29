import os
import base64
import io
from PIL import Image
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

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

# 【极致压缩】图片压缩函数（处理 Base64 输入）
def compress_image_base64(base64_str, max_size=(600, 600), quality=60):
    """
    接收原始 base64 字符串，解码、压缩并重新编码为 base64
    """
    try:
        # 去掉 base64 前缀（如果有）
        if "," in base64_str:
            base64_str = base64_str.split(",")[1]
            
        # 解码
        image_data = base64.b64decode(base64_str)
        img = Image.open(io.BytesIO(image_data))
        
        # 统一转为 RGB
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
            
        # 缩略图处理
        img.thumbnail(max_size)
        
        # 压缩并保存到字节流
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='JPEG', quality=quality, optimize=True)
        
        # 重新编码为 base64
        return base64.b64encode(img_byte_arr.getvalue()).decode('utf-8')
    except Exception as e:
        print(f"Compression error: {e}")
        # 压缩失败则原样返回（去掉前缀后的部分）
        return base64_str

def get_ai_response(image_base64, preset_text):
    """获取完整的 AI 响应内容（非流式，用于标准 JSON 接口）"""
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
    
    try:
        response = client.chat.completions.create(
            model=BOT_ID,
            messages=messages,
            stream=False, # 关闭流式
            temperature=0.0,
            max_tokens=150,
            timeout=15.0
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"分析失败：{str(e)}"

def generate_stream_response(image_base64, preset_text):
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
