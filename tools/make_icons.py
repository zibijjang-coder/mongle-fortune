#!/usr/bin/env python3
"""몽글 운세방 앱 아이콘 생성 (PWA 192/512 + apple-touch 180 + favicon 32).
PIL만 사용, 4배 슈퍼샘플링 후 다운스케일.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 4          # supersample
BASE = 512     # logical size


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rounded_mask(size, radius):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return m


def gradient(size, top, bottom):
    img = Image.new("RGB", (1, size))
    d = ImageDraw.Draw(img)
    for y in range(size):
        d.point((0, y), lerp(top, bottom, y / max(1, size - 1)))
    return img.resize((size, size))


def star(d, cx, cy, r, fill, points=4, inner=0.38):
    pts = []
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        rad = r if i % 2 == 0 else r * inner
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=fill)


def build(size_px):
    N = BASE * S
    scale = N / BASE

    # 배경: 코랄 → 라벤더 세로 그라데이션 + 부드러운 빛무리
    bg = gradient(N, (255, 196, 214), (196, 178, 255)).convert("RGBA")

    glow = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([N * 0.10, N * 0.02, N * 0.92, N * 0.88], fill=(255, 255, 255, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(N * 0.10))
    bg = Image.alpha_composite(bg, glow)

    layer = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    def P(v):
        return v * scale

    # 별가루 (배경)
    for (x, y, r, a, col) in [
        (86, 96, 16, 235, (255, 255, 255)),
        (430, 120, 11, 210, (255, 244, 214)),
        (110, 400, 9, 170, (255, 255, 255)),
        (410, 396, 14, 200, (255, 238, 250)),
        (206, 60, 7, 160, (255, 255, 255)),
        (330, 46, 6, 150, (255, 255, 255)),
    ]:
        star(d, P(x), P(y), P(r), col + (a,))

    # 그림자
    shadow = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([P(126), P(392), P(386), P(452)], fill=(120, 84, 150, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(P(14)))
    layer = Image.alpha_composite(layer, shadow)
    d = ImageDraw.Draw(layer)

    # 몸통
    body = [P(112), P(140), P(400), P(424)]
    d.ellipse(body, fill=(255, 247, 235, 255))
    d.ellipse([P(120), P(148), P(392), P(416)], fill=(255, 253, 248, 255))
    # 볼 터치(따뜻한 그라데이션 느낌)
    blush = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    bd.ellipse([P(140), P(250), P(240), P(340)], fill=(255, 176, 196, 70))
    bd.ellipse([P(272), P(250), P(372), P(340)], fill=(255, 176, 196, 70))
    blush = blush.filter(ImageFilter.GaussianBlur(P(26)))
    layer = Image.alpha_composite(layer, blush)
    d = ImageDraw.Draw(layer)

    # 이마 별
    star(d, P(256), P(196), P(30), (255, 206, 92, 255), points=5, inner=0.44)
    star(d, P(256), P(196), P(15), (255, 246, 220, 230), points=5, inner=0.44)

    # 눈 (반짝반짝)
    for ex in (198, 314):
        d.ellipse([P(ex - 27), P(284), P(ex + 27), P(344)], fill=(74, 54, 70, 255))
        d.ellipse([P(ex - 17), P(292), P(ex - 1), P(312)], fill=(255, 255, 255, 245))
        d.ellipse([P(ex + 6), P(320), P(ex + 17), P(333)], fill=(255, 255, 255, 175))

    # 볼
    d.ellipse([P(150), P(332), P(206), P(364)], fill=(255, 152, 176, 150))
    d.ellipse([P(306), P(332), P(362), P(364)], fill=(255, 152, 176, 150))

    # 입
    d.arc([P(232), P(330), P(280), P(372)], start=16, end=164, fill=(92, 64, 80, 255), width=int(P(7)))
    # 입꼬리 볼터치
    d.ellipse([P(222), P(352), P(240), P(370)], fill=(255, 152, 176, 120))
    d.ellipse([P(272), P(352), P(290), P(370)], fill=(255, 152, 176, 120))

    # 작은 손
    d.ellipse([P(96), P(330), P(140), P(376)], fill=(255, 253, 248, 255))
    d.ellipse([P(372), P(330), P(416), P(376)], fill=(255, 253, 248, 255))

    # 앞쪽 별가루
    star(d, P(408), P(232), P(13), (255, 255, 255, 220))
    star(d, P(104), P(210), P(10), (255, 246, 214, 200))

    img = Image.alpha_composite(bg, layer)

    # 살짝 비네트 (가장자리 부드럽게)
    vig = Image.new("L", (N, N), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-N * 0.18, -N * 0.18, N * 1.18, N * 1.18], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(N * 0.06))
    img.putalpha(vig)

    img = img.resize((size_px, size_px), Image.LANCZOS)
    return img


def main():
    img512 = build(512)
    img512.save(os.path.join(OUT, "icon-512.png"))
    build(192).save(os.path.join(OUT, "icon-192.png"))
    build(180).save(os.path.join(OUT, "apple-touch-icon.png"))
    build(32).save(os.path.join(OUT, "favicon-32.png"))

    # 마스커블용: 안전영역 확보 (가장자리 여백 있는 풀블리드 버전)
    m = build(512)
    Image.alpha_composite(m, Image.new("RGBA", (512, 512), (0, 0, 0, 0)))
    print("icons written to", OUT)


if __name__ == "__main__":
    main()
