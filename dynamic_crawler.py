import os
import csv
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup


class DynamicQuoteCrawler:
    def __init__(self):
        self.url = "https://quotes.toscrape.com/js/"
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

        # 确保 data 目录存在
        os.makedirs("data", exist_ok=True)
        self.output_file = "data/dynamic_quotes.csv"

    def fetch_page(self):
        """使用 Playwright 渲染并获取动态 HTML"""
        print(f"[请求] 启动浏览器访问: {self.url}")
        with sync_playwright() as p:
            # 启动无头浏览器
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=self.user_agent)
            page = context.new_page()

            # 访问网页
            page.goto(self.url)

            # 核心：等待动态元素 .quote 加载完毕 (默认等待 30 秒)
            print("[等待] 正在等待动态内容渲染...")
            page.wait_for_selector(".quote")

            # 获取渲染后的完整 HTML
            html_content = page.content()
            print(f"[成功] 获取 HTML 成功，长度: {len(html_content)}")

            browser.close()
            return html_content

    def parse_page(self, html_content):
        """使用 BeautifulSoup 解析渲染后的 HTML"""
        print("[解析] 开始解析数据...")
        soup = BeautifulSoup(html_content, "html.parser")
        quotes = soup.select(".quote")
        data = []

        for q in quotes:
            try:
                text_node = q.select_one(".text")
                author_node = q.select_one(".author")
                tag_nodes = q.select(".tags .tag")

                text = text_node.get_text(strip=True) if text_node else ""
                author = author_node.get_text(strip=True) if author_node else ""
                # 多个标签用逗号拼接
                tags = ", ".join([tag.get_text(strip=True) for tag in tag_nodes])

                if text and author:
                    data.append({
                        "text": text,
                        "author": author,
                        "tags": tags
                    })
            except Exception as e:
                print(f"[警告] 单条数据解析失败: {e}")
                continue

        print(f"[解析] 完成，共获取 {len(data)} 条数据。")
        return data

    def save_to_csv(self, data):
        """持久化数据"""
        headers = ["text", "author", "tags"]
        print(f"[保存] 正在写入数据至 {self.output_file} ...")

        try:
            with open(self.output_file, mode="w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(data)
            print("[成功] 数据保存完毕！")
        except Exception as e:
            print(f"[错误] 保存失败: {e}")

    def run(self):
        """主调度模块"""
        print("=== 动态爬虫启动 (Playwright + BeautifulSoup) ===")
        html = self.fetch_page()
        if html:
            data = self.parse_page(html)
            if data:
                self.save_to_csv(data)
                print(f"=== 爬虫结束，成功抓取 {len(data)} 条数据 ===")
            else:
                print("=== 未解析到数据 ===")
        else:
            print("=== 页面渲染失败 ===")


if __name__ == "__main__":
    crawler = DynamicQuoteCrawler()
    crawler.run()