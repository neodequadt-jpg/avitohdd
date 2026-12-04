#!/usr/bin/env python3
"""
parser.py — Парсер Avito HDD 5+ TB ≤ 5000 ₽
Использует avito-sdk с правильной извлекаемой ценой и строгим фильтром объёма
"""

import re
import json
import logging
import time
from typing import Optional, List
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def extract_size_strict(text: str) -> Optional[float]:
    """
    Извлекает размер в GB из текста.
    Строгий regex: ищет число перед TB/ТБ с границей слова.
    1.6TB -> 1600 GB (НЕ 6000)
    6TB -> 6000 GB
    16TB -> 16000 GB
    """
    if not text:
        return None
    
    # Нормализация
    text = text.replace('\xa0', ' ').strip()
    
    # Паттерн: число (с возможной точкой/запятой) + пробел/без + TB/ТБ + граница слова
    # Используем отрицательный просмотр назад, чтобы не захватывать часть числа
    tb_pattern = r'(?:^|\s|[^\d.,])(\d+(?:[.,]\d+)?)\s*(?:TB|ТБ|Тб|тБ|тб|tb|Tb|tB)\b'
    matches = re.findall(tb_pattern, text, re.IGNORECASE)
    if matches:
        try:
            value = float(matches[0].replace(',', '.'))
            return value * 1000  # TB -> GB
        except ValueError:
            pass
    
    # GB
    gb_pattern = r'(?:^|\s|[^\d.,])(\d+(?:[.,]\d+)?)\s*(?:GB|ГБ|Гб|гБ|гб|gb|Gb|gB)\b'
    matches = re.findall(gb_pattern, text, re.IGNORECASE)
    if matches:
        try:
            value = float(matches[0].replace(',', '.'))
            return value
        except ValueError:
            pass
    
    return None


def get_price_from_item(item) -> Optional[float]:
    """
    Извлекает цену из объекта avito-sdk Item.
    Приоритет:
    1. item.price (int/float)
    2. item.raw_data['price']['current'] -> парсим число
    """
    # Прямой атрибут
    price = getattr(item, 'price', None)
    if price is not None and price > 0:
        return float(price)
    
    # Из raw_data
    raw = getattr(item, 'raw_data', None)
    if raw and isinstance(raw, dict):
        price_data = raw.get('price', {})
        if isinstance(price_data, dict):
            current = price_data.get('current', '')
            if current and 'не указана' not in current.lower():
                # Парсим "4 000 ₽" -> 4000
                nums = re.findall(r'\d+', current.replace(' ', ''))
                if nums:
                    return float(''.join(nums))
    
    return None


def filter_items_by_criteria(items: List, max_price: float = 5000, min_size_gb: float = 5000) -> List:
    """Фильтрует: price <= max_price И size >= min_size_gb"""
    filtered = []
    for item in items:
        price = get_price_from_item(item)
        if price is None or price > max_price:
            continue
        
        # Объём из title + description
        title = getattr(item, 'title', '')
        desc = getattr(item, 'description', '') or ''
        # Попробуем из raw_data description
        raw = getattr(item, 'raw_data', None)
        if raw and isinstance(raw, dict):
            desc = raw.get('imageAlt', '') or desc
        
        size_gb = extract_size_strict(title + ' ' + desc)
        if size_gb is None or size_gb < min_size_gb:
            continue
        
        # Сохраняем цену в объект для удобства
        item._price = price
        item._size_gb = size_gb
        filtered.append(item)
    return filtered


def save_results_json(items: List, path: str) -> None:
    """Сохраняет результаты в JSON"""
    results = []
    for item in items:
        title = getattr(item, 'title', 'N/A')
        price = getattr(item, '_price', get_price_from_item(item))
        size_gb = getattr(item, '_size_gb', None)
        size_tb = round(size_gb / 1000, 1) if size_gb else None
        url = getattr(item, 'url', '')
        desc = getattr(item, 'description', '') or ''
        
        results.append({
            "title": title,
            "price": price,
            "url": url,
            "size_gb": size_gb,
            "size_tb": size_tb,
            "description": desc,
        })
    
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    logger.info(f"Saved {len(results)} results to {path}")


