from __future__ import annotations
import base64, json, os, socket, sys, time, urllib.request
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(".env"), override=True)

BG_DIR = Path("public/backgrounds")
NEGATIVE_PROMPT = (
    "human, person, man, woman, boy, girl, child, crowd, silhouette, face, hands, "
    "text, watermark, signature, logo, 3d render, photorealistic, blurry, low quality"
)

STYLE_SUFFIX = (
    ", 2D Indian Tamil storybook background illustration, warm painted vector animation style, "
    "rich colors, clean cel-shaded scenery, vertical 9:16 composition, empty scene, no people, no text"
)

PRESET_SCENES: dict[str, str] = {
    "village": "Traditional South Indian Tamil village mud and thatched hut beside a calm river, coconut palm trees, warm golden hour sunlight",
    "village_repaired": "Newly repaired neat Tamil village house with fresh palm-leaf roof and clay walls beside a calm river, blooming marigold plants, bright morning light",
    "palace": "Grand ancient Tamil Chola palace courtyard, carved granite pillars, hanging brass oil lamps, silk drapes, warm royal lighting",
    "temple": "South Indian Tamil village temple gopuram entrance with stone steps, ancient banyan tree, warm evening lamps",
    "classroom": "Traditional Indian village school classroom, green chalkboard, wooden benches, open windows showing green trees, warm daylight",
    "room": "Cozy South Indian village home interior, wooden pillars, terracotta pots, woven floor mat, warm sunlight streaming through window",
    "office": "Clean modern Tamil office interior, wooden desk, bookshelves, large window overlooking green city, soft daylight",
    "outdoor": "Lush South Indian riverbank with a giant banyan tree, distant misty hills, calm water reflection, golden hour sky",
}

def is_port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0

def has_local_diffusers() -> bool:
    try:
        import torch, diffusers
        return True
    except ImportError:
        return False

def detect_backend() -> str:
    if is_port_open(8188):
        return "comfyui"
    if is_port_open(7860):
        return "drawthings"
    if has_local_diffusers():
        return "mps_diffusers"
    return "none"

def generate_via_mps(prompt: str, out_path: Path, init_image: Path | None = None, denoising: float = 0.45):
    import torch
    from PIL import Image
    from diffusers import StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline

    model_id = os.getenv("LOCAL_SD_MODEL", "segmind/SSD-1B")
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    dtype = torch.float16 if device == "mps" else torch.float32
    print(f"Generating with {model_id} on Apple Silicon ({device})...")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if init_image and init_image.exists():
        pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(
            model_id, torch_dtype=dtype, use_safetensors=True, variant="fp16"
        ).to(device)
        pipe.enable_attention_slicing()
        base_img = Image.open(init_image).convert("RGB").resize((768, 1344))
        result = pipe(
            prompt=prompt + STYLE_SUFFIX,
            negative_prompt=NEGATIVE_PROMPT,
            image=base_img,
            strength=denoising,
            num_inference_steps=22,
            guidance_scale=7.0,
        ).images[0]
    else:
        pipe = StableDiffusionXLPipeline.from_pretrained(
            model_id, torch_dtype=dtype, use_safetensors=True, variant="fp16"
        ).to(device)
        pipe.enable_attention_slicing()
        result = pipe(
            prompt=prompt + STYLE_SUFFIX,
            negative_prompt=NEGATIVE_PROMPT,
            width=768,
            height=1344,
            num_inference_steps=22,
            guidance_scale=7.0,
        ).images[0]

    result.save(out_path)
    print(f"Saved 2D storybook plate -> {out_path}")

def generate_via_drawthings(prompt: str, out_path: Path, init_image: Path | None = None, denoising: float = 0.45):
    base_url = os.getenv("DRAWTHINGS_URL", "http://127.0.0.1:7860").rstrip("/")
    payload: dict = {
        "prompt": prompt + STYLE_SUFFIX,
        "negative_prompt": NEGATIVE_PROMPT,
        "width": 768,
        "height": 1344,
        "steps": 24,
        "cfg_scale": 7.0,
        "sampler_name": "DPM++ 2M Karras",
        "seed": -1,
    }
    endpoint = f"{base_url}/sdapi/v1/txt2img"
    if init_image and init_image.exists():
        endpoint = f"{base_url}/sdapi/v1/img2img"
        b64_in = base64.b64encode(init_image.read_bytes()).decode("ascii")
        payload["init_images"] = [b64_in]
        payload["denoising_strength"] = denoising

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        img_b64 = data["images"][0].split(",", 1)[-1]
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(base64.b64decode(img_b64))
        print(f"Saved 2D storybook plate -> {out_path}")

