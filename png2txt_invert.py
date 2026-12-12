#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逆向：把 png2text.py 生成的 base64 txt 还原成原始图片文件。

用法:
    python png2text_invert.py <txt> [out_file]
    python png2text_invert.py a.png.txt          # 还原为 txt 第 1 行记录的原文件名
    python png2text_invert.py a.png.txt b_copy.png

txt 格式（两行）:
    第 1 行: 原文件名
    第 2 行: base64 编码的文件二进制内容
"""

import base64
import os
import sys


def decode_file(src: str, dst: str | None) -> None:
    with open(src, "r", encoding="ascii") as f:
        lines = f.read().splitlines()
    if len(lines) < 2:
        print(f"[png2text_invert] 错误: {src} 格式不对，至少需要两行（文件名 + base64）")
        sys.exit(1)
    name = lines[0].strip()
    # 复制或自动折行可能引入空白，其他非法字符仍由严格解码检查。
    b64 = "".join("".join(lines[1:]).split())
    if not b64:
        sys.exit("[png2text_invert] 错误: base64 内容为空")
    try:
        data = base64.b64decode(b64, validate=True)
    except Exception as e:
        print(f"[png2text_invert] 错误: base64 解码失败: {e}")
        sys.exit(1)
    out = dst if dst is not None else name
    if not out:
        print("[png2text_invert] 错误: txt 中未记录原文件名，请手动指定输出路径")
        sys.exit(1)
    with open(out, "wb") as f:
        f.write(data)
    print(f"[png2text_invert] {src} -> {out} ({len(data)} bytes)")


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    src = sys.argv[1]
    if not os.path.isfile(src):
        print(f"[png2text_invert] 错误: 找不到文件 {src}")
        sys.exit(1)
    dst = sys.argv[2] if len(sys.argv) > 2 else None
    decode_file(src, dst)


if __name__ == "__main__":
    main()
