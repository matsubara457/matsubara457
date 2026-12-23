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
    for i, s in enumerate(big): p.add(t(0, 214 + i * 104, 88, s, c["ink"]))
    demo(p, c); p.save(f"{name}-{th}", alt)


def key(p, c):   # 8つの手順が、Enterキー1つに
    X = 790
    for i in range(8):
        o = p.an("opacity", [(0, 1), (3.6, 1), (3.9, 0), (7.4, 0), (7.8, 1)])
        g = p.an("transform", [(0, "scaleX(0)"), (.3 + i * .36, "scaleX(0)"), (.55 + i * .36, "scaleX(1)")], f"transform-origin:{X + 50}px 0;")
        y = 40 + i * 44
        p.add(f'<g class="{o}"><rect x="{X}" y="{y}" width="28" height="28" fill="none" stroke="{c["sub"]}" stroke-width="4"/><rect x="{X + 50}" y="{y + 8}" width="{[330, 400, 250, 360, 300, 420, 280, 340][i]}" height="12" fill="{c["line"]}"/>'
              f'<rect class="{g}" x="{X + 50}" y="{y + 8}" width="{[330, 400, 250, 360, 300, 420, 280, 340][i]}" height="12" fill="{c["sub"]}"/></g>')
    o = p.an("opacity", [(0, 0), (3.8, 0), (4, 1), (7.3, 1), (7.5, 0)])
    k = p.an("transform", [(0, "translateY(0)"), (5, "translateY(0)"), (5.12, "translateY(22px)"), (5.35, "translateY(22px)"), (5.5, "translateY(0)")])
    p.add(f'<g class="{o}" opacity="0"><rect x="870" y="118" width="350" height="226" rx="22" fill="#a83e14"/><g class="{k}"><rect x="870" y="92" width="350" height="222" rx="22" fill="{OR}"/>{t(1045, 226, 68, "Enter", BK, "middle")}</g></g>')


def four(p, c):  # 1枚が4か所へ
    for i, (n, y) in enumerate(zip(("Vault", "GitHub", "Notion", "Slack"), (36, 132, 228, 324))):
        f = p.an("fill", [(0, c["card"]), (2.2 + i * .12, c["card"]), (2.35 + i * .12, OR), (6.8, OR), (7.3, c["card"])])
        p.add(f'<rect class="{f}" x="1040" y="{y}" width="240" height="76" fill="{c["card"]}"/>' + t(1160, y + 50, 34, n, c["ink"], "middle"))
        s = "translate(0,0)"; e = f"translate(250px,{y + 38 - 218}px)"
        m = p.an("transform", [(0, s), (1.2, s), (2.2 + i * .12, e), (6.9, e), (7, s)], "", "ease-in-out"); o = p.an("opacity", [(0, 1), (2.2 + i * .12, 1), (2.3 + i * .12, 0), (7.5, 0), (7.8, 1)])
        p.add(f'<g class="{o}"><rect class="{m}" x="790" y="{218 - 15}" width="30" height="30" fill="{OR}"/></g>')
    p.add(f'<rect x="740" y="138" width="130" height="160" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="5"/>' + "".join(f'<rect x="764" y="{168 + i * 28}" width="{w}" height="9" fill="{c["sub"]}"/>' for i, w in enumerate((82, 60, 82, 44))))


def nico(p, c):  # 発表の画面を、コメントが横切る
    p.add(f'<svg x="760" y="36" width="520" height="300" viewBox="0 0 520 300"><rect width="520" height="300" fill="{c["card"]}"/>' + "".join(f'<rect x="{70 + i * 70}" y="{230 - h}" width="42" height="{h}" fill="{c["line"]}"/>' for i, h in enumerate((50, 74, 92, 120, 150, 176))))
    for i, (s, y, z, a, d) in enumerate((("8888888888", 60, 40, 0, 4.2), ("おおお", 120, 48, 1, 3.4), ("ｗｗｗｗｗ", 180, 40, 1.8, 3.8), ("8888", 246, 52, 2.6, 3.6), ("天才か", 90, 46, 3.6, 3.2), ("888888888888", 214, 38, 4, 3.8))):
        m = p.an("transform", [(0, "translateX(530px)"), (a, "translateX(530px)"), (a + d, "translateX(-420px)")])
        p.add(f'<g class="{m}">{t(0, y, z, s, OR if i % 2 == 0 else c["ink"])}</g>')
    p.add("</svg>")
    for i in range(6): p.add(f'<rect x="{772 + i * 86}" y="356" width="40" height="60" rx="6" fill="{c["ink"]}"/><rect x="{777 + i * 86}" y="363" width="30" height="42" fill="{OR}"/>')


