#!/usr/bin/env python3
"""Astral Age Sprint: make the pilot video (40 s, vertical 1080x1920).

Everything is generated here, on this machine, from nothing but code:
original nebula skies, chrome geometry, glowing sigils and one hooded
traveller, drawn with PIL; a synth pad made with ffmpeg's own signal
sources. No borrowed footage, art, music or characters.

Output: 8 scene stills (scenes/scene-N.png), video.mp4 (H.264 + AAC,
40 s), keyframes.jpg (the 8-still sheet, made with the exact commands
the kit prescribes). Run: python3 make_video.py
"""

import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
DUR = 40.0
SCENES = 8
SHOT = DUR / SCENES
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
SCENE_DIR = os.path.join(HERE, "scenes")

random.seed(19860712)

# 80s New Age palette: deep violet sky, magenta nebula, cyan chrome.
SKY_TOP = (16, 6, 42)
SKY_MID = (74, 24, 110)
SKY_LOW = (178, 64, 120)
SUN_CORE = (255, 214, 130)
SUN_EDGE = (255, 110, 90)
NEBULA = [(255, 110, 180), (140, 90, 255), (60, 200, 255), (255, 170, 120)]
CHROME_HI = (235, 245, 255)
CHROME_LO = (70, 80, 110)


def vgrad(top, mid, low):
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        f = y / (H - 1)
        if f < 0.55:
            t = f / 0.55
            c = tuple(int(top[i] + (mid[i] - top[i]) * t) for i in range(3))
        else:
            t = (f - 0.55) / 0.45
            c = tuple(int(mid[i] + (low[i] - mid[i]) * t) for i in range(3))
        for x in range(0, W, 4):
            px[x, y] = c
    return img


def add_stars(img, n=420):
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(n):
        x = random.randint(0, W - 1)
        y = random.randint(0, int(H * 0.75))
        r = random.choice([1, 1, 1, 2, 2, 3])
        a = random.randint(120, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))
    return img


def add_nebula(img):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(26):
        x = random.randint(0, W)
        y = random.randint(0, int(H * 0.7))
        rx = random.randint(120, 420)
        ry = random.randint(50, 180)
        col = random.choice(NEBULA)
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col + (46,))
    layer = layer.filter(ImageFilter.GaussianBlur(60))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return img


def synthwave_sun(img, cx, cy, r):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(r, 0, -1):
        t = i / r
        c = tuple(int(SUN_EDGE[j] + (SUN_CORE[j] - SUN_EDGE[j]) * t) for j in range(3))
        d.ellipse([cx - i, cy - i, cx + i, cy + i], fill=c + (255,))
    # horizontal slits, wider toward the bottom
    for k, gap in enumerate([6, 9, 13, 18, 24]):
        y = cy + int(r * 0.15) + k * int(r * 0.18)
        d.rectangle([cx - r, y, cx + r, y + gap], fill=(0, 0, 0, 0))
        d.rectangle([cx - r, y, cx + r, y + gap], fill=(16, 6, 42, 255))
    layer = layer.filter(ImageFilter.GaussianBlur(1))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return img


def grid_floor(img, horizon):
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(-12, 13):
        x0 = W // 2 + i * 46
        d.line([W // 2 + i * 8, horizon, x0, H], fill=(255, 90, 200, 110), width=2)
    y = horizon
    step = 26
    while y < H:
        d.line([0, y, W, y], fill=(120, 240, 255, 90), width=2)
        step = int(step * 1.28)
        y += step
    return img


def sigil(img, cx, cy, r, glow=(120, 240, 255)):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for rr, wdt in [(r, 6), (int(r * 0.78), 3), (int(r * 0.45), 4)]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=glow + (230,), width=wdt)
    for k in range(12):
        a = 2 * math.pi * k / 12
        x1 = cx + int(math.cos(a) * r * 0.78)
        y1 = cy + int(math.sin(a) * r * 0.78)
        x2 = cx + int(math.cos(a) * r)
        y2 = cy + int(math.sin(a) * r)
        d.line([x1, y1, x2, y2], fill=glow + (230,), width=4)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.5
        x = cx + int(math.cos(a) * r * 0.45)
        y = cy + int(math.sin(a) * r * 0.45)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=glow + (255,))
    glow_layer = layer.filter(ImageFilter.GaussianBlur(14))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow_layer).convert("RGB"), (0, 0))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return img


