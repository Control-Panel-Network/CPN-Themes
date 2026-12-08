"""Generate original abstract ops-friendly theme backgrounds (WebP)."""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1] / "themes"


def clamp(v: float) -> int:
    return max(0, min(255, int(v)))


def mix(a, b, t):
    return tuple(clamp(a[i] + (b[i] - a[i]) * t) for i in range(3))


def noise(img, amount=18, seed=1):
    rnd = random.Random(seed)
    px = img.load()
    w, h = img.size
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            n = rnd.randint(-amount, amount)
            r, g, b = px[x, y][:3]
            c = (clamp(r + n), clamp(g + n), clamp(b + n))
            px[x, y] = c
            if x + 1 < w:
                px[x + 1, y] = c
            if y + 1 < h:
                px[x, y + 1] = c
            if x + 1 < w and y + 1 < h:
                px[x + 1, y + 1] = c
    return img


def vignette(img, strength=0.45):
    w, h = img.size
    overlay = Image.new("RGB", (w, h), (0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    m = mask.load()
    cx, cy = w / 2, h / 2
    maxd = math.hypot(cx, cy)
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - cx, y - cy) / maxd
            m[x, y] = clamp(255 * (d**1.6) * strength)
    return Image.composite(overlay, img, mask)


def linear_base(size, c0, c1, angle_deg=160):
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    ang = math.radians(angle_deg)
    dx, dy = math.cos(ang), math.sin(ang)
    corners = [(0, 0), (w, 0), (0, h), (w, h)]
    projs = [x * dx + y * dy for x, y in corners]
    pmin, pmax = min(projs), max(projs)
    span = max(1e-6, pmax - pmin)
    for y in range(h):
        for x in range(w):
            t = (x * dx + y * dy - pmin) / span
            px[x, y] = mix(c0, c1, t)
    return img


def radial_blob(img, center, radius, color, alpha=0.35):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    cx, cy = center
    for i in range(12, 0, -1):
        rr = int(radius * i / 12)
        a = int(255 * alpha * (i / 12) ** 2)
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(*color, a))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def soft_bands(img, color, y0, amp=40, phase=0.0, alpha=0.25):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = overlay.load()
    for y in range(h):
        for x in range(w):
            wave = math.sin((x / w) * math.pi * 2 * 1.4 + phase) * amp
            d = abs(y - (y0 + wave))
            if d < 90:
                a = int(255 * alpha * (1 - d / 90) ** 2)
                px[x, y] = (*color, a)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def grid_lines(img, color, step=36, alpha=0.12, thick=1):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    col = (*color, int(255 * alpha))
    for x in range(0, w, step):
        draw.line([(x, 0), (x, h)], fill=col, width=thick)
    for y in range(0, h, step):
        draw.line([(0, y), (w, y)], fill=col, width=thick)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def circuits(img, color, seed=7, n=28):
    rnd = random.Random(seed)
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    col = (*color, 160)
    for _ in range(n):
        x = rnd.randint(20, w - 20)
        y = rnd.randint(20, h - 20)
        for __ in range(rnd.randint(3, 7)):
            nx = x + rnd.choice([-1, 0, 1]) * rnd.randint(20, 90)
            ny = y if rnd.random() < 0.55 else y + rnd.choice([-1, 1]) * rnd.randint(16, 70)
            nx = max(10, min(w - 10, nx))
            ny = max(10, min(h - 10, ny))
            draw.line([(x, y), (nx, y)], fill=col, width=2)
            draw.line([(nx, y), (nx, ny)], fill=col, width=2)
            draw.ellipse([nx - 3, ny - 3, nx + 3, ny + 3], fill=(*color, 200))
            x, y = nx, ny
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def dots(img, color, step=22, alpha=0.18, r=1):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    a = int(255 * alpha)
    for y in range(step // 2, h, step):
        for x in range(step // 2, w, step):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(*color, a))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def scanlines(img, color, alpha=0.08):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    a = int(255 * alpha)
    for y in range(0, h, 3):
        draw.line([(0, y), (w, y)], fill=(*color, a), width=1)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def strata(img, color, spacing=16, alpha=0.08):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    a = int(255 * alpha)
    for y in range(0, h, spacing):
        draw.line([(0, y), (w, y)], fill=(*color, a), width=2)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def brushed(img):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for y in range(-100, h + 220, 10):
        draw.line([(0, y), (w, y - 220)], fill=(148, 163, 184, 18), width=1)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def summer_horizon(img):
    """Paint a clear sun, sea, and sand scene without night-sky motifs."""
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    sun = (1030, 150)
    for angle in range(0, 360, 30):
        dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        draw.line(
            [(sun[0] + dx * 90, sun[1] + dy * 90), (sun[0] + dx * 125, sun[1] + dy * 125)],
            fill=(255, 191, 55, 130),
            width=7,
        )
    draw.ellipse([945, 65, 1115, 235], fill=(255, 198, 62, 210))
    draw.rectangle([0, 315, w, h], fill=(13, 133, 158, 150))
    draw.polygon([(0, 545), (360, 500), (820, 560), (w, 515), (w, h), (0, h)], fill=(238, 199, 126, 235))
    for row in range(6):
        y = 340 + row * 34
        points = []
        for x in range(-20, w + 20, 12):
            points.append((x, y + math.sin((x / 72) + row * 0.7) * 7))
        draw.line(points, fill=(224, 252, 250, 115), width=3)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def winter_festive(img, seed=111, flakes=150):
    """Paint snowfall, decorated evergreens, lights, and gifts."""
    rnd = random.Random(seed)
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.polygon([(0, 550), (240, 490), (510, 555), (810, 500), (w, 545), (w, h), (0, h)], fill=(224, 239, 238, 175))
    for _ in range(flakes):
        x, y = rnd.randrange(w), rnd.randrange(h)
        r = rnd.choice([1, 1, 2, 2, 3])
        a = rnd.randrange(70, 180)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(245, 250, 255, a))
    for x, base_y, size in [(220, 570, 190), (1010, 565, 235), (820, 565, 145)]:
        draw.rectangle([x - 10, base_y - 40, x + 10, base_y + 30], fill=(92, 55, 34, 210))
        for tier in range(3):
            top = base_y - size + tier * 55
            half = size * (0.33 + tier * 0.15)
            draw.polygon([(x, top), (x - half, top + 130), (x + half, top + 130)], fill=(10, 91 - tier * 8, 65, 235))
        for ox, oy, color in [(-38, -118, (198, 45, 62, 230)), (28, -78, (241, 195, 72, 230)), (-12, -38, (238, 238, 220, 220))]:
            draw.ellipse([x + ox - 7, base_y + oy - 7, x + ox + 7, base_y + oy + 7], fill=color)
    for x, color in [(455, (165, 34, 53, 230)), (540, (213, 160, 52, 230))]:
        draw.rounded_rectangle([x, 500, x + 72, 565], radius=6, fill=color)
        draw.rectangle([x + 31, 500, x + 41, 565], fill=(246, 225, 160, 220))
        draw.rectangle([x, 526, x + 72, 536], fill=(246, 225, 160, 220))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def halloween_scene(img):
    """Paint pumpkins, bats, orange glow, and purple mist."""
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for y, alpha in [(430, 42), (500, 35), (570, 28)]:
        points = []
        for x in range(-30, w + 30, 18):
            points.append((x, y + math.sin(x / 90 + y) * 20))
        draw.line(points, fill=(150, 73, 214, alpha), width=24)
    for x, y, scale in [(170, 150, 1.0), (430, 240, 0.7), (760, 135, 0.55), (1030, 255, 0.8)]:
        draw.polygon(
            [
                (x - 22 * scale, y),
                (x, y - 8 * scale),
                (x + 22 * scale, y),
                (x + 8 * scale, y + 4 * scale),
                (x, y + 14 * scale),
                (x - 8 * scale, y + 4 * scale),
            ],
            fill=(5, 3, 10, 210),
        )
    draw.rectangle([0, 570, w, h], fill=(8, 5, 12, 150))
    for x, y, size in [(240, 505, 95), (600, 535, 72), (965, 490, 112)]:
        for offset in (-0.32, 0, 0.32):
            draw.ellipse(
                [x - size * 0.55 + offset * size, y - size * 0.5, x + size * 0.55 + offset * size, y + size * 0.5],
                fill=(216 - int(abs(offset) * 60), 83, 12, 235),
            )
        draw.rectangle([x - 7, y - size * 0.68, x + 7, y - size * 0.44], fill=(72, 83, 35, 230))
        draw.polygon([(x - 35, y - 10), (x - 12, y - 2), (x - 28, y + 9)], fill=(255, 205, 71, 220))
        draw.polygon([(x + 35, y - 10), (x + 12, y - 2), (x + 28, y + 9)], fill=(255, 205, 71, 220))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def thanksgiving_table(img):
    """Paint a harvest table with wheat, cranberries, squash, and a roast platter."""
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle([0, 485, w, h], fill=(92, 46, 22, 220))
    draw.ellipse([360, 500, 930, 650], fill=(238, 206, 153, 225))
    draw.ellipse([470, 450, 820, 610], fill=(139, 66, 24, 245))
    draw.ellipse([430, 492, 535, 565], fill=(157, 76, 26, 245))
    draw.ellipse([760, 492, 865, 565], fill=(157, 76, 26, 245))
    for x, y in [(925, 520), (965, 555), (1010, 512), (1050, 558), (1100, 525)]:
        draw.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(157, 31, 62, 235))
    for x in (170, 205, 240):
        draw.line([(x, 590), (x + 75, 330)], fill=(226, 168, 60, 210), width=4)
        for step in range(5):
            yy = 365 + step * 37
            xx = x + 65 - step * 11
            draw.ellipse([xx - 5, yy - 14, xx + 7, yy + 14], fill=(239, 185, 71, 205))
    for x, color in [(1040, (204, 100, 19, 235)), (1140, (228, 143, 28, 230))]:
        draw.ellipse([x - 60, 420, x + 60, 535], fill=color)
        draw.rectangle([x - 6, 398, x + 6, 430], fill=(63, 91, 40, 220))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def spring_scene(img, seed=151):
    rnd = random.Random(seed)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle([0, 475, 1280, 720], fill=(91, 160, 98, 125))
    for _ in range(42):
        x, y = rnd.randrange(40, 1240), rnd.randrange(300, 650)
        color = rnd.choice([(244, 139, 177, 205), (255, 211, 105, 210), (178, 126, 214, 190), (255, 247, 234, 220)])
        for angle in range(0, 360, 72):
            dx, dy = math.cos(math.radians(angle)) * 11, math.sin(math.radians(angle)) * 11
            draw.ellipse([x + dx - 7, y + dy - 7, x + dx + 7, y + dy + 7], fill=color)
        draw.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(239, 178, 45, 230))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def autumn_woods(img, seed=161):
    rnd = random.Random(seed)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for x in (130, 370, 690, 1010, 1190):
        draw.rectangle([x - 18, 110, x + 22, 720], fill=(78, 42, 27, 170))
        draw.line([(x, 290), (x - 90, 190)], fill=(78, 42, 27, 150), width=16)
        draw.line([(x, 245), (x + 105, 145)], fill=(78, 42, 27, 150), width=14)
    palette = [(224, 111, 21), (179, 52, 36), (240, 166, 35), (119, 78, 31)]
    for _ in range(105):
        x, y = rnd.randrange(20, 1260), rnd.randrange(50, 620)
        rw, rh = rnd.randrange(5, 12), rnd.randrange(10, 22)
        draw.polygon([(x, y - rh), (x + rw, y), (x, y + rh), (x - rw, y)], fill=(*rnd.choice(palette), rnd.randrange(110, 210)))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def fireworks(img, seed=171):
    rnd = random.Random(seed)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for cx, cy, color in [(240, 220, (239, 189, 74)), (680, 145, (92, 197, 255)), (1020, 285, (224, 92, 140))]:
        for angle in range(0, 360, 12):
            length = rnd.randrange(70, 155)
            dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            draw.line([(cx + dx * 24, cy + dy * 24), (cx + dx * length, cy + dy * length)], fill=(*color, 180), width=3)
            draw.ellipse([cx + dx * length - 3, cy + dy * length - 3, cx + dx * length + 3, cy + dy * length + 3], fill=(*color, 225))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def easter_scene(img):
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle([0, 515, 1280, 720], fill=(127, 185, 125, 125))
    for x, color, stripe in [(250, (245, 183, 199, 230), (255, 244, 197, 210)), (570, (183, 167, 229, 230), (246, 224, 189, 210)), (900, (158, 211, 220, 230), (255, 243, 181, 210))]:
        draw.ellipse([x - 75, 360, x + 75, 600], fill=color)
        draw.arc([x - 65, 410, x + 65, 515], 10, 170, fill=stripe, width=13)
        draw.arc([x - 65, 440, x + 65, 545], 190, 350, fill=stripe, width=13)
    for x, y in [(110, 245), (420, 190), (760, 245), (1100, 170)]:
        for angle in range(0, 360, 72):
            dx, dy = math.cos(math.radians(angle)) * 18, math.sin(math.radians(angle)) * 18
            draw.ellipse([x + dx - 11, y + dy - 11, x + dx + 11, y + dy + 11], fill=(250, 179, 200, 190))
        draw.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(238, 182, 59, 220))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def midsummer_scene(img):
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.ellipse([955, 315, 1135, 495], fill=(255, 180, 62, 190))
    draw.rectangle([0, 460, 1280, 720], fill=(53, 104, 72, 150))
    draw.line([(520, 610), (735, 510)], fill=(92, 52, 28, 230), width=28)
    draw.line([(735, 610), (520, 510)], fill=(92, 52, 28, 230), width=28)
    draw.polygon([(630, 545), (570, 625), (620, 685), (665, 615)], fill=(235, 82, 24, 230))
    draw.polygon([(640, 500), (610, 610), (660, 650), (695, 590)], fill=(255, 177, 42, 235))
    for x, color in [(125, (244, 204, 63, 220)), (250, (236, 134, 174, 215)), (850, (199, 164, 232, 210)), (1170, (248, 231, 207, 220))]:
        draw.line([(x, 650), (x, 520)], fill=(61, 120, 70, 210), width=4)
        for angle in range(0, 360, 60):
            dx, dy = math.cos(math.radians(angle)) * 14, math.sin(math.radians(angle)) * 14
            draw.ellipse([x + dx - 8, 510 + dy - 8, x + dx + 8, 510 + dy + 8], fill=color)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def make_preview(bg: Image.Image, tid: str) -> Image.Image:
    w, h = bg.size
    scene_tops = {
        "summer-coast": 40,
        "winter-christmas": 200,
        "halloween-night": 170,
        "thanksgiving-harvest": 280,
        "spring-bloom": 240,
        "autumn-leaves": 100,
        "new-year": 20,
        "easter": 190,
        "midsummer": 250,
    }
    seasonal = tid in scene_tops
    top = scene_tops.get(tid, int(h * 0.18))
    crop_height = 391 if seasonal else int(h * 0.42)
    crop = bg.crop((0, top, w, min(h, top + crop_height)))
    return crop.resize((720, 220), Image.Resampling.LANCZOS)


