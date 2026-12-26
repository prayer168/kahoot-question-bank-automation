# Wayground 匯出與教師端驗收

在含有 scripts 的目錄執行。沿用本專案的 Python 環境、完整題庫 JSON 與既有審題流程。轉檔只檢查資料結構與 Excel 回讀，內容審查仍按 prepare、pack 的流程記錄。

```sh
python scripts/wayground.py export bank.json unit/light.xlsx
python scripts/wayground.py compare bank.json observed.json unit/check.json
python scripts/test_wayground.py
```

採用 [官方範本](https://docs.google.com/spreadsheets/d/1LKiUEiA8ntcrLQZLyvhruOZENSt1GkbsrymrsxAJj5s/edit) 的 11 欄。測驗單選和是非題使用 Multiple Choice，保留選項文字。多個正解且 multi 為 true 時使用 Checkbox，該映射僅做離線測試。保留題序、秒數、正解和 why 解析。圖片或其他未支援題型會中止並回報題號。輸出請指定新檔名。

教師端依「建立 → 評估 → 使用模板 → 選擇文件」上傳。使用 Computer Use 在編輯器確認批次、總題數、題型與配分，再依序讀取每張題卡。observed.json 須來自畫面，格式為陣列，每筆包含 question、answers、correct（從 1 起算的正解編號陣列）、seconds、why。compare 按順序比對五欄，差異回傳 1，輸入錯誤回傳非零。缺欄或漏題須回查。只有實際讀回且比對一致才能記為教師端通過。正式判分須另驗。

將 Excel 放入 wayground 下對應年級、學期、單元，報告歸入「驗證報表」，記錄版本、編輯頁與驗證範圍。正式題庫與教師端讀回存放於指定私人資料夾。
