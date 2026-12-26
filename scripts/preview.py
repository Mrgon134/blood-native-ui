# Renders docs/preview.png: the gallery in light and dark, drawn with the
# exact colors, sizes, paddings and radii from ui/*.blood. Not a screenshot:
# a faithful mock for reviewing color harmony.
import re, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
SRC = open(f"{ROOT}/ui/theme.blood").read()

def theme(fn):
    body = SRC[SRC.index(f"pub fn {fn}() -> Theme"):]
    body = body[:body.index("\n}")]
    out = {m.group(1): "#" + m.group(2) for m in re.finditer(r"(\w+): native\.rgb\(0x([0-9A-Fa-f]{6})\)", body)}
    # Translucent tokens: native.rgb(0xRRGGBB).fade(a) -> (r, g, b, alpha)
    for m in re.finditer(r"(\w+): native\.rgb\(0x([0-9A-Fa-f]{6})\)\.fade\(([0-9.]+)\)", body):
        h = m.group(2)
        out[m.group(1)] = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), float(m.group(3)))
    return out

FONT = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"
S = 3  # px per point
W = {"Regular": 400, "Medium": 500, "Semibold": 600, "Bold": 700}
_fonts = {}
def font(size, weight="Regular"):
    k = (size, weight)
    if k not in _fonts:
        f = ImageFont.truetype(FONT, int(round(size * S)))
        try:
            f.set_variation_by_axes([14, W[weight]])
        except Exception:
            pass
        _fonts[k] = f
    return _fonts[k]

def px(v): return v * S

class C:
    def __init__(self, img, t):
        self.d = ImageDraw.Draw(img); self.img = img; self.t = t
    def rrect(self, x, y, w, h, r, fill=None, outline=None, width=1.0):
        r = min(r, h / 2, w / 2)
        self.d.rounded_rectangle([px(x), px(y), px(x + w), px(y + h)], radius=px(r), fill=fill, outline=outline, width=max(1, int(px(width))))
    def rect(self, x, y, w, h, fill):
        self.d.rectangle([px(x), px(y), px(x + w), px(y + h)], fill=fill)
    def text(self, x, y, s, size, color, weight="Regular", anchor="la", spacing=0):
        self.d.text((px(x), px(y)), s, font=font(size, weight), fill=color, anchor=anchor)
    def tw(self, s, size, weight="Regular"):
        return self.d.textlength(s, font=font(size, weight)) / S
    def shadow(self, x, y, w, h, r):
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle([px(x), px(y + 1), px(x + w), px(y + h + 1)], radius=px(r), fill=(28, 27, 26, 26))
        layer = layer.filter(ImageFilter.GaussianBlur(px(1)))
        self.img.paste(layer, (0, 0), layer)
        self.d = ImageDraw.Draw(self.img)

def rgb_of(c):
    if isinstance(c, tuple):
        return c[:3]
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

def over(fg, bg):
    """Composite a translucent color (r, g, b, a) over an RGB pixel."""
    a = fg[3]
    return tuple(int(round(f * a + b * (1 - a))) for f, b in zip(fg[:3], bg))

def hex_rgb(c):
    return "#%02X%02X%02X" % tuple(c)

def vgrad(w, h, a, b, angle=135.0):
    """Linear gradient like Style background -> gradient_to at gradient_angle."""
    import math
    a = rgb_of(a); b = rgb_of(b)
    img = Image.new("RGB", (w, h))
    p = img.load()
    th = math.radians(angle)
    dx, dy = math.sin(th), -math.cos(th)
    corners = [(0, 0), (w, 0), (0, h), (w, h)]
    proj = [x * dx + y * dy for x, y in corners]
    lo, hi = min(proj), max(proj)
    for y in range(h):
        for x in range(w):
            k = ((x * dx + y * dy) - lo) / (hi - lo)
            p[x, y] = tuple(int(round(u + (v - u) * k)) for u, v in zip(a, b))
    return img

def soft_shadow(img, x, y, w, h, r, dy, blur, color):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([px(x), px(y + dy), px(x + w), px(y + h + dy)], radius=px(r), fill=color[:3] + (int(round(color[3] * 255)),))
    layer = layer.filter(ImageFilter.GaussianBlur(px(blur) / 2))
    img.alpha_composite(layer)

