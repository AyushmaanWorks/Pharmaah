from __future__ import annotations
import argparse
import json
import time
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin, urlparse
from pathlib import Path

import feedparser
import httpx
import trafilatura
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# -----------------------------
# Data model
# -----------------------------
@dataclass
class Article:
    source_feed: str
    url: str
    title: str
    published: Optional[str]
    author: Optional[str]
    content_text: str
    fetched_at: str

# -----------------------------
# Helpers
# -----------------------------
def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def is_rss_feed(url: str, content: str = None) -> bool:
    if any(x in url.lower() for x in ['/rss', '/feed', '.xml', '/atom']):
        return True
    if content and any(x in content[:500].lower() for x in ['<rss', '<feed', '<atom']):
        return True
    return False

def get_selenium_driver(headless: bool = True) -> webdriver.Chrome:
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def extract_text_from_html(html: str, url: str) -> str:
    downloaded = trafilatura.extract(
        html,
        url=url,
        include_comments=False,
        include_tables=True,
        include_formatting=False,
        favor_recall=True,
    )
    if downloaded and len(downloaded.strip()) >= 200:
        return downloaded.strip()
    
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    return "\n".join(lines).strip()

def fetch_url_httpx(client: httpx.Client, url: str, timeout: float = 25.0, retries: int = 3) -> str:
    last_err: Optional[Exception] = None
    for attempt in range(1, retries + 1):
        try:
            r = client.get(url, timeout=timeout, follow_redirects=True)
            r.raise_for_status()
            return r.text
        except Exception as e:
            last_err = e
            time.sleep(0.6 * attempt)
    raise RuntimeError(f"Failed to fetch {url}. Last error: {last_err}")

def fetch_url_selenium(driver: webdriver.Chrome, url: str, wait_time: int = 10) -> str:
    driver.get(url)
    try:
        WebDriverWait(driver, wait_time).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        time.sleep(2)
    except:
        pass
    return driver.page_source

def extract_links_from_page(html: str, base_url: str, same_domain_only: bool = True) -> List[str]:
    soup = BeautifulSoup(html, "lxml")
    links = []
    base_domain = urlparse(base_url).netloc
    
    article_selectors = [
        'article a', '.post a', '.entry a', '.blog-post a', 'h2 a',
        'h3 a', '.article-title a', '.post-title a',
        'a[href*="/blog/"]', 'a[href*="/post/"]', 'a[href*="/article/"]',
    ]
    
    found = set()
    for selector in article_selectors:
        for link in soup.select(selector):
            href = link.get('href')
            if href:
                full_url = urljoin(base_url, href)
                if same_domain_only and urlparse(full_url).netloc != base_domain:
                    continue
                if any(x in full_url.lower() for x in ['#', 'javascript:', 'mailto:', '/tag/', '/category/', '/author/']):
                    continue
                found.add(full_url)
    
    if not found:
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            if same_domain_only and urlparse(full_url).netloc != base_domain:
                continue
            if any(x in full_url.lower() for x in ['#', 'javascript:', 'mailto:']):
                continue
            found.add(full_url)
    
    return list(found)

def safe_get_entry_link(entry: Dict[str, Any]) -> Optional[str]:
    link = entry.get("link")
    if link: return str(link)
    links = entry.get("links") or []
    for l in links:
        if isinstance(l, dict) and l.get("href"):
            return str(l["href"])
    return None

def safe_get_published(entry: Dict[str, Any]) -> Optional[str]:
    if entry.get("published"): return str(entry["published"])
    if entry.get("updated"): return str(entry["updated"])
    return None

