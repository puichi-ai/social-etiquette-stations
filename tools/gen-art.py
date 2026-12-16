# -*- coding: utf-8 -*-
"""
gen-art.py — 《禮儀小站》AI 插畫 prompt 庫 + 批次請求產生器

做乜？
  沿用《小故事大次序》(story-order) 嘅工具鏈，但畫面換成「社交禮儀」主題：
  同一個主角、同一個畫風，靠 prompt 寫死角色描述令成套圖睇落係同一個小朋友。

三層圖：
  1. scene-*  場景插畫（16:9）→ 答題畫面左邊大圖 + 首頁場景縮圖
  2. act-*    行為選項卡（3:2）→ 選項卡片（遞食物、揮手、拱手拜年⋯⋯）
  3. fix-*    判斷題選項卡（3:2）→ 距離 4 / 眼神 4 / 物件 8

用法：
  1) python tools/gen-art.py            # 產生全部批次
     python tools/gen-art.py --scenes   # 只出場景
     python tools/gen-art.py --acts     # 只出行為卡
     python tools/gen-art.py --fix      # 只出判斷題卡
  2) mcode-tools connector call connector__matrix__generate_image --args-file tools/batch-01.json
  3) python tools/fetch-art.py          # 攞網址、下載、壓縮去 images/
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- 統一角色（全套只有呢三個角色） ----------
CHILD = ("a cheerful 8-year-old Hong Kong Chinese child with short black hair "
         "and a round friendly face, wearing a yellow t-shirt and blue shorts")
PEER = ("a friendly classmate child of the same age with short brown hair, "
        "wearing a green t-shirt and navy shorts")
TEACHER = ("a friendly Hong Kong female teacher with a short black bob haircut, "
           "wearing a purple top and dark trousers")

# ---------- 統一畫風 ----------
STYLE = ("flat vector illustration for a children's educational social-skills game, "
         "bold clean dark outlines, flat solid colours, simple uncluttered background, "
         "warm friendly mood, characters clearly visible in the centre of the picture, "
         "no text, no letters, no words, no numbers, no watermark")

SCENE_STYLE = STYLE + ", wide horizontal composition"

# ---------- 場景插畫（16:9） ----------
SCENES = {
    "scene-gift": (
        CHILD + " standing at a birthday party table looking at a wrapped gift box that " +
        PEER + " is holding out towards him with both hands, the gift still in the friend's "
        "hands and the child's own hands down at his sides waiting to receive it, a cake and "
        "colourful balloons behind them"),
    "scene-gift-offer": (
        CHILD + " holding a wrapped gift box with both hands and offering it to " + PEER +
        " who is smiling and reaching out with both hands to take it, at a birthday party "
        "table with a cake and colourful balloons behind them"),
    "scene-unwrap": (
        CHILD + " opening a wrapped present box with a ribbon, looking happy, "
        "at a party table with balloons behind"),
    "scene-shelf": (
        CHILD + " pointing up with one hand at a high classroom storage shelf and asking for "
        "help, while " + PEER + " stands beside reaching up to take a book from the high "
        "shelf for him, in a school classroom with wooden shelves"),
    "scene-door": (
        "the " + TEACHER + " holding open a classroom door and smiling, " + CHILD +
        " walking through the doorway, school corridor behind"),
    "scene-xmas": (
        CHILD + " waving and smiling at " + PEER + ", a decorated christmas tree and "
        "wrapped presents beside them, in a school hall"),
    "scene-lny": (
        CHILD + " bowing with hands clasped together in front, greeting the " + TEACHER +
        ", red lucky envelopes and a red chinese decoration on the wall behind"),
    "scene-lny-friend": (
        CHILD + " and " + PEER + " standing face to face greeting each other for lunar "
        "new year, both smiling, the child in the yellow t-shirt bowing slightly with his "
        "hands clasped together in front and the child in the green t-shirt doing the same "
        "back to him, two red lucky envelopes and a red chinese knot decoration on the wall "
        "behind them"),
    "scene-envelope": (
        CHILD + " receiving a red lucky envelope with both hands from a smiling adult woman "
        "wearing an orange top, at a home entrance with a red chinese decoration on the door "
        "behind them"),
    "scene-share": (
        CHILD + " offering a plate of cookies to " + PEER + " with one outstretched hand, "
        "both smiling, standing at a table in a school dining area, a plate of cookies "
        "and a glass of water on the table"),
    "scene-greet": (
        CHILD + " waving and smiling at the " + TEACHER + " at the school gate in the "
        "morning, sunny day, backpack on his back"),
    "scene-bye": (
        CHILD + " waving goodbye to the " + TEACHER + " who waves back, school corridor "
        "with backpacks, afternoon light"),
    "scene-dist-talk": (
        CHILD + " and " + PEER + " standing face to face talking happily, "
        "about one arm's length apart, in a school corridor"),
    "scene-dist-teacher": (
        CHILD + " standing about one arm's length in front of the " + TEACHER +
        " while talking to her, in a classroom"),
    "scene-dist-queue": (
        "side view of a queue of three children standing still and waiting in line at a "
        "school canteen counter, the children arranged one behind the other from left to "
        "right, every child facing to the right in profile, feet flat on the floor, "
        "standing still, not walking, no movement, " + CHILD + " at the back of the line, " +
        PEER + " in the middle, another classmate at the front, a gap of empty floor equal "
        "to about one arm's length between each pair of children, a canteen counter and "
        "food trays on the right side of the picture"),
    "scene-eye-talk": (
        CHILD + " sitting at a desk looking up at the " + TEACHER + " while listening, "
        "the teacher standing in front of the class, classroom background"),
    "scene-eye-friend": (
        CHILD + " standing face to face with " + PEER + " in a school corridor, both "
        "children looking straight into each other's eyes while talking, a friendly smile "
        "on their faces, a speech bubble between them"),
    "scene-objects": (
        "a classroom table with a red book, a green book, a blue cup, a green cup, "
        "a yellow school bag, a blue pen, a red apple and a closed yellow umbrella "
        "neatly arranged on it, " + CHILD + " standing beside the table listening"),
}

# ---------- 行為選項卡（3:2） ----------
ACTS = {
    "act-receive": (
        CHILD + " receiving a wrapped gift with both hands from " + PEER + ", "
        "looking at the friend while taking the gift"),
    "act-smile-receive": (
        CHILD + " smiling happily and looking into the eyes of " + PEER +
        " while receiving a wrapped gift with both hands"),
    "act-offer-gift": (
        CHILD + " giving a wrapped gift box to " + PEER + " with both hands, "
        "both children smiling at each other"),
    "act-hold-own": (
        CHILD + " holding the wrapped gift box pressed tightly against his own chest with "
        "both arms, his body turned away, refusing to let go of it, while " + PEER +
        " stands beside reaching out for the gift"),
    "act-ignore": (
        CHILD + " standing with his head bowed down looking at the floor and his shoulders "
        "slumped, his body turned away so he is deliberately ignoring and pretending not "
        "to see " + PEER + " who stands beside him waving a hand with a puzzled look, "
        "trying to get his attention, plain simple light background"),
    "act-take-alone": (
        CHILD + " snatching a wrapped gift box with one hand away from " + PEER + " who is "
        "holding it, pulling it rudely towards himself, plain simple light background"),
    "act-walk-away": (
        CHILD + " walking away with their back turned, ignoring " + PEER +
        " who is calling and waving"),
    "act-point-ask": (
        CHILD + " pointing up at a high shelf with one hand and speaking to " + PEER +
        " who is standing beside, asking for help"),
    "act-stand-wait": (
        CHILD + " standing still and waiting silently with his arms hanging at his sides and "
        "a hesitant shy expression, while " + PEER + " stands beside him waiting for him to "
        "ask for help"),
    "act-wave": (
        CHILD + " waving and smiling at " + PEER + ", looking at the friend, "
        "friendly greeting, school corridor"),
    "act-phone": (
        CHILD + " looking down at a smartphone held in one hand, ignoring " + PEER +
        " who is talking to them"),
    "act-receive-envelope": (
        CHILD + " receiving a red lucky envelope with both hands from an adult, "
        "smiling politely, home entrance"),
    "act-bow": (
        CHILD + " bowing slightly with both hands clasped together in front of his chest "
        "and smiling, greeting the " + TEACHER + " politely in a school corridor"),
    "act-stand-ignore": (
        CHILD + " standing still with his arms at his sides and a blank expression, "
        "not greeting the " + TEACHER + " who is walking past him"),
    "act-offer-food": (
        CHILD + " offering a plate of cookies to " + PEER + " with one outstretched hand, "
        "both smiling, a table with a glass of water beside them"),
    "act-offer-cup": (
        CHILD + " offering a glass of water to " + PEER + " with one outstretched hand, "
        "both smiling, at a table"),
    "act-take-own": (
        CHILD + " holding the whole plate of cookies close to the chest with both hands "
        "and about to eat them alone, while " + PEER + " reaches out for some"),
}

# ---------- 判斷題選項卡（3:2） ----------
# 距離題：用「一隻手臂伸直喺兩個人中間」做視覺錨點
# 眼神題：明確講「眼睛望上／望下／望左／望住手機」
# 註：物件題（紅書／藍筆⋯）唔用 AI 圖，AI 會亂加表情同多餘物件，
#     改用內嵌向量圖（objIcon），保證顏色同物件 100% 準確。
FIXES = {
    "fix-hug": (
        CHILD + " and " + PEER + " hugging each other very tightly, their bodies touching "
        "and their cheeks together, in a school corridor"),
    "fix-tooclose": (
        CHILD + " and " + PEER + " standing very close together talking, their shoulders "
        "almost touching and no space between their bodies, in a school corridor"),
    "fix-right": (
        CHILD + " standing on the left and " + PEER + " standing on the right, facing each "
        "other talking, with exactly one arm's length of space between them: " + CHILD +
        " has one arm stretched straight out sideways and " + PEER + " is standing right "
        "beside that outstretched hand, in a school corridor"),
    "fix-toofar": (
        CHILD + " standing on the far left and " + PEER + " standing on the far right of a "
        "wide school corridor, a large empty space of several steps between them, both "
        "small in the wide picture, talking across the distance"),
    "fix-eye-up": (
        "close-up of the face of " + CHILD + ", chin raised, both eyes clearly looking UP "
        "at an adult standing in front of him, plain simple light background"),
    "fix-eye-down": (
        "close-up of the face of " + CHILD + ", head tilted down, both eyes clearly looking "
        "DOWN at the floor, plain simple light background"),
    "fix-eye-side": (
        "close-up of the face of " + CHILD + ", head turned to the left, both eyes clearly "
        "looking to the LEFT away from the viewer, plain simple light background"),
    "fix-eye-phone": (
        "close-up of the face of " + CHILD + " looking down at a smartphone held in both "
        "hands, both eyes clearly fixed on the phone screen, plain simple light background"),
}

SCENE_RATIO = "16:9"
CARD_RATIO = "3:2"

BATCH = 10


def build():
    jobs = []
    for k, d in SCENES.items():
        jobs.append((k, "%s. %s" % (d, SCENE_STYLE), SCENE_RATIO))
    for k, d in ACTS.items():
        jobs.append((k, "%s. %s" % (d, STYLE), CARD_RATIO))
    for k, d in FIXES.items():
        jobs.append((k, "%s. %s" % (d, STYLE), CARD_RATIO))
    return jobs


def main():
    only = None
    for a in sys.argv[1:]:
        if a == "--scenes":
            only = "scene"
        elif a == "--acts":
            only = "act"
        elif a == "--fix":
            only = "fix"

    jobs = build()
    if only == "scene":
        jobs = [j for j in jobs if j[0].startswith("scene-")]
    elif only == "act":
        jobs = [j for j in jobs if j[0].startswith("act-")]
    elif only == "fix":
        jobs = [j for j in jobs if j[0].startswith("fix-")]

    for f in os.listdir(HERE):
        if f.startswith("batch-") and f.endswith(".json"):
            os.remove(os.path.join(HERE, f))

    for i in range(0, len(jobs), BATCH):
        chunk = jobs[i:i + BATCH]
        requests = [{
            "prompt": prompt,
            "aspect_ratio": ratio,
            "area": "1K",
            "output_file": key + ".jpg",
            "output_format": "jpeg",
        } for key, prompt, ratio in chunk]
        out = os.path.join(HERE, "batch-%02d.json" % (i // BATCH + 1))
        with open(out, "w", encoding="utf-8") as f:
            json.dump({"requests": requests}, f, ensure_ascii=True, indent=1)
        print("wrote %s  (%d 張)" % (os.path.basename(out), len(requests)))

    with open(os.path.join(HERE, "art-manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"jobs": [{"key": k, "ratio": r} for k, p, r in jobs]}, f, ensure_ascii=True, indent=1)

    print()
    for f in sorted(x for x in os.listdir(HERE) if x.startswith("batch-")):
        print("  mcode-tools connector call connector__matrix__generate_image --args-file tools/" + f)


if __name__ == "__main__":
    main()