def traveller(img, cx, base_y, scale=1.0, rim=(140, 230, 255)):
    """A hooded traveller silhouette, dark cloak with a cyan rim light."""
    s = scale
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # cloak: wide triangle-ish body
    d.polygon(
        [
            (cx - 26 * s, base_y - 300 * s),
            (cx + 26 * s, base_y - 300 * s),
            (cx + 95 * s, base_y),
            (cx - 95 * s, base_y),
        ],
        fill=(10, 8, 24, 255),
    )
    # hood
    d.ellipse(
        [cx - 52 * s, base_y - 400 * s, cx + 52 * s, base_y - 296 * s],
        fill=(10, 8, 24, 255),
    )
    # face shadow with two faint glowing eyes
    d.ellipse(
        [cx - 30 * s, base_y - 372 * s, cx + 30 * s, base_y - 316 * s],
        fill=(4, 2, 12, 255),
    )
    for dx in (-12, 12):
        d.ellipse(
            [cx + dx * s - 4, base_y - 352 * s, cx + dx * s + 4, base_y - 344 * s],
            fill=(180, 240, 255, 255),
        )
    # rim light on the cloak's left edge
    d.line(
        [cx - 26 * s, base_y - 300 * s, cx - 95 * s, base_y],
        fill=rim + (255,),
        width=5,
    )
    d.arc(
        [cx - 52 * s, base_y - 400 * s, cx + 52 * s, base_y - 296 * s],
        start=100,
        end=260,
        fill=rim + (255,),
        width=5,
    )
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return img


def chrome_pyramid(img, cx, base_y, size):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    apex = (cx, base_y - size)
    left = (cx - size * 0.75, base_y)
    right = (cx + size * 0.75, base_y)
    d.polygon([apex, left, (cx, base_y)], fill=(200, 215, 240, 255))
    d.polygon([apex, (cx, base_y), right], fill=(90, 100, 130, 255))
    d.polygon([apex, left, right], outline=(240, 250, 255, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return img


def chrome_ring(img, cx, cy, r):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - int(r * 0.32), cx + r, cy + int(r * 0.32)],
              outline=(220, 240, 255, 255), width=10)
    d.ellipse([cx - r, cy - int(r * 0.32), cx + r, cy + int(r * 0.32)],
              outline=(120, 200, 255, 160), width=22)
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return img


