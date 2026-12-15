"""Generate 9:16 lasagna food photography locally (Realistic Vision 5.1 + LCM-LoRA, CPU).
usage: python gen.py jobs.json outdir
Each job: {"name", "prompt", "seed", "init" (optional image path), "strength", "steps", "cfg"}
"""
import json, sys, os, time, torch
from PIL import Image, ImageFilter
from diffusers import StableDiffusionPipeline, StableDiffusionImg2ImgPipeline, AutoencoderKL, LCMScheduler

M = os.environ.get("SD_MODELS", "models")
W, H = 576, 1024
NEG = ("white ceramic dish, porcelain, mushy, shapeless, blob, macaroni, spaghetti, noodles, mushrooms, cartoon, illustration, painting, render, cgi, fake looking food, blurry, lowres, jpeg artifacts, "
       "deformed hands, extra fingers, mutated, text, watermark, logo, oversaturated, burnt, messy")
STYLE = ("professional food photography, editorial magazine food styling, soft natural window daylight, "
         "light grey concrete table and wall, white ceramic, linen napkin, fresh thyme sprigs, "
         "shallow depth of field, 50mm lens, high detail, appetizing, photorealistic")
LASAGNA = ("homemade beef lasagna, thick layers of soft pasta, creamy white bechamel and rich minced beef ragu, "
           "top covered in bubbling melted mozzarella, golden with dark caramelized brown spots, glossy, very cheesy")

def to_916(path):
    im = Image.open(path).convert("RGB")
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H))
    top = (H - im.height) // 2
    if top > 0:  # extend wall up and table down by stretching the edges, softened
        canvas.paste(im.crop((0, 0, W, 8)).resize((W, top + 8)).filter(ImageFilter.GaussianBlur(6)), (0, 0))
        canvas.paste(im.crop((0, im.height - 8, W, im.height)).resize((W, H - top - im.height + 8)).filter(ImageFilter.GaussianBlur(6)), (0, top + im.height - 8))
        canvas.paste(im, (0, top))
    else:
        canvas = im.crop((0, -top, W, -top + H))
    return canvas

def main():
    jobs = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    torch.set_num_threads(os.cpu_count())
    vae = AutoencoderKL.from_pretrained(f"{M}/vae")
    t2i = StableDiffusionPipeline.from_pretrained(f"{M}/rv51", vae=vae, safety_checker=None, requires_safety_checker=False)
    t2i.scheduler = LCMScheduler.from_config(t2i.scheduler.config)
    t2i.load_lora_weights(f"{M}/lcm/pytorch_lora_weights.safetensors"); t2i.fuse_lora()
    i2i = StableDiffusionImg2ImgPipeline(**t2i.components)
    for j in jobs:
        t = time.time()
        prompt = j["prompt"].format(STYLE=STYLE, LASAGNA=LASAGNA)
        g = torch.Generator().manual_seed(j.get("seed", 1))
        kw = dict(prompt=prompt, negative_prompt=NEG, num_inference_steps=j.get("steps", 8),
                  guidance_scale=j.get("cfg", 1.5), generator=g)
        if j.get("init"):
            img = i2i(image=to_916(j["init"]), strength=j.get("strength", 0.6), **kw).images[0]
        else:
            img = t2i(width=W, height=H, **kw).images[0]
        img.save(f"{out}/{j['name']}.png"); print(j["name"], f"{time.time()-t:.0f}s", flush=True)

if __name__ == "__main__":
    main()
