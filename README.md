# Kahoot 智慧命題與自動匯入

**給使用 Codex 備課的老師。** 把教材交給 Codex，指定年級、單元和題數，就能建立題庫、檢查每個選項，並產生 Kahoot 可匯入的 Excel。若 Codex 能操作已登入的瀏覽器，也可以協助你建立私人測驗、追加題目及核對儲存結果。

**沒有 Verify Content 也能使用。** 技能已包含八步查核流程、Excel 範本與離線測試。第一次使用，建議先做 5 題，確認題目和答案後再上傳。

[下載最新版 ZIP](https://github.com/prayer168/kahoot-question-bank-automation/archive/refs/heads/main.zip) · [安裝](#install) · [第一次出題](#first) · [沒有 Verify Content](#verify) · [常見問題](#faq)

## 先選擇你要做到哪一步

| 想完成的工作 | 需要什麼 | 會更動 Kahoot 嗎？ |
|---|---|---|
| 討論命題方向、先看題目草稿 | 可使用 Skills 的 Codex | 不會 |
| 製作 Excel、教師解析、驗證報表 | Codex、Python 3.10 以上、openpyxl、python-docx | 不會 |
| 老師自己上傳 Excel | 上述檔案及 Kahoot 帳號 | 由你操作 |
| 方案 C 自動匯入或追加 | 上述環境、已登入 Kahoot 的瀏覽器、Codex 可用的瀏覽器操作工具 | 會依指令建立或編輯指定題組 |

這是一個 Codex 技能。下載 ZIP 或在 Kahoot 網站開啟它，不會自動安裝。若只想手動填題目，可以直接[下載空白 Excel 範本](https://raw.githubusercontent.com/prayer168/kahoot-question-bank-automation/main/kahoot-question-bank-automation/assets/KahootQuizTemplate.xlsx)。

<a id="install"></a>
## 1. 安裝技能

下面兩種方式**選一種**。已安裝同名技能時先備份，避免重複安裝。

### 方法 A ｜請 Codex 安裝，適合第一次使用

在電腦上開啟 Codex，選擇一個備課資料夾，將下列整段貼進對話。公開儲存庫不需要提供 GitHub 密碼。

```text
請使用 $skill-installer 安裝下列 GitHub 子資料夾中的技能：
https://github.com/prayer168/kahoot-question-bank-automation/tree/main/kahoot-question-bank-automation

安裝後，請找到實際安裝位置，確認 SKILL.md、scripts、references 和 assets 都在。
請檢查 Python 版本是否至少為 3.10，並在備課資料夾的虛擬環境安裝 openpyxl 和 python-docx。
請用同一個 Python 執行技能內的 scripts/selftest.py 和 scripts/kahoot.py detect，
告訴我測試結果及可使用的驗證方式。沒有 Verify Content 時，直接使用內建八步查核。
這一步不登入、不上傳、不更動任何 Kahoot。
```

若環境沒有安裝工具或學校網路限制自動下載，改用方法 B。

### 方法 B ｜手動下載 ZIP

1. 按[下載最新版 ZIP](https://github.com/prayer168/kahoot-question-bank-automation/archive/refs/heads/main.zip)，或在 GitHub 選 **Code → Download ZIP**。
2. 解壓縮。打開外層 `kahoot-question-bank-automation-main`，找到**裡面那個含有 SKILL.md 的 kahoot-question-bank-automation 資料夾**。
3. 複製整個內層資料夾到下表的使用者技能目錄。目錄不存在時先建立。不要只複製 SKILL.md。
4. 開啟新的 Codex 對話，輸入 `$kahoot-question-bank-automation`。若清單尚未更新，重新啟動 Codex。

| 系統 | 使用者技能目錄 | 如何開啟 |
|---|---|---|
| Windows | `%USERPROFILE%\.agents\skills` | 在檔案總管網址列貼上路徑 |
| macOS | `~/.agents/skills` | Finder 按 Shift + Command + G，再貼上路徑 |
| Linux | `~/.agents/skills` | 在家目錄顯示隱藏資料夾 |

若只想給單一備課專案使用，也可放在該專案的 `.agents/skills/`。自動安裝器可能使用不同位置，以它回報的實際路徑為準。詳見 [OpenAI 官方 Skills 說明](https://developers.openai.com/codex/skills/)。

正確的資料夾結構如下。

```text
.agents/skills/
└── kahoot-question-bank-automation/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── assets/KahootQuizTemplate.xlsx
    ├── references/
    └── scripts/
        ├── kahoot.py
        └── selftest.py
```

## 2. 檢查 Python 和安裝結果

方法 A 已成功跑完測試就可跳到下一節。手動安裝的老師也可以直接請 Codex 執行方法 A 提示詞中「安裝後」的檢查。若自行操作，先安裝 [Python 3.10 或以上版本](https://www.python.org/downloads/)，在**備課資料夾**開啟終端機，依作業系統執行其中一組。

### Windows PowerShell

```powershell
$skill = Join-Path $HOME '.agents\skills\kahoot-question-bank-automation'
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install openpyxl python-docx
.\.venv\Scripts\python.exe -B "$skill\scripts\selftest.py"
.\.venv\Scripts\python.exe -B "$skill\scripts\kahoot.py" detect
```

### macOS 或 Linux

```sh
skill="$HOME/.agents/skills/kahoot-question-bank-automation"
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip install openpyxl python-docx
.venv/bin/python -B "$skill/scripts/selftest.py"
.venv/bin/python -B "$skill/scripts/kahoot.py" detect
```

- `selftest.py` 顯示 `PASS` 代表本機檔案處理與防錯測試通過。測試不會連線到你的 Kahoot 帳號。
- `detect` 顯示「內建八步查核」是正常結果。若找到 Verify Content，會顯示版本和位置。
- 以後請在同一備課資料夾開啟 Codex，告訴它使用這個 `.venv` 的 Python。不同電腦或新專案可能要重建環境。

<a id="first"></a>
## 3. 第一次出題，先在電腦上試做 5 題

將課本節錄、講義或教學簡報放進備課資料夾，或直接附在對話中。請使用有權使用的教材，避免附上學生姓名、成績或可辨識的個人資料。

```text
請使用 $kahoot-question-bank-automation，並使用目前資料夾 .venv 的 Python。
依我附上的四年級自然「光的行進方向」教材，先做 5 題四選一。
每題 30 秒，至少 2 題要根據實驗情境推理。請提供答案與教師解析。
逐題、逐選項查證，沒有 Verify Content 就使用內建八步查核。
有問題先列出，不要替我猜答案。通過後請產生 Kahoot 匯入檔和驗證報表。
請存到目前工作區的「四年級自然/光的行進方向」資料夾，不要上傳網站。
```

請先看 **07_驗證報表** 的摘要和全選項，再開啟 **06_教師解析**。確認後，要上傳的是 **04_Kahoot匯入檔** 裡的 Excel。完整題庫和驗證報表含有額外欄位，不能當作網站匯入檔。

<a id="verify"></a>
## 4. 沒有 Verify Content，怎麼驗證？

不必另外下載 Verify Content，也不必略過審題。Codex 依照[內建查核手冊](kahoot-question-bank-automation/references/verification.md)檢查每道題目和每個選項。若已安裝相容版本，技能會加用它的清冊檢查程式。

| 步驟 | 老師可以在報表中檢查的內容 |
|---|---|
| 1. 完整性 | 有沒有漏題、漏選項、漏圖或題號錯置？ |
| 2. 學科知識 | 教材、參考來源與題目主張是否相符？實驗條件足夠嗎？ |
| 3. 獨立解題 | 先推導答案，再比對標答與解析。若已看過答案，說明限制。 |
| 4. 全選項查證 | 正解為何成立？每個誘答為何不適用？ |
| 5. 唯一性 | 單選是否恰有一解？複選是否列出所有正解？ |
| 6. 命題品質 | 年級用語、閱讀量、作答時間和提示線索是否適當？ |
| 7. 平台相容性 | 題型、長度、時間、答案編號與帳號功能是否相符？ |
| 8. 修正與複驗 | 保留原題，依授權修訂並重新檢查整份題庫。 |

例如「黑卡紙擋住反射光，哪裡一定會有清楚的亮斑？」把受光位置和亮斑能否看清楚混在一起。可以改問「反射光會先照到卡紙的哪一面？」讓學生依光路判斷。

**查核需要證據。** Codex 負責閱讀教材、查找資料和推導理由，程式核對查核紀錄是否完整、答案是否相符。離線自我測試通過不代表每題事實都正確。若缺少教材或可靠來源，可以先整理草稿、產生問題報表。未決項目、低信心或錯答會阻止正式匯出，補足證據後再驗證。

只想驗證既有題庫，可直接貼上這段。

```text
請使用 $kahoot-question-bank-automation 的模式 E，檢查我附上的 Excel。
先列題數及選項總數，再逐題逐選項查證，列出題號、原標答、推導答案、
理由、來源和建議改法。使用可用的查核方式，沒有 Verify Content 也請繼續。
只產生驗證報表，保留原檔，不修改網站。
```

## 5. 把題目匯入 Kahoot

### 方法一 ｜自己上傳 Excel

1. 登入 [Kahoot 編輯器](https://create.kahoot.it/)，建立空白題組或打開要追加的題組。
2. 選 **新增（Add）→ 匯入（Import）→ 匯入試算表（Import spreadsheet）**。
3. 從 **04_Kahoot匯入檔** 選取本次的匯入或追加用 `.xlsx`，按「上傳」。先核對成功題數，再按「新增題目」。
4. 檢查有沒有空白占位題、答案勾選是否正確、複選是否真的開啟。原生是非題等其他題型依網頁操作清單補上。
5. 核對標題與可見度，儲存後重開確認。若題數不符，先查原因，不要再把整份檔案上傳一次。

依 [Kahoot 官方匯入說明](https://support.kahoot.com/hc/en-us/articles/115002812547)，試算表只匯入標準 **Quiz**。隨附範本提供 2 至 4 個有效選項，題幹最多 120 字元，每個選項最多 75 字元，秒數可選 5、10、20、30、60、120。多個正解以英文逗號分隔，例如 `1,3`。網站更新時以官方範本與實際介面為準。

### 方法二 ｜方案 C，由 Codex 操作網站

先自行在支援操作的瀏覽器登入 Kahoot，讓 Codex 能使用瀏覽器操作工具。無須在對話中貼上密碼或驗證碼。請先確認學校帳號的[可用題型](https://support.kahoot.com/hc/en-us/articles/115002308428)。本專案的實測環境為 Windows、Chrome 與繁體中文編輯器。

```text
使用 $kahoot-question-bank-automation，採方案 C，把剛才通過驗證的 5 題
建立為新的私人 Kahoot，名稱是「四上自然｜光的行進方向｜試用」。
請儲存後重開，核對題數、題幹、選項、正解和秒數，提供編輯網址與驗收結果。
不要發布、開場、分享或升級付費方案。
```

若環境沒有瀏覽器控制功能，仍可用方法一。Python 腳本負責建檔和比對，網站上的點選與讀回由 Codex 執行。

### 接續備課 ｜把 5 題擴充到 20 題

將下方括號換成你自己的網址。**擴充到 20 題**表示原有 5 題再加 15 題。「再加 20 題」則會變成 25 題。

```text
使用 $kahoot-question-bank-automation，將原 Kahoot（貼上編輯網址）擴充到 20 題。
保留原來的 5 題，另加 13 題四選一與 2 題原生是非題。
先讀回現況並備份，只有新增的 13 題用 Excel，另外 2 題在網站建立。
沿用原本的可見度。中斷後先核對已完成題目，不要重送。
完成後請逐題核對，給我原題組連結及驗收報表。
```

## 6. 常用模式與檔案位置

| 模式 | 適合的指令 |
|---|---|
| A 命題 | 只出題，先讓我看雙向細目表和草稿。 |
| B 建檔 | 通過查核後產生匯入用 Excel，不操作網站。 |
| C 完整建置 | 建立新的私人題組，匯入並重新讀回。 |
| D 追加 | 保留指定網址的原題，擴充到指定總題數。 |
| E 查核 | 只驗證既有題庫並提供報表。 |
| F 訂正 | 保留原版，修正指定問題，複驗通過後再更新指定題組。 |

優先使用你指定的資料夾。可指定本機、已掛載的雲端硬碟，或目前工作區。檔名使用臺灣時間，例如 `題庫_20261226_093000.json`。部分檔名同時含建庫和匯出時間。依任務不同，有些資料夾會留空。

| 資料夾 | 內容 |
|---|---|
| 01_原始教材、02_命題規劃 | 教材及雙向細目表 |
| 03_完整題庫 | 可編輯的 JSON 與完整題庫 Excel |
| 04_Kahoot匯入檔 | 網站專用 Excel、原生題型與操作順序清單 |
| 05_圖片素材、06_教師解析 | 圖片及 Word 解答 |
| 07_驗證報表 | 查核清冊、逐題逐選項紀錄與 Excel 報表 |
| 08_修正與複驗、09_網站驗收、10_歷史版本 | 修正紀錄、網站讀回比對及舊版備份 |

<a id="faq"></a>
## 7. 常見問題

| 狀況 | 建議處理 |
|---|---|
| 找不到技能 | 確認 SKILL.md 在技能資料夾的第一層，沒有多包一層 `-main`。開新對話或重啟 Codex。 |
| Windows 找不到 py | 確認安裝 Python，若 `python --version` 顯示 3.10 以上，可用 `python` 取代 `py -3`。 |
| 缺少 openpyxl 或 docx | 確認使用安裝套件時的同一個 Python。Word 套件名稱為 `python-docx`。 |
| detect 顯示內建八步查核 | 可以繼續使用，不需要安裝額外的 Verify Content。 |
| 有報表但沒有匯入檔 | 看摘要是否有待修或缺證據。模式 E、全原生題型或沒有新增題目時，也不會產生新的匯入檔。 |
| 找不到「匯入試算表」 | 放大瀏覽器視窗，確認使用桌面編輯器並切換到「匯入」分頁。 |
| 題目少於預期 | 先對照網頁操作清單。Excel 只含 Quiz，其他題型須另建。 |
| 網站要求升級 | 先停下來，請 Codex 提出帳號支援的替代題型。 |
| 已儲存是否代表計分正確？ | 讀回可核對編輯器設定。學生實際作答、隨機排列與正式判分需另行測試。 |

## 更新與進階參考

更新前先將自訂設定備份到技能目錄外，再以最新版取代舊版並重跑自我測試。題庫和報表請另存於自己的備課資料夾，不要提交到公開儲存庫。

[技能指令](kahoot-question-bank-automation/SKILL.md) · [題庫格式與命令列](kahoot-question-bank-automation/references/workflow.md) · [網站操作與驗收](kahoot-question-bank-automation/references/browser.md) · [Playwright 範例](kahoot-question-bank-automation/references/creator-playwright.md)

本專案是獨立教學輔助工具，未代表 Kahoot! 或 OpenAI。網站介面、可用題型及帳號權限可能變動。

## Wayground

使用完整 JSON 題庫匯出 Wayground 或核對教師端讀回時，請參閱[匯出與驗收流程](kahoot-question-bank-automation/references/wayground.md)。
