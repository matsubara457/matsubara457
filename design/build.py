"""README用のSVGを作る。  python3 design/build.py  （要 fonttools, brotli と Noto Sans CJK Black）"""
import base64, io, os, re, sys
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
FONT = os.environ.get("NOTO_BLACK", "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc")
OR, BK, WH = "#ff6b35", "#141414", "#ffffff"
TH = {"dark": dict(bg="#0d1117", ink="#f0f3f6", sub="#8d96a0", line="#30363d", card="#1a2028"),
      "light": dict(bg="#ffffff", ink="#141414", sub="#636c76", line="#d1d9e0", card="#f1f3f5")}


def font(text):
    f = TTFont(FONT, fontNumber=0)
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = []; o.name_IDs = []; o.hinting = False
    s = subset.Subsetter(o); s.populate(text=text + " "); s.subset(f)
    b = io.BytesIO(); f.flavor = "woff2"; f.save(b)
    return base64.b64encode(b.getvalue()).decode()


class Pic:
    def __init__(s, w, h, sec, bg): s.w, s.h, s.sec, s.css, s.n, s.b = w, h, sec, "", 0, f'<rect width="{w}" height="{h}" fill="{bg}"/>'

    def an(s, prop, stops, extra="", ease="linear"):
        s.n += 1
        if stops[0][0] > 0: stops = [(0, stops[0][1])] + stops
        if stops[-1][0] < s.sec: stops = stops + [(s.sec, stops[-1][1])]
        s.css += f"@keyframes k{s.n}{{" + "".join(f"{t / s.sec * 100:.2f}%{{{prop}:{v}}}" for t, v in stops) + f"}}.k{s.n}{{animation:k{s.n} {s.sec}s {ease} infinite;{extra}}}"
        return f"k{s.n}"

    def add(s, x): s.b += x

    def save(s, name, alt):
        t = "".join(re.findall(r">([^<]+)<", s.b))
        open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{alt}"><style>@font-face{{font-family:N;font-weight:900;src:url(data:font/woff2;base64,{font(t)})}}'
            f"text{{font-family:N,'Hiragino Sans','Noto Sans JP',sans-serif;font-weight:900}}{s.css}@media(prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important}}}}</style>{s.b}</svg>")


def t(x, y, z, s, c, a="start", e=""): return f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}"{e}>{s}</text>'


# ---- 「めんどくさい。」が、くずれて寝そべる。空いた場所に「だから、作る。」が立つ
def hero():
    p = Pic(1280, 720, 13, OR)
    Z = 286
    pos = [(60, 300, "め"), (338, 300, "ん"), (616, 300, "ど"), (60, 600, "く"), (338, 600, "さ"), (616, 600, "い"), (894, 600, "。")]
    rest = [(100, -88), (292, 84), (484, -104), (660, 96), (846, -80), (1018, 90), (1176, 0)]
    for i, ((x, y, ch), (rx, rot)) in enumerate(zip(pos, rest)):
        cx, cy = x + Z / 2, y - Z * .38            # 字の中心
        a, b = 2.6 + i * .16, 9.6 + (6 - i) * .1
        dx, dy = rx - cx, 610 - cy
        up, dn = "translate(0,0) rotate(0) scale(1)", f"translate({dx:.0f}px,{dy:.0f}px) rotate({rot}deg) scale(.62)"
        lean = f"translate(0,0) rotate({rot * .12:.0f}deg) scale(1)"
        over = f"translate({dx:.0f}px,{dy - 26:.0f}px) rotate({rot * .86:.0f}deg) scale(.62)"
        k = p.an("transform", [(0, up), (a, up), (a + .5, lean), (a + .95, dn), (a + 1.1, over), (a + 1.25, dn), (b, dn), (b + .7, up), (13, up)], f"transform-origin:{cx}px {cy}px;", "ease-in-out")
        p.add(f'<g class="{k}">{t(x, y, Z, ch, BK)}</g>')
    k = p.an("transform", [(0, "translateY(-420px)"), (5, "translateY(-420px)"), (5.35, "translateY(0)"), (9.5, "translateY(0)"), (9.8, "translateY(-420px)")], "", "ease-out")
    p.add(f'<g class="{k}">{t(56, 330, 178, "だから、作る。", WH)}</g>')
    p.save("hero", "めんどくさい。だから、作る。")


