#!/usr/bin/env python3
"""
bake_opencanopy_font.py — 把 TTF 烘焙成 OpenCanopy 图形启动菜单的位图字体。

OpenCanopy（OpenCore 的图形 picker）不支持 TTF：它只加载
EFI/OC/Resources/Font/Font_1x.bin+png 与 Font_2x.bin+png，格式为
AngelCode BMFont v3 二进制（灰度 PNG 图集 + .bin 度量，字形的红色通道当 alpha 用）。

关键约束（来自 OpenCorePkg Platform/OpenCanopy/BitmapFont.c / GuiApp.c）：
  * max(yoffset + height) 必须恰好等于 (BOOT_ENTRY_LABEL_HEIGHT -
    BOOT_ENTRY_LABEL_TEXT_OFFSET) * Scale = 10 * Scale，否则 "Font init failed"，
    整个图形菜单起不来；
  * 渲染缓冲高度 = 10*Scale + 2*Scale，字形 yoffset ≥ -2*Scale（否则顶部被裁切）；
  * 所有字形 xoffset 固定为 0（避免 GuiGetLabel 首字符回读图集左邻像素）；
  * 字符 id 必须升序且唯一；仅支持单页图集；.bin ≤ 2 MB。

排版策略：以汉字的基线关系定全局 shift（汉字恰好占满 24 行框），
少数溢出字形（变音符、降部）做轻微纵向压缩（squeeze），不做大面积裁切。

用法：
    python3 tools/bake_opencanopy_font.py [--probe]

默认从 EFI/OC/Resources/Font/LXGWWenKaiMono-Regular.ttf 生成
Font_1x.bin/png（字形高 12 px）与 Font_2x.bin/png（24 px）。
"""

import argparse
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parent.parent
TTF_PATH = REPO / "EFI/OC/Resources/Font/LXGWWenKaiMono-Regular.ttf"
OUT_DIR = REPO / "EFI/OC/Resources/Font"

# 每档缩放的烘焙参数：em 像素、底部边缘预算、允许的最小 yoffset
SCALES = {
    1: {"em": 12, "budget": 10, "top": -2, "atlas_w": 1024},
    2: {"em": 24, "budget": 20, "top": -4, "atlas_w": 2048},
}

# BMFont v3 头部字段（与 OcBinaryData 原字体保持一致）
BMF_BITFIELD = 0xC0  # smooth + unicode（OpenCore 不校验，仅记录）
BMF_COMMON_CHANNELS = (0, 4, 4, 4)  # alpha/red/green/blue（渲染只读红色通道）


def build_charset():
    """候选码点：ASCII + Latin-1 + 常用标点 + CJK 标点 + 全角 + GB2312 一级汉字。"""
    cps = set(range(0x20, 0x7F))          # ASCII 可见字符
    cps.update(range(0xA0, 0x100))        # Latin-1 补充
    cps.update(range(0x2010, 0x2028))     # 常用标点
    cps.update(range(0x2030, 0x205F))
    cps.update({0x20AC, 0x2103, 0x2122, 0x2190, 0x2192, 0x2264, 0x2265})
    cps.update(range(0x3000, 0x3040))     # CJK 标点
    cps.update(range(0xFF01, 0xFF5E))     # 全角形式
    for cp in range(0x4E00, 0x9FA6):      # GB2312 一级+二级汉字（6763 字）
        try:
            b = chr(cp).encode("gb2312")
        except UnicodeEncodeError:
            continue
        if 0xB0 <= b[0] <= 0xF7:
            cps.add(cp)
    # 剔除组合调号 U+302A-302F 与软连字符：纵向跨度异常且引导项用不到
    cps -= set(range(0x302A, 0x3030)) | {0x00AD}
    return sorted(cps)


def render_glyph(font, ch, em):
    """渲染单个字形，返回 (PIL 位图, xadv, ink_top_rel_baseline, left_bearing)。

    空字形（空格或字体缺失）返回 (None, xadv, 0, 0)。
    以 anchor='ls' 画在 (pad, pad)，即 (pad, pad) 就是基线原点。
    """
    pad = em * 2
    canvas = Image.new("L", (em * 4, em * 4), 0)
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, pad), ch, font=font, fill=255, anchor="ls")
    xadv = int(round(font.getlength(ch)))
    bbox = canvas.getbbox()
    if bbox is None:
        return None, xadv, 0, 0
    x0, y0, x1, y1 = bbox
    bmp = canvas.crop(bbox)
    return bmp, xadv, y0 - pad, x0 - pad


