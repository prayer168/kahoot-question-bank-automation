"""Local preparation and comparison. Live actions use the agent's Chrome tools."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import argparse, json, hashlib, re, sys, subprocess, unicodedata, os
from collections import Counter
from openpyxl import load_workbook, Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter
from docx import Document

BASE=Path(__file__).resolve().parents[1]
STEPS='完整性 學科知識 獨立解題 全選項查證 答案唯一性與完整性 命題品質 平台相容性 修正後複驗'.split()
DIRS='01_原始教材 02_命題規劃 03_完整題庫 04_Kahoot匯入檔 05_圖片素材 06_教師解析 07_驗證報表 08_修正與複驗 09_網站驗收 10_歷史版本'.split()
TF='是非題'
QUIZ='測驗'
def need(cond,msg):
    if not cond: raise ValueError(msg)
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,obj):
    with path.open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def norm(x):return unicodedata.normalize("NFC",x).strip()
def size(x):return len(x.encode('utf-16-le'))//2
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def now():return datetime.now(timezone(timedelta(hours=8))).strftime('%Y%m%d_%H%M%S')
def detect(offline=False):
    if offline:return None
    home=Path.home()
    paths=[Path(os.environ.get('CODEX_HOME',home/'.codex'))/'skills/verify-content', home/'.agents/skills/verify-content']
    paths+=list((home/'.codex/plugins/cache').glob('*/*/*/skills/verify-content'))
    hits=[]
    for path in paths:
        doc=path/'SKILL.md'
        if not doc.exists():continue
        m=re.search(r'(?im)^\s*(?:>\s*)?version:\s*["\x27]?v?(\d+\.\d+\.\d+)',doc.read_text(encoding='utf-8-sig'))
        if m:hits.append((tuple(map(int,m[1].split('.'))),path))
    if hits:
        ver,path=max(hits,key=lambda a:a[0])
        return '.'.join(map(str,ver)),path
def inspect(data):
    need(isinstance(data,list) and data,'題庫須為非空陣列')
    seen=set()
    for i,x in enumerate(data,1):
        q,a,k,t,y=x['question'],x['answers'],x['correct'],x['seconds'],x['type']
        need(isinstance(q,str) and norm(q) and size(q)<=120 and norm(q) not in seen,f'Q{i} 題幹空白、重複或過長')
        seen.add(norm(q))
        need(isinstance(a,list) and all(isinstance(v,str) and norm(v) for v in a),f'Q{i} 選項缺漏')
        need(type(t)==int and 0<=t<=240 and isinstance(k,list) and all(type(n)==int and 1<=n<=len(a) for n in k) and len(k)==len(set(k)),f'Q{i} 秒數或答案不合法')
        if y in [TF,QUIZ]:
            need(k and (len(k)==1 or x.get('multi') is True) and x.get('why','').strip(),f'Q{i} 缺解釋、正解或複選設定')
            need(len(set(map(norm,a)))==len(a) and 2<=len(a)<=4 and max(map(size,a))<=75 and t in (5,10,20,30,60,120),f'Q{i} 選項或秒數錯誤')
            if y==TF:need(a in [['是','否'],['是','非']] and len(k)==1,f'Q{i} 是非格式')
        else:
            need(y in '簡答題 排列解謎 滑桿 圖標答題 票選活動 文字雲 開放式問答 腦力激盪 量表 圖標 NPS量表 投影片'.split() and x.get('setup') and a,f'Q{i} 須附原生操作與檢核單元')
            if y in ['簡答題','排列解謎','滑桿','圖標答題']:need(k and x.get('why'),f'Q{i} 缺答案或解釋')
def bank(data):
    return dict(version=sha(data),complete=True,total=len(data),units=sum(len(x['answers']) for x in data),
      items=[dict(id=f'Q{i:02}',stem=x['question'],checks=[f'{n} {a}' for n,a in enumerate(x['answers'],1)]) for i,x in enumerate(data,1)])
def blank(b):
    return dict(version=b['version'],digest=hashlib.sha256(json.dumps(b,sort_keys=True).encode()).hexdigest(),sources={},items={q['id']:dict(derived=None,steps={s:dict(state='pending',note='') for s in STEPS},checks={a:dict(state='pending',note='',evidence='',confidence='') for a in q['checks']}) for q in b['items']})
def review(data,r):
    tmp=blank(bank(data));errors=[]
    for k in ['version','digest']:need(tmp[k]==r[k],'版本變更，請重建查核清冊')
    need(set(tmp['items'])==set(r['items']),'題號不一致')
    for key,x in zip(tmp['items'],data):
        z=r['items'][key]
        if z.get('derived')!=x['correct'] or not isinstance(z.get('derived'),list) or any(type(n)!=int for n in z['derived']):errors.append(key+' 推導與標答不符或未填')
        for group in ('checks','steps'):
            need(set(tmp['items'][key][group])==set(z[group]),key+' 欄位或選項不同')
            for n,entry in z[group].items():
                good=entry.get('state')=='pass' and entry.get('note','').strip()
                if group=='checks':good=good and entry.get('confidence') in ['High','Medium'] and entry.get('evidence','').strip()
                if not good:errors.append(key+' '+n)
    if not isinstance(r.get('sources'),dict) or not any(isinstance(v,str) and v.strip() for v in r.get('sources',{}).values()):errors.append('缺少來源索引')
    return errors
def payload(x):
    answers=[norm(v) for v in x['answers']]
    if x['type']==TF and answers==['是','非']:answers=['是','否']
    return [x['type'],norm(x['question']),answers,sorted(x['correct']),x['seconds']]
def compare(expected,actual):
    errors=[]
    if len(expected)!=len(actual):errors.append('題數不符')
    for i,(x,y) in enumerate(zip(expected,actual),1):
        a,b=payload(x),payload(y)
        for field,u,v in zip(['題型','題幹','選項','答案','秒數'],a,b):
            if u!=v:errors.append(f'Q{i} {field}')
        if x.get("multi",False)!=y.get("multi",False):errors.append(f'Q{i} 複選設定')
        for f in ('points','image','setup'):
            if f in x and x[f]!=y.get(f):errors.append(f'Q{i} {f}')
    return errors
def remaining(data,existing):
    need(len(existing)<=len(data),'線上題數超過目標')
    errs=compare(data[:len(existing)],existing)
    need(not errs,'既有題序或設定不同，禁止直接追加 '+str(errs))
    return data[len(existing):]
def export(items,path):
    rows=[[x['question'],*x['answers'],*([None]*(4-len(x['answers']))),x['seconds'],','.join(map(str,x['correct']))] for x in items if x['type']==QUIZ]
    if not rows:return
    need(len(rows)<=200,'超過範本容量，請分批')
    w=load_workbook(BASE/'assets/KahootQuizTemplate.xlsx');s=w.active
    need(s['B8'].value.startswith('Question') and s['H8'].value.startswith('Correct'),'範本已變更')
    for i,row in enumerate(rows,9):
        for j,v in enumerate(row,2):
            c=s.cell(i,j);c.value=v
            if isinstance(v,str):c.data_type='s'
    import io
    buf=io.BytesIO();w.save(buf)
    actual=[list(row) for row in load_workbook(buf).active.iter_rows(min_row=9,max_row=208,min_col=2,max_col=8,values_only=True) if any(row)]
    need(actual==rows and len(buf.getvalue())<=1000000,'匯出回讀不一致或過大')
    with path.open('xb') as fp:fp.write(buf.getvalue())


def sheets(path,tables):
    wb=Workbook();wb.remove(wb.active)
    for name,heads,rows,widths in tables:
        s=wb.create_sheet(name);s.append(heads.split('|'))
        for row in rows:s.append(row)
        for i,width in enumerate(widths,1):s.column_dimensions[get_column_letter(i)].width=width
        for n,row in enumerate(s,1):
            height=1
            for c,width in zip(row,widths):
                if isinstance(c.value,str):c.data_type='s'
                height=max(height,sum(1+int(len(line)*2.25/(width-3)) for line in str(c.value).splitlines()))
                c.font=Font(name='Microsoft JhengHei',size=11,bold=n==1,color='FFFFFF' if n==1 else '17304A')
                c.fill=PatternFill('solid',fgColor='086763' if n==1 else 'EFF6FA' if n%2 else 'FFFFFF')
                c.alignment=Alignment(wrap_text=True,vertical='center')
            s.row_dimensions[n].height=32 if n==1 else min(405,18*height+12)
        s.freeze_panes='B2';s.auto_filter.ref=s.dimensions
    wb.save(path);need(len(load_workbook(path).sheetnames)==len(tables),'報表回讀失敗')
def prepare(args):
    d=read(args.input);inspect(d)
    unit=Path(args.unit)
    for name in DIRS:(unit/name).mkdir(exist_ok=True,parents=True)
    t=now();b=bank(d)
    for n,label,obj in [(3,'題庫',d),(7,'清冊',b),(7,'查核',blank(b))]:
        write(unit/DIRS[n-1]/f'{label}_{t}.json',obj)
    print(t,b['total'],b['units'])
def pack(args):
    root=Path(args.unit);t=args.id
    need(re.fullmatch(r'\d{8}_\d{6}',t),'批次格式錯誤')
    def get(n,label):return read(root/DIRS[n-1]/f'{label}_{t}.json')
    d=get(3,'題庫');inspect(d);r=get(7,'查核');b=get(7,'清冊')
    need(b==bank(d),'題庫版本不同，請重建清冊')
    errs=review(d,r)
    vc=detect(args.builtin)
    engine='內建八步查核'
    if vc:
        checker=vc[1]/'scripts/bank_check.py'
        if checker.is_file():
            engine='Verify Content '+vc[0]+' + 內建'
            ret=subprocess.run([sys.executable,str(checker),str(root/DIRS[6]/f'清冊_{t}.json'),str(root/DIRS[6]/f'查核_{t}.json')],capture_output=True,encoding='utf8',errors='replace',env=dict(os.environ,PYTHONUTF8='1'))
            if ret.returncode:errs.append('外部檢核 '+(ret.stdout+ret.stderr)[:260])
    stamp=now()
    def dest(n,label,ext='xlsx'):
        path=root/DIRS[n-1]/f'{label}_{t}_{stamp}.{ext}'
        need(not path.exists(),'同秒重跑，請稍後重試')
        return path
    Q=[];O=[];S=[];plan=[];doc=Document();doc.add_heading(root.name,0)
    for i,(q,x) in enumerate(zip(b['items'],d),1):
        key=q['id'];z=r['items'][key];why=x.get('why','');ans='、'.join(str(n) for n in x['correct'])
        Q.append([key,x['type'],q['stem'],'\n'.join(q['checks']),ans,str(z['derived']),x['seconds'],why])
        plan.append([key,x.get('goal','未註明'),x.get('level','未註明'),x.get('difficulty','未註明'),x.get('source','見來源索引')])
        for a,v in z['checks'].items():O.append([key,a,v['state'],v['note'],v['evidence'],v['confidence']])
        for a,v in z['steps'].items():S.append([key,a,v['state'],v['note']])
        doc.add_heading(str(i)+'．'+q['stem'],2)
        doc.add_paragraph('答案　'+'、'.join(q['checks'][n-1] for n in x['correct']) if ans else '意見蒐集或教學內容')
        doc.add_paragraph(why or x.get('setup',''))
    doc.save(dest(6,'教師解析','docx'))
    tab=('完整題庫','題號|題型|題幹|選項或檢核單元|標答|推導|秒數|解析',Q,[10,14,48,44,10,12,10,46])
    sheets(dest(2,'雙向細目'),[('題目對照','題號|目標|認知層次|預估難度|教材定位',plan,[10,35,18,18,50]),('分布','目標|認知層次|題數',[[a,b,c] for (a,b),c in Counter((v[1],v[2]) for v in plan).items()],[40,20,12])])
    sheets(dest(3,'完整題庫'),[tab])
    sheets(dest(7,'驗證報表'),[('摘要','項目|結果',[['檢核',engine],['題數',len(Q)],['選項或單元',len(O)],['狀態','暫停匯出' if errs else '內容紀錄完備，線上待驗'],*([['問題',e] for e in errs])],[22,78]),tab,('全選項','題號|項目|狀態|判斷|證據|信心',O,[10,38,14,50,50,15]),('八步','題號|步驟|狀態|理由',S,[10,26,14,70]),('來源','代號|位置',list(r['sources'].items()),[15,90])])
    print(engine,'issues',len(errs),errs[:3])
    if errs:return 1
    if args.audit:return 0
    existing=read(args.existing) if args.existing else []
    todo=remaining(d,existing)
    if not todo:print('已完成，無需重複匯入');return 0
    jobs=[];row=8
    for i,x in enumerate(todo,len(existing)+1):
        if x['type']==QUIZ:row+=1
        jobs.append(dict(x,position=i,excelRow=row if x['type']==QUIZ else None))
    write(dest(4,'網頁操作清單','json'),dict(start=len(existing),target=len(d),digest=b['version'],jobs=jobs))
    export(todo,dest(4,'追加' if existing else '匯入'))
    print('Excel',row-8,'Web',len(todo)-row+8)
    return 0
def main():
    parser=argparse.ArgumentParser()
    sp=parser.add_subparsers(dest='command',required=True)
    sp.add_parser('detect')
    p=sp.add_parser('prepare');p.add_argument('input');p.add_argument('unit')
    p=sp.add_parser('pack');p.add_argument('unit');p.add_argument('id');p.add_argument('--existing');p.add_argument('--builtin',action='store_true');p.add_argument('--audit',action='store_true')
    p=sp.add_parser('compare');p.add_argument('expected');p.add_argument('actual');p.add_argument('out')
    a=parser.parse_args()
    if a.command=='detect':print(detect() or '內建八步查核')
    elif a.command=='prepare':prepare(a)
    elif a.command=='pack':return pack(a)
    else:
        x,y=read(a.expected),read(a.actual);inspect(x);e=compare(x,y)
        path=Path(a.out);path.mkdir(parents=True,exist_ok=True)
        write(path/f'讀回比對_{now()}.json',dict(expected=sha(x),actual=sha(y),count=len(y),errors=e,scope='文字、題型、答案、秒數及已指定設定，不含正式判分'))
        print(len(y),e);return int(bool(e))
if __name__=='__main__':
    try:sys.exit(main())
    except (KeyError,ValueError,TypeError,OSError,AttributeError) as exc:print('停止',exc);sys.exit(2)
