"""
Image Generation Tool - Terminal Interface
Uses MiniMax image-01 API
"""

import json
import os
import sys
import time
import random
import string
import requests

API_KEY = "sk-cp-sqQCYMI13izevtUqLZ0hTtXVIBVsHsfJWnzVI3Ga0tN41QRM2A7PiuzI7T5G7SHgChd4px8eieuV4GWt1ISmbvaH5n6IrtrYv1b1VSq1Di15dXvhGvCyuDc"

def get_base_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = get_base_dir()

ASPECT_RATIOS = ["1:1", "16:9", "4:3", "3:2", "2:3", "3:4", "9:16", "21:9"]

def generate_filename(prompt, index, ext="png"):
    # Use first 10 chars of prompt (alphanumeric only) + date
    safe_name = ''.join(c for c in prompt[:10] if c.isalnum())
    date_str = time.strftime("%Y%m%d_%H%M%S")
    rand = ''.join(random.choices(string.ascii_lowercase, k=4))
    return f"img_{date_str}_{safe_name}_{rand}_{index}.{ext}"

def generate_images(prompt, aspect_ratio, n):
    url = "https://api.minimaxi.com/v1/image_generation"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}",
    }
    payload = {
        "model": "image-01",
        "prompt": prompt,
        "aspect_ratio": aspect_ratio,
        "n": n,
    }

    print(f"\n[*] Sending request to MiniMax API...")
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    data = resp.json()

    if resp.status_code != 200:
        msg = data.get("base_resp", {}).get("status_msg", resp.text)
        print(f"[!] API Error ({resp.status_code}): {msg}")
        return []

    image_urls = data.get("data", {}).get("image_urls", [])
    if not image_urls:
        print("[!] No image URLs returned.")
        return []

    saved = []
    for i, img_url in enumerate(image_urls):
        filename = generate_filename(prompt, i + 1)
        filepath = os.path.join(BASE_DIR, filename)
        print(f"[*] Downloading image {i+1}/{len(image_urls)}: {filename}")
        img_resp = requests.get(img_url, timeout=30)
        with open(filepath, "wb") as f:
            f.write(img_resp.content)
        saved.append(filepath)

    return saved

def main():
    print("=" * 50)
    print("  MiniMax 图片生成工具 (终端版)")
    print("=" * 50)
    print(f"\n[*] 图片将保存到: {BASE_DIR}\n")

    # Prompt
    prompt = input("请输入图片描述: ").strip()
    if not prompt:
        print("[!] 描述不能为空")
        return

    # Aspect ratio
    print("\n可选比例:", ", ".join(ASPECT_RATIOS))
    aspect = input(f"选择比例 (默认 1:1): ").strip() or "1:1"
    if aspect not in ASPECT_RATIOS:
        print(f"[!] 无效比例，使用默认值 1:1")
        aspect = "1:1"

    # Number
    try:
        n = int(input("生成数量 1-9 (默认 1): ").strip() or "1")
        n = max(1, min(9, n))
    except ValueError:
        n = 1

    print(f"\n[*] 描述: {prompt}")
    print(f"[*] 比例: {aspect}")
    print(f"[*] 数量: {n}\n")

    saved = generate_images(prompt, aspect, n)

    if saved:
        print(f"\n[+] 成功生成 {len(saved)} 张图片:")
        for p in saved:
            print(f"    {p}")
    else:
        print("\n[-] 生成失败")

    print(f"\n[*] 保存目录: {BASE_DIR}")
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
