import requests
import time
import csv
from bs4 import BeautifulSoup
from urllib.parse import urljoin


def fetch_html(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    max_retries = 3

    for attempt in range(max_retries):
        print(f"正在尝试请求... (第 {attempt + 1}/{max_retries} 次)")
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.encoding = 'utf-8'
            return response
        except requests.exceptions.Timeout:
            print(f"请求超时。")
            if attempt < max_retries - 1:
                print("等待 2 秒后重试...\n")
                time.sleep(2)
            else:
                print("已达到最大重试次数，放弃请求。")
                return None
        except requests.exceptions.RequestException as e:
            print(f"发生其他网络异常: {e}")
            return None


def parse_html(html_content, base_url="https://www.chinanews.com.cn"):
    soup = BeautifulSoup(html_content, "html.parser")
    items = soup.select("div.content_list li")
    parsed_data = []

    for item in items:
        try:
            # 字段缺失时填空字符串
            title_node = item.select_one(".dd_bt a")
            title = title_node.get_text(strip=True) if title_node else ""
            link = title_node.get("href", "") if title_node else ""
            link = urljoin(base_url, link)

            time_node = item.select_one(".dd_time")
            publish_time = time_node.get_text(strip=True) if time_node else ""

            author = "中国新闻网"

            record = {
                "title": title,
                "publish_time": publish_time,
                "author": author,
                "link": link
            }

            # 确保标题和链接有值才加入列表
            if title and link:
                parsed_data.append(record)
        except Exception as e:
            # 单条记录解析失败不崩溃，记录并跳过
            print(f"[警告] 某条记录解析失败，已跳过。原因: {e}")
            continue

    return parsed_data


def save_to_csv(data, filename="result.csv"):
    # 定义列名
    headers = ["title", "publish_time", "author", "link"]

    # 使用 utf-8 编码，newline='' 防止 Windows 下出现多余空行
    with open(filename, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()  # 写入表头
        writer.writerows(data)  # 写入数据


if __name__ == "__main__":
    target_url = "https://www.chinanews.com.cn/scroll-news/news1.html"
    response = fetch_html(target_url)

    if response and response.status_code == 200:
        print("\n--- 开始解析数据 ---")
        data = parse_html(response.text)

        if data:
            print(f"正在将数据写入 result.csv ...")
            save_to_csv(data)
            print(f"成功抓取并保存了 {len(data)} 条记录到 result.csv")
        else:
            print("未解析到任何有效数据，不生成 CSV 文件。")