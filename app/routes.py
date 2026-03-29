import os
from flask import Blueprint, request, jsonify
from app.services import compress_image_base64, get_ai_response

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """根路径返回 API 状态"""
    return jsonify({
        "status": "online",
        "message": "AI Photo Assistant API is running. Please use /api/chat for analysis.",
        "documentation": "/MINIMAL_API_DOC.md (local file)"
    })

@bp.route('/api/chat', methods=['POST'])
def chat():
    """
    极简标准 API: 发起 AI 分析
    接收内容类型: application/json
    请求体: { "image": "base64_string", "preset": "text_instruction" }
    """
    try:
        # 获取 JSON 请求体
        data = request.get_json()
        
        if not data:
            return jsonify({"code": 400, "message": "请求体不能为空"}), 400
            
        image_base64 = data.get('image')
        preset_text = data.get('preset')
        
        if not image_base64 or not preset_text:
            return jsonify({"code": 400, "message": "字段 'image' 或 'preset' 缺失"}), 400
        
        # 1. 在后端进行极致压缩处理（即使传的是 base64，后端也要优化以加速 AI 识别）
        optimized_base64 = compress_image_base64(image_base64)
        
        # 2. 调用 AI 核心服务（非流式一次性返回）
        ai_content = get_ai_response(optimized_base64, preset_text)
        
        # 3. 返回标准结构化 JSON
        return jsonify({
            "code": 200,
            "message": "success",
            "data": {
                "advice": ai_content
            }
        })
    
    except Exception as e:
        return jsonify({
            "code": 500, 
            "message": f"服务器处理异常: {str(e)}"
        }), 500