def scene_1(img):
    # Opening: nebula sky, synthwave sun, hooded traveller under a sigil.
    img = add_nebula(add_stars(vgrad(SKY_TOP, SKY_MID, SKY_LOW)))
    img = synthwave_sun(img, W // 2, 620, 300)
    img = grid_floor(img, 1180)
    img = sigil(img, W // 2, 620, 360)
    img = traveller(img, W // 2, 1560, scale=1.35)
    return img


def scene_2(img):
    # The traveller walks toward a glowing portal arch.
    img = add_nebula(add_stars(vgrad(SKY_TOP, SKY_MID, SKY_LOW)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([W // 2 - 260, 380, W // 2 + 260, 1420], outline=(255, 150, 220, 255), width=14)
    d.ellipse([W // 2 - 220, 430, W // 2 + 220, 1370], outline=(140, 230, 255, 220), width=6)
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              layer.filter(ImageFilter.GaussianBlur(6))).convert("RGB"), (0, 0))
    img = grid_floor(img, 1180)
    img = traveller(img, W // 2, 1500, scale=1.15)
    return img


def scene_3(img):
    # Chrome geometry floats above the nebula sea.
    img = add_nebula(add_stars(vgrad(SKY_TOP, SKY_MID, SKY_LOW)))
    img = chrome_pyramid(img, 300, 1150, 300)
    img = chrome_pyramid(img, 780, 1250, 380)
    img = chrome_ring(img, W // 2, 560, 300)
    img = sigil(img, W // 2, 560, 150, glow=(255, 170, 220))
    return img


def scene_4(img):
    # Sigil close-up: glowing runes over the nebula.
    img = add_nebula(add_stars(vgrad(SKY_TOP, SKY_MID, SKY_LOW)))
    img = sigil(img, W // 2, 880, 520)
    img = sigil(img, W // 2, 880, 300, glow=(255, 190, 120))
    return img


def scene_5(img):
    # Starfield warp: the traveller rides the light.
    img = add_nebula(add_stars(vgrad(SKY_TOP, SKY_MID, SKY_LOW)))
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(90):
        x = random.randint(0, W - 1)
        y = random.randint(0, H - 1)
        ln = random.randint(30, 160)
        d.line([x, y, x, y + ln], fill=(255, 255, 255, 170), width=2)
    img = synthwave_sun(img, W // 2, 500, 240)
    img = traveller(img, W // 2, 1600, scale=1.5)
    return img


def scene_6(img):
    # A chrome bridge over the nebula sea.
    img = add_nebula(add_stars(vgrad(SKY_TOP, SKY_MID, SKY_LOW)))
    img = grid_floor(img, 1000)
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(240, 1920), (480, 1000), (600, 1000), (840, 1920)],
              fill=(150, 170, 210, 255))
    d.polygon([(480, 1000), (600, 1000), (600, 1920), (480, 1920)],
              fill=(210, 225, 250, 255))
    img = traveller(img, W // 2, 1380, scale=1.0)
    img = chrome_ring(img, W // 2, 480, 220)
    return img


def scene_7(img):
    # Crystal obelisk, light beams, the traveller small before it.
    img = add_nebula(add_stars(vgrad(SKY_TOP, SKY_MID, SKY_LOW)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon([(W // 2 - 110, 1500), (W // 2 - 60, 420), (W // 2 + 60, 420),
               (W // 2 + 110, 1500)], fill=(170, 220, 255, 255))
    d.polygon([(W // 2 - 60, 420), (W // 2, 300), (W // 2 + 60, 420)],
              fill=(235, 245, 255, 255))
    for dx in (-260, 260):
        d.polygon([(W // 2 + dx, 420), (W // 2 + dx + 40, 420),
                   (W // 2 + dx + 300, 1500), (W // 2 + dx + 220, 1500)],
                  fill=(255, 150, 220, 90))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              layer.filter(ImageFilter.GaussianBlur(2))).convert("RGB"), (0, 0))
    img = grid_floor(img, 1500)
    img = traveller(img, W // 2, 1760, scale=0.9)
    return img


def scene_8(img):
    # Bookend: the traveller faces us under the same sky as the opening.
    img = add_nebula(add_stars(vgrad(SKY_TOP, SKY_MID, SKY_LOW)))
    img = synthwave_sun(img, W // 2, 620, 300)
    img = grid_floor(img, 1180)
    img = sigil(img, W // 2, 620, 360, glow=(255, 190, 120))
    img = traveller(img, W // 2, 1560, scale=1.5)
    return img


BUILDERS = [scene_1, scene_2, scene_3, scene_4, scene_5, scene_6, scene_7, scene_8]


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    os.makedirs(SCENE_DIR, exist_ok=True)
    paths = []
    for i, build in enumerate(BUILDERS):
        img = build(Image.new("RGB", (W, H)))
        p = os.path.join(SCENE_DIR, f"scene-{i}.png")
        img.save(p)
        paths.append(p)
        print("scene", i, "->", p)

    # One 5 s zoompan segment per scene, then concat.
    seg_paths = []
    for i, p in enumerate(paths):
        seg = os.path.join(SCENE_DIR, f"seg-{i}.mp4")
        run([
            "ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", p,
            "-vf", f"zoompan=z='min(zoom+0.0006,1.10)':d={int(SHOT * FPS)}:s={W}x{H}:fps={FPS}",
            "-t", str(SHOT), "-c:v", "libx264", "-pix_fmt", "yuv420p", seg,
        ])
        seg_paths.append(seg)
    concat = os.path.join(SCENE_DIR, "concat.txt")
    with open(concat, "w") as f:
        for s in seg_paths:
            f.write(f"file '{s}'\n")
    tmp = os.path.join(SCENE_DIR, "video-noaudio.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
         "-i", concat, "-c", "copy", tmp])

    # Synth pad: layered sines with a slow swell, plus a soft chime.
    pad = (
        "aevalsrc='0.10*sin(2*PI*110*t)*(0.65+0.35*sin(2*PI*0.05*t))"
        " + 0.08*sin(2*PI*164.81*t)*(0.65+0.35*sin(2*PI*0.07*t+1))"
        " + 0.07*sin(2*PI*220*t)*(0.65+0.35*sin(2*PI*0.06*t+2))"
        " + 0.05*sin(2*PI*277.18*t)*(0.65+0.35*sin(2*PI*0.09*t+3))'"
        ":s=44100:d=40"
    )
    audio = os.path.join(SCENE_DIR, "pad.aac")
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", pad,
         "-af", "lowpass=f=1200,afade=t=in:st=0:d=2,afade=t=out:st=38:d=2",
         "-c:a", "aac", "-b:a", "128k", audio])

    video = os.path.join(HERE, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", audio,
         "-vf", "fade=t=in:st=0:d=0.5,fade=t=out:st=39.5:d=0.5",
         "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-shortest", video])
    print("video ->", video, os.path.getsize(video), "bytes")

    # keyframes.jpg with the kit's exact commands.
    dur = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", video],
        capture_output=True, text=True, check=True).stdout.strip()
    print("duration:", dur)
    for i in range(8):
        t = (i + 0.5) * float(dur) / 8
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video,
             "-frames:v", "1",
             "-vf", "scale=248:441:force_original_aspect_ratio=decrease,"
                    "pad=248:441:(ow-iw)/2:(oh-ih)/2:black",
             os.path.join(HERE, f"still-{i}.png")])
    run(["ffmpeg", "-v", "error", "-y", "-i",
         os.path.join(HERE, "still-%d.png"),
         "-vf", "tile=4x2:padding=4:color=black",
         "-frames:v", "1", "-q:v", "3",
         os.path.join(HERE, "keyframes.jpg")])
    kf = os.path.join(HERE, "keyframes.jpg")
    print("keyframes ->", kf, os.path.getsize(kf), "bytes")
    print("DONE")


if __name__ == "__main__":
    main()
