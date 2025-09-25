from setuptools import setup, find_packages

setup(
    name="news-mcp",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "mcp>=1.0.0",
        "aiohttp>=3.8.0",
        "beautifulsoup4>=4.12.0",
        "requests>=2.28.0",
        "fastapi>=0.104.0",
        "uvicorn>=0.24.0",
    ],
    author="Your Name",
    author_email="your.email@example.com",
    description="MCP server for fetching hot news",
    python_requires=">=3.8",
)