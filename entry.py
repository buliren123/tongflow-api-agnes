import os
import sys
import json
import requests
from tongflow import node_slot, progress
from tongflow.node_slots import NodeSlots
from tongflow.models.gen_text import GenTextInput, GenTextOutput
from tongflow.models.image_gen import ImageGenInput, ImageGenOutput
from tongflow.models.gen_video import GenVideoInput, GenVideoOutput
from tongflow.protocol import asset, prompt_media_to_bytes

# ========== 官方正确模型名 ==========
AGNES_API_KEY = os.getenv("AGNES_API_KEY", "")
DEF_TEXT_MODEL = "agnes-2.0-flash"
DEF_IMG_MODEL = "agnes-image-2.1-flash"
DEF_VID_MODEL = "agnes-video-v2.0"

BASE_CHAT_URL = "https://apihub.agnes-ai.com/v1/chat/completions"
BASE_IMG_URL = "https://apihub.agnes-ai.com/v1/images/generations"
BASE_VID_URL = "https://apihub.agnes-ai.com/v1/videos/generations"

# ===================== 文本对话 =====================
@node_slot(NodeSlots.GEN_TEXT)
def agnes_chat(inp: GenTextInput) -> GenTextOutput:
    try:
        progress("Agnes 文本生成中", 20)
        headers = {
            "Authorization": f"Bearer {AGNES_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": os.getenv("AGNES_TEXT_MODEL", DEF_TEXT_MODEL),
            "messages": [{"role":"user","content":inp.prompt}],
            "temperature": inp.temperature or 0.7,
            "max_tokens": inp.max_tokens or 2048
        }
        resp = requests.post(BASE_CHAT_URL, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
        res = resp.json()
        content = res["choices"][0]["message"]["content"]
        return GenTextOutput(success=True, content=content, usage=res.get("usage",{}))
    except Exception as e:
        return GenTextOutput(success=False, error=str(e))

# ===================== 文生图 =====================
@node_slot(NodeSlots.IMAGE_GEN)
def agnes_image(inp: ImageGenInput) -> ImageGenOutput:
    try:
        progress("Agnes 文生图生成中", 20)
        headers = {
            "Authorization": f"Bearer {AGNES_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": os.getenv("AGNES_IMAGE_MODEL", DEF_IMG_MODEL),
            "prompt": inp.prompt,
            "n": getattr(inp, "n", 1),
            "size": getattr(inp, "size", "1024x1024")
        }
        resp = requests.post(BASE_IMG_URL, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
        res = resp.json()
        img_list = []
        for d in res.get("data", []):
            url = d.get("url")
            if not url:
                continue
            img_bin = requests.get(url, timeout=60).content
            img_list.append(asset(img_bin, "image/png", "agnes_img.png"))
        return ImageGenOutput(success=True, images=img_list)
    except Exception as e:
        return ImageGenOutput(success=False, error=str(e))

# ===================== 图生视频 =====================
@node_slot(NodeSlots.GEN_VIDEO)
def agnes_video(inp: GenVideoInput) -> GenVideoOutput:
    try:
        progress("Agnes 图生视频生成中", 20)
        headers = {"Authorization": f"Bearer {AGNES_API_KEY}"}
        img_bytes, _ = prompt_media_to_bytes(inp.input_image)
        if not img_bytes:
            return GenVideoOutput(success=False, error="未传入图片素材")
        
        files = {
            "model": (None, os.getenv("AGNES_VIDEO_MODEL", DEF_VID_MODEL)),
            "duration": (None, str(getattr(inp, "duration", 5))),
            "image": ("source.png", img_bytes, "image/png")
        }
        resp = requests.post(BASE_VID_URL, headers=headers, files=files, timeout=300)
        resp.raise_for_status()
        res = resp.json()
        vid_url = res.get("data", [{}])[0].get("url")
        if not vid_url:
            return GenVideoOutput(success=False, error="未获取到视频链接")
        vid_bin = requests.get(vid_url, timeout=120).content
        return GenVideoOutput(
            success=True,
            video=asset(vid_bin, "video/mp4", "agnes_video.mp4")
        )
    except Exception as e:
        return GenVideoOutput(success=False, error=str(e))

# ===================== 统一入口调度 =====================
def main():
    raw_data = json.loads(sys.stdin.read())
    slot = raw_data.get("nodeSlot")
    input_data = raw_data.get("input", {})
    result = None

    if slot == NodeSlots.GEN_TEXT:
        result = agnes_chat(GenTextInput(**input_data))
    elif slot == NodeSlots.IMAGE_GEN:
        result = agnes_image(ImageGenInput(**input_data))
    elif slot == NodeSlots.GEN_VIDEO:
        result = agnes_video(GenVideoInput(**input_data))

    print(json.dumps(result.model_dump(), ensure_ascii=False))

if __name__ == "__main__":
    main()