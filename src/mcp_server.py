import asyncio
import mcp.types as types
from src.news_fetcher import NewsFetcher
from mcp.server.fastmcp import FastMCP
import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse, HTMLResponse
import os

# 创建FastAPI应用
app = FastAPI(title="News MCP Server")

# 创建MCP服务器
mcp = FastMCP("NewsServer")


class NewsMCPServer:
    def __init__(self):
        self.news_fetcher = NewsFetcher()
        self.setup_routes()

    def setup_routes(self):
        """设置HTTP路由"""

        # 添加根路径的HTML响应
        @app.get("/", response_class=HTMLResponse)
        async def root():
            return """
            <!DOCTYPE html>
            <html>
            <head>
                <title>News MCP Server</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 40px; }
                    h1 { color: #333; }
                    .endpoint { background: #f5f5f5; padding: 10px; margin: 10px 0; border-left: 4px solid #007acc; }
                    code { background: #eee; padding: 2px 4px; }
                </style>
            </head>
            <body>
                <h1>📰 News MCP Server</h1>
                <p>服务器运行正常！可用的API端点：</p>

                <div class="endpoint">
                    <strong>健康检查</strong><br>
                    <code>GET /health</code><br>
                    <a href="/health" target="_blank">测试</a>
                </div>

                <div class="endpoint">
                    <strong>新闻分类</strong><br>
                    <code>GET /news/categories</code><br>
                    <a href="/news/categories" target="_blank">测试</a>
                </div>

                <div class="endpoint">
                    <strong>热点新闻</strong><br>
                    <code>GET /news/hot?category=tech&limit=5</code><br>
                    <a href="/news/hot?category=tech&limit=3" target="_blank">测试科技新闻</a>
                </div>

                <div class="endpoint">
                    <strong>搜索新闻</strong><br>
                    <code>GET /news/search?keyword=科技&limit=5</code><br>
                    <a href="/news/search?keyword=科技&limit=2" target="_blank">测试搜索</a>
                </div>

                <hr>
                <p>查看 <a href="/docs" target="_blank">API文档</a> 获取完整接口信息</p>
            </body>
            </html>
            """

        @app.get("/health")
        async def health_check():
            return {"status": "healthy", "service": "News MCP Server"}

        @app.get("/news/categories")
        async def get_categories():
            categories = list(self.news_fetcher.news_sources.keys())
            return JSONResponse({
                "categories": categories,
                "message": f"可用的新闻分类: {', '.join(categories)}"
            })

        @app.get("/news/hot")
        async def get_hot_news_api(category: str = "general", limit: int = 10):
            try:
                result = await self.get_hot_news(category, limit)
                return JSONResponse({
                    "success": True,
                    "category": category,
                    "limit": limit,
                    "data": result
                })
            except Exception as e:
                return JSONResponse({
                    "success": False,
                    "error": str(e)
                }, status_code=500)

        @app.get("/news/search")
        async def search_news_api(keyword: str, limit: int = 10):
            try:
                result = await self.search_news(keyword, limit)
                return JSONResponse({
                    "success": True,
                    "keyword": keyword,
                    "limit": limit,
                    "data": result
                })
            except Exception as e:
                return JSONResponse({
                    "success": False,
                    "error": str(e)
                }, status_code=500)

    @mcp.tool()
    async def get_hot_news(self, category: str = "general", limit: int = 10) -> str:
        """获取热点新闻"""
        try:
            news_list = await self.news_fetcher.fetch_hot_news(category, limit)
            return self._format_news(news_list)
        except Exception as e:
            return f"获取新闻失败: {str(e)}"

    @mcp.tool()
    async def search_news(self, keyword: str, limit: int = 10) -> str:
        """搜索新闻"""
        try:
            news_list = await self.news_fetcher.search_news(keyword, limit)
            return self._format_news(news_list)
        except Exception as e:
            return f"搜索新闻时出错: {e}"

    def _format_news(self, news_list: list) -> str:
        """格式化新闻列表"""
        if not news_list:
            return "没有找到新闻"

        result = []
        for i, news in enumerate(news_list, 1):
            result.append(f"{i}. {news.get('title', '无标题')}")
            if news.get('source'):
                result.append(f"   来源: {news['source']}")
            if news.get('time'):
                result.append(f"   时间: {news['time']}")
            if news.get('url'):
                result.append(f"   链接: {news['url']}")
            result.append("")  # 空行分隔

        return "\n".join(result)


# 创建服务器实例
server = NewsMCPServer()


@app.on_event("startup")
async def startup_event():
    """启动时初始化"""
    print("News MCP Server starting up...")


@app.on_event("shutdown")
async def shutdown_event():
    """关闭时清理"""
    await server.news_fetcher.close()
    print("News MCP Server shutting down...")


def run_server(host: str = "0.0.0.0", port: int = 8000):
    """运行服务器"""
    print(f"Starting server on http://{host}:{port}")
    print(f"👉 本地访问地址: http://localhost:{port}")
    print(f"📚 API文档地址: http://localhost:{port}/docs")
    uvicorn.run(app, host=host, port=port)


if __name__ == '__main__':
    # 测试模式
    async def test_server():
        print("Testing news server...")
        categories = list(server.news_fetcher.news_sources.keys())
        print(f"可用的新闻分类: {', '.join(categories)}")

        # 测试获取新闻
        for category in categories[:1]:  # 只测试第一个分类
            print(f"\n测试 {category} 新闻:")
            result = await server.get_hot_news(category, limit=2)
            print(result)


    # 如果是直接运行，进行测试
    asyncio.run(test_server())