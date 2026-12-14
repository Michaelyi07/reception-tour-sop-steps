"""Generate the tour-route diagrams (normal + rainy-day variant) as SVG and
render them to PNG via a local Edge/Chrome headless instance (offline).

Run: python scripts/make_diagram.py
Output: diagrams/tour-route.svg/.png, diagrams/tour-route-rainy.svg/.png
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "diagrams"
BROWSERS = [
    r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
]

# 站点逐字沿用订单原文：前台 → 开放工位 → 独立办公室 → 共享空间 → 洽谈室
STOPS = [
    ("前台", "5 分钟", "迎宾与登记核对；介绍平台一句话定位"),
    ("开放工位", "8 分钟", "展示入驻企业工作场景与工位规格"),
    ("独立办公室", "8 分钟", "展示面积档位与朝向；记录访客关注点"),
    ("共享空间", "8 分钟", "展示会议/活动配套与资源对接场景"),
    ("洽谈室", "10 分钟", "落座进入需求访谈（step-05）"),
]

W, H = 1480, 400
BOX_W, BOX_H = 250, 210
GAP = 45
X0 = 40
Y = 90


def esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_svg(rainy: bool) -> str:
    title = ("参观动线示意图（雨备动线 · 连廊）" if rainy
             else "参观动线示意图")
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'font-family="Microsoft YaHei, PingFang SC, sans-serif">',
             f'<rect width="{W}" height="{H}" fill="#f8fafc"/>',
             f'<text x="{W / 2}" y="42" text-anchor="middle" font-size="22" '
             f'font-weight="bold" fill="#1f2d3d">{esc(title)}</text>',
             f'<text x="{W / 2}" y="68" text-anchor="middle" font-size="13" '
             f'fill="#64748b">招商接待与参观 SOP（虚构示意） · 全程 30-40 分钟 · '
             f'站点逐字沿用订单原文</text>']
    x = X0
    for i, (name, dur, points) in enumerate(STOPS):
        stroke = "#345c8c" if not rainy else "#2f6f5e"
        parts.append(
            f'<rect x="{x}" y="{Y}" width="{BOX_W}" height="{BOX_H}" rx="10" '
            f'fill="#ffffff" stroke="{stroke}" stroke-width="2"/>')
        parts.append(
            f'<circle cx="{x + 26}" cy="{Y + 30}" r="14" fill="{stroke}"/>'
            f'<text x="{x + 26}" cy="{Y + 30}" dy="5" text-anchor="middle" '
            f'font-size="13" fill="#fff">{i + 1}</text>')
        parts.append(
            f'<text x="{x + 50}" y="{Y + 36}" font-size="17" '
            f'font-weight="bold" fill="#1f2d3d">{esc(name)}</text>')
        parts.append(
            f'<text x="{x + 20}" y="{Y + 72}" font-size="13" '
            f'fill="{stroke}">建议时长：{esc(dur)}</text>')
        # wrap talking points at ~13 chars
        line = points
        ty = Y + 100
        while line:
            seg, line = (line[:13], line[13:]) if len(line) > 13 else (line, "")
            parts.append(
                f'<text x="{x + 20}" y="{ty}" font-size="12.5" '
                f'fill="#475569">{esc(seg)}</text>')
            ty += 20
        if i < len(STOPS) - 1:
            ax1, ax2 = x + BOX_W + 8, x + BOX_W + GAP - 8
            arrow = (f'<line x1="{ax1}" y1="{Y + BOX_H / 2}" x2="{ax2}" '
                     f'y2="{Y + BOX_H / 2}" stroke="{stroke}" '
                     f'stroke-width="2.5" marker-end="url(#arrow)"/>')
            if rainy:
                arrow = (f'<line x1="{ax1}" y1="{Y + BOX_H / 2}" x2="{ax2}" '
                         f'y2="{Y + BOX_H / 2}" stroke="{stroke}" '
                         f'stroke-width="2.5" stroke-dasharray="7,5" '
                         f'marker-end="url(#arrow)"/>')
            parts.append(arrow)
        x += BOX_W + GAP
    note = ("雨备说明：站点间改走室内连廊（虚线路径），五站顺序与讲解内容不变。"
            if rainy else
            "说明：站点顺序逐字沿用订单原文；各站建议时长与讲解要点为虚构示意。")
    parts.append(f'<text x="{W / 2}" y="{H - 22}" text-anchor="middle" '
                 f'font-size="13" fill="#64748b">{esc(note)}</text>')
    parts.append('</svg>')
    return "".join(parts)


def render(svg_path: Path, png_path: Path) -> None:
    browser = next(p for p in BROWSERS if Path(p).exists())
    with tempfile.TemporaryDirectory(prefix="p3319-svg-") as tmp:
        profile = Path(tmp) / "profile"
        html = Path(tmp) / "d.html"
        html.write_text(
            f'<!DOCTYPE html><meta charset="utf-8"><body style="margin:0">'
            f'<img src="{svg_path.as_uri()}" style="width:1480px"></body>',
            encoding="utf-8")
        cmd = [browser, "--headless", "--disable-gpu", "--no-first-run",
               f"--user-data-dir={profile}",
               f"--screenshot={png_path}", "--window-size=1480,420",
               "--hide-scrollbars", html.as_uri()]
        result = subprocess.run(cmd, capture_output=True, timeout=120)
        if result.returncode != 0 or not png_path.exists():
            raise SystemExit(f"render failed: {result.stderr[:300]}")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rainy in (("tour-route", False),
                        ("tour-route-rainy", True)):
        svg = OUT / f"{name}.svg"
        svg.write_text(build_svg(rainy), encoding="utf-8")
        render(svg, OUT / f"{name}.png")
        print(f"built {svg.name} + {name}.png")


if __name__ == "__main__":
    main()
