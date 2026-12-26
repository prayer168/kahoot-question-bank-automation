---
name: kahoot-question-bank-automation
description: 以臺灣繁體中文建立、驗證、追加、訂正及自動匯入 Kahoot! 題庫。適用指定教材、Excel、原有 Kahoot 網址、方案 C 混合匯入、Playwright 或 Computer Use 網站驗收、教師解析及雲端歸檔。支援無 Verify Content 的獨立查核。
metadata:
  version: 1.0.0
---

# Kahoot 智慧命題與自動匯入
先確認使用者要的終點。A 命題、B 本機匯入檔、C 新建及匯入、D 追加至指定總數、E 只驗證、F 授權訂正。完整建置採 C。只問計畫或指定離線不得寫網站。保留原題及已開啟的遊戲，不逕自購買、啟動實況、分享或發布。新增預設私人，已有題組沿用可見度。

## 流程
1. 讀 references/workflow.md。以指定課本及題庫為準，查找缺少的公開參考資料，未見課本時揭露。D/F 先以 references/browser.md 讀回原 ID、標題、模式、題序、答案、時間與可見度。備份原版和操作前快照。發現他人同步修改先重新對照。
2. A 產生細目表與題庫草稿即止。其餘先用 Python scripts/kahoot.py detect，按 references/verification.md 查核。Verify Content 存在時讀取版本最高的可用技能，缺少時由你執行內建八步，不能虛構查核或要求使用者先安裝。視需要整合現有自然科命題、素養評量、assessment-quality-auditor、kahoot-import-file-auditor。它們均非必要依賴。
3. 以 prepare 建立清冊，完成逐題逐項判定，再 pack。E 加 --audit。出現未通過先交付問題報表與建議，依授權另存修正版並重跑全卷。B 交付本機檔案後停止。
4. C/D/F 已授權網站操作才依 references/browser.md 實際執行。嚴格區分檔案產生、網站匯入、儲存後驗收、學生端正式判分。不得把本機比對冒充線上測試。
5. 報告已完成與未完成的步驟、題數、未決題號、網站連結、完整檔案路徑、證據來源、引擎及版本、假設和限制。檔名末尾使用臺灣日期與時間。

## Wayground

使用完整 JSON 題庫匯出 Wayground 或核對教師端讀回時，請參閱[匯出與驗收流程](references/wayground.md)。
