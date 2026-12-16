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
    'build-web.py',      # 打包 Pages 版（index.html + art-*.js）
    'check-content.py',  # 題庫自查
    'add-values.py',     # 批量加入 vals（價值觀扣連）同 sum（本題小結）
    'push-repo.py',      # 呢個 script 本身
    'fix-repo-images.py',  # 遠端插畫修正（base64 圖庫）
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
    """GitHub Pages 用 index.html（由 build-web.py 產生：載入 images/art-*.js 圖庫）。"""
    return [('index.html', read_text('index.html'))]


def collect_images(chunk=None, max_bytes=180 * 1024):
    """位元組直傳：JSON 用 \\uXXXX 表示，connector 會自動 base64，GitHub 收到真 JPEG。

    依總位元組切成多批，每批細過 connector 上限；chunk=None 代表全部一次過（會爆）。
    """
    img_dir = os.path.join(ROOT, 'images')
    files = sorted(f for f in os.listdir(img_dir) if f.lower().endswith('.jpg'))
    sizes = dict((f, os.path.getsize(os.path.join(img_dir, f))) for f in files)

    batches, cur, size = [[]], 0, 0
    for f in files:
        if size + sizes[f] > max_bytes and batches[-1]:
            batches.append([])
            size = 0
        batches[-1].append(f)
        size += sizes[f]

    out = []
    for b in (batches if chunk is None else [batches[chunk]]):
        for f in b:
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
        msg = '《禮儀小站》：加入十二種首要價值觀扣連同每題小結，更新教師指引'
    elif group == 'single':
        files = collect_single()
        msg = '加入單機版（43 幅插畫已 base64 內嵌，1.85 MB，雙擊即玩）'
    elif group == 'index':
        files = collect_index()
        msg = '更新 index.html（GitHub Pages 版：加入十二種首要價值觀扣連）'
    elif group.startswith('images'):
        chunk = int(group.split(':')[1]) if ':' in group else None
        files = collect_images(chunk)
        msg = '加入 AI 生成插畫（%d 幅，第 %s 批）' % (len(files), (chunk + 1) if chunk is not None else '全部')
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
