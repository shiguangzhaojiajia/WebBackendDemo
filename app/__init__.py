from flask import Flask
from flask_cors import CORS
import os
from dotenv import load_dotenv

def create_app():
    # 加载环境变量
    load_dotenv()
    
    app = Flask(__name__)
    CORS(app)
    app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10M图片限制
    
    # 注册蓝图
    from app.routes import bp as main_bp
    app.register_blueprint(main_bp)
    
    return app
