import os
from flask import Blueprint, request, jsonify, Response, render_template, send_from_directory, current_app
from app.services import compress_image, generate_stream_response

bp = Blueprint('main', __name__)

# 图片存储路径
IMAGE_FOLDER = os.path.join(os.getcwd(), 'image')

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/api/images')
def list_images():
    """列出image目录下的所有图片"""
    try:
        if not os.path.exists(IMAGE_FOLDER):
            return jsonify([])
        
        images = [f for f in os.listdir(IMAGE_FOLDER) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))]
        # 返回图片URL列表
        return jsonify([{'name': img, 'url': f'/image/{img}'} for img in images])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/image/<path:filename>')
def serve_image(filename):
    """服务image目录下的图片"""
    return send_from_directory(IMAGE_FOLDER, filename)

@bp.route('/api/chat', methods=['POST'])
def chat():
    try:
        # 1. 解析请求数据
        preset_text = request.form.get('preset', '')
        image_file = request.files.get('image')
        
        if not image_file or not preset_text:
            return jsonify({"error": "请上传图片并填写预设文本"}), 400
        
        # 2. 极致压缩图片
        image_base64 = compress_image(image_file)
        
        # 3. 生成流式响应
        return Response(generate_stream_response(image_base64, preset_text), mimetype='text/plain')
    
    except Exception as e:
        return jsonify({"error": f"服务器错误：{str(e)}"}), 500
