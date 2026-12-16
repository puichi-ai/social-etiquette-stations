# -*- coding: utf-8 -*-
"""
retry-art.py — 計返仲爭幾多張未生成，砌新批次

做乜？
  圖片服務有速率限制，一次過跑 5 批會撞「request limit reached」。
  呢個 script 會：
    1. 讀 tools/_res-*.json，收集已經成功嘅 key
    2. 對照 gen-art.py 嘅完整 job 清單，砌出「未生成」嘅批次（每批 5 張）
    3. 逐批執行，中間等 70 秒

用法：
  python tools/retry-art.py --list     # 只睇未生成嘅
  python tools/retry-art.py --run      # 逐批生成（自動等）
"""
import glob
import io
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("gen_art", os.path.join(HERE, "gen-art.py"))
gen_art = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen_art)  # noqa: E402

BATCH = 5
SLEEP = 70


def succeeded():
    out = set()
    for p in sorted(glob.glob(os.path.join(HERE, '_res-*.json'))):
        txt = io.open(p, encoding='utf-8-sig').read().strip()
        if not txt or not txt.startswith('{'):
            continue
        try:
            j = json.loads(txt)
        except ValueError:
            continue
        for item in j.get('success_items') or []:
            key = os.path.splitext(item['file_name'])[0]
            out.add(re.sub(r'\s*\(\d+\)$', '', key))
    return out


def main():
    jobs = gen_art.build()
    have = succeeded()
    only = None
    force = False
    for a in sys.argv[1:]:
        if a.startswith('--only='):
            only = set(k.strip() for k in a.split('=', 1)[1].split(',') if k.strip())
            force = True
    missing = [(k, p, r) for k, p, r in jobs if k not in have]
    if only:
        missing = [(k, p, r) for k, p, r in missing if k in only]
        if force:
            # --only 模式：即使之前成功過都要重出
            missing = [(k, p, r) for k, p, r in jobs if k in only]
    print('已完成 %d / %d' % (len(have), len(jobs)))
    print('未生成：%d 張' % len(missing))
    for k, p, r in missing:
        print('  -', k)

    if '--list' in sys.argv:
        return

    chunks = [missing[i:i + BATCH] for i in range(0, len(missing), BATCH)]
    for i, chunk in enumerate(chunks):
        name = 'retry-%02d.json' % (i + 1)
        requests = [{
            "prompt": prompt,
            "aspect_ratio": ratio,
            "area": "1K",
            "output_file": key + ".jpg",
            "output_format": "jpeg",
        } for key, prompt, ratio in chunk]
        path = os.path.join(HERE, name)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({"requests": requests}, f, ensure_ascii=True, indent=1)
        print('=== %s (%d 張) ===' % (name, len(requests)))
        sys.stdout.flush()
        r = subprocess.run('mcode-tools connector call connector__matrix__generate_image --args-file "%s"' % path,
                           shell=True, capture_output=True, text=True, timeout=900)
        out = r.stdout.strip()
        with open(os.path.join(HERE, '_res-retry-%02d.json' % (i + 1)), 'w', encoding='utf-8') as f:
            f.write(out)
        try:
            print(json.loads(out).get('summary'))
        except ValueError:
            print(out[:300])
        sys.stdout.flush()
        if i < len(chunks) - 1:
            print('等 %d 秒...' % SLEEP)
            time.sleep(SLEEP)


if __name__ == '__main__':
    main()