def build(tid: str) -> Image.Image:
    if tid == "summer-coast":
        base = linear_base((1280, 720), (147, 220, 229), (255, 224, 153), 175)
        return summer_horizon(noise(base, 7, 111))
    if tid == "winter-christmas":
        base = vignette(noise(linear_base((1280, 720), (5, 37, 45), (18, 75, 64), 165), 8, 121), 0.4)
        return winter_festive(base)
    if tid == "halloween-night":
        base = vignette(noise(linear_base((1280, 720), (12, 7, 19), (45, 19, 62), 160), 11, 131), 0.55)
        return halloween_scene(base)
    if tid == "thanksgiving-harvest":
        base = vignette(noise(linear_base((1280, 720), (255, 242, 204), (173, 83, 30), 155), 10, 141), 0.24)
        return thanksgiving_table(base)
    if tid == "spring-bloom":
        return spring_scene(noise(linear_base((1280, 720), (239, 252, 235), (165, 219, 181), 175), 6, 151))
    if tid == "autumn-leaves":
        return autumn_woods(vignette(noise(linear_base((1280, 720), (238, 181, 82), (117, 54, 28), 165), 10, 161), 0.3))
    if tid == "new-year":
        return fireworks(vignette(noise(linear_base((1280, 720), (4, 10, 28), (22, 18, 62), 170), 6, 171), 0.42))
    if tid == "easter":
        return easter_scene(noise(linear_base((1280, 720), (250, 239, 247), (208, 235, 222), 175), 5, 181))
    if tid == "midsummer":
        return midsummer_scene(noise(linear_base((1280, 720), (246, 170, 95), (67, 87, 118), 170), 7, 191))
    if tid == "arctic-mint":
        return dots(
            vignette(noise(linear_base((1280, 720), (240, 253, 250), (204, 251, 241), 180), 12, 11), 0.25),
            (13, 148, 136),
            22,
            0.22,
            1,
        )
    if tid == "aurora-teal":
        base = vignette(noise(linear_base((1280, 720), (4, 16, 24), (7, 24, 32), 165), 10, 21), 0.5)
        base = radial_blob(base, (int(1280 * 0.3), int(720 * 0.12)), 320, (45, 212, 191), 0.28)
        base = radial_blob(base, (int(1280 * 0.75), int(720 * 0.2)), 260, (103, 232, 249), 0.22)
        base = soft_bands(base, (45, 212, 191), 90, 55, 0.2, 0.22)
        return soft_bands(base, (20, 184, 166), 520, 40, 1.4, 0.16)
    if tid == "copper-circuit":
        base = vignette(noise(linear_base((1280, 720), (7, 16, 28), (12, 26, 46), 155), 8, 31), 0.4)
        return circuits(grid_lines(base, (217, 119, 6), 32, 0.1), (217, 119, 6), 9, 34)
    if tid == "ember-forge":
        base = vignette(noise(linear_base((1280, 720), (20, 12, 8), (36, 20, 12), 155), 12, 41), 0.55)
        base = radial_blob(base, (int(1280 * 0.7), int(720 * 0.92)), 380, (245, 158, 11), 0.32)
        return radial_blob(base, (int(1280 * 0.15), int(720 * 0.2)), 220, (234, 88, 12), 0.16)
    if tid == "forest-night":
        base = vignette(noise(linear_base((1280, 720), (6, 20, 15), (16, 42, 28), 170), 10, 51), 0.5)
        base = radial_blob(base, (int(1280 * 0.15), 0), 300, (52, 211, 153), 0.2)
        return radial_blob(base, (int(1280 * 0.85), 720), 340, (16, 185, 129), 0.16)
    if tid == "graphite-terminal":
        base = vignette(linear_base((1280, 720), (5, 7, 5), (10, 15, 11), 180), 0.4)
        return scanlines(noise(base, 16, 61), (74, 222, 128), 0.1)
    if tid == "high-contrast":
        base = noise(linear_base((1280, 720), (248, 250, 252), (226, 232, 240), 180), 6, 71)
        return grid_lines(base, (15, 23, 42), 28, 0.06)
    if tid == "ocean-blue":
        base = vignette(noise(linear_base((1280, 720), (6, 21, 37), (10, 58, 92), 165), 10, 81), 0.45)
        base = radial_blob(base, (int(1280 * 0.2), int(720 * 0.1)), 340, (56, 189, 248), 0.22)
        base = radial_blob(base, (int(1280 * 0.9), int(720 * 0.85)), 300, (14, 116, 144), 0.24)
        return soft_bands(base, (56, 189, 248), 260, 35, 0.6, 0.12)
    if tid == "sandstone-ops":
        base = vignette(noise(linear_base((1280, 720), (28, 25, 20), (42, 36, 28), 160), 14, 91), 0.4)
        return strata(base, (180, 83, 9), 16, 0.1)
    if tid == "slate-pro":
        base = vignette(noise(linear_base((1280, 720), (15, 20, 27), (26, 34, 46), 160), 10, 101), 0.35)
        return brushed(base)
    raise KeyError(tid)


def main() -> None:
    for tid in sorted(
        [
            "arctic-mint",
            "aurora-teal",
            "copper-circuit",
            "ember-forge",
            "forest-night",
            "graphite-terminal",
            "high-contrast",
            "ocean-blue",
            "sandstone-ops",
            "slate-pro",
            "summer-coast",
            "winter-christmas",
            "halloween-night",
            "thanksgiving-harvest",
            "spring-bloom",
            "autumn-leaves",
            "new-year",
            "easter",
            "midsummer",
        ]
    ):
        out_dir = ROOT / tid / "assets"
        out_dir.mkdir(parents=True, exist_ok=True)
        print("generating", tid, "...")
        bg = build(tid)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=0.6))
        bg = ImageEnhance.Contrast(bg).enhance(1.05)
        preview = make_preview(bg, tid)
        bg_path = out_dir / "bg.webp"
        prev_path = out_dir / "preview.webp"
        bg.save(bg_path, "WEBP", quality=78, method=6)
        preview.save(prev_path, "WEBP", quality=80, method=6)
        print(f"  bg={bg_path.stat().st_size // 1024}KB preview={prev_path.stat().st_size // 1024}KB")
    print("done")


if __name__ == "__main__":
    main()
