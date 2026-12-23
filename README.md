# Tesla 全車系 3D 互動展示網頁（四車合一 · 完全離線單檔版）

以 **Sculta** 參數化 CAD 建構的 **Tesla 四車系 3D 互動展示網頁**，所有車款 GLB 模型、`three.js`（`0.169.0`）與控制介面均已內嵌進單一 HTML 檔案（`index.html`，約 **5.7 MB**），**開啟即用、無需連網、支援手機與桌面全螢幕瀏覽**。

## 收錄車型與規格（預設開啟 Cybertruck 旗艦皮卡）

| 車型 | 實測尺寸 (L × W × H mm) | 可點選部件 | 圓柱電芯實例 | 來源誠實度標註 | 專屬機構亮點 |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Cybertruck Cyberbeast** | `5,692.4 × 2,413.4 × 1,793.8` | **106** | **384** 顆 `4680` | 官方 `57` / 拆解 `7` / 推定 `42` | **6 段氣壓懸吊升降**、電動捲簾、尾門平放 90°、前後輪反向轉向（前 ±24° / 後 ±10°） |
| **Model Y Juniper (2025+)** | `4,800.5 × 2,121.0 × 1,646.0` | **90** | **176** 顆 `2170` | 官方 `49` / 拆解 `8` / 推定 `33` | 電動掀背尾門、四門、前備箱、收折鏡、拆輪蓋、前輪轉向 |
| **Model X Plaid** | `5,089.8 × 2,263.0 × 1,689.0` | **94** | **265** 顆 `18650` | 官方 `51` / 拆解 `9` / 推定 `34` | **雙節鷹翼門（Falcon Wing Doors）**、前門、掀背尾門、Yoke 方向盤 |
| **Model 3 Highland (v2)** | `4,760.8 × 2,081.0 × 1,462.0` | **81** | **144** 顆 | 官方 `49` / 拆解 `8` / 推定 `24` | 電動行李廂、四門、前備箱、收折鏡、拆輪蓋、前輪轉向 |

> 註：Tesla 未公開原廠零件級 CAD 藍圖。外形總尺寸對齊官方公開數據；底盤內件、電池包與機構細節則依拆解實測與比例推定，並明確標示於每一件零件卡片中。

## 實機功能截圖

### 1. Cybertruck Cyberbeast 預設視角（單行快捷工具列＋全螢幕按鈕）
![Cybertruck 預設視角](screenshots/01_cybertruck_default.png)

### 2. 加強版座艙氛圍燈（暗室氛圍＋三顆座艙點光源＋強度滑桿＋呼吸／彩虹循環）
![Cybertruck 氛圍燈暗室效果](screenshots/02_cybertruck_ambient_night.png)

### 3. X 光透視與爆炸拆解（檢視底盤電池包與 4680 電芯）
![Cybertruck X 光透視與爆炸拆解](screenshots/03_cybertruck_xray_explode.png)

### 4. Model X Plaid 經典雙節鷹翼門開啟
![Model X 鷹翼門開啟](screenshots/04_modelx_falcon_doors.png)

### 5. Model Y Juniper 車身換色（烈焰寶石紅＋多層金屬清漆質感＋漆面選項）
![Model Y 烈焰寶石紅換色](screenshots/05_modely_red_paint.png)

### 6. 手機直式響應式介面（390×844，無水平溢位）
![手機版 Cybertruck 展示](screenshots/06_mobile_cybertruck.png)

## 完整功能說明

### 頂部與單行快捷工具列
- **車型切換分頁**：`Cybertruck 旗艦皮卡`（預設第一台）→ `Model Y SUV` → `Model X 鷹翼門` → `Model 3 房車`。
- **右上徽章按鈕**：
  - **規格**：彈出該車型官方尺寸、GLB 實測包圍盒、部件與電芯統計。
  - **重置**：清除選取／隔離狀態並回到預設最佳視角。
  - **全螢幕**：支援標準 Fullscreen API 與 `webkit` 前綴，並在受限瀏覽器自動切換 CSS 擬真全螢幕模式（`.pseudo-fs`）。
