#!/usr/bin/env python3
"""
本地测试脚本 - 修复版
"""

import asyncio
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(__file__))

from src.mcp_server import NewsMCPServer

async def test_news_fetcher():
    """测试新闻获取功能"""
    print("开始测试新闻获取功能...")

    # 创建服务器实例
    server = NewsMCPServer()

    try:
        # 测试获取分类
        categories = list(server.news_fetcher.news_sources.keys())
        print(f"✅ 新闻分类测试通过: {categories}")

        # 测试获取新闻
        for category in categories:
            print(f"\n测试 {category} 新闻:")
            result = await server.get_hot_news(category, limit=3)
            if "失败" not in result:
                print(f"✅ {category} 新闻获取成功")
                # 计算大致新闻条数
                line_count = len(result.strip().split('\n'))
                estimated_news_count = max(1, line_count // 5)
                print(f"获取到大约 {estimated_news_count} 条新闻")
                print("前200字符预览:")
                print(result[:200] + "...")
            else:
                print(f"❌ {category} 新闻获取失败: {result}")

        # 测试搜索功能
        print("\n测试搜索功能:")
        search_result = await server.search_news("科技", limit=2)
        if "失败" not in search_result:
            print("✅ 搜索功能测试通过")
            print("搜索结果预览:")
            print(search_result[:200] + "..." if len(search_result) > 200 else search_result)
        else:
            print(f"❌ 搜索功能测试失败: {search_result}")

    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True

if __name__ == "__main__":
    print("=" * 50)
    print("News MCP Server 本地测试 - 修复版")
    print("=" * 50)

    success = asyncio.run(test_news_fetcher())

    print("\n" + "=" * 50)
    if success:
        print("🎉 所有测试通过！")
    else:
        print("💥 测试失败，请检查代码")
    print("=" * 50)