"""Cartões de foto/vídeo que "clicam" na tela por ~1 s enquanto ele fala (não ocupam a tela inteira) -> RGBA cru em stdout.

Uso: python3 -I scripts/ferndoc/cards.py cards.json DURACAO | ffmpeg -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - ...

cards.json = [{"t": 3.0, "dur": 1.0, "img": "foto.png", "w": 560, "yc": 980},
              {"t": 5.0, "dur": 3.0, "img": "sem_fundo.png", "recorte": true, "w": 960, "yc": 1100},  # PNG transparente
              # "xc": centro horizontal do cartão (padrão 540, centro da tela) — p/ pôr vários lado a lado
              {"t": 24.9, "dur": 1.5, "video": "clip.mp4", "crop": [x, y, w, h], "w": 560, "yc": 980}]
Entrada: pop (escala 0,7 -> 1 com leve passada, 0,16 s); saída: encolhe e some (0,12 s). Cantos arredondados + sombra suave.
O som de clique é colocado no montar/ffmpeg no mesmo "t" (public/sfx/ferndoc/clique/).
"""
import json
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W_, H_, FPS = 1080, 1920, 30
cards = json.load(open(sys.argv[1]))
DUR = float(sys.argv[2])
IN, OUT, RAD = 0.16, 0.12, 28


def arredonda(im):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], RAD, fill=255)
    im = im.convert("RGBA"); im.putalpha(m)
    pad = 40
    sh = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    a = Image.new("L", sh.size, 0); a.paste(m.point(lambda v: int(v * .45)), (pad, pad + 8))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(16)))
    sh.alpha_composite(im, (pad, pad))
    return sh


def frames_video(c):
    x, y, w, h = c["crop"]
    tw = c["w"]; th = round(h * tw / w)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", c["video"], "-vf",
                          f"crop={w}:{h}:{x}:{y},scale={tw}:{th},fps={FPS}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, th, tw, 3)
    return [arredonda(Image.fromarray(f)) for f in fr]


prep = []
for c in cards:
    if "img" in c and c.get("recorte"):
        # PNG sem fundo (recorte): mantém a transparência, só uma sombra suave seguindo a silhueta
        im = Image.open(c["img"]).convert("RGBA")
        im = im.resize((c["w"], round(im.height * c["w"] / im.width)), Image.LANCZOS)
        pad = 40
        sh = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
        a = Image.new("L", sh.size, 0); a.paste(im.getchannel("A").point(lambda v: int(v * .4)), (pad, pad + 8))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(14)))
        sh.alpha_composite(im, (pad, pad))
        prep.append([sh])
    elif "img" in c:
        im = Image.open(c["img"]).convert("RGB")
        im = im.resize((c["w"], round(im.height * c["w"] / im.width)), Image.LANCZOS)
        prep.append([arredonda(im)])
    else:
        prep.append(frames_video(c))


def ease(p, s=1.6):
    p -= 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


vazio = bytes(W_ * H_ * 4)
out = sys.stdout.buffer
for fi in range(int(round(DUR * FPS))):
    t = fi / FPS
    fr = None
    for c, P in zip(cards, prep):
        dt = t - c["t"]
        if 0 <= dt < c["dur"]:
            k = min(len(P) - 1, int(dt * FPS))
            im = P[k]
            if dt < IN:
                sc, al = .7 + .3 * ease(dt / IN), min(1, dt / IN * 2)
            elif dt > c["dur"] - OUT:
                q = (c["dur"] - dt) / OUT
                sc, al = .85 + .15 * q, q
            else:
                sc, al = 1, 1
            if sc != 1:
                im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
            if al < 1:
                im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
            if fr is None:
                fr = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
            fr.alpha_composite(im, (c.get("xc", W_ // 2) - im.width // 2, c.get("yc", 980) - im.height // 2))
    out.write(fr.tobytes() if fr else vazio)