def strip(th, name, small, big, alt, demo, sec=8):
    c = TH[th]; p = Pic(1280, 420, sec, c["bg"])
    p.add(f'<rect width="1280" height="4" fill="{c["ink"]}"/>' + t(0, 84, 38, small, c["sub"]))
    for i, s in enumerate(big): p.add(t(0, 196 + i * 100, 84, s, c["ink"]))
    demo(p, c); p.save(f"{name}-{th}", alt)


def likes(p, c, n): p.add(t(0, p.h - 34, 40, str(n), "#ff6b35" if c is TH["dark"] else "#c8430f") + t(len(str(n)) * 25 + 10, p.h - 36, 28, "いいね", c["sub"]))


def rpg(th):     # 無機質な新規タブが、冒険の画面に変わる
    c = TH[th]; p = Pic(1280, 620, 10, c["bg"])
    p.add(f'<rect width="1280" height="4" fill="{c["ink"]}"/>' + t(0, 84, 38, "ブラウザの新規タブが、無機質すぎる。", c["sub"]) + t(0, 214, 88, "RPGの世界に、", c["ink"]) + t(0, 318, 88, "した。", c["ink"]))
    X, Y, w, h = 660, 130, 620, 440
    p.add(f'<rect x="{X}" y="{Y}" width="{w}" height="{h}" fill="{c["card"]}"/><rect x="{X + 130}" y="{Y + 190}" width="360" height="54" rx="27" fill="{c["line"]}"/>')
    # 上から1段ずつ塗り替わる
    for i in range(11):
        o = p.an("opacity", [(0, 0), (1.4 + i * .07, 0), (1.41 + i * .07, 1), (9.3 + i * .03, 1), (9.31 + i * .03, 0)])
        p.add(f'<rect class="{o}" x="{X}" y="{Y + i * 40}" width="{w}" height="40.5" fill="#000" opacity="0"/>')
    o = p.an("opacity", [(0, 0), (2.3, 0), (2.31, 1), (9.2, 1), (9.21, 0)])
    win = lambda x, y, ww, hh: f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="#000" stroke="#fff" stroke-width="6" rx="8"/>'
    g = win(X + 24, Y + 24, 276, 232) + "".join(t(X + 84, Y + 80 + i * 50, 31, m, WH) for i, m in enumerate(("ニュース", "カレンダー", "ブックマーク", "ひみつ")))
    cur = p.an("transform", [(0, "translateY(0)"), (3.6, "translateY(0)"), (3.61, "translateY(50px)"), (4.4, "translateY(50px)"), (4.41, "translateY(100px)"), (5.2, "translateY(100px)"), (5.21, "translateY(150px)")])
    g += f'<path class="{cur}" d="M{X + 48} {Y + 56}l20 12l-20 12z" fill="{OR}"/>' + win(X + 24, Y + 282, 572, 134)
    for i, (m, y) in enumerate((("べんりな まどが あらわれた。", 336), ("まいあさ ひらくのが たのしみだ。", 386))):
        n = len(m); k = p.an("width", [(0, "0px"), (3 + i * 1.6, "0px"), (4.4 + i * 1.6, "540px")], "", f"steps({n})")
        p.add(f'<defs><clipPath id="c{i}"><rect class="{k}" x="{X + 48}" y="{Y + y - 40}" width="540" height="60"/></clipPath></defs>'); g += f'<g clip-path="url(#c{i})">{t(X + 50, Y + y, 31, m, WH)}</g>'
    # 自作のドット絵4人が足踏み
    SP = ["..XX..", ".XXXX.", ".XOXO.", ".XXXX.", "XXXXXX", ".XXXX.", ".X..X."]; S2 = SP[:6] + ["..XX.."]
    for j, col in enumerate((OR, "#ffd166", "#5fc9c0", "#d9dde2")):
        for f, sp in enumerate((SP, S2)):
            q = p.an("opacity", [(z * .5, v) for z in range(20) for v in [1 if (z + j) % 2 == f else 0]], "", "steps(1)")
            g += f'<g class="{q}">' + "".join(f'<rect x="{X + 322 + j * 71 + a * 9}" y="{Y + 160 + r_ * 11}" width="9.4" height="11.4" fill="{col if ch == "X" else "#000"}"/>' for r_, row in enumerate(sp) for a, ch in enumerate(row) if ch != ".") + "</g>"
    p.add(f'<g class="{o}" opacity="0">{g}</g>'); likes(p, c, 353)
    p.save(f"rpg-{th}", "無機質なブラウザの新規タブを、RPG風の画面に改造した。353いいね")


