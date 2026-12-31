"""Rewrite the system chips in profile/banner.svg and fit its height to them.

Edit ROWS and run: python scripts/banner_chips.py
"""
import re
from pathlib import Path

ROWS = [
    ["PS1", "PS2", "PS3", "PSP", "VITA", "SATURN", "DREAMCAST", "PC"],
    ["FAMICOM", "SUPER FAMICOM", "N64", "GAMECUBE", "GBC", "GBA", "DS", "3DS"],
]

BANNER = Path(__file__).resolve().parent.parent / "profile" / "banner.svg"
WIDTH, TOP, BOTTOM, CHIP_H, GAP, PAD, BG = 1280, 286, 40, 34, 12, 30, "#0e0b1c"


def width(label):
    return len(label) * 13 + PAD


def chip(x, y, label):
    w = width(label)
    corners = "".join(
        f'<rect x="{cx}" y="{cy}" width="4" height="4" fill="{BG}"/>'
        for cy in (0, 30)
        for cx in (0, w - 4)
    )
    return (
        f'<g transform="translate({x} {y})">'
        f'<rect width="{w}" height="{CHIP_H}" fill="#1b1533" stroke="#3a2f63" stroke-width="2"/>'
        f'{corners}<text x="{w / 2}" y="23" text-anchor="middle">{label}</text></g>'
    )


def sub(pattern, repl, text, count):
    new, n = re.subn(pattern, lambda m: repl, text, flags=re.S)
    assert n == count, f"{pattern}: expected {count} matches, found {n}"
    return new


def main():
    parts = []
    for i, row in enumerate(ROWS):
        total = sum(map(width, row)) + GAP * (len(row) - 1)
        x, y = (WIDTH - total) // 2, TOP + i * (CHIP_H + GAP)
        assert x > 60, f"row {i + 1} is too wide"
        for label in row:
            parts.append(chip(x, y, label))
            x += width(label) + GAP
    h = TOP + len(ROWS) * CHIP_H + (len(ROWS) - 1) * GAP + BOTTOM

    text = BANNER.read_text(encoding="utf-8")
    text = sub(r'<g class="chips">.*?</g></g>', f'<g class="chips">{"".join(parts)}</g>', text, 1)
    text = sub(r'viewBox="0 0 1280 \d+" width="1280" height="\d+"', f'viewBox="0 0 1280 {h}" width="1280" height="{h}"', text, 1)
    for fill in ("glow", "scan"):
        text = sub(rf'<rect width="1280" height="\d+" fill="url\(#{fill}\)"/>', f'<rect width="1280" height="{h}" fill="url(#{fill})"/>', text, 1)
    for x, edge in ((24, 24), (1228, 1252)):
        text = sub(
            rf'<rect x="{x}" y="(?!24")\d+" width="28" height="4"/><rect x="{edge}" y="\d+" width="4" height="28"/>',
            f'<rect x="{x}" y="{h - 28}" width="28" height="4"/><rect x="{edge}" y="{h - 52}" width="4" height="28"/>',
            text, 1)
    with BANNER.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"{len(parts)} chips written, banner height {h}")


if __name__ == "__main__":
    main()
