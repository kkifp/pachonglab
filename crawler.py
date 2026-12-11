import time
import csv
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


class NewsCrawler:
    def __init__(self):
        self.base_url = "https://www.chinanews.com.cn"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        self.timeout = 10
        self.max_retries = 3
        self.delay = 2
        self.default_author = "中国新闻网"
        import os
        # ... 在 __init__ 里 ...
        os.makedirs("data", exist_ok=True)  # 如果没有 data 文件夹则自动创建
        self.output_file = "data/result.csv"

    def fetch_page(self, page_num):
        """请求模块：获取指定页码的 HTML"""
        url = f"{self.base_url}/scroll-news/news{page_num}.html"

        for attempt in range(self.max_retries):
            print(f"  [请求] 正在抓取第 {page_num} 页 (尝试 {attempt + 1}/{self.max_retries})")
            time.sleep(self.delay)

            try:
                response = requests.get(url, headers=self.headers, timeout=self.timeout)
                response.encoding = 'utf-8'

                if response.status_code != 200:
                    raise requests.exceptions.HTTPError(f"HTTP 状态码异常: {response.status_code}")

                print(f"  [成功] 第 {page_num} 页抓取成功 (HTML 长度: {len(response.text)})")
                return response.text

            except (requests.exceptions.RequestException, requests.exceptions.HTTPError) as e:
                print(f"  [失败] 请求第 {page_num} 页出错: {e}")
                if attempt == self.max_retries - 1:
                    print(f"  [放弃] 第 {page_num} 页已达最大重试次数，跳过。")
                    return None

    def parse_page(self, html_content):
        """解析模块：从 HTML 中提取数据"""
        soup = BeautifulSoup(html_content, "html.parser")
        items = soup.select("div.content_list li")
        parsed_data = []

        for item in items:
            try:
                title_node = item.select_one(".dd_bt a")
                if title_node:
                    title = title_node.get_text(strip=True)
                    link = title_node.get("href", "")
                    link = urljoin(self.base_url, link)
                else:
                    title = ""
                    link = ""

                time_node = item.select_one(".dd_time")
                publish_time = time_node.get_text(strip=True) if time_node else ""

                record = {
                    "title": title,
                    "publish_time": publish_time,
                    "author": self.default_author,
                    "link": link
                }

                if title and link:
                    parsed_data.append(record)

            except Exception as e:
                print(f"  [警告] 某条记录解析失败，已跳过。原因: {e}")
                continue

        return parsed_data

    def save_to_csv(self, data):
        """持久化模块：保存数据到 CSV"""
        headers = ["title", "publish_time", "author", "link"]

        print(f"  [保存] 正在将 {len(data)} 条数据写入 {self.output_file} ...")
        try:
            # 使用 utf-8-sig 防止 Excel 打开乱码，newline='' 防止多余空行
            with open(self.output_file, mode="w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(data)
            print(f"  [成功] 数据已成功保存至 {self.output_file}")
        except Exception as e:
            print(f"  [错误] 保存 CSV 文件时发生异常: {e}")

    def run(self, max_pages=3):
        """调度模块：控制抓取流程"""
        print(f"=== 爬虫启动 ===")
        print(f"目标站点: {self.base_url}")
        print(f"计划抓取页数: {max_pages} 页")
        print(f"请求间隔: {self.delay} 秒\n")

        all_data = []

        for page in range(1, max_pages + 1):
            print(f"--- 开始处理第 {page} 页 ---")

            html = self.fetch_page(page)

            if html:
                page_data = self.parse_page(html)
                all_data.extend(page_data)
                print(f"  [解析] 第 {page} 页解析完成，获得 {len(page_data)} 条数据。")

            print(f"--- 第 {page} 页处理结束 ---\n")

        # 最后统一持久化数据
        if all_data:
            self.save_to_csv(all_data)
            print(f"=== 爬虫结束，共成功抓取并保存 {len(all_data)} 条记录 ===")
        else:
            print("=== 爬虫结束，未获取到任何数据 ===")


if __name__ == "__main__":
    crawler = NewsCrawler()
    crawler.run(max_pages=3)