#!/usr/bin/env python3
"""
News MCP Server - ModelScope部署版本
"""

from src.mcp_server import run_server
import os
import webbrowser
import threading
import time


def open_browser(port):
    """在浏览器中打开应用"""
    time.sleep(2)  # 等待服务器启动
    url = f"http://localhost:{port}"
    print(f"🔄 正在打开浏览器: {url}")
    try:
        webbrowser.open(url)
    except Exception as e:
        print(f"❌ 无法自动打开浏览器: {e}")
        print(f"📋 请手动访问: {url}")


def main():
    """主函数"""
    # 获取环境变量配置
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))

    print("=" * 60)
    print("📰 News MCP Server Starting...")
    print("=" * 60)
    print(f"📍 监听地址: {host}")
    print(f"🔌 端口: {port}")
    print("=" * 60)
    print("🌐 访问地址:")
    print(f"   本地: http://localhost:{port}")
    print(f"   网络: http://127.0.0.1:{port}")
    print(f"📚 API文档: http://localhost:{port}/docs")
    print("=" * 60)

    # 如果是本地开发，自动打开浏览器
    if host == "0.0.0.0" or host == "127.0.0.1":
        print("🌐 检测到本地开发环境，将自动打开浏览器...")
        browser_thread = threading.Thread(target=open_browser, args=(port,))
        browser_thread.daemon = True
        browser_thread.start()

    # 运行服务器
    run_server(host=host, port=port)


if __name__ == "__main__":
    main()