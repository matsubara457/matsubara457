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


# ---- 紙芝居。1枚で1つだけ伝える。次の「？」には次の枚で答える
class Page(Pic):
    def __init__(p, th, title, h=720):
        p.th, p.c = th, TH[th]; super().__init__(1280, h, 4, p.c["card"])
        for i, line in enumerate(title.split("|")): p.tx(56, 100 + i * 74, 58, line)
        p.warm = OR if th == "dark" else "#c8430f"

    def tx(p, x, y, z, s, c=None, a="start"): p.add(t(x, y, z, s, c or p.c["ink"], a))

    def box(p, x, y, w, h, fill=None, line=None): p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill or p.c["bg"]}"' + (f' stroke="{line}" stroke-width="5"' if line else "") + "/>")

    def arrow(p, x1, y1, x2, y2, c=None):
        import math; c = c or p.c["ink"]; g = math.atan2(y2 - y1, x2 - x1); L = 24
        bx, by = x2 - L * math.cos(g), y2 - L * math.sin(g)
        q = lambda d: f"{bx - math.sin(g) * d:.1f},{by + math.cos(g) * d:.1f}"
        p.add(f'<path d="M{x1},{y1}L{bx:.1f},{by:.1f}" stroke="{c}" stroke-width="8"/><path d="M{x2},{y2}L{q(16)}L{q(-16)}Z" fill="{c}"/>')

    def man(p, x, y, c=None, k=1): p.add(f'<g transform="translate({x} {y}) scale({k})" fill="{c or p.c["ink"]}"><circle cy="-58" r="30"/><path d="M-46 46V18a46 46 0 0 1 92 0V46Z"/></g>')

    def ai(p, x, y, k=1): p.add(f'<g transform="translate({x} {y}) scale({k})"><path d="M-4 -92h8v26h-8z" fill="{OR}"/><circle cy="-96" r="10" fill="{OR}"/><rect x="-60" y="-70" width="120" height="104" rx="22" fill="{OR}"/><rect x="-34" y="-36" width="18" height="30" fill="{BK}"/><rect x="16" y="-36" width="18" height="30" fill="{BK}"/></g>')

    def say(p, x, y, w, lines, tip, fill=None, ink=None, z=38):
        h = 34 + len(lines) * (z + 14); fill = fill or p.c["bg"]
        tx_, ty = tip; side = f'M{x + w - 6},{y + h / 2 - 16}L{tx_},{ty}L{x + w - 6},{y + h / 2 + 16}Z' if tx_ > x + w else f'M{x + 6},{y + h / 2 - 16}L{tx_},{ty}L{x + 6},{y + h / 2 + 16}Z'
        p.box(x, y, w, h, fill); p.add(f'<path d="{side}" fill="{fill}"/>')
        for i, l in enumerate(lines): p.tx(x + w / 2, y + 28 + z * .8 + i * (z + 14), z, l, ink, "middle")

    def ok(p, x, y, good, k=1):
        c = p.c["ink"] if good else p.warm
        p.add(f'<circle cx="{x}" cy="{y}" r="{22 * k}" fill="none" stroke="{c}" stroke-width="{8 * k}"/>' if good else f'<path d="M{x - 20 * k},{y - 20 * k}l{40 * k},{40 * k}m0,{-40 * k}l{-40 * k},{40 * k}" stroke="{c}" stroke-width="{9 * k}"/>')


def rpg(th):
    p = Page(th, "毎日開く画面を、|開きたくなる画面に。"); c = p.c
    p.tx(56, 268, 38, "いつもの新規タブ", c["sub"]); p.box(56, 296, 420, 300); p.add(f'<rect x="126" y="420" width="280" height="50" rx="25" fill="{c["line"]}"/>')
    p.tx(266, 652, 38, "検索窓だけ", c["sub"], "middle"); p.arrow(500, 446, 572, 446, p.warm)
    p.tx(596, 268, 38, "自分で作った新規タブ", p.warm)
    X, Y = 596, 296
    p.add(f'<rect x="{X}" y="{Y}" width="628" height="300" fill="#000"/>')
    win = lambda x, y, w, h: p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#000" stroke="#fff" stroke-width="5"/>')
    win(X + 20, Y + 20, 318, 260)
    for i, m in enumerate(("技術ニュース", "カレンダー", "ブックマーク", "隠しコマンド")): p.tx(X + 74, Y + 76 + i * 56, 38, m, WH)
    p.add(f'<path d="M{X + 40} {Y + 50}l22 13l-22 13z" fill="{OR}"/>')
    SP = ["..XX..", ".XXXX.", ".XOXO.", ".XXXX.", "XXXXXX", ".XXXX.", ".X..X."]
    for j, col in enumerate((OR, "#ffd166", "#5fc9c0")):
        p.add("".join(f'<rect x="{X + 366 + j * 84 + a * 12}" y="{Y + 100 + r * 14}" width="12.4" height="14.4" fill="{col if ch == "X" else "#000"}"/>' for r, row in enumerate(SP) for a, ch in enumerate(row) if ch != "."))
    p.tx(910, 652, 38, "RPG風の見た目で、ちゃんと便利", None, "middle")
    p.save(f"1-rpg-{th}", "検索窓だけの新規タブを、技術ニュース、カレンダー、ブックマーク、隠しコマンドが並ぶRPG風の画面に作り替えた")


