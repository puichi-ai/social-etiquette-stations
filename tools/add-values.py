# -*- coding: utf-8 -*-
"""
add-values.py — 為每條題目加上「連到嘅價值觀」vals 同「本題小結」sum

做乜？
  教育局《價值觀教育》訂明學校應培育學生十二種首要的價值觀和態度：
  堅毅、尊重他人、責任感、國民身份認同、承擔精神、誠信、仁愛、守法、
  同理心、勤勞、團結、孝親。
  呢個 script 會喺題庫每一條題目嘅 hint 後面插入：
    vals:["尊重他人","仁愛"]     ← 扣連到嘅價值觀
    sum:"……"                     ← 本題小結（一句話）

  （一次過做，之後 HTML 本身已經有呢兩個欄位，唔使再行呢個 script。）

用法：python tools/add-values.py
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'social-etiquette-stations.html')

# id -> (values[], 小結)
MAP = {
    # ---- 生日會：多謝 ----
    'b1': (['benevolence', 'integrity'], "收到禮物要講「多謝」，顯示你珍惜對方嘅心意。"),
    'b2': (['respect', 'benevolence'], "用兩隻手接過禮物，係對送禮物嘅人嘅尊重。"),
    'b3': (['integrity'], "未拆之前先講「多謝」，先表達到你係真心嘅。"),
    'b4': (['benevolence', 'unity'], "主動送禮物俾朋友，係你同大家分享關心。"),
    # ---- 請人幫手：唔該 ----
    'p1': (['respect', 'empathy'], "請人幫手要講「唔該」，唔好淨係指住就要人幫。"),
    'p2': (['respect', 'empathy'], "請老師幫手要講「唔該」，唔好淨係用手指住。"),
    'p3': (['benevolence', 'integrity'], "別人幫你攞嘢，要望住對方笑一笑講「多謝」。"),
    'p4': (['perseverance', 'empathy'], "需要幫手要主動開口講，唔好唔出聲等。"),
    # ---- 聖誕節：聖誕快樂 ----
    'c1': (['benevolence', 'respect'], "主動同老師講「聖誕快樂」，係關心亦係有禮貌。"),
    'c2': (['respect'], "見到同學揮揮手笑一笑，大家都知道你打招呼。"),
    'c3': (['integrity', 'benevolence'], "收咗禮物要講「多謝」，唔好淨係收唔講。"),
    'c4': (['empathy', 'integrity'], "回祝福要睇清楚係聖誕定新年，講錯咗就唔啱。"),
    # ---- 農曆新年：新年快樂 ----
    'l1': (['identity', 'benevolence'], "新年同同學講「新年快樂」，係香港人過新年的習慣。"),
    'l2': (['identity', 'integrity'], "老師祝福你，回一句「恭喜發財」就啱晒。"),
    'l3': (['respect', 'filial'], "利是通常係長輩派嘅，要用兩隻手接，再講「多謝」。"),
    'l4': (['filial', 'respect'], "同老師拜年要拱手微笑講「新年快樂，多謝老師」。"),
    # ---- 分享食物 ----
    's1': (['benevolence', 'unity'], "分食物俾同學，係學識同大家分享。"),
    's2': (['empathy', 'benevolence'], "留意到同學攞唔到水，攞杯水遞俾佢。"),
    's3': (['respect', 'benevolence'], "遞食物俾人要講「請你食」，唔係淨係遞。"),
    's4': (['diligence', 'unity'], "三個同學都要分，耐心逐個遞，唔可以只顧自己。"),
    # ---- 早晨／再見 ----
    'g1': (['respect', 'filial'], "返學見到老師主動講「早晨」，係尊敬老師。"),
    'g2': (['respect'], "離開時講「再見」，唔好靜靜咁走咗。"),
    'g3': (['integrity', 'respect'], "老師同你講早晨，你都要回一句。"),
    'g4': (['respect'], "離開時望住對方揮揮手講「再見」。"),
    # ---- 一臂之遙 ----
    'd1': (['empathy', 'respect'], "傾偈保持一臂之遙，唔好黐埋一齊，顧住對方感受。"),
    'd2': (['empathy', 'respect'], "同老師傾偈一樣要保持距離，唔好貼住人哋。"),
    'd3': (['law', 'empathy'], "排隊要守規矩，保持一臂之遙就唔會撞到人。"),
    # ---- 眼神接觸 ----
    'e1': (['respect', 'empathy'], "同人傾偈要望住對方，咁先顯得有禮貌。"),
    'e2': (['empathy', 'respect'], "有人邀請你，要望住對方嘅眼睛先答。"),
    'e3': (['empathy'], "有人同你講嘢，就望住佢，唔好望地下。"),
    # ---- 聽指令 ----
    'i1': (['responsibility', 'commitment'], "聽清楚指令就去做，做自己份工。"),
    'i2': (['responsibility'], "聽指令揀返啱嘅嘢，唔可以隨便揀。"),
    'i3': (['responsibility', 'diligence'], "「綠色嘅杯」要聽得仔細，認真先做得到。"),
}


def main():
    txt = io.open(HTML, encoding='utf-8').read()
    if 'vals:[' in txt:
        print('! 已經加咗 vals，唔使再行')
        return

    done = set()

    def repl(m):
        qid = m.group(2)
        if qid not in MAP:
            return m.group(0)
        vals, sm = MAP[qid]
        done.add(qid)
        vs = ','.join('"%s"' % v for v in vals)
        return '%s, vals:[%s], sum:"%s"' % (m.group(1), vs, sm)

    pat = re.compile(r'(\{id:"([a-z]\d)"[\s\S]*?hint:"[^"]*")')
    new = pat.sub(repl, txt)
    if len(done) != len(MAP):
        missing = sorted(set(MAP) - done)
        print('!! 漏咗：%s' % ', '.join(missing))
        sys.exit(1)
    io.open(HTML, 'w', encoding='utf-8', newline='').write(new)
    print('已為 %d 條題目加上 vals 同 sum' % len(done))


if __name__ == '__main__':
    main()
