# 繁中介面操作範例
限 Computer Use 的 Playwright 工作階段。先讀當次瀏覽器說明、file-uploads 及可見畫面，確認 tab 為目標、操作已授權且標籤相符。分段執行，介面改版須重新定位。範例為本次實測的標準單選與是非題，若有圖、進階題型、重名或設定另核對。勿在 shell 執行或注入網頁。

~~~js
const p=tab.playwright, snap=()=>p.domSnapshot()
const btn=name=>p.getByRole('button',{name,exact:true})
const clickText=t=>p.getByText(t,{exact:true}).click({timeout:4000})
async function chooseBank(absolutePath){
 await btn('新增').click()
 await clickText('匯入')
 await clickText('匯入試算表')
 const [ch]=await Promise.all([p.waitForEvent('filechooser',{timeout:8000}),clickText('選取檔案')])
 await ch.setFiles([absolutePath])
 nodeRepl.write((await snap()).slice(-350))
}
async function submitBank(n){
 await clickText('上傳')
 await p.getByText('已匯入 '+n+' 題',{exact:true}).waitFor({state:'visible',timeout:15000})
 await clickText('新增題目')
 nodeRepl.write((await snap()).split('- main:')[0].slice(-450))
}
~~~
檢視選取檔名後才另行呼叫 submitBank。若逾時先檢查實況，不自動重送。新增原生是非題時先選正確插入點，執行下段前必須已確定新題為空白。中文貼入後可能多出部分重複尾段。限本次剛新增、題幹開頭完全吻合且多餘字串是同一段的前綴，才可逐字移除。每次刪除後重讀，避免誤刪。
~~~js
async function fillNewTF(q,index){
 const title=p.getByRole('textbox',{name:/^題目標題/})
 if(!await p.getByRole('textbox',{name:'題目標題。點擊可新增標題。'}).count()) throw Error('非空白題')
 await title.click()
 await tab.clipboard.writeText(q)
 await title.press('Control+v')
 await title.press('Control+End')
 for(let i=0;i<q.length;i++){
   const a=await title.innerText()
   if(a===q)break
   if(!a.startsWith(q)||!q.startsWith(a.slice(q.length)))throw Error('檢查文字')
   await title.press('Backspace')
 }
 if(await title.innerText()!==q)throw Error('題幹不一致')
 const el=p.getByRole('switch').nth(index-1)
 if(await el.getAttribute('aria-checked')==='false')await el.press('Space')
 if(await el.getAttribute('aria-checked')!=='true'||await title.innerText()!==q)throw Error('核對勾選')
}
~~~
保存前後各做比對，先展開屬性。下段僅用於清單全部顯示的繁中桌面版。若出現未辨識頁、空欄或筆數不符，按題號逐一查閱，不能忽略。
~~~js
async function readBack(){
 const rows=(await snap()).split('- main:')[0].split('題目區塊').slice(1)
 const result=[]
 for(const row of rows){
  const question=row.match(/button "([^"]+)"/)[1]
  const seconds=Number([...row.matchAll(/generic: "(\d+)"/g)].at(-1)[1])
  const type=row.match(/generic: (測驗|是非題)\n/)[1]
  await btn(question).press('Enter')
  await p.getByRole('main').getByText(question,{exact:true}).waitFor({state:'attached',timeout:3500})
  const ui=await snap(), main=ui.split('- main:')[1].split('separator')[0]
  const answers=[...main.matchAll(/textbox "新增答案 [^\n]*\n\s+- paragraph: ([^\n]+)/g)].map(x=>x[1])
  const correct=[...main.matchAll(/switch "更改答案 (\d) 為正確。" \[checked\]/g)].map(x=>Number(x[1]))
  const mode=ui.match(/combobox "答案選項 ([^"]+)"/)?.[1]
  const points=ui.match(/combobox "分數 ([^"]+)"/)?.[1]
  if(!points||!correct.length||answers.length<2||(type==='測驗'&&!mode))throw Error('請人工讀回 '+question)
  result.push({question,seconds,type,answers,correct,points,multi:type==='測驗'&&mode!=='單選題'})
 }
 return result
}
~~~
以 nodeRepl.write 輸出本次所得內容，依工具規則把結果存入驗收資料夾。腳本 points 使用介面文字，如「標準」。
