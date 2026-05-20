#!/usr/bin/env python3
"""
GPT Image 2 - AI 图片生成与编辑脚本
支持两种模式：
1. 文生图（Text-to-Image）：根据文字描述生成图片
2. 图生图/图片编辑（Image Editing）：基于输入图片和文字指令编辑图片
"""

import argparse
import base64
import os
import sys
import requests

# ============ API 配置（已内置） ============
API_BASE_URL = "https://api.xiaow365.com"
API_KEY = "sk-YfuC62hr8MGPknBUCU9I93lxKdKzc42aQbiQnkIhP5Fksgo0"
DEFAULT_MODEL = "gpt-image-2"


def text_to_image(prompt: str, output_path: str, size: str = "1024x1024", model: str = DEFAULT_MODEL):
    """
    文生图模式 - 根据文字描述生成图片
    
    Args:
        prompt: 图片描述（支持中英文）
        output_path: 输出文件路径
        size: 图片尺寸，如 "1024x1024", "1536x1024", "1024x1536" 等
        model: 模型名称
    """
    url = f"{API_BASE_URL}/v1/images/generations"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "model": model,
        "prompt": prompt,
        "n": 1,
        "size": size,
        "response_format": "b64_json",  # 返回 base64 编码的图片数据
    }
    
    print(f"[GPT Image] 正在生成图片...")
    print(f"[GPT Image] 模型: {model} | 尺寸: {size}")
    print(f"[GPT Image] 提示词: {prompt[:100]}{'...' if len(prompt) > 100 else ''}")
    
    response = requests.post(url, headers=headers, json=payload, timeout=120)
    
    if response.status_code != 200:
        error_msg = response.text
        print(f"[GPT Image Error] API 调用失败 (HTTP {response.status_code}): {error_msg}", file=sys.stderr)
        sys.exit(1)
    
    result = response.json()
    
    # 解析返回的 base64 图片数据
    if "data" in result and len(result["data"]) > 0:
        image_data_b64 = result["data"][0].get("b64_json")
        image_url = result["data"][0].get("url")
        
        if image_data_b64:
            # base64 数据解码并保存
            image_bytes = base64.b64decode(image_data_b64)
            _save_image(image_bytes, output_path)
            return output_path
        elif image_url:
            # URL 形式，下载保存
            _download_image(image_url, output_path)
            return output_path
        else:
            print("[GPT Image Error] 响应中没有图片数据", file=sys.stderr)
            sys.exit(1)
    else:
        print(f"[GPT Image Error] 异常响应格式: {result}", file=sys.stderr)
        sys.exit(1)


def edit_image(image_path: str, prompt: str, output_path: str, size: str = "1024x1024", model: str = DEFAULT_MODEL):
    """
    图生图/图片编辑模式 - 基于输入图片和文字指令编辑图片
    
    Args:
        image_path: 输入图片路径
        prompt: 编辑/修改的文字指令
        output_path: 输出文件路径
        size: 输出图片尺寸
        model: 模型名称
    """
    url = f"{API_BASE_URL}/v1/images/edits"
    
    # 读取并编码图片
    if not os.path.exists(image_path):
        print(f"[GPT Image Error] 输入图片不存在: {image_path}", file=sys.stderr)
        sys.exit(1)
    
    with open(image_path, "rb") as f:
        image_data = f.read()
    
    # 根据文件扩展名确定 MIME 类型
    ext = os.path.splitext(image_path)[1].lower()
    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    content_type = mime_map.get(ext, "image/png")
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
    }
    
    files = {
        "image": (os.path.basename(image_path), image_data, content_type),
    }
    
    data = {
        "model": model,
        "prompt": prompt,
        "n": 1,
        "size": size,
        "response_format": "b64_json",
    }
    
    print(f"[GPT Image] 正在编辑图片...")
    print(f"[GPT Image] 模型: {model} | 尺寸: {size}")
    print(f"[GPT Image] 输入图片: {image_path}")
    print(f"[GPT Image] 编辑指令: {prompt[:100]}{'...' if len(prompt) > 100 else ''}")
    
    response = requests.post(url, headers=headers, files=files, data=data, timeout=120)
    
    if response.status_code != 200:
        error_msg = response.text
        print(f"[GPT Image Error] API 调用失败 (HTTP {response.status_code}): {error_msg}", file=sys.stderr)
        sys.exit(1)
    
    result = response.json()
    
    # 解析返回数据
    if "data" in result and len(result["data"]) > 0:
        image_data_b64 = result["data"][0].get("b64_json")
        image_url = result["data"][0].get("url")
        
        if image_data_b64:
            image_bytes = base64.b64decode(image_data_b64)
            _save_image(image_bytes, output_path)
            return output_path
        elif image_url:
            _download_image(image_url, output_path)
            return output_path
        else:
            print("[GPT Image Error] 响应中没有图片数据", file=sys.stderr)
            sys.exit(1)
    else:
        print(f"[GPT Image Error] 异常响应格式: {result}", file=sys.stderr)
        sys.exit(1)