def glass_surface(c, x, y, w, h, r, fill, border, shadow, pill=False):
    img = c.img
    soft_shadow(img, x, y, w, h, r, 8 if not pill else 4, 22 if not pill else 12, shadow)
    # Translucent fill: composite over whatever is already painted.
    box = [int(px(x)), int(px(y)), int(px(x + w)), int(px(y + h))]
    region = img.crop(box).convert("RGB")
    tint = Image.new("RGB", region.size, fill[:3])
    region = Image.blend(region, tint, fill[3])
    mask = Image.new("L", region.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, region.size[0] - 1, region.size[1] - 1], radius=px(r), fill=255)
    img.paste(region, box[:2], mask)
    c.d = ImageDraw.Draw(img)
    # Specular rim.
    rim = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle([px(x) + 1, px(y) + 1, px(x + w) - 1, px(y + h) - 1], radius=px(r), outline=border[:3] + (int(round(border[3] * 255)),), width=max(1, int(px(1))))
    img.alpha_composite(rim)
    c.d = ImageDraw.Draw(img)

def sheen(c, x, y, w, inset, color):
    layer = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle([px(x + inset), px(y + 1), px(x + w - inset), px(y + 2)], radius=px(0.5), fill=color[:3] + (int(round(color[3] * 255)),))
    c.img.alpha_composite(layer)
    c.d = ImageDraw.Draw(c.img)

def glass_pill(c, x, y, label, sel):
    t = c.t
    w = c.tw(label, 13, "Semibold") + 32
    fill = t["glass_bg_strong"] if sel else t["glass_bg"]
    border = rgb_of(t["accent"]) + (1.0,) if sel else t["glass_border"]
    glass_surface(c, x, y, w, 36, 999, fill, border, t["glass_shadow"], pill=True)
    c.text(x + w / 2, y + 18, label, 13, t["accent"] if sel else t["text"], "Semibold", anchor="mm")
    return w

def glass_section(c, x, y, w):
    t = c.t
    pad = 16
    # card height: 20 + 40 + 12 + 36 + 20
    card_h = 20 + 40 + 12 + 36 + 20
    bar_h = 60
    stage_h = pad + card_h + 12 + bar_h + pad
    sw, sh = int(px(w)), int(px(stage_h))
    stage = vgrad(sw, sh, t["glass_glow_from"], t["glass_glow_to"], 135.0).convert("RGBA")
    mask = Image.new("L", stage.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=px(24), fill=255)
    c.img.paste(stage, (int(px(x)), int(px(y))), mask)
    c.d = ImageDraw.Draw(c.img)
    # glass card
    cx, cy, cw = x + pad, y + pad, w - 2 * pad
    glass_surface(c, cx, cy, cw, card_h, 20, t["glass_bg"], t["glass_border"], t["glass_shadow"])
    sheen(c, cx, cy, cw, 24, t["glass_highlight"])
    iy = cy + 20
    avatar(c, cx + 20, iy, 40, "AL", "accent")
    c.text(cx + 72, iy + 11, "Morning focus", 17, t["text"], "Semibold", anchor="lm")
    c.text(cx + 72, iy + 30, "Frosted glass over a soft glow", 13, t["text_secondary"], anchor="lm")
    bw = c.tw("Live", 12, "Semibold") + 16
    badge(c, cx + cw - 20 - bw, iy + 9, "Live", "success")
    py_ = iy + 40 + 12
    pxx = cx + 20
    pxx += glass_pill(c, pxx, py_, "Pin", False) + 8
    glass_pill(c, pxx, py_, "Follow", False)
    # glass bar
    bx, by, bw2 = cx, cy + card_h + 12, cw
    glass_surface(c, bx, by, bw2, bar_h, 30, t["glass_bg_strong"], t["glass_border"], t["glass_shadow"])
    sheen(c, bx, by, bw2, 30, t["glass_highlight"])
    c.text(bx + 20, by + 21, "Up next", 15, t["text"], "Semibold", anchor="lm")
    c.text(bx + 20, by + 40, "Design review · 14:00", 13, t["text_secondary"], anchor="lm")
    aw = c.tw("Pin", 15, "Semibold") + 40
    c.rrect(bx + bw2 - 8 - aw, by + 8, aw, 44, 999, fill=t["accent_solid"])
    c.text(bx + bw2 - 8 - aw / 2, by + 30, "Pin", 15, t["on_accent"], "Semibold", anchor="mm")
    return stage_h

