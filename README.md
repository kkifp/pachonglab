# 中新网及动态网站爬虫 (Vibe Coding 实验)

## 项目简介
本项目包含两个爬虫实践：
1. **静态爬虫** (`crawler.py`)：基于 `requests` + `BeautifulSoup`，抓取中新网滚动新闻列表。
2. **动态爬虫** (`dynamic_crawler.py`)：基于 `Playwright` + `BeautifulSoup`，抓取 JS 渲染的动态网站数据。

## 环境依赖
安装依赖：
`pip install -r requirements.txt`
安装 Playwright 浏览器内核：
`playwright install chromium`

## 运行方式
- 运行静态爬虫：`python crawler.py` (结果保存在 `data/result.csv`)
- 运行动态爬虫：`python dynamic_crawler.py` (结果保存在 `data/dynamic_quotes.csv`)

## 设计说明
... (前面静态的说明保持不变) ...
5. **动态渲染突破**：使用 `Playwright` 绕过静态 HTML 限制，通过 `page.wait_for_selector` 确保页面完全渲染后再进行解析，成功抓取 Vue/React 类动态数据。