# -*- coding: utf-8 -*-
"""
fix-repo-images.py — 修正 GitHub 倉庫入面損壞嘅插畫

做乜？
  GitHub MCP 連接器上載時會把 content 做 UTF-8 編碼，令 jpg 二進位被展開成壞檔。
  所以：
    1. 刪走遠端 images/*.jpg（壞檔）
    2. 改推 images/art-NN.js（base64 文字圖庫，純 ASCII，唔會損壞）

用法：python tools/fix-repo-images.py
"""
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARGS = os.path.join(HERE, '_gh-args.json')
OWNER = 'puichi-ai'
REPO = 'social-etiquette-stations'
BRANCH = 'main'


def call(tool, args, timeout=900):
    io.open(ARGS, 'w', encoding='utf-8', newline='').write(json.dumps(args, ensure_ascii=False))
    r = subprocess.run('mcode-tools connector call %s --args-file "%s"' % (tool, ARGS),
                       shell=True, capture_output=True, timeout=timeout)
    out = (r.stdout or b'').decode('utf-8', 'replace').strip()
    if not out:
        out = (r.stderr or b'').decode('utf-8', 'replace').strip()
    return out


def main():
    # 1. 刪走遠端壞圖
    tree = json.loads(json.loads(call('connector__github__get_repository_tree',
                                       {'owner': OWNER, 'repo': REPO, 'branch': BRANCH, 'recursive': True}))[0]['text'])
    jpgs = [e['path'] for e in tree['tree'] if e['type'] == 'blob' and e['path'].startswith('images/')
            and e['path'].endswith('.jpg')]
    print('遠端要刪嘅壞 jpg：%d 張' % len(jpgs))
    for p in jpgs:
        out = call('connector__github__delete_file',
                   {'owner': OWNER, 'repo': REPO, 'branch': BRANCH, 'path': p,
                    'message': '移除損壞嘅插畫（改用 base64 圖庫）'})
        ok = 'error' not in out.lower()
        print('  %-34s %s' % (p, '刪除 OK' if ok else out[:80]))
        sys.stdout.flush()

    # 2. 推 base64 圖庫
    img_dir = os.path.join(ROOT, 'images')
    arts = sorted(f for f in os.listdir(img_dir) if f.startswith('art-') and f.endswith('.js'))
    print('推 base64 圖庫：%d 個檔' % len(arts))
    for f in arts:
        content = io.open(os.path.join(img_dir, f), encoding='utf-8').read()
        out = call('connector__github__create_or_update_file',
                   {'owner': OWNER, 'repo': REPO, 'branch': BRANCH,
                    'path': 'images/' + f, 'content': content,
                    'message': '加入 base64 插畫圖庫 %s（GitHub Pages 版用）' % f})
        ok = 'error' not in out.lower()
        print('  images/%-14s %6.1f KB  %s' % (f, len(content.encode('utf-8')) / 1024,
                                                'OK' if ok else out[:120]))
        sys.stdout.flush()


if __name__ == '__main__':
    main()
