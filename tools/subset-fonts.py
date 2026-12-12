#!/usr/bin/env python3
"""重新生成 Maple Mono CN 子集字体（assets/fonts/*.subset.woff2）。

页面文字改动后，新出现的汉字会回退到系统字体；想保持全站 Maple Mono 观感，
改完 index.html 跑一次本脚本即可：

    nix shell --impure --expr \
      'let pkgs = import <nixpkgs> {}; in pkgs.python3.withPackages (ps: [ ps.fonttools ps.brotli ])' \
      -c python3 tools/subset-fonts.py --src /path/to/MapleMono-CN

--src 指向解压后的 Maple Mono CN 目录（需含 MapleMono-CN-Regular.ttf /
MapleMono-CN-Bold.ttf），来自
https://github.com/subframe7536/maple-font/releases （v7.9，OFL-1.1）。
"""
import argparse
import pathlib
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "fonts"
SOURCES = ["index.html", "assets/style.css", "assets/app.js"]

# 页面之外也要保留的符号：ASCII、Latin-1、常用标点、箭头、制表符、方块、勾叉等
RANGES = [
    (0x0020, 0x007E),  # ASCII
    (0x00A0, 0x00FF),  # Latin-1（含 · × ÷）
    (0x2010, 0x2027),  # 破折号、引号、省略号、项目符号
    (0x2030, 0x203B),
    (0x2190, 0x21FF),  # 箭头
    (0x2500, 0x257F),  # 制表符
    (0x2580, 0x259F),  # 方块元素
    (0x25A0, 0x25FF),  # 几何图形（含 ▸）
    (0x2600, 0x26FF),  # 杂项符号
    (0x2700, 0x27BF),  # 装饰符号（含 ✓ ✗ ❯）
    (0x3000, 0x303F),  # CJK 标点
    (0xFF00, 0xFFEF),  # 全角形式
]


def gb2312_level1():
    """GB2312 一级汉字（3755 个常用字），保证以后改文案不用重新挑字。"""
    chars = set()
    for hi in range(0xB0, 0xD8):
        for lo in range(0xA1, 0xFF):
            try:
                chars.add(bytes([hi, lo]).decode("gb2312"))
            except UnicodeDecodeError:
                pass
    return chars


def page_chars():
    chars = set()
    for rel in SOURCES:
        path = ROOT / rel
        if path.exists():
            chars.update(path.read_text(encoding="utf-8"))
    return {c for c in chars if not c.isspace() or c == " "}


def build_unicodes():
    chars = page_chars() | gb2312_level1()
    for lo, hi in RANGES:
        chars.update(chr(cp) for cp in range(lo, hi + 1))
    return {ord(c) for c in chars}


def make_subset(src: pathlib.Path, dst: pathlib.Path, unicodes):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]  # 保留 Maple Mono 的连字与 CJK 特性
    opts.hinting = False
    opts.desubroutinize = True
    opts.notdef_outline = True
    opts.name_IDs = [1, 2, 3, 4, 6, 13, 14]
    opts.drop_tables += ["DSIG"]

    font = subset.load_font(str(src), opts)
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=unicodes)
    sub.subset(font)
    subset.save_font(font, str(dst), opts)
    return dst


def missing_chars(dst: pathlib.Path, wanted):
    cmap = TTFont(str(dst)).getBestCmap()
    return sorted(chr(cp) for cp in wanted if cp not in cmap)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="Maple Mono CN 字体目录")
    args = ap.parse_args()
    src_dir = pathlib.Path(args.src).expanduser().resolve()
    OUT.mkdir(parents=True, exist_ok=True)

    unicodes = build_unicodes()
    page = {ord(c) for c in page_chars()}
    print(f"字符集：{len(unicodes)} 个码位（其中页面实际用到 {len(page)} 个）")

    for weight in ("Regular", "Bold"):
        src = src_dir / f"MapleMono-CN-{weight}.ttf"
        if not src.exists():
            sys.exit(f"缺少 {src}")
        dst = OUT / f"MapleMonoCN-{weight}.subset.woff2"
        make_subset(src, dst, unicodes)
        missing = missing_chars(dst, page)
        print(f"{dst.name}: {dst.stat().st_size / 1024:.0f} KiB，页面缺字 {len(missing)} 个"
              + (f" -> {''.join(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
