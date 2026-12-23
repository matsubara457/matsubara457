"""READMEの心理実験で使うSVGをすべて作る。  python3 lab/build.py   (要 fonttools, brotli)

JavaScriptは使わない。<details> の中のSVGアニメーションは開いた瞬間に始まるので、
「押した直後」から時間を計れる。それだけで全部動いている。
"""
import base64
import io
import os
import re

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
W, H = 1280, 720
PINK, INK, PAPER = "#e0659b", "#1c0a13", "#fff6ea"
DEEP = ["#e0659b", "#b43f72", "#7d2c58", "#4f1f45", "#2e1533", "#190c20", "#0b0510"]
ICON = [(1, 0), (2, 0), (3, 0), (0, 1), (2, 1), (4, 1), (2, 2), (1, 3), (3, 3), (2, 4)]


def font(text):
    f = TTFont(os.path.join(HERE, "dela.ttf"))
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = []; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(text=text + " "); s.subset(f)
    b = io.BytesIO(); f.flavor = "woff2"; f.save(b)
    return base64.b64encode(b.getvalue()).decode()


class Film:
    """秒で書けるCSSアニメーション。1回きりで、最後の状態のまま止まる（loop=True で繰り返す）。"""

    def __init__(self, seconds, bg, loop=False, w=W, h=H):
        self.s, self.loop, self.w, self.h, self.css, self.body, self.n = seconds, loop, w, h, "", f'<rect width="{w}" height="{h}" fill="{bg}"/>', 0

    def anim(self, prop, stops, extra="", ease="linear"):
        self.n += 1
        k = f"k{self.n}"
        stops = sorted(stops, key=lambda a: a[0])
        if stops[0][0] > 0: stops = [(0, stops[0][1])] + stops
        if stops[-1][0] < self.s: stops = stops + [(self.s, stops[-1][1])]
        self.css += f"@keyframes {k}{{" + "".join(f"{t / self.s * 100:.3f}%{{{prop}:{v}}}" for t, v in stops) + "}"
        self.css += f".{k}{{animation:{k} {self.s}s {ease} {'infinite' if self.loop else 'forwards'};{extra}}}"
        return k

    def show(self, inner, a, b=None, fade=.15):
        """a秒からb秒まで見せる。bがなければ最後まで。"""
        st = [(0, 0), (max(a - .001, 0), 0), (a + fade, 1)] if a > 0 else [(0, 1)]
        if b is not None: st += [(b, 1), (b + fade, 0)]
        self.body += f'<g class="{self.anim("opacity", st)}" opacity="0">{inner}</g>'

    def add(self, s):
        self.body += s

    def save(self, name, label):
        txt = "".join(re.findall(r">([^<]+)<", self.body))
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{label}"><style>'
                    f"@font-face{{font-family:D;src:url(data:font/woff2;base64,{font(txt)})}}text{{font-family:D,sans-serif}}{self.css}</style>{self.body}</svg>")


