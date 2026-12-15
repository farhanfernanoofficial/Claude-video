"""Jana QR code (PNG) untuk link rotator.  Guna: python3 review/make_qr.py [URL]"""
import sys, qrcode
from PIL import Image, ImageDraw, ImageFont

URL = sys.argv[1] if len(sys.argv) > 1 else "https://farhanfernanoofficial.github.io/Claude-video/review/"
out_dir = __file__.rsplit("/", 1)[0]

qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=20, border=4)
qr.add_data(URL); qr.make(fit=True)
code = qr.make_image(fill_color="#2b2420", back_color="white").convert("RGB")
code.save(f"{out_dir}/qr.png")

# Kad siap cetak: tajuk + QR + arahan
W, H = 1200, 1600
card = Image.new("RGB", (W, H), "#faf7f2")
d = ImageDraw.Draw(card)
def font(size, bold=False):
    for f in (["DejaVuSans-Bold.ttf"] if bold else ["DejaVuSans.ttf"]):
        try: return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{f}", size)
        except OSError: pass
    return ImageFont.load_default()
def center(text, y, f, fill="#2b2420"):
    w = d.textlength(text, font=f); d.text(((W - w) / 2, y), text, font=f, fill=fill)
center("Suka dengan kami?", 120, font(84, True))
center("Scan & tinggalkan review ★★★★★", 240, font(48), "#6b5f57")
q = code.resize((860, 860), Image.NEAREST)
card.paste(q, ((W - 860) // 2, 370))
center("Terima kasih atas sokongan anda!", 1300, font(46, True))
card.save(f"{out_dir}/qr-card.png")
print("QR ->", URL)