- **單行快捷工具列**：
  - **一鍵展示**：依車型自動運鏡播放完整動態分鏡（Cybertruck `10` 段 / 約 `51.4s`；Y/X/3 `9` 段 / 約 `45.4s`），含 **360° 環繞、英雄前臉、車尾線條、前備箱、車門／鷹翼門、尾門／捲簾、拆輪蓋轉向、6 段氣壓懸吊（Cybertruck）、X 光透視、爆炸拆解總覽**；拖曳畫面會自動暫停，底部 HUD 支援上一段／暫停／下一段／結束。
  - **X 光透視**：外殼半透明化，穿透檢視電池包、電芯、馬達、懸吊與座艙內裝（氛圍燈保持高亮）。
  - **爆炸拆解**：`0%–100%` 滑桿層層展開全車部件。
  - **調光**：`50%–220%` 亮度滑桿＋4 種棚拍預設（**日光棚拍 / 明亮展廳 / 柔和棚光（預設）/ 暗室氛圍**），並內建 `RoomEnvironment` IBL 環境反射。

### 底部互動控制列
- **車門 / 鷹翼門開關**：Cybertruck、Y、3 開啟四門；Model X 開啟經典雙節上掀式鷹翼門＋前門。
- **前備箱 / 掀背尾門 / 行李廂 / 尾門捲簾**：依車型呈現專屬機構動作。
- **車身顏色（物理烤漆升級）**：全車系外漆改採 `MeshPhysicalMaterial` 雙層清漆物理材質（`clearcoat` / `clearcoatRoughness` / `iridescence` / `envMapIntensity`），含原廠原色＋8 種精調汽車色（**珍珠白多層漆、曜石黑、深海金屬藍、烈焰寶石紅、隱形鐵灰、快銀液態金屬、香檳賽博金、緞面軍綠**）＋自訂色盤，並提供 4 種漆面質感切換（**預設質感 / 亮面金屬烤漆 / 緞面消光 / 極霧改色膜**）。
- **收折鏡 / 拆輪蓋 / 轉向示範**：後視鏡收折、卸除氣動輪蓋、前輪 ±24° 轉向（Cybertruck 同步後輪 ±10° 反向轉向）。
- **加強版座艙氛圍燈**：
  - **真 3D 座艙點光源**：每台車在儀表台前緣與左右門側內建 **3 顆 `THREE.PointLight`**（掛載於 `sprungGroup`，會隨氣壓懸吊升降），將光暈真正打在內裝上。
  - **獨立開關**：可隨時一鍵開／關。
  - **多色＋自訂色盤**：預設 6 色＋完整 HTML5 自訂色盤。
  - **三種動態模式**：`恆亮` / `呼吸`（正弦脈動） / `彩虹循環`（HSL 連續漸層）。
  - **強度滑桿**：`20%–300%`（預設 `160%`），同步驅動燈條自發光強度與點光源亮度。
- **零件清單抽屜**：支援中文／英文／ID 搜尋，依 **8 大分類**與 **3 種來源（官方尺寸／拆解實測／比例推定）** 篩選；點擊任意零件會彈出卡片，支援**聚焦**與**隔離檢視**。
- **6 段氣壓懸吊（Cybertruck 專屬）**：`Entry` / `Low` / `Medium` / `High` / `Very High` / `Extract`，避震支柱同步伸縮並顯示 Tesla 官方接近／通過／離去角。

## 專案結構與重新建置

```text
.
├── index.html                  # 完全離線單檔成品（已內嵌 4 車 GLB + three.js）
├── build.py                    # 一鍵重建 data -> esbuild bundle -> single HTML
├── models/                     # 4 台車 Sculta 匯出之 GLB 模型與 metadata JSON
├── scripts/build_data.py       # 產生 src/vehicles_data.js（base64 GLB + metadata）
├── src/
│   ├── template.html           # 頁面結構與 HUD
│   ├── style.css               # 手機優先響應式樣式
│   └── main.js                 # three.js 場景、機構動畫、氛圍燈與全螢幕邏輯
├── screenshots/                # 自動化無頭瀏覽器實測截圖
└── verify/capture_and_verify.mjs
```

```bash
# 重新打包單檔 HTML
python3 build.py

# 語法檢查
node --check dist/app.js

# 無頭 Chrome 實測與截圖
node verify/capture_and_verify.mjs
```

## 技術棧
- **3D 建模**：Sculta 參數化 CAD（全部實體通過 `--strict` 密封與無非流形檢查）
- **渲染引擎**：`three.js 0.169.0`（`WebGLRenderer` + `ACESFilmicToneMapping` + `RoomEnvironment` IBL + `PCFSoftShadowMap`）
- **打包**：`esbuild 0.25.12` + Python 單檔內聯腳本
