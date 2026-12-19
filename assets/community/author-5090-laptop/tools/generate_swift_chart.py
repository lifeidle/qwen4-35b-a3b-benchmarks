"""Generate the Swift xhigh A/B chart (light + dark) for production-stack doc."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "assets" / "charts"
DARK = OUT / "dark"


def chart(dark: bool) -> str:
    if dark:
        text, muted, grid, bg = "#e6edf3", "#8b949e", "#30363d", "#0d1117"
        blue, green = "#58a6ff", "#3fb950"
        chip = "#21262d"
    else:
        text, muted, grid, bg = "#1f2328", "#57606a", "#d8dee4", "#ffffff"
        blue, green = "#0969da", "#1a7f37"
        chip = "#f0f3f6"

    W, H = 760, 360
    x0, y0, plot_w, plot_h = 90, 60, 560, 210
    rows = [
        ("输出 token（中位）", 1295, 763, "tok"),
        ("墙钟/轮（中位）", 131.0, 115.4, "s"),
        ("首字延迟（中位）", 31.4, 27.9, "s"),
        ("解码速度", 60.2, 61.3, "tok/s"),
    ]
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Official NVFP4 vs Swift NVFP4 xhigh benchmark">',
        f'<rect width="{W}" height="{H}" fill="{bg}"/>',
        f'<text x="30" y="34" font-family="sans-serif" font-size="18" font-weight="600" fill="{text}">xhigh 300K · 4 槽 · 原版 vs Swift</text>',
        f'<text x="30" y="52" font-family="sans-serif" font-size="11" fill="{muted}">Basalt 0.7.3 · spec 6 · DFlash2 · kv int8 · 3 轮中位</text>',
        f'<rect x="80" y="64" width="12" height="12" rx="2" fill="{blue}"/><text x="98" y="75" font-family="sans-serif" font-size="11" fill="{text}">官方 NVFP4</text>',
        f'<rect x="210" y="64" width="12" height="12" rx="2" fill="{green}"/><text x="228" y="75" font-family="sans-serif" font-size="11" fill="{text}">Swift NVFP4</text>',
    ]
    for i, (label, a, b, unit) in enumerate(rows):
        y = y0 + 30 + i * 50
        s.append(f'<text x="{x0-8}" y="{y+16}" text-anchor="end" font-family="sans-serif" font-size="11" fill="{muted}">{label}</text>')
        s.append(f'<rect x="{x0}" y="{y}" width="{plot_w}" height="30" rx="6" fill="{chip}"/>')
        m = max(a, b) * 1.15
        wa = plot_w * a / m
        wb = plot_w * b / m
        s.append(f'<rect x="{x0}" y="{y+2}" width="{wa:.1f}" height="12" rx="3" fill="{blue}"/>')
        s.append(f'<rect x="{x0}" y="{y+16}" width="{wb:.1f}" height="12" rx="3" fill="{green}"/>')
        s.append(f'<text x="{x0+wa+6:.1f}" y="{y+12}" font-family="sans-serif" font-size="10" fill="{blue}">{a:g}{unit}</text>')
        s.append(f'<text x="{x0+wb+6:.1f}" y="{y+26}" font-family="sans-serif" font-size="10" fill="{green}">{b:g}{unit}</text>')
    s.append(f'<text x="30" y="{H-16}" font-family="sans-serif" font-size="11" fill="{muted}">输出 −41% · 墙钟 −12% · 解码速度不变 → 收益来自少生成 token</text>')
    s.append("</svg>")
    return "\n".join(s)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DARK.mkdir(parents=True, exist_ok=True)
    (OUT / "swift-xhigh-ab.svg").write_text(chart(False), encoding="utf-8")
    (DARK / "swift-xhigh-ab.svg").write_text(chart(True), encoding="utf-8")
    print("wrote swift-xhigh-ab.svg (light + dark)")


if __name__ == "__main__":
    main()
