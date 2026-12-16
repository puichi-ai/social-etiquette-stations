# -*- coding: utf-8 -*-
"""
build-single.py — 打包成「單一 HTML 檔」版本（圖片 base64 內嵌）

做乜？
  禮儀小站預設用相對路徑 images/*.jpg（同《小故事大次序》一樣，資料夾模式）。
  但老師想方便嘅話，一個 .html 檔傳到任何機、雙擊就玩得，唔使抄埋圖片。
  呢個 script 會：
    1. 讀 social-etiquette-stations.html
    2. 將實際會用到嘅 JPG 轉成 base64 data URI
    3. 換走 ART-SRC 區塊，輸出 禮儀小站-單機版.html

用法：
  python tools/build-single.py
"""
import base64
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'social-etiquette-stations.html')
OUT = os.path.join(ROOT, 'social-etiquette-single.html')
IMAGES = os.path.join(ROOT, 'images')


def used_keys(txt):
    """從 ART 對照表抽出真正會用到嘅圖片 key"""
    keys = []
    for name in ('SCENE_ART', 'ACT_ART', 'DIST_ART', 'EYE_ART'):
        m = re.search(r'const %s=\{([^}]*)\};' % name, txt, re.S)
        if not m:
            continue
        for v in re.findall(r':\s*"([a-z0-9\-]+)"', m.group(1)):
            if v not in keys:
                keys.append(v)
    return keys


def main():
    txt = io.open(SRC, encoding='utf-8').read()
    keys = used_keys(txt)
    if not keys:
        print('!! 搵唔到圖片清單')
        sys.exit(1)

    data = {}
    missing = []
    for k in keys:
        p = os.path.join(IMAGES, k + '.jpg')
        if not os.path.exists(p):
            missing.append(k)
            continue
        raw = open(p, 'rb').read()
        data[k] = 'data:image/jpeg;base64,' + base64.b64encode(raw).decode('ascii')

    if missing:
        print('!! 缺少圖片：%s' % ', '.join(missing))
        sys.exit(1)

    entries = ',\n'.join('  %s:"%s"' % (json_key(k), data[k]) for k in keys)
    block = '/* ART-SRC-BEGIN */\nconst ART_BASE="";\nconst ART_SRC={\n%s\n};\n/* ART-SRC-END */' % entries

    new = re.sub(r'/\* ART-SRC-BEGIN \*/.*?/\* ART-SRC-END \*/', lambda m: block, txt, flags=re.S)
    if new == txt:
        print('!! 換唔到 ART-SRC 區塊')
        sys.exit(1)

    io.open(OUT, 'w', encoding='utf-8', newline='').write(new)
    print('已產生單機版：%s' % os.path.basename(OUT))
    print('  內嵌 %d 張圖，%.2f MB' % (len(keys), len(new) / 1024 / 1024))
    print('  （原檔 %.2f MB）' % (len(txt) / 1024 / 1024))


def json_key(k):
    return '"%s"' % k


if __name__ == '__main__':
    main()