def dots(p, c):  # 100回のうち13回は、道具を使わなかった
    miss = {2, 3, 5, 6, 9, 11, 14, 19, 27, 38, 52, 71, 90}
    for i in range(100):
        a = .4 + i * .04; k = p.an("opacity", [(0, .12), (a, .12), (a + .05, 1), (7.7, 1), (8, .12)])
        p.add(f'<rect class="{k}" x="{846 + i % 10 * 44}" y="{26 + i // 10 * 38}" width="32" height="28" fill="{OR if i in miss else c["ink"]}"/>')
    likes(p, c, 99)


def party(p, c): # 発表がライブになる
    import random; R = random.Random(5)
    p.add(f'<svg x="840" y="36" width="440" height="348" viewBox="0 0 440 348"><rect width="440" height="348" fill="{OR}"/>')
    for i in range(9):
        k = p.an("transform", [(z * .25, f"scaleY({R.uniform(.2, 1):.2f})") for z in range(32)], f"transform-origin:0 348px;")
        p.add(f'<rect class="{k}" x="{24 + i * 45}" y="150" width="32" height="198" fill="{BK}"/>')
    for i in range(34):
        x, d, r = R.randint(0, 430), R.uniform(0, 4), R.randint(200, 700)
        k = p.an("transform", [(0, "translateY(-40px) rotate(0)"), (d, "translateY(-40px) rotate(0)"), (d + 3.6, f"translateY(390px) rotate({r}deg)")], f"transform-origin:{x + 8}px 8px;")
        p.add(f'<rect class="{k}" x="{x}" y="0" width="{R.choice((12, 16, 20))}" height="12" fill="{R.choice((WH, WH, "#ffe08a", BK))}"/>')
    p.add("</svg>"); likes(p, c, 26)


def heal(p, c):  # 配置が変わる。5つのうち4つは見つけ直す
    A = [(850, 40, 190, 130), (1060, 40, 220, 58), (1060, 112, 220, 58), (850, 186, 430, 70), (850, 272, 200, 110)]
    B = [(1090, 40, 190, 130), (850, 40, 220, 58), (850, 272, 220, 58), (850, 112, 220, 144), (1090, 186, 190, 196)]
    for i, (a, b) in enumerate(zip(A, B)):
        st = [(0, a), (2, a), (2.7, b), (7.3, b), (7.9, a)]
        kt = p.an("transform", [(z, f"translate({v[0]}px,{v[1]}px)") for z, v in st], "", "ease-in-out")
        kw = p.an("width", [(z, f"{v[2]}px") for z, v in st], "", "ease-in-out"); kh = p.an("height", [(z, f"{v[3]}px") for z, v in st], "", "ease-in-out")
        f = p.an("fill", [(0, OR), (2, OR), (2.1, c["card"])] + ([] if i == 4 else [(3.6 + i * .5, c["card"]), (3.7 + i * .5, OR)]) + [(7.3, c["card"] if i == 4 else OR), (7.8, OR)])
        p.css += f".r{i}{{animation:{kw} {p.sec}s ease-in-out infinite,{kh} {p.sec}s ease-in-out infinite,{f} {p.sec}s linear infinite}}"
        p.add(f'<g class="{kt}"><rect class="r{i}" width="{a[2]}" height="{a[3]}" fill="{OR}"/></g>')
    likes(p, c, 25)


