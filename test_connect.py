#!/usr/bin/env python3
"""
Test if www.avito.ru is reachable at all
"""
import requests

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
}

try:
    resp = requests.get("https://www.avito.ru/", headers=headers, timeout=10)
    print(f"www.avito.ru status: {resp.status_code}")
except Exception as e:
    print(f"www.avito.ru error: {e}")

try:
    resp = requests.get("https://m.avito.ru/", headers=headers, timeout=10)
    print(f"m.avito.ru status: {resp.status_code}")
except Exception as e:
    print(f"m.avito.ru error: {e}")