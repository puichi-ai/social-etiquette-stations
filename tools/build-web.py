# -*- coding: utf-8 -*-
"""
build-web.py — 打包「GitHub Pages 版」（index.html + images/art-*.js）

做乜？
  GitHub MCP 連接器上載檔案時會把 content 字串做 UTF-8 編碼，
  所以二進位（jpg）直傳會被「展開」成壞檔（ff d8 → c3 bf c3 98）。
  為咗令 GitHub Pages 版嘅插畫正常顯示，改用 base64 文字圖庫：
    index.html        ← 遊戲本身（<head> 載入 art-01.js … art-NN.js）
    images/art-NN.js  ← window.ART_B64 = { "scene-gift": "data:image/jpeg;base64,…" }

  本機版（social-etiquette-stations.html + images/*.jpg）唔受影響：
  冇 art-*.js 就唔會觸發 ART_B64，繼續行 images/。

用法：
  python tools/build-web.py
"""
import base64
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'social-etiquette-stations.html')
OUT_HTML = os.path.join(ROOT, 'index.html')
IMAGES = os.path.join(ROOT, 'images')
CHUNK_BYTES = 260 * 1024      # 每個 art-NN.js 大約大細（遠低過 connector 500 KB 上限）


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

    # ---- 分批，每批細過 CHUNK_BYTES ----
    chunks, cur, size = [], [], 0
    for k in keys:
        n = len(data[k])
        if cur and size + n > CHUNK_BYTES:
            chunks.append(cur)
            cur, size = [], 0
        cur.append(k)
        size += n
    if cur:
        chunks.append(cur)

    # 順手清走舊嘅 art-*.js
    for f in os.listdir(IMAGES):
        if f.startswith('art-') and f.endswith('.js'):
            os.remove(os.path.join(IMAGES, f))

    names = []
    for i, chunk in enumerate(chunks, 1):
        name = 'art-%02d.js' % i
        names.append(name)
        entries = ',\n'.join('"%s":"%s"' % (k, data[k]) for k in chunk)
        body = ('/* 圖庫 %d／%d：AI 生成插畫（base64） */\n'
                'window.ART_B64=window.ART_B64||{};\n'
                'Object.assign(window.ART_B64,{\n%s\n});\n' % (i, len(chunks), entries))
        io.open(os.path.join(IMAGES, name), 'w', encoding='utf-8', newline='').write(body)

    # ---- index.html：喺 <head> 插入 art-*.js ----
    tags = '\n'.join('<script src="images/%s"></script>' % n for n in names)
    inject = '\n<!-- 插畫圖庫（base64；GitHub Pages 版用，本機版冇呢幾個檔） -->\n%s\n' % tags
    m = re.search(r'<head[^>]*>', txt)
    if not m:
        print('!! 搵唔到 <head>')
        sys.exit(1)
    out = txt[:m.end()] + inject + txt[m.end():]
    io.open(OUT_HTML, 'w', encoding='utf-8', newline='').write(out)

    total = sum(os.path.getsize(os.path.join(IMAGES, n)) for n in names)
    print('已產生 Pages 版：index.html（%.2f MB）＋ %d 個 art-*.js（共 %.2f MB）'
          % (os.path.getsize(OUT_HTML) / 1024 / 1024, len(names), total / 1024 / 1024))
    for n in names:
        print('   images/%-12s %7.1f KB' % (n, os.path.getsize(os.path.join(IMAGES, n)) / 1024))


if __name__ == '__main__':
    main()