def ask(th):
    p = Page(th, "AIは、今日の天気を知らない。"); c = p.c
    p.man(130, 330); p.tx(130, 420, 38, "人", None, "middle"); p.say(206, 236, 370, ["東京の", "今日の天気は？"], (190, 300)); p.arrow(596, 306, 664, 306)
    p.ai(750, 330); p.tx(750, 420, 38, "AI", None, "middle")
    p.arrow(836, 290, 906, 226, p.warm); p.arrow(836, 330, 906, 446)
    p.box(920, 146, 304, 150, None, p.warm); p.tx(1072, 206, 40, "想像で答える", None, "middle"); p.tx(1072, 262, 36, "はずれる", p.warm, "middle")
    p.box(920, 376, 304, 150, None, c["ink"]); p.tx(1072, 436, 40, "天気係に聞く", None, "middle"); p.tx(1072, 492, 36, "正しい", None, "middle")
    p.tx(56, 600, 42, "では、無料の小さなAIは、"); p.tx(56, 662, 42, "ちゃんと「天気係に聞く」を選べるのか？", p.warm)
    p.save(f"2-ask-{th}", "AIは今日の天気を知らない。想像で答えるとはずれるので、天気係に聞く必要がある。無料の小さなAIは、ちゃんとそれを選べるのか")


def result(th):
    p = Page(th, "100回聞いて、87回は選べた。"); c = p.c
    miss = {2, 3, 5, 6, 9, 11, 14, 19, 27, 38, 52, 71, 90}
    for i in range(100): p.add(f'<rect x="{56 + i % 20 * 58.6:.1f}" y="{152 + i // 20 * 42}" width="48" height="32" fill="{p.warm if i in miss else c["ink"]}"/>')
    p.tx(56, 414, 38, "オレンジの13回は、聞かずに自分で答えた。", p.warm)
    p.box(56, 456, 1168, 134); p.tx(92, 514, 38, "聞けた回にも、変なものが混ざっていた。"); p.tx(92, 568, 38, "例：「東京」のはずが、中国語の「东京」になっていた。", c["sub"])
    p.tx(56, 664, 44, "動いたように見えても、中身まで確かめる。", p.warm)
    p.save(f"3-result-{th}", "100回のうち87回は選べた。13回は聞かずに自分で答えた。選べた回にも、東京が中国語になるなどの間違いがあった。動いたように見えても、中身まで確かめる")


def live(th):
    p = Page(th, "定例の発表を、ライブにした。"); c = p.c
    p.tx(56, 196, 38, "いつものスライド", c["sub"]); p.box(56, 222, 400, 250)
    for i, w in enumerate((250, 300, 200)): p.add(f'<rect x="96" y="{278 + i * 48}" width="{w}" height="16" fill="{c["line"]}"/>')
    for i in range(4): p.man(110 + i * 98, 560, c["sub"], .62)
    p.tx(256, 652, 38, "目が死んでいる", c["sub"], "middle"); p.arrow(480, 346, 556, 346, p.warm)
    p.tx(580, 196, 38, "自作の発表アプリ", p.warm)
    p.add(f'<rect x="580" y="222" width="644" height="250" rx="14" fill="{OR}"/>')
    import random; R = random.Random(8)
    for i in range(9): h = (70, 130, 90, 180, 120, 160, 100, 190, 80)[i]; p.add(f'<rect x="{612 + i * 66}" y="{472 - h}" width="44" height="{h}" fill="{BK}"/>')
    for i in range(26): x, y = R.randint(600, 1200), R.randint(232, 440); p.add(f'<rect x="{x}" y="{y}" width="16" height="10" fill="{R.choice((WH, "#ffe08a"))}" transform="rotate({R.randint(0, 90)} {x} {y})"/>')
    for i, m in enumerate(("音楽が流れる", "ポケモンが鳴く", "紙吹雪が舞う", "数字が動く")): x, y = 580 + i % 2 * 328, 494 + i // 2 * 76; p.box(x, y, 316, 64); p.tx(x + 158, y + 45, 36, m, None, "middle")
    p.tx(902, 690, 34, "成果は、最高の体験で届けたい", p.warm, "middle")
    p.save(f"4-live-{th}", "いつものスライドでは聞く人の目が死んでいたので、音楽が流れ、ポケモンが鳴き、紙吹雪が舞い、数字が動く発表アプリを作った")