def tone(t, name):
    return t["neutral"] if name == "neutral" else t[name]
def tone_soft(t, name):
    return t["neutral_soft"] if name == "neutral" else t[name + "_soft"]
def tone_solid(t, name):
    if name == "accent":
        return t["accent_solid"]
    if name == "danger":
        return t["danger_solid"]
    return tone(t, name)

def badge(c, x, y, label, tn):
    t = c.t
    w = c.tw(label, 12, "Semibold") + 16
    c.rrect(x, y, w, 22, 999, fill=tone_soft(t, tn))
    c.text(x + 8, y + 11, label, 12, tone(t, tn), "Semibold", anchor="lm")
    return w

def button(c, x, y, w, label, kind, size="Medium", disabled=False):
    t = c.t
    h = {"Small": 36, "Medium": 46, "Large": 52}[size]
    fs = {"Small": 15, "Medium": 16, "Large": 17}[size]
    if disabled:
        bg, fg, bd = t["sunken"], t["text_muted"], None
    elif kind == "primary":
        bg, fg, bd = t["accent_solid"], t["on_accent"], None
    elif kind == "secondary":
        bg, fg, bd = t["surface"], t["text"], t["border_strong"]
    elif kind == "ghost":
        bg, fg, bd = None, t["accent"], None
    else:
        bg, fg, bd = t["danger_solid"], t["on_danger"], None
    if bg or bd:
        c.rrect(x, y, w, h, 12, fill=bg, outline=bd, width=1)
    c.text(x + w / 2, y + h / 2, label, fs, fg, "Semibold", anchor="mm")
    return h

def segmented(c, x, y, w, labels, sel):
    t = c.t
    c.rrect(x, y, w, 38, 11, fill=t["sunken"])
    n = len(labels)
    sw = (w - 6 - 2 * (n - 1)) / n
    for i, l in enumerate(labels):
        sx = x + 3 + i * (sw + 2)
        if i == sel:
            if not t["dark"]:
                c.shadow(sx, y + 3, sw, 32, 8)
            c.rrect(sx, y + 3, sw, 32, 8, fill=t["surface"])
        c.text(sx + sw / 2, y + 19, l, 13, t["text"] if i == sel else t["text_secondary"], "Semibold" if i == sel else "Medium", anchor="mm")
    return 38

def stepper(c, x, y, value):
    t = c.t
    w = 2 + 40 + 40 + 40 + 2
    c.rrect(x, y, w, 36, 10, fill=t["sunken"])
    c.rrect(x + 2, y + 2, 40, 32, 8, fill=t["surface"])
    c.rrect(x + 82, y + 2, 40, 32, 8, fill=t["surface"])
    c.text(x + 22, y + 18, "−", 18, t["text"], "Medium", anchor="mm")
    c.text(x + 102, y + 18, "+", 18, t["text"], "Medium", anchor="mm")
    c.text(x + 62, y + 18, str(value), 15, t["text"], "Semibold", anchor="mm")
    return w

def chip(c, x, y, label, sel):
    t = c.t
    w = c.tw(label, 13, "Medium") + 28
    c.rrect(x, y, w, 34, 999, fill=t["accent_solid"] if sel else t["surface"], outline=t["accent_solid"] if sel else t["border_strong"])
    c.text(x + w / 2, y + 17, label, 13, t["on_accent"] if sel else t["text"], "Medium", anchor="mm")
    return w

def card(c, x, y, w, h):
    t = c.t
    c.rrect(x, y, w, h, 16, fill=t["surface"], outline=t["border"])

def section(c, x, y, w, title, trailing=""):
    t = c.t
    c.text(x + 4, y + 9, title.upper(), 13, t["text_muted"], "Semibold", anchor="lm")
    if trailing:
        c.text(x + w - 4, y + 9, trailing, 13, t["text_muted"], anchor="rm")
    return 18

