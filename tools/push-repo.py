# -*- coding: utf-8 -*-
"""
push-repo.py — 把《禮儀小站》project 推上 GitHub（經 GitHub MCP push_files）

做乜？
  本機冇 git / gh CLI，所以用 GitHub MCP 嘅 push_files（一次 commit 推多個檔）。

  用法：
    python tools/push-repo.py puichi-ai social-etiquette-stations main code
    python tools/push-repo.py puichi-ai social-etiquette-stations main images

  group = code   → index.html／單機版／資料夾版／README／TEACHER-GUIDE／.gitignore／tools/*.py
          images → images/*.jpg（用 Latin-1 直傳位元組，測試 GitHub 會唔會自動 base64）
"""
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TMP = os.path.join(HERE, '_gh-args.json')

# 入 Git 嘅工具腳本（_res-*.json／batch-*.json 呢啲批次記錄唔入）
TOOL_FILES = [
    'gen-art.py',        # AI 插畫 prompt 庫
    'fetch-art.py',      # 下載 + 壓縮
    'retry-art.py',      # 限速重生
    'build-single.py',   # 打包單機版
    'check-content.py',  # 題庫自查
    'push-repo.py',      # 呢個 script 本身
]


def read_text(rel):
    return io.open(os.path.join(ROOT, rel), encoding='utf-8').read()


def collect_code():
    files = [
        ('social-etiquette-stations.html', read_text('social-etiquette-stations.html')),
        ('README.md', read_text('README.md')),
        ('TEACHER-GUIDE.md', read_text('TEACHER-GUIDE.md')),
        ('.gitignore', read_text('.gitignore')),
    ]
    for t in TOOL_FILES:
        p = os.path.join(HERE, t)
        if os.path.exists(p):
            files.append(('tools/' + t, io.open(p, encoding='utf-8').read()))
    return files


def collect_single():
    return [('social-etiquette-single.html', read_text('social-etiquette-single.html'))]


def collect_index():
    return [('index.html', read_text('social-etiquette-single.html'))]


def collect_images(chunk=None, total=1):
    """位元組直傳：JSON 用 \\uXXXX 表示，GitHub 端如果自動 base64 就會變返正確圖片。"""
    all_files = []
    img_dir = os.path.join(ROOT, 'images')
    for f in sorted(os.listdir(img_dir)):
        if not f.lower().endswith('.jpg'):
            continue
        all_files.append(f)
    # 平均分幾批，每批個 args 唔好太大
    per = (len(all_files) + total - 1) // total
    part = all_files[chunk * per:(chunk + 1) * per] if chunk is not None else all_files
    out = []
    for f in part:
        raw = open(os.path.join(img_dir, f), 'rb').read()
        out.append(('images/' + f, raw.decode('latin-1')))
    return out


def main():
    if len(sys.argv) < 5:
        print(__doc__)
        sys.exit(1)
    owner, repo, branch, group = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]

    if group == 'code':
        files = collect_code()
        msg = '《禮儀小站》社交禮儀桌遊：資料夾版 + 教師指引 + AI 插畫工具鏈'
    elif group == 'single':
        files = collect_single()
        msg = '加入單機版（42 幅插畫已 base64 內嵌，1.8 MB，雙擊即玩）'
    elif group == 'index':
        files = collect_index()
        msg = '加入 index.html（單機版，供 GitHub Pages 直接遊玩）'
    elif group.startswith('images'):
        chunk, total = 0, 1
        if ':' in group:
            chunk, total = [int(x) for x in group.split(':', 1)[1].split('/')]
        files = collect_images(chunk, total)
        msg = '加入 AI 生成插畫（第 %d/%d 批，共 42 幅）' % (chunk + 1, total)
    else:
        print('! 未知 group：%s' % group)
        sys.exit(1)

    payload = {
        'owner': owner,
        'repo': repo,
        'branch': branch,
        'message': msg,
        'files': [{'path': p, 'content': c} for p, c in files],
    }
    io.open(TMP, 'w', encoding='utf-8', newline='').write(json.dumps(payload, ensure_ascii=False))
    size = os.path.getsize(TMP) / 1024 / 1024
    print('準備推 %d 個檔，args %.2f MB' % (len(files), size))
    for p, c in files[:60]:
        print('  - %-40s %8.1f KB' % (p, len(c.encode('utf-8')) / 1024))

    r = subprocess.run('mcode-tools connector call connector__github__push_files --args-file "%s"' % TMP,
                       shell=True, capture_output=True, text=True, timeout=3600)
    out = (r.stdout or '').strip()
    if not out:
        out = (r.stderr or '').strip()
    print('--- 結果 ---')
    print(out[:2000])
    sys.exit(0 if r.returncode == 0 else 1)


if __name__ == '__main__':
    main()