# ---- 試した回数を、1回1つの点で全部描く
def counts(th):
    c = TH[th]; p = Pic(1280, 760, 10, c["bg"])
    def grid(x, y, n, cols, s, miss, d0, step):
        o = ""
        for i in range(n):
            a = d0 + i * step
            k = p.an("opacity", [(0, .12), (a, .12), (a + .05, 1), (9.6, 1), (10, .12)])
            hit = i in miss; X, Y = x + i % cols * s, y + i // cols * s; r = s * .74
            o += f'<rect class="{k}" x="{X:.1f}" y="{Y:.1f}" width="{r:.1f}" height="{r:.1f}" fill="{OR if hit else c["ink"]}"/>'
        return o
    p.add(f'<rect width="1280" height="4" fill="{c["ink"]}"/>')
    R = [(400, "さっきの100回が気になって、追試した。", "「必ず使え」と命じたら、逆に下がった。", 25, 100, 80, set(), .3, .007),
         (20, "4つの言語で、同じアプリを書かせた。", "1回だけ、ビルドでコケた。", 48, 340, 20, {15}, 3.2, .08),
         (11, "自分で作ったサーバーを、攻撃した。", "1回、突破。騙されたのは人間。", 48, 580, 11, {10}, 5.4, .16)]
    for n, a, b, s, y, cols, miss, d0, step in R:
        p.add(t(0, y + 62, 120, str(n), c["ink"]) + t(20 + len(str(n)) * 72, y + 62, 46, "回", c["ink"]) + t(330, y - 0, 42, a, c["ink"]) + t(330, y + 54, 42, b, OR if th == "dark" else "#c8430f"))
    p.add(grid(0, 190, 400, 80, 16.05, set(), .3, .007) + grid(0, 440, 20, 20, 48, {15}, 3.2, .08) + grid(0, 680, 11, 11, 48, {10}, 5.2, .18))
    p.save(f"counts-{th}", "400回、20回、11回。試した回数を1回1つの点で描いた図。オレンジは失敗や突破")


def end():
    p = Pic(1280, 400, 9, OR)
    p.add(t(60, 160, 68, "趣味は、ポイ活とクレジットカード。", BK))
    o = p.an("opacity", [(0, 0), (2, 0), (2.05, 1), (8.7, 1), (9, 0)])
    p.add(f'<g class="{o}">{t(60, 292, 68, "それは、めんどくさくないらしい。", WH)}</g>')
    p.save("end", "趣味は、ポイ活とクレジットカード。それは、めんどくさくないらしい。")


hero(); end()
for th in TH:
    counts(th)
    rpg(th)
    strip(th, "llm", "無料のAIに、道具を100回使わせた。", ["成功は、87回。", "中身はカオス。"], "無料のローカルAIに道具を100回使わせた。成功は87回、中身はカオス。99いいね", dots)
    strip(th, "wrapped", "定例の発表中、みんなの目が死んでいる。", ["スライドを捨てて、", "ライブにした。"], "月次定例のスライドをやめて、音楽と紙吹雪のライブにした。26いいね", party)
    strip(th, "heal", "サイトが変わると、データが取れなくなる。", ["5つ中4つ、", "自力で直った。"], "サイトの構造を変えても、5要素中4要素を自動で見つけ直した。25いいね", heal)
