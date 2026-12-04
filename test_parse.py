import re

with open('test_fixture.html', 'r', encoding='utf-8') as f:
    html = f.read()

pattern = r'<div[^>]*class=["\']iva-item-root["\'][^>]*>(.*?)</div>'
items = re.findall(pattern, html, re.DOTALL)

print('Found ' + str(len(items)) + ' item blocks')
for i, item in enumerate(items[:5]):
    print()
    title_match = re.search(r'<h3[^>]*class=["\']title-root["\'][^>]*>(.*?)</h3>', item)
    title = title_match.group(1).strip() if title_match else 'N/A'
    print('  Title: ' + title)
    price_match = re.search(r'<div[^>]*class=["\']price-root["\'][^>]*><span>(.*?)</span>', item)
    price = price_match.group(1).strip() if price_match else 'N/A'
    print('  Price: ' + price)
    link_match = re.search(r'<a[^>]*href=["]([^"]+)["]', item)
    link = link_match.group(1).strip() if link_match else 'N/A'
    print('  URL: ' + link)