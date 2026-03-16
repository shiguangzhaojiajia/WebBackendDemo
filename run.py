import os
import asyncio
from app import create_app
from hypercorn.config import Config
from hypercorn.asyncio import serve
from asgiref.wsgi import WsgiToAsgi
from generate_certs import generate_self_signed_cert

app = create_app()

# 将 Flask (WSGI) 包装为 ASGI 以支持 HTTP/3
asgi_app = WsgiToAsgi(app)

async def main():
    # 1. 确保生成证书（HTTP/3 必须使用 HTTPS）
    cert_file = "cert.pem"
    key_file = "key.pem"
    generate_self_signed_cert(cert_file, key_file)

    # 2. 配置 Hypercorn 支持 HTTP/3 (QUIC)
    config = Config()
    config.bind = ["0.0.0.0:5000"]
    config.certfile = cert_file
    config.keyfile = key_file
    
    # 启用 HTTP/3 (QUIC)
    config.quic_bind = ["0.0.0.0:5000"]
    
    print("Starting server on https://localhost:5000 (HTTP/3 enabled)")
    await serve(asgi_app, config)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