# -----------------------------
# Core scraping
# -----------------------------
def scrape_rss_feed(feed_url, client, driver, max_items=20, sleep_s=0.0, use_selenium=False):
    parsed = feedparser.parse(feed_url)
    if parsed.bozo and not parsed.entries:
        raise RuntimeError(f"Could not parse feed: {feed_url}")
    
    articles = []
    for entry in parsed.entries[:max_items]:
        link = safe_get_entry_link(entry)
        if not link: continue
        
        title = str(entry.get("title") or "").strip()
        published = safe_get_published(entry)
        author = (str(entry.get("author")).strip() if entry.get("author") else None)
        
        try:
            html = fetch_url_selenium(driver, link) if use_selenium and driver else fetch_url_httpx(client, link)
            content_text = extract_text_from_html(html, link)
            if not title:
                soup = BeautifulSoup(html, "lxml")
                if soup.title and soup.title.string:
                    title = soup.title.string.strip()
            
            articles.append(Article(feed_url, link, title or link, published, author, content_text, iso_now()))
        except Exception as e:
            articles.append(Article(feed_url, link, title or link, published, author, f"[ERROR] {e}", iso_now()))
        
        if sleep_s > 0: time.sleep(sleep_s)
    return articles

def scrape_website(url, client, driver, max_items=20, sleep_s=0.0, use_selenium=False):
    articles = []
    try:
        html = fetch_url_selenium(driver, url) if use_selenium and driver else fetch_url_httpx(client, url)
        if is_rss_feed(url, html):
            return scrape_rss_feed(url, client, driver, max_items, sleep_s, use_selenium)
        
        links = extract_links_from_page(html, url)[:max_items]
        for link in links:
            try:
                a_html = fetch_url_selenium(driver, link) if use_selenium and driver else fetch_url_httpx(client, link)
                soup = BeautifulSoup(a_html, "lxml")
                title = soup.title.string.strip() if soup.title and soup.title.string else link
                content_text = extract_text_from_html(a_html, link)
                articles.append(Article(url, link, title, None, None, content_text, iso_now()))
            except Exception as e:
                articles.append(Article(url, link, link, None, None, f"[ERROR] {e}", iso_now()))
            if sleep_s > 0: time.sleep(sleep_s)
    except Exception as e:
        articles.append(Article(url, url, "WEBSITE_ERROR", None, None, f"[ERROR] {e}", iso_now()))
    return articles

def scrape_all(urls, max_items_per_source=20, sleep_s=0.0, use_selenium=False):
    headers = {"User-Agent": "WebScraper/2.0"}
    out = []
    driver = get_selenium_driver() if use_selenium else None
    
    try:
        with httpx.Client(headers=headers, verify=False) as client:
            for url in urls:
                if not url.strip(): continue
                print(f"Processing: {url}")
                try:
                    out.extend(scrape_website(url, client, driver, max_items_per_source, sleep_s, use_selenium))
                except Exception as e:
                    print(f"  -> ERROR: {e}")
    finally:
        if driver: driver.quit()
    return out

def load_urls_from_json(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    urls = []
    items = data if isinstance(data, list) else data.get("sources", [])
    for item in items:
        if isinstance(item, str): urls.append(item.strip())
        elif isinstance(item, dict) and item.get("enabled") is not False:
            for k in ("rss_url", "url", "feed"):
                if item.get(k): 
                    urls.append(item[k].strip())
                    break
    return list(dict.fromkeys(urls))

# -----------------------------
# CLI (Fixes Directory Error)
# -----------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources-json", type=str)
    ap.add_argument("--max-items", type=int, default=20)
    ap.add_argument("--sleep", type=float, default=1.0)
    ap.add_argument("--selenium", action="store_true")
    ap.add_argument("--out", type=str, default="articles.json")
    args = ap.parse_args()
    
    urls = load_urls_from_json(args.sources_json) if args.sources_json else []
    if not urls: raise SystemExit("No URLs provided.")
    
    articles = scrape_all(urls, args.max_items, args.sleep, args.selenium)
    
    # FIX: Ensure directory exists before writing
    output_path = Path(args.out)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump([asdict(a) for a in articles], f, ensure_ascii=False, indent=2)
    
    print(f"✓ Wrote {len(articles)} articles to {args.out}")

if __name__ == "__main__":
    main()