def banner(c, x, y, w, tn, title, msg, end):
    t = c.t
    h = 12 + 20 + (18 + 2 if msg else 0) + 12
    c.rrect(x, y, w, h, 12, fill=tone_soft(t, tn))
    c.rect(x, y + 10, 3, h - 20, tone(t, tn))
    c.text(x + 15, y + 12 + 10, title, 15, t["text"], "Semibold", anchor="lm")
    if msg:
        c.text(x + 15, y + 12 + 20 + 2 + 9, msg, 13, t["text_secondary"], anchor="lm")
    if end == "dismiss":
        c.text(x + w - 22, y + 6 + 16, "×", 20, t["text_secondary"], anchor="mm")
    return h

def field(c, x, y, w, label, value, placeholder, helper, error=False):
    t = c.t
    yy = y
    if label:
        c.text(x, yy + 9, label, 13, t["text_secondary"], "Medium", anchor="lm"); yy += 18 + 6
    c.rrect(x, yy, w, 46, 12, fill=t["surface"], outline=t["danger"] if error else t["border_strong"])
    if value:
        c.text(x + 14, yy + 23, value, 16, t["text"], anchor="lm")
    else:
        c.text(x + 14, yy + 23, placeholder, 16, t["text_muted"], anchor="lm")
    yy += 46
    if helper:
        yy += 6
        c.text(x, yy + 8, helper, 12, t["danger"] if error else t["text_muted"], anchor="lm"); yy += 16
    return yy - y

def avatar(c, x, y, size, letters, tn):
    t = c.t
    c.d.ellipse([px(x), px(y), px(x + size), px(y + size)], fill=tone_soft(t, tn))
    c.text(x + size / 2, y + size / 2, letters, size * 0.38, tone(t, tn), "Semibold", anchor="mm")

def progress(c, x, y, w, part, tn):
    t = c.t
    c.rrect(x, y, w, 6, 999, fill=t["sunken"])
    if part > 0:
        c.rrect(x, y, max(6, w * part), 6, 999, fill=tone_solid(t, tn))

def stat(c, x, y, w, label, value, delta, tn):
    t = c.t
    h = 16 + 18 + 8 + 34 + 8 + 22 + 16
    card(c, x, y, w, h)
    c.text(x + 16, y + 16 + 9, label, 13, t["text_secondary"], "Medium", anchor="lm")
    c.text(x + 16, y + 16 + 18 + 8 + 17, value, 28, t["text"], "Bold", anchor="lm")
    badge(c, x + 16, y + 16 + 18 + 8 + 34 + 8, delta, tn)
    return h

def row(c, x, y, w, title, subtitle, end, value="", tn="accent", last=False):
    t = c.t
    h = 12 + 21 + (2 + 18 if subtitle else 0) + 12
    c.rect(x + 1, y, w - 2, h, t["surface"])
    ty = y + 12
    if subtitle:
        c.text(x + 16, ty + 10.5, title, 16, t["text"], anchor="lm")
        c.text(x + 16, ty + 21 + 2 + 9, subtitle, 13, t["text_secondary"], anchor="lm")
    else:
        c.text(x + 16, y + h / 2, title, 16, t["text"], anchor="lm")
    rx = x + w - 16
    if "chevron" in end:
        c.text(rx, y + h / 2 - 1, "›", 22, t["text_muted"], anchor="rm"); rx -= 16
    if "value" in end:
        c.text(rx, y + h / 2, value, 16, t["text_secondary"], anchor="rm")
    if end == "badge":
        bw = c.tw(value, 12, "Semibold") + 16
        badge(c, rx - bw, y + h / 2 - 11, value, tn)
    if not last:
        c.rect(x + 16, y + h, w - 17, 1 / S * 1, t["border"])
    return h

