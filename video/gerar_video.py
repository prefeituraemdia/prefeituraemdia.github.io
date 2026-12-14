import subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

UP = "/root/.claude/uploads/dd31ff31-6e58-5fc5-860f-b16ced497fbe/"
OUT = sys.argv[1]
W, H, FPS, DUR = 1080, 1920, 30, 30
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(s, bold=True): return ImageFont.truetype(B if bold else R, s)
RED = (225, 22, 45); YEL = (255, 230, 0); WHITE = (255, 255, 255)

cover = Image.open(UP + "65df3d4b-image.jpg").convert("RGB")
sat = Image.open(UP + "00b5367d-image.jpg").convert("RGB")
houses = cover.crop((0, 292, 1080, 780))          # foto das casas
inset = cover.crop((655, 58, 1014, 289))          # mapa do projeto (lotes amarelos)
logo = cover.crop((75, 1262, 252, 1334))          # logo RN
satmap = sat.crop((0, 360, 1440, 2480))           # mapa sem a interface
PIN = (760, 1513 - 360)                           # alfinete no recorte

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def kenburns(img, t, z0, z1, cx=0.5, cy=0.5, cx1=None, cy1=None):
    """preenche 1080x1920 com zoom de z0 a z1 e foco (cx,cy)->(cx1,cy1)"""
    cx1 = cx if cx1 is None else cx1; cy1 = cy if cy1 is None else cy1
    e = ease(t); z = z0 + (z1 - z0) * e
    fx = cx + (cx1 - cx) * e; fy = cy + (cy1 - cy) * e
    iw, ih = img.size
    base = max(W / iw, H / ih) * z
    cw, ch = W / base, H / base
    x0 = min(max(fx * iw - cw / 2, 0), iw - cw); y0 = min(max(fy * ih - ch / 2, 0), ih - ch)
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))

def dark(img, k): return ImageEnhance.Brightness(img).enhance(k)

def grad(img, top=0, bottom=900):
    ov = Image.new("L", (W, H), 0); d = ImageDraw.Draw(ov)
    for y in range(H):
        a = 0
        if y > H - bottom: a = int(235 * (y - (H - bottom)) / bottom)
        if y < top: a = max(a, int(200 * (top - y) / top))
        d.line([(0, y), (W, y)], fill=a)
    black = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(black, img, ov)

GRAD_CACHE = {}
def gradc(img, top, bottom):
    key = (top, bottom)
    if key not in GRAD_CACHE:
        ov = Image.new("L", (W, H), 0); d = ImageDraw.Draw(ov)
        for y in range(H):
            a = 0
            if y > H - bottom: a = int(235 * (y - (H - bottom)) / bottom)
            if y < top: a = max(a, int(210 * (top - y) / top))
            d.line([(0, y), (W, y)], fill=a)
        GRAD_CACHE[key] = ov
    return Image.composite(Image.new("RGB", (W, H)), img, GRAD_CACHE[key])

def text(d, xy, s, size, fill=WHITE, bold=True, anchor="la", a=1.0, stroke=0):
    if a <= 0: return
    f = F(size, bold)
    col = tuple(fill) + (int(255 * min(1, a)),)
    d.text(xy, s, font=f, fill=col, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, int(255 * a)))

def appear(t, start, dur=0.35): return ease((t - start) / dur)

