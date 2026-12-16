# 🎁 禮儀小站 · Social Etiquette Stations

> 互動學習桌遊 · **實踐合宜的社交禮儀及友善行為** ＋ **學習基本社交技巧**
> 對象：中度智障學生（RT）｜ 繁體中文・粵語 ｜ 全離線・單機・無需安裝

同系列作品：📖 [《小故事大次序》](https://github.com/puichi-ai) —— 排圖卡、講先／後／然後
（同一個主角、同一個畫風、同一套設計語言）

---

## 快速開始

| 檔案 | 點用 | 適合邊種情況 |
|---|---|---|
| **`index.html`**（本倉庫） | 雙擊就得（插畫由 `images/art-*.js` 嘅 base64 圖庫載入） | 喺 GitHub Pages 直接玩、或者下載成 ZIP 帶去學校 |
| `social-etiquette-single.html`（1.8 MB，本機版） | **雙擊就得**（43 幅插畫已 base64 內嵌，一個檔搞掂） | 想一個檔 Send 畀其他老師、傳去平板、U 盤帶去學校 |
| `social-etiquette-stations.html` + `images/*.jpg` | 雙擊（需同目錄嘅 `images/`） | 想自己改插畫、改題目、改內容 |

> **點解倉庫用 `images/art-*.js` 而唔係 `images/*.jpg`？**
> 呢個倉庫係經 GitHub MCP 連接器上載嘅，該連接器會把檔案內容做 UTF-8 編碼，
> jpg 這種二進位檔會被「展開」成壞檔（`ff d8` → `c3 bf c3 98`），瀏覽器開唔到。
> 所以倉庫版本改用 **base64 文字圖庫**：`images/art-01.js` … `art-08.js`，
> 每個檔載入自己嗰部分圖，`index.html` 自動優先用佢。
> 本機版（`social-etiquette-stations.html` + `images/*.jpg`）完全唔受影響，仍然用返真 jpg。

兩份都係完全離線，唔會上網，唔會上傳任何學生資料。

### 線上版

開咗 GitHub Pages 之後可以直接喺瀏覽器玩：
<https://puichi-ai.github.io/social-etiquette-stations/>

> 首次開 Pages：倉庫 **Settings → Pages → Source 揀「Deploy from a branch」→ branch 揀 `main`、folder 揀 `/ (root)`** → Save。

---

## 兩條學習目標

| # | 目標 | 對應場景 |
|---|---|---|
| 1 | 實踐合宜的社交禮儀及友善行為 | 多謝、唔該、聖誕快樂、新年快樂、請你食 |
| 2 | 學習基本社交技巧 | 早晨／再見、一臂之遙、眼神接觸、聽一步指令 |

**9 個場景 ・ 33 題 ・ 5 種題型**（講出正確說話／做出正確行為／社交距離／眼神方向／聽指令揀物件）

---

## 玩法

```
出題 → 自動讀題目 → 🔊 讀完先解鎖選項
     → 學生撳一張卡（會讀出嗰個選項嘅讀音）
     → 撳「✅ 確認答案」先評分
     → 出正確／再試提示 ＋ 📘 正確做法示範 → 「繼續 ▶」
```

- **讀題先解鎖**：等學生聽清楚先可以答，避免亂撳。
- **揀完先確認**：撳卡只係「揀咗＋讀出讀音」，撳「確認」先評分，減少誤觸送答。
- **答完必出示範卡**：把記憶焦點拉返去正向行為（唔好淨係記錯嗰個做法）。
- 答錯唔扣分、冇倒數、冇 Game Over。

### 三種模式

| 模式 | 玩法 |
|---|---|
| 👤 個人 | 自己一個玩 |
| ⚔️ 二人對戰 | 一部機兩個人輪流答（會彈「🔁 輪到 X 啦！」） |
| 🤝 合作 | 兩個人一齊答，共享同一批星星 |

### 自適應難度

程度 1 → 2 個選項；程度 2 → 3 個；程度 3 → 4 個＋「多一步」題。
**連續答對 2 題升級，連錯 2 題降級。** 星星：第一次就答啱先有。

---

## 老師區（右上角 ⚙️）

- 🔊 語音朗讀 ／ 🐢 語速（0.5–1.2）／ 🔔 音效
- 🔠 **字體大小**（投影／平板調大到 1.3 左右）
- 📝 **顯示題目文字**（評估時可關咗，只留圖片同 🔊，睇學生自己答）
- ⭐ 難度（自動適應／鎖死第 1–3 級）
- 👤 學生名單（首頁可揀返邊個學生）
- 🗑 清除全部進度

## 學習記錄（右上角 📊）

KPI（總星星／完成局數／首次答對率／徽章）＋ 9 項學習目標掌握度 ＋ ⬇️ 匯出 CSV（Excel 直接開得）。

> 掌握度 ＝ **第一次就答啱**嘅次數 ÷ 總嘗試次數。
> 學生名同作答紀錄只存喺該部裝置嘅瀏覽器 localStorage，唔會上傳。

---

## 技術

- 原生 HTML / CSS / JS，**無框架、無 build step、無外部資源**。
- 語音：Web Speech API，粵語優先（Windows 有 *Microsoft Danny – 中文（繁體，香港）*）。
- 圖片：42 幅 AI 生成插畫（640×360 場景 / 480×320 選項卡），同一主角同一畫風。
  - 物件題（紅書／藍筆⋯）刻意用**內嵌向量圖**而唔係 AI 圖 —— AI 會亂加表情同多餘物件，評分題要 100% 準確先得。
  - 萬一圖片載入唔到，會自動換返內嵌向量後備圖，唔會開天窗。

---

## 資料夾結構

```
social-etiquette-stations/
├─ index.html                      ← GitHub Pages 版（配 images/art-*.js 圖庫）
├─ social-etiquette-single.html    ← 單機版（雙擊呢個；用 tools/build-single.py 打包）
├─ social-etiquette-stations.html  ← 資料夾版（開發／改內容用）
├─ images/                         ← 43 幅 AI 生成插畫（jpg，本機版用）
│  └─ art-01.js … art-08.js        ← 同批插畫嘅 base64 圖庫（倉庫 Pages 版用）
├─ TEACHER-GUIDE.md                ← 教師手冊（完整玩法、老師區、記錄匯出）
├─ tools/                          ← AI 生成插畫同維護嘅工具鏈
│  ├─ gen-art.py       ← prompt 庫（角色／畫風寫死，唔好改）
│  ├─ fetch-art.py     ← 攞生成結果 → 下載 → 壓縮去 images/
│  ├─ retry-art.py     ← 撞速率限制時自動隔 70 秒重試
│  ├─ build-single.py  ← 由資料夾版打包出單機版
│  ├─ build-web.py     ← 打包出 Pages 版（index.html + art-*.js）
│  ├─ check-content.py ← 題庫自查（重複 id／答案太接近／語法平衡）
│  └─ push-repo.py     ← 用 GitHub MCP push_files 推上 GitHub
└─ .gitignore
```

### 改插畫流程

```powershell
# 1. 改 tools/gen-art.py 入面嘅 prompt
python tools/gen-art.py

# 2. 逐批生成（服務有速率限制，每次最多 10 張）
mcode-tools connector call connector__matrix__generate_image --args-file tools/batch-01.json

# 3. 落載 + 壓縮
python tools/fetch-art.py

# 4. 重新打包單機版
python tools/build-single.py

# 5. 自查題庫（可選但建議）
python tools/check-content.py
```

---

## 已知限制

- 呢個係「**睇圖揀正確做法**」；真正嘅角色扮演（學生自己演一次）仍然要配合實體活動或短片。
- 語音用系統 Web Speech API：**Windows / Chrome / Edge 最穩**。iPad Safari 要先喺設定開咗「朗讀」。

---

*由 MCode 協助開發 ｜ 目標對象：香港特殊學校 RT（中度智障）班*
