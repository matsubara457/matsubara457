"""コントリビューションを等角投影の街にする。1日 = 1区画、コミットが多い日ほど高いビルが建つ。

使い方:
  GITHUB_TOKEN=... python3 scripts/city.py matsubara457      # GitHubから取得して assets/city-*.svg を更新
  python3 scripts/city.py --data data.json                   # {"YYYY-MM-DD": 件数} から生成
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request

W, H = 1280, 560
TX, TY = 10.4, 5.2  # 1区画の半分の幅・高さ
THEMES = {
    "dark": dict(bg="#0a2430", lot=("#1d4450", "#14323d", "#102b35"), b=("#e0659b", "#a8406f", "#7c2c52"),
                 top=("#ffb347", "#c97f24", "#97590f"), win="#ffe3a8", ink="#fdf6e9", sub="#a9c9cc", bot=("#a5f0de", "#5fb9a5", "#469485")),
    "light": dict(bg="#cfe2df", lot=("#e6efec", "#b9cdc9", "#a6bdb9"), b=("#ec86b1", "#cf5589", "#b04272"),
                  top=("#f3c56c", "#d39c3a", "#b5822a"), win="#8f3560", ink="#123640", sub="#35565d", bot=("#86dfca", "#57b7a1", "#42998a")),
}


def fetch(user):
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": user}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(f"GraphQL error: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def render(days, theme):
    c = THEMES[theme]
    dates = sorted(days)
    first = dt.date.fromisoformat(dates[0])
    lead = (first.weekday() + 1) % 7  # 日曜はじまり
    ox, oy = 128, 196

    def iso(x, y, z=0):  # x = 週, y = 曜日
        return ox + x * TX * 1.87 + y * -TX * 1.0 + 60, oy + x * TY * 0.72 + y * TY * 2.1 - z

    def poly(pts, fill, extra=""):
        return f'<path d="M{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}Z" fill="{fill}"{extra}/>'

    def box(x, y, z0, h, cols, w=0.84):
        a, b, d, e = iso(x, y, z0 + h), iso(x + w, y, z0 + h), iso(x + w, y + w, z0 + h), iso(x, y + w, z0 + h)
        lo = lambda p: (p[0], p[1] + h)
        return poly([a, b, d, e], cols[0]) + poly([e, d, lo(d), lo(e)], cols[1]) + poly([d, b, lo(b), lo(d)], cols[2])

    out = []
    total, active, best = sum(days.values()), sum(v > 0 for v in days.values()), max(dates, key=lambda k: days[k])
    cells = []
    for i, k in enumerate(dates):
        n = i + lead
        cells.append((n // 7, n % 7, days[k], k))
    # 奥から手前へ。歩くロボットは4曜日目の通りを進む
    for row in range(7):
        for wx, wy, v, k in cells:
            if wy != row:
                continue
            out.append(box(wx, wy, -4, 4, c["lot"]))
            if not v:
                continue
            h = 12 + (13.5 if active < 180 else 7.5) * math.sqrt(min(v, 130))
            peak = k == best
            cols = c["top"] if peak else c["b"]
            out.append(box(wx, wy, 0, h, cols))
            p0, p1 = iso(wx, wy + .84), iso(wx + .84, wy + .84)
            for r in range(int((h - 6) // 10)):
                for s in range(2):
                    if (wx * 7 + wy * 3 + r * 5 + s * 11) % 4 == 0:
                        continue
                    f = .2 + s * .4
                    x = p0[0] + (p1[0] - p0[0]) * f
                    y = p0[1] + (p1[1] - p0[1]) * f - h + 5 + r * 10
                    cls = ' class="w"' if (wx + r * 3 + s) % 5 == 0 else ""
                    out.append(f'<path d="M{x:.1f},{y:.1f}l3.6,.7v5l-3.6,-.7z" fill="{c["win"]}"{cls} style="animation-delay:-{(wx * 1.7 + r) % 6:.1f}s"/>')
        if row == 5:
            sx, sy = iso(-1.5, 5.95)
            ex, ey = iso(54, 5.95)
            u = 5.2
            robot = "".join(
                f'<path d="M{x * u:.1f},{y * u:.1f}h{u}v{u}h-{u}z" fill="{c["bot"][0]}"/><path d="M{x * u + u:.1f},{y * u:.1f}l2.4,-1.4v{u}l-2.4,1.4z" fill="{c["bot"][2]}"/>'
                for x, y in [(1, 0), (2, 0), (3, 0), (0, 1), (2, 1), (4, 1), (2, 2), (1, 3), (3, 3), (2, 4)])
            eyes = f'<path d="M{1.6 * u:.1f},1.2h1.6v3h-1.6zM{3 * u:.1f},1.2h1.6v3h-1.6z" fill="#0a2430"/>'
            out.append(f'<g class="walk" style="--a:{sx - 13:.0f}px,{sy - 28:.0f}px;--b:{ex - 13:.0f}px,{ey - 28:.0f}px"><g class="hop">{robot}{eyes}</g></g>')
    vac = len(days) - active
    title = f"ビル{active}棟、空き地{vac}区画。" if active < 180 else f"ビル{active}棟。土地が足りません。"
    b = dt.date.fromisoformat(best)
    font = "'Hiragino Kaku Gothic StdN','Hiragino Sans','Yu Gothic UI','Noto Sans JP','Noto Sans CJK JP',sans-serif"
    head = (f'<text x="60" y="82" font-size="42" font-weight="800" fill="{c["ink"]}">{title}</text>'
            f'<text x="60" y="508" font-size="26" font-weight="600" fill="{c["sub"]}">一番高いビルは{b.month}月{b.day}日の{days[best]}件分。1年で{total:,}件。</text>')
    css = ("@keyframes b{0%,86%{opacity:1}88%,98%{opacity:.12}}@keyframes k{from{transform:translate(var(--a))}to{transform:translate(var(--b))}}"
           "@keyframes h{50%{transform:translateY(-4px)}}.w{animation:b 6s infinite}.walk{animation:k 46s linear infinite}.hop{animation:h .6s infinite}"
           "@media(prefers-reduced-motion:reduce){*{animation:none!important}.walk{transform:translate(var(--a))}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{title}" font-family="{font}">'
            f'<style>{css}</style><rect width="{W}" height="{H}" fill="{c["bg"]}"/>{"".join(out)}{head}</svg>')


if __name__ == "__main__":
    data = json.load(open(sys.argv[2])) if sys.argv[1] == "--data" else fetch(sys.argv[1])
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    for name in THEMES:
        with open(os.path.join(root, f"city-{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render(data, name))
    print(f"{len(data)} days, {sum(data.values())} contributions")
