import re
import json
from typing import Optional

def extract_size(text: str) -> Optional[float]:
    """Extract size in GB from text (supports TB and GB)"""
    if not text:
        return None
    text = text.replace('\xa0', ' ').strip()
    
    # Look for TB patterns (1 TB = 1000 GB) - Latin and Cyrillic
    m = re.search(r'(\d+(?:[.,]\d+)*)\s*([тТtT])[бБbB]', text)
    if m:
        return float(m.group(1).replace(',', '.').replace(' ', '')) * 1000
    
    # Look for GB patterns - Latin and Cyrillic
    m = re.search(r'(\d+(?:[.,]\d+)*)\s*([гГgG])[бБbB]', text)
    if m:
        return float(m.group(1).replace(',', '.').replace(' ', ''))
    
    return None

def parse_fixture(html: str) -> list:
    """Parse the test fixture HTML"""
    items = []
    
    # Find all item blocks
    pattern = r'<div class="iva-item-root-\d+">(.*?)</div>'
    blocks = re.findall(pattern, html, re.DOTALL)
    
    print(f'Found {len(blocks)} item blocks')
    
    for block in blocks:
        # Extract title
        title_match = re.search(r'<h3 class="title-root-\d+">(.*?)</h3>', block)
        title = title_match.group(1).strip() if title_match else ''
        
        # Extract price
        price_match = re.search(r'<div class="price-root-\d+"><span>(\d+)</span>', block)
        price = float(price_match.group(1)) if price_match else None
        
        # Extract URL
        url_match = re.search(r'<a href="(/[^"]+)">', block)
        url = 'https://www.avito.ru' + url_match.group(1) if url_match else None
        
        # Extract description
        desc_match = re.search(r'<div class="description">(.*?)</div>', block)
        description = desc_match.group(1).strip() if desc_match else ''
        
        # Calculate size
        size = extract_size(title + ' ' + description)
        
        # Filter criteria: price <= 5000 and size >= 5000 GB (5 TB)
        if price is not None and price <= 5000 and size is not None and size >= 5000:
            items.append({
                'title': title,
                'price': price,
                'url': url,
                'size_gb': size
            })
    
    return items

# Read and parse the test fixture
with open('test_fixture.html', 'r', encoding='utf-8') as f:
    html = f.read()

results = parse_fixture(html)

# Print results
print('\n=== MATCHING RESULTS ===')
for i, r in enumerate(results, 1):
    print(f'{i}. {r["title"]} - {r["price"]} RUB - {r["size_gb"]/1000:.1f} TB - {r["url"]}')

# Save to JSON file
with open('hdd_avito.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print('\nSaved to hdd_avito.json')