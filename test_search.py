#!/usr/bin/env python3
"""
Quick test: single Avito search query via AvitoClient
"""
from avito_sdk import AvitoClient

client = AvitoClient()

# Try a single search
print("Searching for 'жесткий диск 5tb' max_price=5000...")
count = 0
for item in client.search(
    query="жесткий диск 5tb",
    region="moscow",
    max_price=5000,
    limit=20,
    max_pages=2,
    show_progress=True,
):
    count += 1
    print(f"  [{count}] {item.title} | {item.price} ₽ | {item.url}")
    if count >= 10:
        break

print(f"\nTotal items yielded: {count}")
client.close()