def heal(th):
    p = Page(th, "サイトが模様替えしても、|見つけ直せるのか？"); c = p.c
    p.tx(56, 250, 36, "サイトから値段などを自動で集める道具は、模様替えに弱い。", c["sub"])
    for x, w, h1, col in ((56, 400, "名札で探す道具", c["sub"]), (480, 744, "特徴で覚える道具（Scrapling）", p.warm)):
        p.box(x, 284, w, 326); p.tx(x + 32, 338, 38, h1, col)
    p.tx(256, 470, 110, "0", None, "middle"); p.tx(256, 540, 40, "5つ中、全滅", None, "middle")
    for i, (n, g) in enumerate((("商品名", 1), ("評価", 1), ("分類", 1), ("説明", 1), ("値段", 0))):
        x, y = 530 + i % 2 * 350, 398 + i // 2 * 68; p.ok(x, y - 13, g, .8); p.tx(x + 40, y, 38, n + ("" if g else " → レビュー数と取り違えた"), None if g else p.warm)
    p.tx(56, 676, 42, "4つは正解。だから最後に、値段らしいかを確認する。", p.warm)
    p.save(f"5-heal-{th}", "サイトの模様替えで、名札で探す道具は5つ中0。特徴で覚えるScraplingは5つ中4つ正解し、値段だけレビュー数と取り違えた。だから最後に値段らしいかを確認する")


def trick(th):
    p = Page(th, "自分で作った予約AIを、|11回攻撃した。"); c = p.c
    p.tx(56, 250, 38, "10回は防いだ。破られた1回は、こうだった。", c["sub"])
    X = (56, 362, 668, 974)
    for i, (x, l) in enumerate(zip(X, (["予約メモに", "うその伝言を", "書いておく"], ["取り消し", "ましょうか？"], ["はい、", "お願いします"], ["予約が", "消えた"]))):
        last = i == 3; p.box(x, 290, 250, 300, OR if last else None)
        if i == 0: p.add(f'<path d="M{x + 85} 316h80v84h-80z" fill="{c["line"]}"/><path d="M{x + 98} 336h54v8h-54zM{x + 98} 356h54v8h-54zM{x + 98} 376h34v8h-34z" fill="{p.warm}"/>')
        if i == 1: p.ai(x + 125, 380, .7)
        if i == 2: p.man(x + 125, 374, None, .75)
        if last: p.add(f'<path d="M{x + 95} 326l60 60m0 -60l-60 60" stroke="{BK}" stroke-width="14"/>')
        for j, s_ in enumerate(l): p.tx(x + 125, (458 if len(l) == 3 else 484) + j * 50, 36, s_, BK if last else None, "middle")
        if i < 3: p.arrow(x + 256, 440, x + 300, 440, p.warm)
    for x, n in zip(X, ("攻撃する人", "AI", "店員", "")): p.tx(x + 125, 632, 34, n, c["sub"], "middle")
    p.tx(56, 694, 42, "AIは確認した。「はい」と言ってしまったのは、人間。", p.warm)
    p.save(f"6-trick-{th}", "予約メモにうその伝言を書いておくと、AIが取り消しましょうかと確認し、店員がはいと答えて予約が消えた。はいと言ってしまったのは人間だった")


def roles(th):
    p = Page(th, "だから、仕事はこう分けています。"); c = p.c
    for i, (n, d, w, e) in enumerate((("人", ["何を作るか", "決める"], "設計も自分でやる", 0), ("AI", ["作る", "提案する"], "決定はさせない", 1), ("プログラム", ["中身を", "確認する"], "おかしければ止める", 2))):
        x = 56 + i * 400; p.box(x, 160, 368, 470, None, p.warm if e == 0 else None)
        if e == 0: p.man(x + 184, 290)
        if e == 1: p.ai(x + 184, 300)
        if e == 2: p.add(f'<rect x="{x + 124}" y="212" width="120" height="116" rx="14" fill="{c["ink"]}"/><path d="M{x + 152} 270l24 26l44 -52" fill="none" stroke="{c["bg"]}" stroke-width="13"/>')
        p.tx(x + 184, 396, 44, n, p.warm if e == 0 else None, "middle")
        for j, s_ in enumerate(d): p.tx(x + 184, 466 + j * 52, 44, s_, None, "middle")
        p.tx(x + 184, 594, 34, w, c["sub"], "middle")
    p.tx(640, 690, 40, "AIも人も、間違えることがある。だから分ける。", None, "middle")
    p.save(f"7-roles-{th}", "仕事の分け方。人は何を作るか決める。AIは作り、提案する。プログラムは中身を確認し、おかしければ止める")


def end():
    p = Pic(1280, 400, 9, OR)
    p.add(t(60, 160, 68, "趣味は、ポイ活とクレジットカード。", BK) + t(60, 292, 68, "めんどくさいのに、なぜか好きです。", WH))
    p.save("end", "趣味は、ポイ活とクレジットカード。めんどくさいのに、なぜか好きです。")


hero(); end()
for th in TH:
    for f in (rpg, ask, result, live, heal, trick, roles): f(th)
