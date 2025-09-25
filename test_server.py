import asyncio
from src.mcp_server import NewsMCPServer


async def test_server():
    server = NewsMCPServer()

    # 测试获取分类
    result = await server.get_news_categories()
    print("新闻分类:")
    print(result)

    # 测试获取科技新闻
    result = await server.get_hot_news("tech", 20)
    print("\n科技新闻:")
    print(result)

    # 测试搜索新闻
    result = await server.search_news("人工智能", 3)
    print("\n搜索'人工智能'结果:")
    print(result)


if __name__ == "__main__":
    asyncio.run(test_server())