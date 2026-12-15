"""Upscale a 576x1024 generation to 1080x1920 with a light img2img detail pass.
usage: python refine.py in.png out.png "prompt" [strength] [seed]
"""
import sys, os, torch
from PIL import Image
from diffusers import StableDiffusionImg2ImgPipeline, AutoencoderKL, LCMScheduler
M = os.environ.get("SD_MODELS", "models")
src, dst, prompt = sys.argv[1], sys.argv[2], sys.argv[3]
strength = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 7
torch.set_num_threads(os.cpu_count())
vae = AutoencoderKL.from_pretrained(f"{M}/vae")
pipe = StableDiffusionImg2ImgPipeline.from_pretrained(f"{M}/rv51", vae=vae, safety_checker=None, requires_safety_checker=False)
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
pipe.load_lora_weights(f"{M}/lcm/pytorch_lora_weights.safetensors"); pipe.fuse_lora()
pipe.enable_attention_slicing(); pipe.enable_vae_tiling()
img = Image.open(src).convert("RGB").resize((864, 1536), Image.LANCZOS)
neg = "cartoon, illustration, blurry, lowres, deformed hands, extra fingers, text, watermark, plastic"
out = pipe(prompt=prompt, negative_prompt=neg, image=img, strength=strength, num_inference_steps=10,
           guidance_scale=1.5, generator=torch.Generator().manual_seed(seed)).images[0]
out.resize((1080, 1920), Image.LANCZOS).save(dst)
print("done", dst)
