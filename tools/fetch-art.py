# -*- coding: utf-8 -*-
"""
fetch-art.py — 攞生成結果嘅圖 → 下載 → 壓縮去 images/

做乜？
  AI 生成出嚟係 1K 大 JPEG（每張 200-300KB），太重。
  呢個 script 會：
    1. 讀 tools/_res-*.json（每批嘅 node_id / file_name）
    2. 用 mcode-tools get_asset_url 攞下載網址
    3. 落載原始圖去 tools/raw/
    4. 場景圖縮到 640×360、選項卡縮到 480×320，存成 images/<key>.jpg（q82）

用法：
  python tools/fetch-art.py
"""
import glob
import io
import json
import os
import re
import subprocess
import sys
import urllib.request

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(HERE, 'raw')
OUT = os.path.join(ROOT, 'images')

SCENE_SIZE = (640, 360)   # 16:9
CARD_SIZE = (480, 320)    # 3:2


def node_map():
    """收集已經成功嘅 key → node_id。
    按檔案修改時間排（唔係檔名），確保「最後一次重生」嗰批 wins。"""
    out = {}
    files = sorted(glob.glob(os.path.join(HERE, '_res-*.json')), key=lambda p: os.path.getmtime(p))
    for p in files:
        txt = io.open(p, encoding='utf-8-sig').read().strip()
        if not txt:
            continue
        try:
            j = json.loads(txt)
        except ValueError:
            print('  ! 讀唔到', os.path.basename(p))
            continue
        for item in j.get('success_items') or []:
            key = os.path.splitext(item['file_name'])[0]
            key = re.sub(r'\s*\(\d+\)$', '', key)
            out[key] = item['node_id']
    return out


def download(key, node, force=False):
    raw_path = os.path.join(RAW, key + '.jpg')
    if not force and os.path.exists(raw_path) and os.path.getsize(raw_path) > 1000:
        return raw_path, True
    try:
        r = subprocess.run('mcode-tools get_asset_url ' + node,
                           shell=True, capture_output=True, text=True, timeout=180)
        url = json.loads(r.stdout.strip())['download_url']
    except Exception as e:
        print('  ! %s 攞網址失敗：%s' % (key, e))
        return None, False
    try:
        urllib.request.urlretrieve(url, raw_path)
    except Exception as e:
        print('  ! %s 下載失敗：%s' % (key, e))
        return None, False
    return raw_path, True


def main():
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    force = set()
    for a in sys.argv[1:]:
        if a.startswith('--force='):
            force = set(k.strip() for k in a.split('=', 1)[1].split(',') if k.strip())
    nodes = node_map()
    print('生成結果：%d 張' % len(nodes))
    ok = fail = 0
    for key, node in sorted(nodes.items()):
        raw_path, got = download(key, node, force=(key in force))
        if not got:
            fail += 1
            continue
        size = SCENE_SIZE if key.startswith('scene-') else CARD_SIZE
        try:
            im = Image.open(raw_path).convert('RGB')
            # 先 crop 去正確比例，再 resize（唔會拉爛）
            tw, th = size
            target = tw / th
            w, h = im.size
            if w / h > target:
                nw = int(h * target)
                im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
            else:
                nh = int(w / target)
                im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
            im = im.resize(size, Image.LANCZOS)
            p = os.path.join(OUT, key + '.jpg')
            im.save(p, 'JPEG', quality=82, optimize=True)
            ok += 1
        except Exception as e:
            print('  ! %s 轉換失敗：%s' % (key, e))
            fail += 1
    print('完成：成功 %d 張，失敗 %d 張 → %s' % (ok, fail, OUT))
    if fail:
        sys.exit(1)


if __name__ == '__main__':
    main()