def t(x, y, size, s, fill=PAPER, a="middle", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{a}" fill="{fill}"{extra}>{s}</text>'


def eyes(f, look=(), blink=(), y=205, size=250, gap=600, cx=640, col=PAPER, pupil=INK):
    lk = f.anim("transform", [(a, f"translate({x}px,{y_}px)") for a, x, y_ in look] or [(0, "none")])
    st = [(0, "scaleY(1)")]
    for b in blink: st += [(b, "scaleY(1)"), (b + .08, "scaleY(.04)"), (b + .2, "scaleY(1)")]
    bl = f.anim("transform", st, f"transform-origin:0 {y + size / 2}px;")
    p, out = size * .5, ""
    for x in (cx - gap / 2 - size / 2, cx + gap / 2 - size / 2):
        out += (f'<g class="{bl}"><rect x="{x}" y="{y}" width="{size}" height="{size}" fill="{col}"/><g class="{lk}">'
                f'<rect x="{x + p / 2}" y="{y + p / 2}" width="{p}" height="{p}" fill="{pupil}"/>'
                f'<rect x="{x + p / 2 + size * .06}" y="{y + p / 2 + size * .06}" width="{size * .13}" height="{size * .13}" fill="{col}"/></g></g>')
    return out


def button(name, text, bg, side, top, fg=PAPER, h=170, size=58):
    f = Film(6, "none", True, 1280, h)
    k = f.anim("transform", [(0, "translateY(0)"), (4.6, "translateY(0)"), (4.8, "translateY(8px)"), (5, "translateY(0)"), (5.2, "translateY(8px)"), (5.4, "translateY(0)")])
    f.add(f'<rect x="4" y="26" width="1272" height="{h - 32}" fill="{side}"/><g class="{k}"><rect x="4" y="4" width="1272" height="{h - 32}" fill="{bg}"/>'
          f'<rect x="4" y="4" width="1272" height="10" fill="{top}"/>{t(640, (h - 24) / 2 + size * .4, size, text, fg)}</g>')
    f.save(name, text)


def tag(f, a, name, line, y=600, bar=".38"):
    """心理学の用語札。必ず手口を明かす。"""
    f.show(f'<rect x="0" y="{y - 74}" width="1280" height="{H - y + 74}" fill="#000" opacity="{bar}"/>' + t(60, y, 56, name, "#ffb347", "start") + t(60, y + 72, 40, line, PAPER, "start"), a)


# ---------- 0 表層：目が合う。見ている環境を言い当てる ----------
def hero(theme):
    f = Film(27, PINK, True)
    f.add(f'<rect width="1280" height="34" fill="#f08cb7"/><rect x="1234" width="46" height="720" fill="#c54f84"/>')
    look = [(0, 0, 0), (6.2, 0, 0), (6.35, -50, 0), (7, -50, 0), (7.15, 50, 0), (7.8, 50, 0), (7.95, 0, 0), (21, 0, 0), (21.12, 0, 60), (21.9, 0, 60), (22.02, 0, 0), (23, 0, 0), (23.12, 0, 60), (23.6, 0, 60), (23.72, 0, 0)]
    zoom = f.anim("transform", [(0, "scale(1)"), (14, "scale(1)"), (19.6, "scale(1.13)"), (20.4, "scale(1.13)"), (20.8, "scale(1)")], "transform-origin:640px 330px;")
    f.add(f'<g class="{zoom}">{eyes(f, look, (3, 10.4, 18, 25), y=150)}<rect x="604" y="440" width="72" height="26" fill="{INK}"/></g>')
    d = lambda s: t(620, 575, 58, s, INK)
    f.show(d("……来ましたね。"), .6, 4.4)
    f.show(d(f"{'暗い' if theme == 'dark' else '明るい'}画面が、好きですね。"), 5, 9)
    f.css += ".sm{display:none}@media(max-width:560px){.sm{display:inline}.lg{display:none}}"
    f.show(f'<g class="lg">{d("いま、パソコンで見ていますね。")}</g><g class="sm">{d("いま、スマホで見ていますね。")}</g>', 9.6, 13.6)
    f.show(d("これから、あなたの心を読みます。"), 14.2, 20.2)
    f.show(d("下は、まだ見ないでください。"), 20.8, 26.4)
    # 滞在秒数。3つの桁が別々の速さで回っているだけ
    f.css += "@keyframes dg{to{transform:translateY(-600px)}}"
    dig = ""
    for i, sec in enumerate((1000, 100, 10)):
        dig += (f'<svg x="{700 + i * 44}" y="622" width="44" height="60" viewBox="0 0 44 60"><g style="animation:dg {sec}s steps(10) infinite">'
                + "".join(t(22, 48 + k * 60, 46, str(k), PAPER) for k in range(10)) + "</g></svg>")
    f.add(f'<rect x="0" y="616" width="1280" height="104" fill="{INK}"/>' + t(684, 670, 40, "あなたがここに来てから", PAPER, "end") + dig + t(850, 670, 40, "秒", PAPER, "start"))
    f.save(f"hero-{theme}", "画面いっぱいの顔。見ている環境と滞在時間を言い当て、心を読むと言っている")


# ---------- 1 リアクタンス ----------
def reactance():
    f = Film(11, DEEP[1])
    z = f.anim("transform", [(0, "scale(1.5)"), (.5, "scale(1)")], "transform-origin:640px 300px;", "ease-out")
    f.add(f'<g class="{z}">{eyes(f, [(0, 0, 0)], (1.2, 1.5, 6), y=90, size=290, gap=640)}</g>')
    f.show(t(640, 500, 84, "押しましたね。"), .7, 3.6)
    f.show(t(640, 500, 60, "「押さないで」と書いたのに。"), 4, 6.6)
    tag(f, 7, "心理的リアクタンス", "禁止されると、自由を取り返したくなる。")
    f.save("s1", "押しましたね。心理的リアクタンス：禁止されると自由を取り返したくなる")


# ---------- 2 読心カード ----------
def court(x, y, rank, suit, red, w=180, h=260):
    c = "#d6304f" if red else INK
    # 絵札は工場長の顔。どれも似ているのが大事
    u = 20
    face = "".join(f'<rect x="{x + w / 2 - 50 + a * u}" y="{y + 92 + b * u}" width="{u}" height="{u}" fill="{c}"/>' for a, b in ICON)
    s = {"H": "M0 -8C-6 -20 -24 -16 -22 0C-20 12 -6 18 0 26C6 18 20 12 22 0C24 -16 6 -20 0 -8Z", "D": "M0 -24L18 0L0 24L-18 0Z",
         "S": "M0 -24C-4 -14 -22 -6 -20 6C-18 16 -6 14 -4 8L-8 24H8L4 8C6 14 18 16 20 6C22 -6 4 -14 0 -24Z",
         "C": "M0 -24A10 10 0 0 0 -8 -6A10 10 0 1 0 -4 9L-8 24H8L4 9A10 10 0 1 0 8 -6A10 10 0 0 0 0 -24Z"}[suit]
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PAPER}"/>' + t(x + 16, y + 58, 52, rank, c, "start")
            + f'<path transform="translate({x + w - 36} {y + 40})" d="{s}" fill="{c}"/>{face}'
            + f'<path transform="translate({x + 34} {y + h - 34})" d="{s}" fill="{c}"/>')