def bake_scale(scale, codepoints, probe=False):
    cfg = SCALES[scale]
    em, budget, top = cfg["em"], cfg["budget"], cfg["top"]
    font = ImageFont.truetype(str(TTF_PATH), em)

    glyphs = []          # [cp, bmp, xadv, ink_top, left_bearing]
    missing = []
    for cp in codepoints:
        bmp, xadv, ink_top, lbear = render_glyph(font, chr(cp), em)
        if bmp is None and not chr(cp).isspace():
            missing.append(cp)
        glyphs.append([cp, bmp, xadv, ink_top, lbear])

    # 全局 shift 由汉字定基线：最深汉字正好落在 budget 上
    hanzi_bottoms = [g[3] + g[1].height for g in glyphs
                     if g[1] is not None and 0x4E00 <= g[0] <= 0x9FFF]
    max_bottom = max(hanzi_bottoms) if hanzi_bottoms else max(
        g[3] + g[1].height for g in glyphs if g[1] is not None)
    shift = budget - max_bottom

    if probe:
        tops = [g[3] + shift for g in glyphs if g[1] is not None]
        heights = sorted((g[1].height for g in glyphs if g[1]), reverse=True)[:5]
        print(f"[{scale}x] em={em} shift={shift} 缺字 {len(missing)}: "
              f"{[hex(c) for c in missing[:10]]}")
        print(f"[{scale}x] 平移后 yoff 范围 {min(tops)}..{max(tops)} (顶限 {top})，"
              f"最高字形 top5: {heights}")

    squeezed = clamped = 0
    records = []         # (cp, raw, w, h, yoff, xadv)
    for cp, bmp, xadv, ink_top, lbear in glyphs:
        if bmp is None:
            records.append((cp, b"", 0, 0, 0, xadv))
            continue
        yoff = ink_top + shift
        img = bmp
        if yoff < top:                       # 顶部越界：下移到顶限
            yoff = top
            clamped += 1
        if yoff + img.height < 0:            # BmfConstruct 要求 yoff+h >= 0
            yoff = -img.height               # （高置小符号不能整颗悬在行框上方）
            clamped += 1
        h_max = budget - yoff                # 底部预算内的最大高度
        if img.height > h_max:               # 轻微纵向压缩保住降部形状
            img = img.resize((img.width, h_max), Image.LANCZOS)
            squeezed += 1
        x0 = max(0, lbear)                   # xoffset 恒为 0，左轴承接进位图
        if lbear < 0:
            img = img.crop((-lbear, 0, img.width, img.height))
        w = max(img.width + x0, xadv)        # 位图覆盖 [0, w)，含右侧留白
        pad_bmp = Image.new("L", (w, img.height), 0)
        pad_bmp.paste(img, (x0, 0))
        records.append((cp, pad_bmp.tobytes(), w, img.height, yoff, xadv))

    if probe:
        print(f"[{scale}x] 顶部下移 {clamped} 个，纵向压缩 {squeezed} 个")

    # ---- 图集排布（shelf packing，字形间距 1px）----
    cells = []
    for cp, raw, w, h, _, _ in records:
        if h == 0 or w == 0:
            continue
        cells.append([cp, w, h, raw])
    cells.sort(key=lambda c: (-c[2], c[0]))
    atlas_w = cfg["atlas_w"]
    gap, margin = 1, 1
    x, y, shelf_h, atlas_h = margin, margin, 0, 0
    for c in cells:
        if x + c[1] + gap > atlas_w - margin:
            x = margin
            y += shelf_h + gap
            shelf_h = 0
        c += [x, y]                          # cells[i] = [cp, w, h, raw, px, py]
        x += c[1] + gap
        shelf_h = max(shelf_h, c[2])
        atlas_h = max(atlas_h, y + c[2] + margin)
    atlas = Image.new("L", (atlas_w, atlas_h), 0)
    pos = {}
    for cp, w, h, raw, px, py in cells:
        atlas.paste(Image.frombytes("L", (w, h), raw), (px, py))
        pos[cp] = (px, py)

    # ---- 生成 .bin（BMFont v3 二进制）----
    def block(btype, payload):
        return bytes([btype]) + struct.pack("<I", len(payload)) + payload

    out = bytearray(b"BMF\x03")
    out += block(1, struct.pack(
        "<HBBHBBBBBBBB", budget, BMF_BITFIELD, 0, 100, 1, 0, 0, 0, 0, 1, 1, 0
    ) + b"\x00")
    out += block(2, struct.pack(
        "<HHHHHBBBBB", em + 2, 9 * scale, atlas_w, atlas_h, 1, 0,
        *BMF_COMMON_CHANNELS
    ))
    page_name = f"Font_{scale}x.png".encode()
    out += block(3, page_name + b"\x00")

    chars = []
    for cp, raw, w, h, yoff, xadv in sorted(records, key=lambda r: r[0]):
        px, py = pos.get(cp, (0, 0))
        chars.append(struct.pack(
            "<IHHHHhhhBB", cp, px, py, w, h, 0, yoff, xadv, 0, 15
        ))
    out += block(4, b"".join(chars))
    assert len(out) <= 2 * 1024 * 1024, "BMF 超过 2 MB 上限"

    # ---- 落盘 ----
    bin_path = OUT_DIR / f"Font_{scale}x.bin"
    png_path = OUT_DIR / f"Font_{scale}x.png"
    bin_path.write_bytes(bytes(out))
    atlas.save(png_path)
    print(f"[{scale}x] {bin_path.name} {len(out)} B / {png_path.name} "
          f"{atlas_w}x{atlas_h}, {len(records)} 字形")

    validate(bin_path, atlas_w, atlas_h, budget, top)
    return atlas, pos, records


