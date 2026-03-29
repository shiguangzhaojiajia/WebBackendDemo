from flask import Flask
from flask_cors import CORS
import os
from dotenv import load_dotenv

def create_app():
    # 加载环境变量
    load_dotenv()
    
    app = Flask(__name__)
    # 允许所有来源、所有方法、所有头
    CORS(app, resources={r"/*": {"origins": "*"}})
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 放宽限制到50M便于测试
    
    # 注册蓝图
    from app.routes import bp as main_bp
    app.register_blueprint(main_bp)
    
    return app
