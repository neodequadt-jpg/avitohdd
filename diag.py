#!/usr/bin/env python3
"""
Diagnostic: Find non-callable attributes of first Avito item from avito-sdk.
"""
import avito_sdk
import inspect
from avito_sdk import extract_catalog_items, build_search_url, load_avito_config

print("=== AVITO-SDK DIAGNOSTIC ===")
print(f"avito_sdk version: {avito_sdk.__version__}")
print(f"avito_sdk module: {avito_sdk.__file__}")
print()

# List all available functions
print("=== Available functions ===")
for name, obj in inspect.getmembers(avito_sdk):
    if inspect.isfunction(obj):
        print(f"  {name}")
print()

# Try to build a search URL
print("=== Building search URL ===")
try:
    url = build_search_url("hdd 5tb", region="moscow")
    print(f"Search URL: {url}")
except Exception as e:
    print(f"Error building URL: {e}")
print()

# Try to load config
print("=== Loading config ===")
try:
    config = load_avito_config()
    print(f"Config type: {type(config)}")
    print(f"Config: {config}")
except Exception as e:
    print(f"Error loading config: {e}")
print()

# Check Item class
print("=== Item class inspection ===")
try:
    from avito_sdk import Item
    print(f"Item found: {Item}")
    if hasattr(Item, '__dataclass_fields__'):
        for field_name, field_info in Item.__dataclass_fields__.items():
            print(f"  Field: {field_name}, type: {field_info.type}")
except Exception as e:
    print(f"Error inspecting Item: {e}")
print()

# Try to extract a sample item from any cached/example data
print("=== Sample item extraction attempt ===")
# Create a minimal mock payload to test parsing
mock_payload = {
    "items": [
        {
            "id": "test123",
            "title": "Test HDD 5TB",
            "price": {"value": 4500},
            "description": "Test description"
        }
    ]
}
try:
    items = extract_catalog_items(mock_payload)
    if items:
        item = items[0]
        print(f"Extracted item type: {type(item)}")
        print(f"Item repr: {item}")
        # Show all attributes
        print("Item attributes:")
        for attr_name in dir(item):
            if not attr_name.startswith('_') and not callable(getattr(item, attr_name)):
                try:
                    val = getattr(item, attr_name)
                    print(f"  {attr_name}: {val}")
                except:
                    pass
except Exception as e:
    print(f"Error extracting items: {e}")

print()
print("=== DIAGNOSTIC COMPLETE ===")