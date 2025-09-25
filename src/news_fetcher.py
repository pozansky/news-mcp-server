import httpx
import asyncio
import feedparser
import json
from datetime import datetime
from typing import List, Dict, Optional
from bs4 import BeautifulSoup

class NewsFetcher:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)

        # 配置多个新闻源RSS
        self.news_sources = {
            "tech": [
                "https://www.ithome.com/rss/",  # IT之家 - 稳定可用
                ],
            "general": [
                "http://www.people.com.cn/rss/politics.xml" # 人民日报
            ]
        }

    def _initialize_client(self):
        """初始化HTTP客户端"""
        if self.client is None:
            self.client = httpx.AsyncClient(
                timeout=30.0,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            )

    async def fetch_hot_news(self, category: str="general", limit: int=20) -> List[Dict]:
        """从rss获取热点新闻"""
        self._initialize_client()
        news_list = []
        sources = self.news_sources.get(category, self.news_sources["general"])
        # 并发获取所有RSS源
        tasks = [self._fetch_rss_feed(source) for source in sources[:3]]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        for result in results:
            if isinstance(result, Exception):
                print(f"Error fetching RSS feed: {result}")
                continue
            news_list.extend(result)

        news_list = self._deduplicate_news(news_list)
        news_list.sort(key=lambda x: x.get('time', ''), reverse=True)

        return news_list[:limit]

    async def _fetch_rss_feed(self, rss_url: str) -> List[Dict]:
        """获取单个RSS源的新闻"""
        try:
            response = await self.client.get(rss_url)
            feed = feedparser.parse(response.content)

            news_items = []
            for entry in feed.entries[:10]:  # 每个源取前10条
                news_item = {
                    'title': entry.title,
                    'url': entry.link,
                    'source': feed.feed.get('title', '未知来源'),
                    'time': self._parse_time(entry.get('published', '')),
                    'summary': entry.get('summary', '')[:200]  # 摘要前200字符
                }
                news_items.append(news_item)

            return news_items
        except Exception as e:
            print(f"获取RSS源失败 {rss_url}: {e}")
            return []

    async def search_news(self, keyword: str, limit: int = 10) -> List[Dict]:
        """搜索新闻（使用第三方API或RSS搜索）"""
        # 这里使用Bing新闻搜索API（需要申请免费API key）
        # 暂时先用模拟数据，后续可以接入真实API
        try:
            # 模拟搜索多个源
            all_news = await self.fetch_hot_news("general", 20)
            filtered_news = [
                news for news in all_news
                if keyword.lower() in news['title'].lower()
            ]
            return filtered_news[:limit]
        except Exception as e:
            print(f"搜索新闻失败: {e}")
            return []

    def _parse_time(self, time_str: str) -> str:
        """解析时间字符串"""
        try:
            if time_str:
                # 尝试解析各种时间格式
                time_formats = [
                    '%a, %d %b %Y %H:%M:%S %Z',
                    '%a, %d %b %Y %H:%M:%S %z',
                    '%Y-%m-%dT%H:%M:%S%z',
                    '%Y-%m-%d %H:%M:%S'
                ]

                for fmt in time_formats:
                    try:
                        dt = datetime.strptime(time_str, fmt)
                        return dt.strftime('%Y-%m-%d %H:%M:%S')
                    except ValueError:
                        continue
            return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        except:
            return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def _deduplicate_news(self, news_list: List[Dict]) -> List[Dict]:
        """去重新闻（基于标题）"""
        seen_titles = set()
        unique_news = []

        for news in news_list:
            title = news['title'].lower().strip()
            if title not in seen_titles:
                seen_titles.add(title)
                unique_news.append(news)

        return unique_news

    async def close(self):
        """关闭HTTP客户端"""
        if self.client:
            await self.client.aclose()
            self.client = None

    async def __aenter__(self):
        self._initialize_client()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()