def tag(d, x, y, s, size=40, bg=RED, fg=WHITE, a=1.0):
    if a <= 0: return
    f = F(size); bb = d.textbbox((0, 0), s, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle([x, y, x + w + 36, y + h + 30], fill=bg + (int(255 * a),))
    d.text((x + 18, y + 15 - bb[1]), s, font=f, fill=fg + (int(255 * a),))

def overlay_layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def brand(frame, a=1.0):
    lg = logo.resize((logo.width * 2, logo.height * 2), Image.LANCZOS)
    if a < 1:
        m = Image.new("L", lg.size, int(255 * a)); frame.paste(lg, (W - lg.width - 50, 40), m)
    else: frame.paste(lg, (W - lg.width - 50, 40))

def progress(d, t):
    d.rectangle([0, 0, int(W * t / DUR), 10], fill=RED + (255,))

def scene(t):
    # ---------- CENA 1 (0-5s): gancho ----------
    if t < 5:
        lt = t / 5
        bg = gradc(kenburns(houses, lt, 1.0, 1.25, 0.55, 0.5, 0.65, 0.5), 300, 1050)
        o = overlay_layer(); d = ImageDraw.Draw(o)
        tag(d, 60, 110, "RURÓPOLIS (PA)", 42, a=appear(t, 0.1))
        text(d, (60, 210), "Imagem ilustrativa do anúncio de 2024", 34, bold=False, a=appear(t, 0.3))
        text(d, (60, 1080), "Prometeram", 70, a=appear(t, 0.4))
        n = int(50 * ease((t - 0.8) / 1.6))
        if t > 0.8: text(d, (50, 1150), f"{n} CASAS", 190, fill=YEL, a=1)
        text(d, (60, 1400), "populares para a cidade.", 64, a=appear(t, 2.6))
        text(d, (60, 1490), "O que aconteceu?", 64, fill=YEL, a=appear(t, 3.6))
        return bg, o
    # ---------- CENA 2 (5-10s): rescisão ----------
    if t < 10:
        lt = (t - 5) / 5
        img = kenburns(houses, lt, 1.25, 1.4, 0.65, 0.5, 0.4, 0.5)
        img = ImageEnhance.Color(dark(img, 0.45)).enhance(0.15)
        bg = gradc(img, 0, 700)
        o = overlay_layer(); d = ImageDraw.Draw(o)
        text(d, (60, 520), "O contrato das", 72, a=appear(t, 5.1))
        text(d, (60, 610), "50 casas foi", 72, a=appear(t, 5.3))
        # carimbo
        s = appear(t, 6.0, 0.25)
        if s > 0:
            st = Image.new("RGBA", (980, 260), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rectangle([6, 6, 974, 254], outline=RED + (255,), width=14)
            sd.text((490, 130), "RESCINDIDO", font=F(118), fill=RED + (255,), anchor="mm")
            sc = 1.6 - 0.6 * s
            st = st.resize((int(980 * sc), int(260 * sc)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
            if s < 1:
                al = st.split()[3].point(lambda v: int(v * s)); st.putalpha(al)
            o.alpha_composite(st, (W // 2 - st.width // 2, 880 - st.height // 2))
        text(d, (60, 1150), "A obra foi cancelada", 60, a=appear(t, 7.3))
        text(d, (60, 1230), "antes de sair do papel.", 60, fill=YEL, a=appear(t, 7.8))
        return bg, o
    # ---------- CENA 3 (10-16s): onde seria ----------
    if t < 16:
        lt = (t - 10) / 6
        px, py = PIN[0] / satmap.width, PIN[1] / satmap.height
        bg = gradc(kenburns(satmap, lt, 1.0, 1.9, 0.5, 0.5, px, py - 0.04), 380, 1000)
        o = overlay_layer(); d = ImageDraw.Draw(o)
        tag(d, 60, 110, "ONDE SERIAM AS CASAS", 42, a=appear(t, 10.1))
        text(d, (60, 215), "-4.079992, -54.912855", 40, fill=YEL, a=appear(t, 10.4))
        # pulso no alfinete (posição na tela aproximada pelo mesmo cálculo do ken burns)
        e = ease(lt); z = 1.0 + 0.9 * e
        iw, ih = satmap.size; base = max(W / iw, H / ih) * z; cw, ch = W / base, H / base
        fx = 0.5 + (px - 0.5) * e; fy = 0.5 + (py - 0.04 - 0.5) * e
        x0 = min(max(fx * iw - cw / 2, 0), iw - cw); y0 = min(max(fy * ih - ch / 2, 0), ih - ch)
        sx, sy = (PIN[0] - x0) * base, (PIN[1] - y0) * base
        for k in range(2):
            ph = ((t * 1.2) + k * 0.5) % 1
            r = 30 + 140 * ph
            d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=YEL + (int(255 * (1 - ph)),), width=8)
        d.rectangle([30, 1410, 1050, 1640], fill=(0, 0, 0, int(200 * appear(t, 10.9))))
        text(d, (60, 1450), "Este é o terreno indicado", 62, a=appear(t, 11.0))
        text(d, (60, 1530), "para o conjunto habitacional.", 62, a=appear(t, 11.4))
        text(d, (60, 1700), "Imagem: Google Maps", 30, bold=False, a=appear(t, 10.5))
        return bg, o
    # ---------- CENA 4 (16-23s): projeto x satélite ----------
    if t < 23:
        lt = (t - 16) / 7
        bg = Image.new("RGB", (W, H), (10, 12, 16))
        o = overlay_layer(); d = ImageDraw.Draw(o)
        text(d, (60, 110), "PROJETO", 56, fill=YEL, a=appear(t, 16.1))
        a1 = appear(t, 16.2, 0.4)
        p = inset.resize((960, int(960 * inset.height / inset.width)), Image.LANCZOS)  # ~618 alto
        p = p.convert("RGBA"); p.putalpha(int(255 * a1))
        o.alpha_composite(p, (60, 190))
        text(d, (60, 830), "lotes previstos (em amarelo)", 34, bold=False, a=a1)
        text(d, (60, 930), "NO LOCAL", 56, fill=RED, a=appear(t, 17.6))
        a2 = appear(t, 17.7, 0.4)
        px, py = PIN[0], PIN[1]
        cw = 1000; chh = int(cw * 640 / 960)
        z = 1 + 0.15 * ease((t - 17.7) / 5)
        cw2, ch2 = cw / z, chh / z
        crop = satmap.crop((px - cw2 / 2, py - ch2 * 0.78, px + cw2 / 2, py + ch2 * 0.22)).resize((960, 640), Image.LANCZOS)
        crop = crop.convert("RGBA"); crop.putalpha(int(255 * a2))
        o.alpha_composite(crop, (60, 1010))
        text(d, (60, 1690), "Imagem de satélite: terreno sem", 44, a=appear(t, 18.6))
        text(d, (60, 1750), "nenhuma casa construída.", 44, fill=YEL, a=appear(t, 19.0))
        return bg, o
    # ---------- CENA 5 (23-27s): placar ----------
    if t < 27:
        lt = (t - 23) / 4
        img = ImageEnhance.Color(dark(kenburns(houses, lt, 1.1, 1.2, 0.3, 0.5), 0.3)).enhance(0.1)
        bg = img
        o = overlay_layer(); d = ImageDraw.Draw(o)
        text(d, (W // 2, 560), "CASAS PROMETIDAS", 58, anchor="mm", a=appear(t, 23.1))
        text(d, (W // 2, 720), "50", 230, fill=WHITE, anchor="mm", a=appear(t, 23.2))
        text(d, (W // 2, 1000), "CASAS ENTREGUES", 58, anchor="mm", a=appear(t, 24.0))
        text(d, (W // 2, 1170), "0", 260, fill=RED, anchor="mm", a=appear(t, 24.4, 0.2))
        text(d, (W // 2, 1440), "Nenhuma saiu do papel.", 64, fill=YEL, anchor="mm", a=appear(t, 25.4))
        return bg, o
    # ---------- CENA 6 (27-30s): CTA ----------
    bg = Image.new("RGB", (W, H), (0, 0, 0))
    o = overlay_layer(); d = ImageDraw.Draw(o)
    d.rectangle([60, 700, 74, 1110], fill=RED + (int(255 * appear(t, 27.0)),))
    text(d, (110, 690), "50 CASAS", 130, a=appear(t, 27.0))
    text(d, (110, 850), "NO PAPEL", 110, a=appear(t, 27.2))
    text(d, (110, 1000), "Leia a matéria completa", 54, fill=YEL, a=appear(t, 27.6))
    text(d, (W // 2, 1400), "Siga e compartilhe", 50, anchor="mm", a=appear(t, 28.0))
    return bg, o

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
    "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
cuts = [5, 10, 16, 23, 27]
for i in range(FPS * DUR):
    t = i / FPS
    bg, o = scene(t)
    fr = bg.convert("RGBA"); fr.alpha_composite(o)
    d = ImageDraw.Draw(fr); progress(d, t)
    fr = fr.convert("RGB")
    if t >= 1: brand(fr, 1.0)
    # flash branco curto nos cortes
    for c in cuts:
        if 0 <= t - c < 0.12:
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 0.5 * (1 - (t - c) / 0.12))
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
print("ok")