def cards():
    f = Film(27, DEEP[2])
    A = [("K", "H", 1), ("Q", "C", 0), ("J", "D", 1), ("K", "C", 0), ("Q", "D", 1), ("J", "S", 0)]
    B = [("K", "D", 1), ("Q", "S", 0), ("J", "H", 1), None, ("K", "S", 0), ("Q", "H", 1)]
    X = [40 + i * 204 for i in range(6)]
    Y = 250
    f.show(t(640, 130, 60, "1枚だけ、心の中で選んでください。"), .3, 5)
    f.show(t(640, 130, 60, "選んだカードを、じっと見て。"), 5.5, 10.2)
    f.show(t(640, 130, 60, "……読んでいます。"), 11.4, 15.6)
    f.show(t(640, 130, 60, "わかりました。これですね。"), 16.2, 19.4)
    f.show(t(640, 130, 60, "あなたのカードを、抜きました。"), 20.2)
    for i, x in enumerate(X):
        o = f"transform-origin:{x + 90}px 380px;"
        a = f.anim("transform", [(0, "scaleX(1)"), (10.6 + i * .06, "scaleX(1)"), (10.8 + i * .06, "scaleX(0)")], o)
        f.add(f'<g class="{a}">{court(x, Y, *A[i])}</g>')
        # 裏面。読んでいる間に入れ替わる
        sw = [(0, "translateX(0) scaleX(0)"), (10.8 + i * .06, "translateX(0) scaleX(0)"), (11 + i * .06, "translateX(0) scaleX(1)")]
        for k, p in enumerate(([1, 0, 3, 2, 5, 4], [2, 3, 0, 1, 4, 5], [5, 1, 4, 3, 2, 0], [0, 1, 2, 3, 4, 5])):
            sw += [(11.8 + k * .9, sw[-1][1]), (12.4 + k * .9, f"translateX({(p[i] - i) * 204}px) scaleX(1)")]
        back = (f'<rect x="{x}" y="{Y}" width="180" height="260" fill="{PINK}"/><rect x="{x + 12}" y="{Y + 12}" width="156" height="236" fill="#8f2f5c"/>'
                + "".join(f'<rect x="{x + 40 + a_ * 20}" y="{Y + 80 + b * 20}" width="20" height="20" fill="{PINK}"/>' for a_, b in ICON))
        if B[i]:
            sw += [(20.2 + i * .1, sw[-1][1]), (20.4 + i * .1, "translateX(0) scaleX(0)")]
            f.add(f'<g class="{f.anim("transform", sw, o)}">{back}</g>')
            b = f.anim("transform", [(0, "scaleX(0)"), (20.4 + i * .1, "scaleX(0)"), (20.6 + i * .1, "scaleX(1)")], o)
            f.add(f'<g class="{b}">{court(x, Y, *B[i])}</g>')
        else:
            sw += [(16.4, sw[-1][1]), (17, "translate(0,-40px) scaleX(1)"), (18.2, "translate(0,-40px) scaleX(1)"), (19, "translate(0,620px) scaleX(1)")]
            sw = [(a_, v.replace("translateX(0)", "translate(0,0)").replace("translateX(", "translate(").replace("px) scaleX", "px,0) scaleX") if "translateX" in v else v) for a_, v in sw]
            f.add(f'<g class="{f.anim("transform", sw, o)}">{back}</g>')
    f.show(t(640, 620, 60, "もう、ありませんよね。"), 22.6)
    f.save("s2", "6枚の絵札から1枚を心の中で選ばせ、伏せてから1枚抜く。開くと選んだカードだけがない")


