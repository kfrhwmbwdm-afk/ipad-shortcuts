from PIL import Image, ImageDraw, ImageFont
import math

S = 4          # supersample
N = 180        # final size
W = N * S

# vertical-diagonal gradient background (blue -> indigo/violet)
top = (37, 99, 235)     # #2563eb
bot = (109, 70, 224)    # #6d46e0
bg = Image.new("RGB", (W, W))
px = bg.load()
for y in range(W):
    for x in range(W):
        t = (x * 0.35 + y * 0.65) / W
        t = max(0.0, min(1.0, t))
        r = int(top[0] + (bot[0] - top[0]) * t)
        g = int(top[1] + (bot[1] - top[1]) * t)
        b = int(top[2] + (bot[2] - top[2]) * t)
        px[x, y] = (r, g, b)

img = bg.convert("RGBA")

def layer():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))

# soft glow highlight top-left
glow = layer()
gd = ImageDraw.Draw(glow)
for i in range(60, 0, -1):
    rr = int(W * 0.02 * i)
    a = int(2.2 * (60 - i) / 60 * 1.2)
    gd.ellipse([-rr*1.1, -rr*1.1, rr*1.1, rr*1.1], fill=(255, 255, 255, a))
img = Image.alpha_composite(img, glow)

# keycap geometry (fractions of W)
k_l, k_t, k_r, k_b = 0.155 * W, 0.145 * W, 0.845 * W, 0.815 * W
rad = 0.115 * W

# shadow under keycap
sh = layer()
sd = ImageDraw.Draw(sh)
sd.rounded_rectangle([k_l - 0.012*W, k_t + 0.045*W, k_r + 0.012*W, k_b + 0.075*W], radius=rad, fill=(10, 20, 60, 110))
img = Image.alpha_composite(img, sh)

# bottom edge (3D side of keycap)
edge = layer()
ed = ImageDraw.Draw(edge)
ed.rounded_rectangle([k_l, k_t + 0.045*W, k_r, k_b + 0.045*W], radius=rad, fill=(176, 190, 220, 255))
img = Image.alpha_composite(img, edge)

# keycap face
face = layer()
fd = ImageDraw.Draw(face)
fd.rounded_rectangle([k_l, k_t, k_r, k_b], radius=rad, fill=(255, 255, 255, 255))
img = Image.alpha_composite(img, face)

# subtle inner top highlight
hi = layer()
hd = ImageDraw.Draw(hi)
hd.rounded_rectangle([k_l + 0.02*W, k_t + 0.015*W, k_r - 0.02*W, k_t + 0.10*W], radius=int(rad*0.7), fill=(255, 255, 255, 70))
img = Image.alpha_composite(img, hi)

# command glyph
d = ImageDraw.Draw(img)
glyph = "\u2318"
font = None
for path in [
    "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSerif.ttf",
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
    "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
]:
    try:
        f = ImageFont.truetype(path, int(0.52 * W))
        # verify glyph has ink
        bbox = f.getbbox(glyph)
        if bbox and bbox[2] - bbox[0] > 0:
            font = f
            used = path
            break
    except Exception:
        continue
if font is None:
    raise SystemExit("no font with command glyph")

# draw to its own layer to size precisely
gl = layer()
gdw = ImageDraw.Draw(gl)
bbox = gdw.textbbox((0, 0), glyph, font=font)
gw, gh = bbox[2] - bbox[0], bbox[3] - bbox[1]
cx, cy = W / 2, (k_t + k_b) / 2 + 0.01 * W
gdw.text((cx - gw / 2 - bbox[0], cy - gh / 2 - bbox[1]), glyph, font=font, fill=(37, 99, 235, 255))
img = Image.alpha_composite(img, gl)
print("glyph font:", used, "size px:", gw, gh)

# downsample
out = img.convert("RGB").resize((N, N), Image.LANCZOS)
out.save("projects/ipad-shortcuts/apple-touch-icon.png", "PNG", optimize=True)
# also 32px favicon
# (same file is linked as icon)
print("saved", out.size)
