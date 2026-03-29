from app import create_app

app = create_app()

if __name__ == '__main__':
    print("Starting server on http://localhost:5000 (Plain HTTP for testing)")
    # 使用 threaded=True 支持并发流式输出，host='0.0.0.0' 允许外网/局域网访问
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
