import asyncio
import json
import subprocess
import sys
import os


async def test_mcp_server():
    """测试MCP服务器通信"""
    # 启动服务器进程
    process = await asyncio.create_subprocess_exec(
        sys.executable, "run_server.py",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    try:
        # 发送初始化请求
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }

        # 发送请求
        request_str = json.dumps(init_request) + "\n"
        process.stdin.write(request_str.encode())
        await process.stdin.drain()

        # 读取响应
        response_line = await process.stdout.readline()
        response = json.loads(response_line.decode())
        print("初始化响应:", response)

        # 测试工具列表请求
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        }

        request_str = json.dumps(tools_request) + "\n"
        process.stdin.write(request_str.encode())
        await process.stdin.drain()

        response_line = await process.stdout.readline()
        response = json.loads(response_line.decode())
        print("工具列表响应:", response)

    finally:
        # 关闭进程
        process.terminate()
        await process.wait()


if __name__ == "__main__":
    asyncio.run(test_mcp_server())