def phone(t, dark_toggle_sel):
    t = dict(t); t["dark"] = dark_toggle_sel == 1
    PW, PH = 393, 2300
    img = Image.new("RGBA", (int(px(PW)), int(px(PH))), t["bg"])
    c = C(img, t)
    x, w = 16, PW - 32
    y = 59 + 16
    # header
    avatar(c, x, y + 1, 44, "BN", "accent")
    c.text(x + 56, y + 15, "Gallery", 28, t["text"], "Bold", anchor="lm")
    c.text(x + 56, y + 36, "blood-native-ui", 13, t["text_secondary"], anchor="lm")
    segmented(c, x + w - 132, y + 4, 132, ["Light", "Dark"], dark_toggle_sel)
    y += 46 + 8 + 12
    # stats
    sw = (w - 12) / 2
    sh = stat(c, x, y, sw, "Taps", "3", "+3 today", "success")
    stat(c, x + sw + 12, y, sw, "Guests", "2", "Open", "accent")
    y += sh + 12
    gh = 16 + 20 + 12 + 6 + 16
    card(c, x, y, w, gh)
    c.text(x + 16, y + 16 + 10, "Tap goal", 15, t["text"], "Medium", anchor="lm")
    c.text(x + w - 16, y + 16 + 10, "60%", 15, t["text_secondary"], "Semibold", anchor="rm")
    progress(c, x + 16, y + 16 + 20 + 12, w - 32, 0.6, "accent")
    y += gh + 12
    y += banner(c, x, y, w, "accent", "Welcome to the gallery", "Every component here follows the light and dark tokens.", "dismiss") + 12
    # glass
    section(c, x, y, w, "Glass"); y += 18 + 12
    y += glass_section(c, x, y, w) + 12
    # buttons
    section(c, x, y, w, "Buttons"); y += 18 + 12
    bh = 16 + 52 + 12 + 46 + 12 + 46 + 12 + 36 + 12 + 22 + 16
    card(c, x, y, w, bh)
    yy = y + 16
    button(c, x + 16, yy, w - 32, "Primary · 3", "primary", "Large"); yy += 52 + 12
    hw = (w - 32 - 12) / 2
    button(c, x + 16, yy, hw, "Secondary", "secondary"); button(c, x + 16 + hw + 12, yy, hw, "Ghost", "ghost"); yy += 46 + 12
    button(c, x + 16, yy, hw, "Delete", "destructive"); button(c, x + 16 + hw + 12, yy, hw, "Disabled", "primary", disabled=True); yy += 46 + 12
    bx = x + 16
    bw = c.tw("Small", 15, "Semibold") + 24
    button(c, bx, yy, bw, "Small", "primary", "Small"); yy += 36 + 12
    bx = x + 16
    for lab, tn in [("Neutral", "neutral"), ("New", "accent"), ("Paid", "success"), ("Pending", "warning"), ("Failed", "danger")]:
        bwid = badge(c, bx, yy, lab, tn); bx += bwid + 8
    y += bh + 12
    # controls
    section(c, x, y, w, "Controls"); y += 18 + 12
    ch = 16 + 38 + 12 + 36 + 12 + 34 + 16
    card(c, x, y, w, ch)
    yy = y + 16
    segmented(c, x + 16, yy, w - 32, ["Day", "Week", "Month"], 1); yy += 38 + 12
    c.text(x + 16, yy + 18, "Guests", 16, t["text"], anchor="lm")
    stw = 124
    stepper(c, x + w - 16 - stw, yy, 2); yy += 36 + 12
    cx = x + 16
    for lab, sel in [("Design", True), ("Code", False), ("Motion", True), ("Audio", False)]:
        cx += chip(c, cx, yy, lab, sel) + 8
    y += ch + 12
    # inputs
    section(c, x, y, w, "Inputs"); y += 18 + 12
    fh = 16 + (18 + 6 + 46 + 6 + 16) + 12 + (18 + 6 + 46 + 6 + 16) + 12 + 46 + 16
    card(c, x, y, w, fh)
    yy = y + 16
    yy += field(c, x + 16, yy, w - 32, "Name", "Ada Lovelace", "", "Shown on your profile.") + 12
    yy += field(c, x + 16, yy, w - 32, "Email", "ada", "", "Enter a valid email address.", error=True) + 12
    button(c, x + 16, yy, w - 32, "Save profile", "primary")
    y += fh + 12
    # settings
    section(c, x, y, w, "Settings", "3 items"); y += 18 + 12
    rows = [("Account", "Personal details", "valuechevron", "Ada", ""), ("Plan", "", "badge", "Pro", "accent"), ("Storage", "", "value", "12.4 GB", "")]
    heights = [12 + 21 + (20 if r[1] else 0) + 12 for r in rows]
    gh = sum(heights) + 2
    c.rrect(x, y, w, gh, 12, fill=t["surface"], outline=t["border"])
    yy = y + 1
    for i, r in enumerate(rows):
        yy += row(c, x, yy, w, r[0], r[1], r[2], r[3], r[4], last=i == 2)
    y += gh + 12
    c.rect(x, y, w, 1, t["border"]); y += 1 + 12
    sizes = [(32, "AL", "accent"), (40, "GH", "success"), (48, "?", "neutral"), (56, "AT", "warning")]
    total = sum(s[0] for s in sizes) + 8 * 3
    ax = x + (w - total) / 2
    for s_, l, tn in sizes:
        avatar(c, ax, y + (56 - s_) / 2, s_, l, tn); ax += s_ + 8
    y += 56 + 12
    # empty
    section(c, x, y, w, "Empty state"); y += 18 + 12
    eh = 32 + 56 + 4 + 8 + 22 + 8 + 20 + 8 + 8 + 36 + 32
    card(c, x, y, w, eh)
    c.d.ellipse([px(x + w / 2 - 28), px(y + 32), px(x + w / 2 + 28), px(y + 88)], fill=t["sunken"])
    c.d.ellipse([px(x + w / 2 - 9), px(y + 60 - 9), px(x + w / 2 + 9), px(y + 60 + 9)], outline=t["text_secondary"], width=int(px(2)))
    c.text(x + w / 2, y + 92 + 8 + 11, "No results", 17, t["text"], "Semibold", anchor="mm")
    c.text(x + w / 2, y + 122 + 8 + 10, "Try another filter or reset the gallery.", 15, t["text_secondary"], anchor="mm")
    bw = c.tw("Reset", 15, "Semibold") + 24
    button(c, x + w / 2 - bw / 2, y + 150 + 8 + 8, bw, "Reset", "secondary", "Small")
    y += eh + 32
    print("content bottom", y, "image", img.size)
    return img.crop((0, 0, img.width, min(img.height, int(px(y))))).convert("RGB")