def tab(p, c):   # AIの初手は remove。でも画面には触らせない
    for i, (x, y, w, h) in enumerate(((760, 36, 250, 160), (1030, 36, 250, 76), (1030, 132, 250, 130), (760, 216, 250, 180), (1030, 282, 250, 114))):
        if i == 2:
            k = p.an("transform", [(0, "rotate(0)"), (2, "rotate(0)"), *[(2.1 + j * .1, f"rotate({2.2 if j % 2 else -2.2}deg)") for j in range(12)], (3.4, "rotate(0)")], "transform-origin:1155px 197px;")
            f = p.an("fill", [(0, c["card"]), (1.9, c["card"]), (2, OR), (6.6, OR), (7, c["card"])]); o = p.an("opacity", [(0, 0), (1.9, 0), (2, 1), (6.6, 1), (7, 0)])
            p.add(f'<g class="{k}"><rect class="{f}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{c["card"]}"/><g class="{o}">{t(1155, 212, 46, "remove", BK, "middle")}</g></g>')
        else:
            p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c["card"]}"/><rect x="{x + 22}" y="{y + 24}" width="{w * .5:.0f}" height="12" fill="{c["line"]}"/><rect x="{x + 22}" y="{y + 48}" width="{w * .32:.0f}" height="12" fill="{c["line"]}"/>')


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
    R = [(100, "ローカルLLMに、道具を使わせた。", "13回は、無視された。", 25, 100, 25, set((2, 3, 5, 6, 9, 11, 14, 19, 27, 38, 52, 71, 90)), .3, .025),
         (20, "4つの言語で、同じアプリを書かせた。", "1回だけ、ビルドでコケた。", 48, 340, 20, {15}, 3.2, .08),
         (11, "自分で作ったサーバーを、攻撃した。", "1回、突破。騙されたのは人間。", 48, 580, 11, {10}, 5.4, .16)]
    for n, a, b, s, y, cols, miss, d0, step in R:
        p.add(t(0, y + 62, 120, str(n), c["ink"]) + t(20 + len(str(n)) * 72, y + 62, 46, "回", c["ink"]) + t(330, y - 0, 42, a, c["ink"]) + t(330, y + 54, 42, b, OR if th == "dark" else "#c8430f"))
    p.add(grid(0, 200, 100, 50, 25.6, R[0][6], .3, .025) + grid(0, 440, 20, 20, 48, {15}, 3.2, .08) + grid(0, 680, 11, 11, 48, {10}, 5.2, .18))
    p.save(f"counts-{th}", "100回、20回、11回。試した回数を1回1つの点で描いた図。オレンジは失敗や突破")


def end():
    p = Pic(1280, 400, 9, OR)
    p.add(t(60, 160, 68, "趣味は、ポイ活とクレジットカード。", BK))
    o = p.an("opacity", [(0, 0), (2, 0), (2.05, 1), (8.7, 1), (9, 0)])
    p.add(f'<g class="{o}">{t(60, 292, 68, "それは、めんどくさくないらしい。", WH)}</g>')
    p.save("end", "趣味は、ポイ活とクレジットカード。それは、めんどくさくないらしい。")


hero(); end()
for th in TH:
    counts(th)
    strip(th, "meeting", "会議が終わるたび、手作業が8つ。15分。", ["Enterキーを、", "1回。"], "会議後の8つの手作業、15分を、Enterキー1回にした", key)
    strip(th, "report", "日報を、4か所に書く。15分。", ["1回書けば、", "2分。"], "日報を4か所に書く15分を、2分にした", four)
    strip(th, "live", "発表中、みんなが手元のスマホを見る。", ["スマホごと、", "巻き込んだ。"], "発表中に見られてしまうスマホに、スライドとコメントを流した", nico)
    strip(th, "tab", "新規タブの設定を、いちいち直す。", ["AIに任せたら、", "初手が「削除」。"], "毎晩1手だけ画面を直すAIを作ったら、最初の提案が削除だった", tab)
