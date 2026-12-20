"""Legenda pequena do ferndoc (TikTok Sans Regular = "Classic" normal), sempre em UMA linha, abaixo do meio da tela.

Uso: python3 -I scripts/ferndoc/legenda.py palavras.json DURACAO [tamanho=42] [y_centro=1230] [correcoes.json] \
        | ffmpeg -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - ...

palavras.json = [{"w": "texto", "s": inicio, "e": fim}, ...] com tempos do vídeo FINAL (whisper com word_timestamps).
correcoes.json (opcional) = {"palavra errada": "certa", ...} aplicado palavra a palavra (ignora maiúsculas e pontuação).
Quebra a linha quando: passaria da largura máxima, pausa > 0,4 s, ou a palavra anterior termina em . ? !
Cada linha aparece no início da 1ª palavra e some no fim da última (+0,25 s, sem encostar na próxima).
Estilo (05/12): branca, sombra suave, sem caixa; sem ponto final nem vírgula no fim da linha.
Opcional (20/12, bolsas): LEG_YS=ys.json  -> lista com o y_centro de cada linha (mesma ordem de legenda_linhas.json),
                                             ex.: legenda centralizada que desce quando o rosto está no meio.
                          LEG_ROT=rot.json -> rótulos [{"t0","t1","txt","y","size"}] (TikTok Sans SemiBold), por cima.
"""
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
W_, H_, FPS, SS = 1080, 1920, 30, 2
pal = json.load(open(sys.argv[1]))
DUR = float(sys.argv[2])
SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 42
YC = int(sys.argv[4]) if len(sys.argv) > 4 else 1230
COR = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}
FONT = ImageFont.truetype(f"{ROOT}/fonts/TikTokSans-Regular.ttf", SIZE)
MAXW = 700


def limpa(w):
    k = re.sub(r"[^\wÀ-ÿ-]", "", w).lower()
    if k in COR:
        pre = re.match(r"^\W*", w).group(0); pos = re.search(r"\W*$", w).group(0)
        return pre + COR[k] + pos
    return w


ws = [dict(p, w=limpa(p["w"])) for p in pal if p["w"].strip()]
MAXP = 6   # no máximo 6 palavras por linha: legenda curta, lida de relance


def frases(ws):
    """Frase = até fim de segmento do whisper ("fim"), ponto, ? ou ! ou pausa > 0,4 s."""
    out, cur = [], []
    for p in ws:
        if cur and p["s"] - cur[-1]["e"] > 0.4:
            out.append(cur); cur = []
        cur.append(p)
        if p.get("fim") or re.search(r"[.?!]$", p["w"]):
            out.append(cur); cur = []
    return out + ([cur] if cur else [])


def parte(F):
    """Divide a frase em linhas equilibradas que cabem em uma linha, preferindo quebrar depois de vírgula."""
    caber = lambda L: FONT.getlength(" ".join(x["w"] for x in L)) <= MAXW and len(L) <= MAXP
    if caber(F):
        return [F]
    n = max(2, -(-len(F) // MAXP))
    while True:
        alvo = len(F) / n
        cortes, ini = [], 0
        for k in range(1, n):
            ideal = round(alvo * k)
            cand = [j for j in range(max(ini + 1, ideal - 2), min(len(F), ideal + 3)) if F[j - 1]["w"].endswith(",")]
            j = min(cand, key=lambda j: abs(j - ideal)) if cand else ideal
            cortes.append(j); ini = j
        Ls = [F[a:b] for a, b in zip([0] + cortes, cortes + [len(F)])]
        if all(L and caber(L) for L in Ls):
            return Ls
        n += 1
        if n > len(F):   # não achou divisão equilibrada (cortes repetidos): uma palavra por bloco, sem travar
            out, cur = [], []
            for p in F:
                if cur and not caber(cur + [p]):
                    out.append(cur); cur = []
                cur.append(p)
            return out + ([cur] if cur else [])


linhas = [L for F in frases(ws) for L in parte(F)]

itens = []
for k, L in enumerate(linhas):
    t0 = L[0]["s"]
    t1 = L[-1]["e"] + 0.25
    if k + 1 < len(linhas):
        t1 = min(t1, linhas[k + 1][0]["s"] - 0.02)
    txt = " ".join(x["w"] for x in L)
    txt = re.sub(r"[.,;:]+$", "", txt)
    itens.append((t0, t1, txt))
json.dump(itens, open("raw/ferndoc/legenda_linhas.json", "w"), ensure_ascii=False, indent=0)


YS = json.load(open(os.environ["LEG_YS"])) if os.environ.get("LEG_YS") else None
ROT = json.load(open(os.environ["LEG_ROT"])) if os.environ.get("LEG_ROT") else []


def render(txt, yc=None, size=None, fonte=None):
    size = size or SIZE; yc = yc or YC
    f2 = ImageFont.truetype(fonte or FONT.path, size * SS)
    a, d = f2.getmetrics(); pad = 16 * SS
    im = Image.new("RGBA", (int(f2.getlength(txt)) + pad * 2, a + d + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad, pad), txt, font=f2, fill=(255, 255, 255, 255))
    sh = Image.merge("RGBA", [Image.new("L", im.size, 0)] * 3 + [im.getchannel("A").point(lambda v: int(v * .7))])
    sh = sh.filter(ImageFilter.GaussianBlur(4 * SS))
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.alpha_composite(sh, (0, 2 * SS)); o.alpha_composite(im)
    o = o.resize((o.width // SS, o.height // SS), Image.LANCZOS)
    fr = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    fr.alpha_composite(o, ((W_ - o.width) // 2, yc - o.height // 2))
    return fr


vazio = bytes(W_ * H_ * 4)
SEMI = f"{ROOT}/fonts/TikTokSans-SemiBold.ttf"
cache, out = {}, sys.stdout.buffer
for fi in range(int(round(DUR * FPS))):
    t = fi / FPS
    k = next((k for k, (a, b, x) in enumerate(itens) if a <= t < b), None)
    rs = [r for r in ROT if r["t0"] <= t < r["t1"]]
    chave = (k, tuple(r["txt"] for r in rs))
    if k is None and not rs:
        out.write(vazio); continue
    if chave not in cache:
        cache.clear()
        fr = render(itens[k][2], YS[k] if YS else None) if k is not None else Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
        for r in rs:
            fr.alpha_composite(render(r["txt"], r["y"], r.get("size", 64), SEMI))
        cache[chave] = fr.tobytes()
    out.write(cache[chave])