# ---------- 3 シロクマ ----------
def bear():
    f = Film(23, DEEP[3])
    f.show(t(640, 330, 64, "これから10秒間、") + t(640, 430, 64, "シロクマのことだけは、考えないで。"), .3, 4)
    for i in range(10):
        f.show(t(640, 470, 330, str(10 - i), PINK), 4.6 + i, 5.45 + i, .08)
    up = f.anim("transform", [(0, "translateY(560px)"), (14.8, "translateY(560px)"), (15.6, "translateY(0)")], "", "ease-out")
    b = ('<rect x="250" y="130" width="170" height="150" fill="#f4f7fa"/><rect x="860" y="130" width="170" height="150" fill="#f4f7fa"/>'
         '<rect x="290" y="170" width="90" height="70" fill="#c9d3dc"/><rect x="900" y="170" width="90" height="70" fill="#c9d3dc"/>'
         '<rect x="200" y="220" width="880" height="520" fill="#f4f7fa"/><rect x="200" y="220" width="880" height="26" fill="#fff"/>'
         f'<rect x="370" y="330" width="80" height="80" fill="{INK}"/><rect x="830" y="330" width="80" height="80" fill="{INK}"/><rect x="380" y="340" width="24" height="24" fill="#fff"/><rect x="840" y="340" width="24" height="24" fill="#fff"/>'
         f'<rect x="520" y="390" width="240" height="150" fill="#dfe6ec"/><rect x="590" y="400" width="100" height="60" fill="{INK}"/>')
    f.add(f'<g class="{up}">{b}</g>')
    f.show(t(640, 90, 70, "ずっと、いましたよね。"), 16.2)
    tag(f, 18.6, "皮肉過程理論", "考えまいと見張るほど、頭に浮かぶ。", bar=".86")
    f.save("s3", "10秒間シロクマのことを考えないように言われ、最後にシロクマが出てくる")


# ---------- 4 偽の記憶 ----------
WORDS = ["ベッド", "休む", "まくら", "疲れ", "夢", "夜", "毛布", "いびき", "昼寝", "あくび", "目覚め", "静か"]


def words():
    f = Film(23, DEEP[4])
    f.show(t(640, 390, 60, "いまから出る12の言葉を、覚えて。"), .3, 3)
    for i, w in enumerate(WORDS):
        a = 3.6 + i * 1.35
        f.show(t(640, 420, 150, w), a, a + 1.05, .1)
    f.show(t(640, 340, 60, "では、質問です。") + t(640, 440, 60, "「眠る」は、ありましたか。"), 20.4)
    f.save("s4", "12の言葉が1つずつ表示され、「眠る」があったかを聞かれる")