def search_with_sdk(queries: List[str], max_price: float = 5000, limit_per_query: int = 5, pause_sec: float = 8) -> List:
    """
    Выполняет поиск через avito-sdk с паузами между запросами.
    """
    try:
        import avito_sdk
        from avito_sdk import AvitoClient
    except ImportError:
        logger.error("avito_sdk not installed")
        return []
    
    all_items = []
    client = AvitoClient()
    
    for query in queries:
        logger.info(f"Searching: '{query}'")
        try:
            count = 0
            for item in client.search(
                query=query,
                region='rossiya',
                max_price=int(max_price),
                limit=limit_per_query,
                max_pages=1,
                show_progress=False
            ):
                all_items.append(item)
                count += 1
                if count >= limit_per_query:
                    break
            logger.info(f"  Found {count} items")
        except Exception as e:
            logger.warning(f"  Error for '{query}': {e}")
        
        # Пауза между запросами, чтобы избежать 429
        if query != queries[-1]:
            logger.info(f"  Waiting {pause_sec}s...")
            time.sleep(pause_sec)
    
    client.close()
    return all_items


def deduplicate_items(items: List) -> List:
    """Удаляет дубликаты по URL или title"""
    seen = set()
    unique = []
    for item in items:
        url = getattr(item, 'url', '')
        title = getattr(item, 'title', '')
        key = url or title
        if key and key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def main(json_path: str = "hdd_avito.json") -> List:
    """
    Главная функция: ищет HDD 5+ TB ≤ 5000 ₽ через avito-sdk
    """
    logger.info("=" * 60)
    logger.info("Avito HDD Parser: 5+ TB, ≤ 5000 ₽")
    logger.info("=" * 60)
    
    # Запросы для поиска больших HDD
    queries = [
        "hdd 6tb",
        "hdd 8tb", 
        "hdd 10tb",
        "hdd 12tb",
        "hdd 16tb",
        "hdd 20tb",
        "жесткий диск 6tb",
        "жесткий диск 8tb",
    ]
    
    # Поиск через SDK
    all_items = search_with_sdk(queries, max_price=5000, limit_per_query=5, pause_sec=10)
    logger.info(f"Total items from SDK: {len(all_items)}")
    
    # Дедупликация
    unique_items = deduplicate_items(all_items)
    logger.info(f"Unique items: {len(unique_items)}")
    
    # Фильтрация
    filtered = filter_items_by_criteria(unique_items, max_price=5000, min_size_gb=5000)
    logger.info(f"Filtered (5+ TB, ≤ 5000₽): {len(filtered)}")
    
    # Сохранение
    save_results_json(filtered, json_path)
    
    # Вывод
    if filtered:
        logger.info("\nРЕЗУЛЬТАТЫ:")
        for i, item in enumerate(filtered, 1):
            title = getattr(item, 'title', 'N/A')
            price = getattr(item, '_price', 'N/A')
            size_gb = getattr(item, '_size_gb', None)
            size_tb = round(size_gb / 1000, 1) if size_gb else None
            url = getattr(item, 'url', '')
            logger.info(f"  {i}. {title} | {price}₽ | {size_tb}TB | {url}")
    else:
        logger.warning("No items matching criteria found.")
    
    return filtered


if __name__ == "__main__":
    results = main()
    
    print("\n" + "=" * 60)
    print("РЕЗУЛЬТАТЫ ПОИСКА HDD (5+ TB, ≤ 5000 ₽)")
    print("=" * 60)
    if not results:
        print("⚠ Объявления не найдены.")
    else:
        for i, item in enumerate(results, 1):
            title = getattr(item, 'title', 'N/A')
            price = getattr(item, '_price', 'N/A')
            size_gb = getattr(item, '_size_gb', None)
            size_tb = round(size_gb / 1000, 1) if size_gb else None
            url = getattr(item, 'url', '')
            print(f"\n{i}. {title}")
            print(f"   Цена: {price} ₽")
            print(f"   Объём: {size_tb} TB" if size_tb else "   Объём: не определен")
            print(f"   Ссылка: {url}")