def validate(bin_path, atlas_w, atlas_h, budget, top):
    """按 BitmapFont.c 的规则复核生成的 .bin。"""
    d = bin_path.read_bytes()
    assert d[:4] == b"BMF\x03"
    pos, blocks = 4, {}
    while pos < len(d):
        btype, size = d[pos], struct.unpack_from("<I", d, pos + 1)[0]
        blocks.setdefault(btype, b"")
        blocks[btype] += d[pos + 5:pos + 5 + size]
        pos += 5 + size
    assert 1 in blocks and 2 in blocks and 3 in blocks and 4 in blocks
    lh, base, sw, sh, pages = struct.unpack_from("<HHHHH", blocks[2])
    assert pages == 1, pages
    assert sw == atlas_w and sh == atlas_h
    chars = blocks[4]
    assert len(chars) % 20 == 0
    n = len(chars) // 20
    ids, max_bottom = [], -1
    for i in range(n):
        cid, x, y, w, h, xo, yo, xa, pg, ch = struct.unpack_from(
            "<IHHHHhhhBB", chars, i * 20
        )
        ids.append(cid)
        assert 0 <= yo + h <= 65535 and 0 <= xo + w <= 65535
        assert xo == 0 and xa >= 0
        assert x + w <= atlas_w and y + h <= atlas_h
        assert yo >= top or h == 0, (cid, yo)
        max_bottom = max(max_bottom, yo + h)
    assert ids == sorted(ids) and len(ids) == len(set(ids))
    assert max_bottom == budget, max_bottom
    print(f"    validate OK: {n} 字形, max(yoff+h)={max_bottom} == {budget}")


def make_preview(atlas, pos, records, scale, text, zoom=4):
    """手动逐字拼一行预览图（模拟 OpenCanopy 的画法），便于肉眼检查。"""
    pen, rows = 0, []
    glyphs = []
    for ch in text:
        cp = ord(ch)
        rec = next((r for r in records if r[0] == cp), None)
        if rec is None or rec[3] == 0:
            pen += 12 * scale if rec is None else rec[5]
            continue
        glyphs.append((rec, pen))
        pen += rec[5]
    width = pen + 8 * scale
    height = 14 * scale
    img = Image.new("L", (width, height), 0)
    for rec, px in glyphs:
        cp, raw, w, h, yoff, xadv = rec
        gx, gy = pos[cp]
        crop = atlas.crop((gx, gy, gx + w, gy + h))
        img.paste(crop, (px + 2 * scale, yoff + 2 * scale))
    return img.resize((img.width * zoom, img.height * zoom), Image.NEAREST)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true", help="只打印度量统计")
    args = ap.parse_args()

    if not TTF_PATH.exists():
        sys.exit(f"找不到字体: {TTF_PATH}")
    codepoints = build_charset()
    print(f"字符集: {len(codepoints)} 个码点 (U+{codepoints[0]:04X}..U+{codepoints[-1]:04X})")

    if args.probe:
        for scale in sorted(SCALES):
            cfg = SCALES[scale]
            font = ImageFont.truetype(str(TTF_PATH), cfg["em"])
            probe_glyphs(font, scale, codepoints)
        return

    for scale in sorted(SCALES):
        atlas, pos, records = bake_scale(scale, codepoints, probe=True)
        prev = make_preview(atlas, pos, records, scale,
                            "macOS  Windows 11  霞鹜文楷  睡眠唤醒正常")
        prev_path = Path(f"/tmp/font_preview_{scale}x.png")
        prev.save(prev_path)
        print(f"    预览图: {prev_path}")


def probe_glyphs(font, scale, codepoints):
    cfg = SCALES[scale]
    em, budget, top = cfg["em"], cfg["budget"], cfg["top"]
    ascent, descent = font.getmetrics()
    tops, bottoms, missing = [], [], []
    hz_bottoms = []
    for cp in codepoints:
        bmp, xadv, ink_top, lbear = render_glyph(font, chr(cp), em)
        if bmp is None:
            if not chr(cp).isspace():
                missing.append(cp)
            continue
        tops.append(ink_top)
        bottoms.append(ink_top + bmp.height)
        if 0x4E00 <= cp <= 0x9FFF:
            hz_bottoms.append(ink_top + bmp.height)
    shift = budget - max(hz_bottoms)
    over_top = sum(1 for t in tops if t + shift < top)
    over_bottom = sum(1 for b in bottoms if b + shift > budget)
    print(f"[{scale}x] em={em} ascent={ascent} descent={descent} shift={shift}")
    print(f"[{scale}x] yoff 平移后 {min(tops) + shift}..{max(tops) + shift} "
          f"(顶限 {top})；顶部越界 {over_top} 个，底部越界 {over_bottom} 个")
    print(f"[{scale}x] 缺字 {len(missing)}: {[hex(c) for c in missing[:12]]}")


if __name__ == "__main__":
    main()