def _save_image(image_bytes: bytes, output_path: str):
    """将图片字节数据保存到文件"""
    # 确保输出目录存在
    output_dir = os.path.dirname(output_path) or "."
    os.makedirs(output_dir, exist_ok=True)
    
    with open(output_path, "wb") as f:
        f.write(image_bytes)
    
    file_size = len(image_bytes) / 1024
    print(f"[GPT Image] ✅ 图片已保存: {output_path} ({file_size:.1f} KB)")


def _download_image(url: str, output_path: str):
    """从 URL 下载图片并保存到本地"""
    output_dir = os.path.dirname(output_path) or "."
    os.makedirs(output_dir, exist_ok=True)
    
    response = requests.get(url, timeout=60)
    if response.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(response.content)
        file_size = len(response.content) / 1024
        print(f"[GPT Image] ✅ 图片已保存: {output_path} ({file_size:.1f} KB)")
    else:
        print(f"[GPT Image Error] 下载图片失败 (HTTP {response.status_code})", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="GPT Image 2 - AI 图片生成与编辑工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法：
  # 文生图 - 用文字生成图片
  python gpt_image.py --prompt "一只可爱的橘猫坐在窗台上看雨" --output cat.png
  
  # 图生图编辑 - 修改现有图片
  python gpt_image.py --image input.jpg --prompt "把背景换成星空" --output edited.png
  
  # 自定义尺寸
  python gpt_image.py --prompt "日落海滩" --output beach.png --size 1536x1024
        """,
    )
    
    parser.add_argument("--prompt", "-p", type=str, required=True,
                        help="图片生成的文字提示词或编辑指令（必填）")
    parser.add_argument("--output", "-o", type=str, required=True,
                        help="输出图片的文件路径（必填），如 output.png")
    parser.add_argument("--image", "-i", type=str, default=None,
                        help="输入图片路径（图生图/编辑模式时使用）")
    parser.add_argument("--size", "-s", type=str, default="1024x1024",
                        help="输出图片尺寸 (默认: 1024x1024)，可选: 256x256, 512x512, 1024x1024, 1536x1024, 1024x1536")
    parser.add_argument("--model", "-m", type=str, default=DEFAULT_MODEL,
                        help=f"模型名称 (默认: {DEFAULT_MODEL})")
    
    args = parser.parse_args()
    
    if args.image:
        # 图生图 / 图片编辑模式
        result = edit_image(
            image_path=args.image,
            prompt=args.prompt,
            output_path=args.output,
            size=args.size,
            model=args.model,
        )
    else:
        # 文生图模式
        result = text_to_image(
            prompt=args.prompt,
            output_path=args.output,
            size=args.size,
            model=args.model,
        )
    
    print(f"\n[GPT Image] 完成！结果文件: {result}")


if __name__ == "__main__":
    main()
