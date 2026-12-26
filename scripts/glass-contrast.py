# Prints contrast pairs for text on the glass surfaces, as composited
# colors, in the format scripts/contrast.py reads.
#
# Blood Native has no backdrop blur, so glass is a translucent fill
# (native.rgb(...).fade(alpha)) drawn over whatever is behind it. Each text
# color is checked over the glass composited on the plain page (bg) and over
# the glass composited on the glow gradient of glass_stage, sampled along
# the gradient from glass_glow_from to glass_glow_to.
import re, sys
root = sys.argv[1] if len(sys.argv) > 1 else "."
src = open(f"{root}/ui/theme.blood").read()

def theme(fn):
    body = src[src.index(f"pub fn {fn}() -> Theme"):]
    body = body[:body.index("\n}")]
    out = {m.group(1): (m.group(2), 1.0) for m in re.finditer(r"(\w+): native\.rgb\(0x([0-9A-Fa-f]{6})\)", body)}
    for m in re.finditer(r"(\w+): native\.rgb\(0x([0-9A-Fa-f]{6})\)\.fade\(([0-9.]+)\)", body):
        out[m.group(1)] = (m.group(2), float(m.group(3)))
    return out

def rgb(h):
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]

def hexof(c):
    return "#" + "".join("%02X" % int(round(x)) for x in c)

def over(fg, bg):
    h, a = fg
    # Color.fade rounds alpha to 8 bits: (a * 255 + 0.5) as u32.
    a = int(a * 255 + 0.5) / 255
    return [f * a + b * (1 - a) for f, b in zip(rgb(h), bg)]

def lerp(a, b, k):
    return [x + (y - x) * k for x, y in zip(rgb(a), rgb(b))]

for mode in ("light", "dark"):
    t = theme(mode)
    backs = [("bg", rgb(t["bg"][0]))]
    for i in range(5):
        k = i / 4
        backs.append((f"glow@{k:.2f}", lerp(t["glass_glow_from"][0], t["glass_glow_to"][0], k)))
    for glass in ("glass_bg", "glass_bg_strong"):
        for bname, b in backs:
            comp = hexof(over(t[glass], b))
            for text in ("text", "text_secondary"):
                print(f"{mode} {text}/{glass} over {bname} #{t[text][0]} {comp} 4.5")
            if glass == "glass_bg_strong":
                print(f"{mode} accent/{glass} over {bname} #{t['accent'][0]} {comp} 4.5")
