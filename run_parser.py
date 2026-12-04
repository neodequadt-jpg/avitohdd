#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Menu-driven Avito HDD parser for Termux.
"""

import os
import sys
import subprocess
import time

PROJECT_DIR = os.path.expanduser("~/avitohdd")
PARSER = os.path.join(PROJECT_DIR, "parser.py")
AVITO_URL = "https://www.avito.ru/rossiya/tovary_dlya_kompyutera-ASgBAgICAkSSA8gQ8AeQ?cd=1&q=%D0%B6%D0%B5%D1%81%D1%82%D0%BA%D0%B8%D0%B9%20%D0%B4%D0%B8%D1%81%D0%BA"

def clear():
    os.system("clear")

def run_cmd(cmd, desc=""):
    if desc:
        print(f"\n>>> {desc}")
    print(f"$ {cmd}")
    ret = subprocess.run(cmd, shell=True)
    return ret.returncode

def step_1_open_browser():
    print("=== Step 1: Open Avito in Mozilla ===")
    print(f"URL: {AVITO_URL}")
    run_cmd(f'termux-open-url "{AVITO_URL}"', "Opening Mozilla...")
    print("\n✓ Page opened. Scroll down to load more listings.")
    input("Press Enter when ready...")

def step_2_save_html():
    print("\n=== Step 2: Save page as HTML ===")
    print("In Mozilla browser:")
    print("  1. Tap ⋮ (three dots menu)")
    print("  2. Tap 'Share' / 'Поделиться'")
    print("  3. Tap 'Save page as HTML' / 'Сохранить страницу как HTML'")
    print("  4. Save as 'avito_search.html' in Downloads folder")
    print()
    input("Press Enter when saved...")

def step_3_copy_file():
    print("\n=== Step 3: Copy file to project folder ===")
    src = "~/storage/downloads/avito_search.html"
    dst = os.path.join(PROJECT_DIR, "avito_search.html")
    
    # Ensure storage permission
    run_cmd("termux-setup-storage", "Ensuring storage access...")
    
    # Copy
    if run_cmd(f"cp {src} {dst}", "Copying HTML file...") != 0:
        print("⚠ Copy failed. Try manual:")
        print(f"  cp {src} {dst}")
        return False
    
    if os.path.exists(dst):
        size = os.path.getsize(dst)
        print(f"✓ File copied: {dst} ({size} bytes)")
        return True
    else:
        print("✗ File not found after copy")
        return False

def step_4_run_parser():
    print("\n=== Step 4: Run parser ===")
    html_file = os.path.join(PROJECT_DIR, "avito_search.html")
    if not os.path.exists(html_file):
        print(f"✗ File not found: {html_file}")
        return
    
    cmd = f"python3 {PARSER} -f {html_file}"
    run_cmd(cmd, "Running parser...")
    print("\n✓ Done! Check results above.")

def step_5_save_results():
    print("\n=== Step 5: Save results to file (optional) ===")
    html_file = os.path.join(PROJECT_DIR, "avito_search.html")
    out_file = os.path.join(PROJECT_DIR, "results.txt")
    
    if run_cmd(f"python3 {PARSER} -f {html_file} > {out_file}", "Saving results...") == 0:
        print(f"✓ Results saved to {out_file}")
        run_cmd(f"cat {out_file}", "Showing results:")
    else:
        print("✗ Failed to save results")

def main():
    clear()
    print("=" * 50)
    print("  Avito HDD Parser - Termux Menu")
    print("  Finds: HDD > 10 GB, Price < 5000 RUB")
    print("=" * 50)
    
    steps = [
        ("Open Avito in Mozilla", step_1_open_browser),
        ("Save page as HTML", step_2_save_html),
        ("Copy HTML to project", step_3_copy_file),
        ("Run parser", step_4_run_parser),
        ("Save results to file", step_5_save_results),
    ]
    
    for i, (name, func) in enumerate(steps, 1):
        print(f"\n[{i}] {name}")
    
    print("\n[0] Run all steps automatically")
    print("[q] Quit")
    
    choice = input("\nSelect step (0-5, q): ").strip().lower()
    
    if choice == 'q':
        return
    elif choice == '0':
        step_1_open_browser()
        step_2_save_html()
        if step_3_copy_file():
            step_4_run_parser()
            step_5_save_results()
    elif choice in ['1', '2', '3', '4', '5']:
        steps[int(choice) - 1][1]()
    else:
        print("Invalid choice")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()