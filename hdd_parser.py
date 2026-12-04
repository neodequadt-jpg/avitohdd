#!/usr/bin/env python3
"""
Avito HDD parser - tries multiple approaches to get data:
1. Direct HTML parsing (if page loads)
2. API attempts
3. Saved HTML files
"""
import sys
import re
import json
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup

def extract_size(text: str) -> Optional[float]:
    """Extract size in GB from text (supports TB and GB)"""
    if not text:
        return None
    text = text.replace('\xa0', ' ').strip()
    
    # TB patterns (Latin and Cyrillic)
    m = re.search(r'(\d+(?:[.,]\d+)*)\s*([тТtT])[бБbB]', text)
    if m:
        return float(m.group(1).replace(',', '.').replace(' ', '')) * 1000
    
    # GB patterns
    m = re.search(r'(\d+(?:[.,]\d+)*)\s*([гГgG])[бБbB]', text)
    if m:
        return float(m.group(1).replace(',', '.').replace(' ', ''))
    
    return None

def parse_html(html: str) -> List[Dict]:
    """Parse Avito HTML and extract listings"""
    soup = BeautifulSoup(html, "html.parser")
    items = []
    
    # Try different container patterns
    containers = soup.find_all(class_=re.compile(r"iva-item-root|item-root"))
    if not containers:
        containers = soup.find_all(attrs={"data-item-id": True})
    if not containers:
        containers = soup.find_all("div", class_=re.compile(r"item"))
    
    for container in containers:
        # Title
        title_tag = container.find(class_=re.compile(r"title"))
        title = title_tag.get_text(strip=True) if title_tag else container.get_text(strip=True)
        
        # Price - look for price class or data attributes
        price = None
        price_tag = container.find(class_=re.compile(r"price"))
        if price_tag:
            price_text = price_tag.get_text(strip=True)
            price_match = re.search(r'(\d+(?:[.,]\d+)?)', price_text.replace(' ', '').replace('\xa0', ''))
            if price_match:
                price = float(price_match.group(1).replace(',', '.'))
        
        # URL
        url = None
        link_tag = container.find("a", href=True)
        if link_tag:
            href = link_tag["href"]
            if href.startswith("/"):
                url = "https://www.avito.ru" + href
            elif href.startswith("http"):
                url = href
        
        # Size from description and title
        size = None
        desc_tag = container.find(class_=re.compile(r"description"))
        if desc_tag:
            size = extract_size(desc_tag.get_text())
        if size is None:
            size = extract_size(title)
        
        items.append({
            "title": title,
            "price": price,
            "url": url,
            "size": size,
        })
    
    return items

def filter_items(items: List[Dict]) -> List[Dict]:
    """Filter: price <= 5000 and size >= 5000 GB (5 TB)"""
    filtered = []
    for it in items:
        if it["price"] is None or it["price"] > 5000:
            continue
        if it["size"] is None or it["size"] < 5000:  # 5 TB = 5000 GB
            continue
        filtered.append(it)
    return filtered

def main():
    print("=" * 60)
    print("Avito HDD Parser - Moscow, >=5TB, <=5000 RUB")
    print("=" * 60)
    
    # Try reading from various sources
    html_files = [
        "avito_search.html",
        "avito_search_live.html", 
        "avito_403.html",
        "avito_429.html",
    ]
    
    all_items = []
    
    for fname in html_files:
        try:
            with open(fname, 'r', encoding='utf-8') as f:
                html = f.read()
            items = parse_html(html)
            if items:
                print(f"[+] Found {len(items)} items in {fname}")
                all_items.extend(items)
        except FileNotFoundError:
            continue
        except Exception as e:
            print(f"[-] Error reading {fname}: {e}")
    
    # Also try live fetch with retries
    print("\n[*] Attempting live fetch...")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept-Language': 'ru-RU,ru;q=0.9',
    }
    
    urls = [
        'https://www.avito.ru/moskva/tovary_dlya_kompyutera?cd=1&q=%D0%B6%D0%B5%D1%81%D1%82%D0%BA%D0%B8%D0%B9%20%D0%B4%D0%B8%D1%81%D0%BA',
        'https://www.avito.ru/moskva/zapchasti_i_aksessuary?cd=1&q=HDD',
    ]
    
    for url in urls:
        try:
            resp = requests.get(url, headers=headers, timeout=15)
            if resp.status_code == 200 and len(resp.text) > 5000:
                items = parse_html(resp.text)
                if items:
                    print(f"[+] Live fetch success: {len(items)} items")
                    all_items.extend(items)
                    break
            else:
                print(f"[-] {url}: status {resp.status_code}, len {len(resp.text)}")
        except Exception as e:
            print(f"[-] {url}: {e}")
    
    if not all_items:
        print("\n[!] No data available.")
        print("    Please save Avito search page as HTML in ~/avitohdd/avito_search.html")
        print("    Use: Menu → Share → Save page as HTML")
        sys.exit(1)
    
    # Deduplicate
    seen = set()
    unique = []
    for it in all_items:
        key = it["url"] or it["title"]
        if key not in seen:
            seen.add(key)
            unique.append(it)
    
    # Filter
    filtered = filter_items(unique)
    print(f"\n[i] Total unique items: {len(unique)}")
    print(f"[i] Filtered (>=5TB, <=5000 RUB): {len(filtered)}")
    
    # Output
    results = []
    for i, it in enumerate(filtered[:20], 1):
        result = {
            "title": it["title"],
            "price": it["price"],
            "url": it["url"],
            "size_gb": it["size"],
        }
        results.append(result)
        print(f"\n{i}. {it['title']}")
        print(f"   Price: {it['price']:.0f} ₽")
        print(f"   Size: {it['size']:.0f} GB ({it['size']/1000:.1f} TB)")
        print(f"   URL: {it['url']}")
    
    # Save JSON
    with open("hdd_avito.json", 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n[✓] Saved to hdd_avito.json")

if __name__ == "__main__":
    main()