def words_answer(name, head, line, label):
    f = Film(9, DEEP[4])
    f.show(t(640, 130, 66, head), .4)
    for i, w in enumerate(WORDS):
        f.show(t(175 + i % 4 * 310, 240 + i // 4 * 95, 56, w, "#c9a9d6"), 1.4 + i * .16)
    tag(f, 5, "虚記憶", line)
    f.save(name, label)


# ---------- 5 インクのしみ ----------
def goo():
    return ('<filter id="g" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="17"/>'
            '<feColorMatrix values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 26 -11"/></filter>')


# 左半分の点。(中心からの距離, y, 大きさ) を3通り。右は鏡写し
BLOT = [[(40, 130, 120), (150, 170, 150), (270, 120, 90), (300, 260, 130), (120, 300, 170), (30, 260, 150), (210, 420, 110), (60, 470, 120), (140, 540, 60)],
        [(70, 170, 160), (210, 110, 100), (330, 190, 110), (240, 290, 160), (100, 330, 130), (20, 400, 150), (300, 440, 80), (130, 500, 120), (40, 580, 70)],
        [(20, 110, 90), (120, 220, 170), (250, 220, 120), (350, 330, 90), (190, 370, 140), (50, 330, 130), (100, 490, 140), (240, 520, 70), (20, 580, 90)]]


def blot():
    f = Film(12, PAPER, True)
    f.add(f"<defs>{goo()}</defs><g filter='url(#g)' fill='{INK}' transform='translate(0 20)'>")
    for side in (-1, 1):
        for i in range(9):
            P = [b[i] for b in BLOT]
            seq = [(0, P[0]), (3, P[0]), (4, P[1]), (7, P[1]), (8, P[2]), (11, P[2]), (12, P[0])]
            k = f.anim("transform", [(a, f"translate({640 + side * d}px,{y}px) scale({s / 100})") for a, (d, y, s) in seq], "", "ease-in-out")
            f.add(f'<circle class="{k}" r="50"/>')
    f.add("</g>" + t(640, 696, 46, "何に見えますか。", INK))
    f.save("s5", "左右対称のインクのしみが、ゆっくり形を変えている")


def reveal():
    f = Film(17, PAPER)
    bg = f.anim("opacity", [(0, 0), (4.6, 0), (6, 1)])
    f.add(f"<rect class='{bg}' width='1280' height='720' fill='#f0f0f0'/><defs>{goo()}</defs>")
    cells = [c for c in ICON]
    src = [(s * d, y, z) for (d, y, z) in BLOT[0][:5] for s in (-1, 1)]
    order = [3, 5, 0, 2, 7, 8, 4, 1, 6, 9]
    u = 92
    # しみ（ぼかして繋げた丸）→ 四角
    ink = f.anim("fill", [(0, INK), (3, INK), (4.6, PINK)])
    off = f.anim("opacity", [(0, 1), (3.6, 1), (4.4, 0)])
    on = f.anim("opacity", [(0, 0), (3.4, 0), (4.2, 1)])
    round_, square = "", ""
    for j, (x, y, z) in enumerate(src):
        a, b = cells[order[j]]
        tx, ty = 640 + (a - 2) * u, 96 + b * u + 46
        k = f.anim("transform", [(0, f"translate({640 + x}px,{y}px) scale({z / 100})"), (1, f"translate({640 + x}px,{y}px) scale({z / 100})"), (3.6, f"translate({tx}px,{ty}px) scale(.92)")], "", "ease-in-out")
        round_ += f'<circle class="{k}" r="50"/>'
        square += f'<rect x="{tx - 46}" y="{ty - 46}" width="92.5" height="92.5"/>'
    f.add(f'<g class="{off}"><g class="{ink}" filter="url(#g)">{round_}</g></g><g class="{on}"><g class="{ink}">{square}</g></g>')
    f.show(t(640, 640, 54, "見覚え、ありませんか。", INK), 5, 8.2)
    f.show(t(640, 640, 54, "このページのどこかから、見ています。", INK), 8.8, 12.6)
    f.show(t(640, 640, 70, "いま、探しましたね。", INK), 13.2)
    f.save("s5-reveal", "インクのしみが、matsubara457のGitHubアイコンに変わる")


# ---------- 6 診断 ----------
def report():
    f = Film(24, DEEP[5])
    f.show(t(640, 250, 60, "あなたを分析しています。"), .3, 7)
    f.add(f'<g class="{f.anim("opacity", [(0, 1), (7, 1), (7.2, 0)])}"><rect x="140" y="330" width="1000" height="36" fill="#3a2244"/><rect class="{f.anim("transform", [(0, "scaleX(0)"), (1, "scaleX(.1)"), (3, "scaleX(.62)"), (4.6, "scaleX(.66)"), (6.4, "scaleX(1)")], "transform-origin:140px 0;")}" x="140" y="330" width="1000" height="36" fill="{PINK}"/></g>')
    for i, s in enumerate(("押した。", "選んだ。", "考えた。", "覚えた。", "見えた。")):
        f.show(t(228 + i * 206, 460, 46, s, "#c9a9d6"), .8 + i * 1.05, 7)
    f.show(t(70, 110, 46, "診断結果", "#ffb347", "start"), 7.6)
    L = ["人に合わせるのは得意。", "でも、合わせたくない日がある。", "自分に厳しい。まだ本気を出していない、", "とも思っている。", "決めたあとで、これでよかったのかと考える。", "夜になると、急にやる気が出る。"]
    for i, (s, y, a) in enumerate(zip(L, (210, 280, 380, 450, 550, 650), (8.4, 10, 12, 13.2, 15.4, 18))):
        f.show(t(70, y, 52, s, PAPER, "start"), a)
    f.save("s6", "診断結果：" + "".join(L))


def verdict(name, head, label):
    f = Film(12, DEEP[5])
    f.show(t(640, 220, 62, head), .4, 3.6)
    f.show(t(640, 190, 62, "この診断は、") + t(640, 290, 62, "ここに来た全員に、同じ文章です。"), 4.2)
    f.show(t(640, 420, 48, "あなたの答えは、ひとつも見ていません。", "#c9a9d6"), 6.6)
    tag(f, 9, "バーナム効果", "誰にでも当てはまる話を、自分のことだと思う。")
    f.save(name, label)


# ---------- 7 底 ----------
def bottom():
    f = Film(13, DEEP[6])
    y = f.anim("transform", [(0, "translateY(-420px)"), (2.6, "translateY(0)")], "", "ease-out")
    u = 44
    f.add(f'<g class="{y}">' + "".join(f'<rect x="{530 + a * u}" y="{60 + b * u}" width="{u + .5}" height="{u + .5}" fill="{PINK}"/>' for a, b in ICON)
          + f'<rect x="600" y="72" width="12" height="20" fill="{INK}"/><rect x="668" y="72" width="12" height="20" fill="{INK}"/></g><rect y="300" width="1280" height="6" fill="#2e1533"/>')
    f.show(t(640, 400, 64, "ここが、底です。"), 3, 5.6)
    f.show(t(640, 400, 64, "心は、読んでいません。"), 6.2)
    f.show(t(640, 490, 64, "あなたが、自分で動いただけです。"), 7.6)
    f.show(t(640, 630, 46, "使ったAI 0回　JavaScript 0行", "#ffb347"), 9.8)
    f.save("s7", "ここが底です。心は読んでいません。使ったAIは0回、JavaScriptは0行")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    hero("dark"); hero("light"); reactance(); cards(); bear(); words(); blot(); reveal(); report(); bottom()
    words_answer("s4-yes", "ありませんでした。", "似た言葉の束から、脳が勝手に作った。", "「眠る」はありませんでした。虚記憶：似た言葉の束から脳が勝手に作った")
    words_answer("s4-no", "正解。ありませんでした。", "「あった」と答える人が、とても多い問題です。", "正解。「眠る」はありませんでした")
    verdict("s6-yes", "当たっていましたか。よかった。", "全員に同じ文章です。バーナム効果")
    verdict("s6-no", "1行も、当たりませんでしたか。", "全員に同じ文章です。バーナム効果")
    button("b1", "押さないでください", "#f0483e", "#8a1f1a", "#ff8a78", size=70)
    D = lambda i: (DEEP[i], "#000", "#ffffff55")
    button("b2", "カードを1枚、心で選ぶ", *D(2)); button("b3", "シロクマに会わない", *D(3)); button("b4", "記憶を試す", *D(4))
    button("b5", "インクのしみを見る", PAPER, "#b9a98f", "#ffffff", INK); button("b6", "診断結果を受け取る", *D(5)); button("b7", "底まで降りる", "#0b0510", "#4f1f45", PINK)
    for n, s in (("c4-yes", "あった"), ("c4-no", "なかった"), ("c5-face", "顔に見えた"), ("c5-animal", "生き物に見えた"), ("c5-none", "ただのしみ"),
                 ("c6-yes", "けっこう当たっている"), ("c6-no", "当たっていない")):
        button(n, s, "#ffb347", "#97590f", "#ffe0a0", INK, 130, 48)