def get_comfyui_checkpoint() -> str:
    base_url = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
    env_ckpt = os.getenv("COMFYUI_CKPT")
    if env_ckpt:
        return env_ckpt
    try:
        with urllib.request.urlopen(f"{base_url}/object_info/CheckpointLoaderSimple", timeout=10) as resp:
            info = json.loads(resp.read().decode("utf-8"))
            ckpts = info["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
            if ckpts:
                return ckpts[0]
    except Exception:
        pass
    return "sd_xl_base_1.0.safetensors"

def generate_via_comfyui(prompt: str, out_path: Path):
    base_url = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
    ckpt = get_comfyui_checkpoint()
    workflow = {
        "3": {"class_type": "KSampler", "inputs": {"seed": int(time.time()) % 1000000, "steps": 24, "cfg": 7.0, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0, "model": ["4", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["5", 0]}},
        "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "5": {"class_type": "EmptyLatentImage", "inputs": {"width": 768, "height": 1344, "batch_size": 1}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt + STYLE_SUFFIX, "clip": ["4", 1]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"text": NEGATIVE_PROMPT, "clip": ["4", 1]}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
        "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": out_path.stem, "images": ["8", 0]}},
    }
    req = urllib.request.Request(
        f"{base_url}/prompt",
        data=json.dumps({"prompt": workflow}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        prompt_id = json.loads(resp.read().decode("utf-8"))["prompt_id"]

    for _ in range(180):
        time.sleep(2)
        with urllib.request.urlopen(f"{base_url}/history/{prompt_id}", timeout=30) as hresp:
            hist = json.loads(hresp.read().decode("utf-8"))
            if prompt_id in hist:
                outputs = hist[prompt_id]["outputs"]["9"]["images"][0]
                fname = outputs["filename"]
                sub = outputs.get("subfolder", "")
                img_url = f"{base_url}/view?filename={fname}&subfolder={sub}&type=output"
                with urllib.request.urlopen(img_url, timeout=30) as iresp:
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_bytes(iresp.read())
                    print(f"Saved 2D storybook plate -> {out_path}")
                    return
    raise TimeoutError("ComfyUI generation timed out.")

def generate_plate(name: str, custom_prompt: str | None = None, init_name: str | None = None, denoising: float = 0.45):
    backend = detect_backend()
    if backend == "none":
        print("No local SDXL backend available.")
        sys.exit(1)

    prompt = custom_prompt or PRESET_SCENES.get(name, name)
    out_file = BG_DIR / f"{name}.png"
    init_file = (BG_DIR / f"{init_name}.png") if init_name else None

    if backend == "comfyui":
        generate_via_comfyui(prompt, out_file)
    elif backend == "drawthings":
        generate_via_drawthings(prompt, out_file, init_image=init_file, denoising=denoising)
    else:
        generate_via_mps(prompt, out_file, init_image=init_file, denoising=denoising)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/generate_backgrounds.py <status|all|village|palace|temple|classroom|room|outdoor>")
        sys.exit(1)

    cmd = sys.argv[1].lower()
    if cmd == "status":
        print(f"Detected backend: {detect_backend()}")
    elif cmd == "all":
        for key in ("village", "palace", "temple", "classroom", "room", "outdoor"):
            generate_plate(key)
    elif cmd == "variant" and len(sys.argv) >= 5:
        generate_plate(sys.argv[3], custom_prompt=sys.argv[4], init_name=sys.argv[2], denoising=0.45)
    else:
        custom = sys.argv[2] if len(sys.argv) >= 3 else None
        generate_plate(cmd, custom_prompt=custom)
