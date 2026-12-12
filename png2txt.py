#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""正向：把图片 (png / jpg / 任意二进制文件) 编码成 base64 文本 txt。

用法:
    python png2text.py <image> [out.txt]
    python png2text.py a.png            # 生成 a.png.txt
    python png2text.py a.jpg out.txt

txt 格式（两行）:
    第 1 行: 原文件名
    第 2 行: base64 编码的文件二进制内容
逆向还原请用 png2text_invert.py。
"""

import base64
import os
import sys


def encode_file(src: str, dst: str) -> None:
    with open(src, "rb") as f:
        data = f.read()
    b64 = base64.b64encode(data).decode("ascii")
    name = os.path.basename(src)
    with open(dst, "w", encoding="ascii") as f:
        f.write(name + "\n")
        f.write(b64 + "\n")
    print(f"[png2text] {src} ({len(data)} bytes) -> {dst} ({len(b64)} chars)")


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    src = sys.argv[1]
    if not os.path.isfile(src):
        print(f"[png2text] 错误: 找不到文件 {src}")
        sys.exit(1)
    dst = sys.argv[2] if len(sys.argv) > 2 else src + ".txt"
    encode_file(src, dst)


if __name__ == "__main__":
    main()
