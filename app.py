"""
Image Generation Tool - Gradio UI
Tab 3: Text-to-Image using MiniMax image-01 API
"""

import json
import os
import sys
import time
import urllib.request
import gradio as gr

API_KEY = "sk-cp-sqQCYMI13izevtUqLZ0hTtXVIBVsHsfJWnzVI3Ga0tN41QRM2A7PiuzI7T5G7SHgChd4px8eieuV4GWt1ISmbvaH5n6IrtrYv1b1VSq1Di15dXvhGvCyuDc"

# Determine if running as PyInstaller exe
def get_base_dir():
    if getattr(sys, 'frozen', False):
        # Running as compiled exe - use exe directory
        return os.path.dirname(sys.executable)
    else:
        # Running as script - use user's Downloads
        return os.path.expanduser("~/Downloads")

BASE_DIR = get_base_dir()


def generate_images(prompt: str, aspect_ratio: str, n: int):
    """
    Generate images using MiniMax image-01 API and download to Downloads folder.

    Args:
        prompt: Image description prompt
        style: Image style (realistic, anime, watercolor, medieval, vibrant)
        aspect_ratio: Aspect ratio (1:1, 16:9, 4:3, 3:2, 2:3, 3:4, 9:16, 21:9)
        n: Number of images to generate (1-9)

    Returns:
        List of local file paths for the Gallery component
    """
    api_url = "https://api.minimaxi.com/v1/image_generation"

    payload = {
        "model": "image-01",
        "prompt": prompt,
        "aspect_ratio": aspect_ratio,
        "n": n,
    }
    
    try:
        req = urllib.request.Request(
            api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {API_KEY}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        
        # API returns image_urls (lowercase)
        image_urls = data.get("data", {}).get("image_urls", [])
        if not image_urls:
            return [], "错误：未返回图片地址。"
        
        # Download images to Downloads folder
        local_paths = []
        for i, url in enumerate(image_urls):
            # Generate filename with date and prompt
            date_str = time.strftime("%Y%m%d_%H%M%S")
            safe_prompt = ''.join(c for c in prompt[:20] if c.isalnum()).strip()
            filename = f"img_{date_str}_{safe_prompt}_{i+1}.png"
            filepath = os.path.join(BASE_DIR, filename)
            
            # Download the image
            img_req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(img_req, timeout=30) as img_resp:
                with open(filepath, "wb") as f:
                    f.write(img_resp.read())
            
            local_paths.append(filepath)
            print(f"已下载：{filepath}")
        
        return local_paths, f"成功生成 {len(local_paths)} 张图片，已保存到 {BASE_DIR}/"
    
    except Exception as e:
        return [], f"生成图片时出错：{e}"


# Gradio UI
with gr.Blocks(title="图片生成工具") as demo:
    gr.Markdown("# 🎨 图片生成工具")
    gr.Markdown("使用 MiniMax AI 从文字描述生成图片")

    with gr.Tab("文字转图片"):
        with gr.Row():
            with gr.Column(scale=2):
                prompt = gr.Textbox(
                    label="描述词",
                    placeholder="一只可爱的猫咪坐在窗台上...",
                    lines=3
                )
                aspect_ratio = gr.Dropdown(
                    choices=["1:1", "16:9", "4:3", "3:2", "2:3", "3:4", "9:16", "21:9"],
                    value="1:1",
                    label="图片比例"
                )
                n = gr.Slider(minimum=1, maximum=4, value=1, step=1, label="生成数量")
                generate_btn = gr.Button("生成图片", variant="primary")

            with gr.Column(scale=3):
                gallery = gr.Gallery(label="生成的图片", columns=2, height=400)
                status = gr.Textbox(label="状态", lines=2)
        
        generate_btn.click(
            fn=generate_images,
            inputs=[prompt, aspect_ratio, n],
            outputs=[gallery, status]
        )

if __name__ == "__main__":
    import traceback
    print("正在启动图片生成工具...")
    print(f"图片将保存到：{BASE_DIR}")
    try:
        demo.launch(server_name="0.0.0.0", server_port=7861, allowed_paths=[BASE_DIR])
    except Exception as e:
        log_path = os.path.join(BASE_DIR, "error.log")
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        print(f"启动失败，错误已记录到 {log_path}")
