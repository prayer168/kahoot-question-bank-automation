# 單元資料夾與操作
優先使用老師指定的資料夾，未指定時使用目前工作區下的 kahoot/{年級}{學科}/{年級}{上或下}學期/{版本}_{單元}_{主題}。若已指定雲端硬碟，確認路徑可寫，無法使用時改存工作區並說明位置。保留既有檔案，使用臺灣 YYYYMMDD_HHMMSS 時間戳記。未確認時不聲稱已遠端同步。

命題先對齊教學目標與學生年段。20 題初案記憶 2、理解 6、應用 8、分析 4，可隨教材調整。選項對應具體迷思，避免長短洩答、題間洩答和規律答案。使用明確情境、單一問題。時間依閱讀量和推理量給定。既有 xlsx 讀取所有工作表、隱藏列、選項和多重答案，辨識表頭與空白樣本，逐一轉下列格式。不得把解析當選項。

輸入為 UTF-8 JSON 陣列，每題一筆，例如
~~~json
[{"id":"U4-01","type":"測驗","question":"三乘四是多少？","answers":["7","12","16","9"],"correct":[2],"seconds":20,"why":"三組各四個，共十二個。","goal":"乘法","level":"理解","difficulty":"易","source":"自編","distractors":["誤加","正解","四的平方","三的平方"]}]
~~~
正解從 1 起，多選按升序另填 multi:true。是非題依序是、否。可附 image、points。其他原生題型見腳本 inspect，必填 setup，answers 列出具體容許答案、排序、熱區或評分單元。無標答用 correct:[]，非計時內容 seconds:0。進階題型須依當次編輯器確認設定合法性。

在技能目錄執行，Python 3.10+、openpyxl、python-docx。缺套件時在專案隔離環境安裝。參數使用實際完整引號路徑。
~~~text
python scripts/kahoot.py detect
python scripts/kahoot.py prepare 完整輸入.json 單元目錄
python scripts/kahoot.py pack 單元目錄 批次
python scripts/kahoot.py pack 單元目錄 批次 --existing 已讀回.json
python scripts/kahoot.py pack 單元目錄 批次 --audit
python scripts/kahoot.py compare 完整輸入.json 儲存後讀回.json 網站驗收目錄
~~~
批次是 prepare 印出的時間。輸入永遠是目標全文。D 以使用者的「擴充到」為總數、「再加」為增量。--existing 必須是剛讀回的完整前綴，無差異就不產生追加。中斷時重讀，若為非連續缺題，逐一對照唯一題幹與 ID，另製僅缺題清單，於網站插回指定位置，不重送已完成批次。F 只在允許時直接編輯差異，記錄前後對照、來源與問題等級到 08，保存原檔到 10，禁止把差異當成追加。
