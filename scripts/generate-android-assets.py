#!/usr/bin/env python3
"""assets/ 의 PWA 아이콘을 안드로이드 앱 아이콘/스플래시로 변환한다.

- mipmap-*/ic_launcher.png, ic_launcher_round.png  : 레거시(원형/사각) 아이콘
- mipmap-*/ic_launcher_foreground.png              : 어댑티브 아이콘 전경(108dp, 글리프 세이프존 유지)
- drawable*/splash.png                             : 어두운 배경(#080b0f) + 중앙 로고
"""
from PIL import Image, ImageDraw
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "android", "app", "src", "main", "res")
ICON = Image.open(os.path.join(ROOT, "assets", "icon-512.png")).convert("RGBA")
MASKABLE = Image.open(os.path.join(ROOT, "assets", "icon-maskable-512.png")).convert("RGBA")

BG = (8, 11, 15, 255)  # manifest theme_color

DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def resized(im, size):
    return im.resize((size, size), Image.LANCZOS)


def circle(im):
    size = im.size[0]
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def foreground(size):
    """전경은 108dp 캔버스를 꽉 채우고, 글리프는 세이프존(중앙 66dp 원) 안에 들어오게 한다."""
    k = 1.15  # maskable 글리프(캔버스의 50%)를 58% 정도로 키움
    inner = int(round(size * k))
    scaled = resized(MASKABLE, inner)
    canvas = Image.new("RGBA", (size, size), (19, 26, 36, 255))  # maskable 배경색과 동일
    canvas.paste(scaled, ((size - inner) // 2, (size - inner) // 2), scaled)
    return canvas


def splash(w, h):
    canvas = Image.new("RGBA", (w, h), BG)
    logo_size = int(round(min(w, h) * 0.30))
    logo = resized(ICON, logo_size)
    canvas.paste(logo, ((w - logo_size) // 2, (h - logo_size) // 2), logo)
    return canvas.convert("RGB")


changed = []

for density, scale in DENSITIES.items():
    folder = os.path.join(RES, f"mipmap-{density}")
    os.makedirs(folder, exist_ok=True)
    for size_dp, name, maker in (
        (48, "ic_launcher.png", lambda s: resized(ICON, s)),
        (48, "ic_launcher_round.png", lambda s: circle(resized(ICON, s))),
        (108, "ic_launcher_foreground.png", foreground),
    ):
        px = int(round(size_dp * scale))
        out = os.path.join(folder, name)
        maker(px).save(out)
        changed.append(f"{out} ({px}px)")

for folder in sorted(os.listdir(RES)):
    if not folder.startswith("drawable"):
        continue
    path = os.path.join(RES, folder)
    if not os.path.isdir(path):
        continue
    splash_path = os.path.join(path, "splash.png")
    if not os.path.exists(splash_path):
        continue
    w, h = Image.open(splash_path).size
    splash(w, h).save(splash_path)
    changed.append(f"{splash_path} ({w}x{h})")

print("\n".join(changed))
print(f"총 {len(changed)}개 파일 갱신")
