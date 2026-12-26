# Kahoot 智慧命題與自動匯入

Codex Skill v1.0.0，支援繁體中文命題、逐題查證、批次匯入、既有題庫追加與儲存後驗收。

## 安裝

將 [kahoot-question-bank-automation](kahoot-question-bank-automation/SKILL.md) 整個目錄放入使用者的 ~/.codex/skills/，保留目錄名稱。若已有同名技能，先比對版本。

使用 Python 3.10 以上，在儲存庫根目錄執行以下指令安裝依賴並離線測試。

```sh
python -m pip install openpyxl python-docx
python -B kahoot-question-bank-automation/scripts/selftest.py
python -B kahoot-question-bank-automation/scripts/kahoot.py detect
```

## 使用範例

> 使用 $kahoot-question-bank-automation，根據提供的教材建立 20 題私人 Kahoot，逐項查核後用方案 C 匯入並驗收。

> 使用 $kahoot-question-bank-automation，只驗證這份 Excel 題庫並產生報表，不變更網站。

## 運作方式

- [工作流程](kahoot-question-bank-automation/references/workflow.md) 說明檔案格式、臺灣時間戳記及歸檔路徑。其他環境使用前請依需要調整預設路徑。
- [查核流程](kahoot-question-bank-automation/references/verification.md) 支援 Verify Content 及內建八步查核。代理負責查證來源，Python 負責檢查紀錄完整性和一致性。
- [網站操作](kahoot-question-bank-automation/references/browser.md) 由 Codex 透過已登入的瀏覽器執行。Excel 僅匯入標準測驗，其他題型依帳號權限在編輯器建立。單獨執行 Python 不會登入或操作 Kahoot。
- [Kahoot 官方範本及匯入規格](https://support.kahoot.com/hc/en-us/articles/115002812547) 可供核對 assets 內的範本。官方規格變更後應先複核。

此儲存庫不收錄課堂題庫、學生資料、驗收紀錄或登入憑證。