def cfont(size, weight="Regular"):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([14, W[weight]])
    except Exception:
        pass
    return f

def swatches(img, x0, y0, t, title):
    d = ImageDraw.Draw(img)
    d.text((x0, y0), title, font=cfont(40, "Semibold"), fill="#1C1B1A")
    names = ["bg", "surface", "sunken", "border", "text", "text_secondary", "text_muted", "accent", "accent_soft", "accent_solid", "success", "success_soft", "warning", "warning_soft", "danger", "danger_soft", "danger_solid"]
    cols = 6
    step = 192
    for i, n in enumerate(names):
        x = x0 + (i % cols) * step
        yy = y0 + (i // cols) * 150
        d.rounded_rectangle([x, yy + 52, x + 168, yy + 112], radius=14, fill=t[n], outline="#D3D0CB", width=2)
        d.text((x, yy + 120), n, font=cfont(19, "Medium"), fill="#5F5C58")
        d.text((x, yy + 144), t[n], font=cfont(18), fill="#67635E")

L = theme("light"); D = theme("dark")
pl = phone(L, 0); pd = phone(D, 1)
H = max(pl.height, pd.height)
pad = 72
top = 720
canvas = Image.new("RGB", (pl.width + pd.width + pad * 3, H + top + pad), "#ECEAE6")
d = ImageDraw.Draw(canvas)
d.text((pad, 56), "blood-native-ui", font=cfont(84, "Bold"), fill="#1C1B1A")
d.text((pad, 160), "Gallery preview · light and dark tokens", font=cfont(38), fill="#5F5C58")
swatches(canvas, pad, 222, L, "Light")
# dark swatches on right half
swatches(canvas, pad + pl.width + pad, 222, D, "Dark")
for p, xx in ((pl, pad), (pd, pad + pl.width + pad)):
    mask = Image.new("L", p.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, p.width - 1, p.height - 1], radius=px(44), fill=255)
    canvas.paste(p, (xx, top), mask)
canvas = canvas.crop((0, 0, canvas.width, top + H + pad))
canvas.save(f"{ROOT}/docs/preview.png")
print(canvas.size)
