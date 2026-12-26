"""Offline regression tests. Never access an account."""
from tempfile import TemporaryDirectory
from pathlib import Path
import kahoot as k
from unittest.mock import patch
import copy
def test():
    x=dict(question='3 × 4 = ?',answers=['12','7'],correct=[1],seconds=20,type='測驗',why='4+4+4=12')
    y=dict(question='3+4=7',answers=['是','否'],correct=[1],seconds=20,type='是非題',why='相加得七')
    d=[x,y]
    k.inspect(d)
    with TemporaryDirectory() as tmp:
        with patch.object(Path,'home',return_value=Path(tmp)),patch.dict(k.os.environ,{'CODEX_HOME':tmp}):
            assert k.detect() is None
        path=Path(tmp)/'quiz.xlsx'
        k.export(d,path)
        sheet=k.load_workbook(path).active
        assert sheet['B9'].value==x['question'] and sheet['H9'].value=='1' and not sheet['B10'].value
        assert k.remaining(d,[x])==[y] and k.remaining(d,d)==[]
        assert k.compare([x],[dict(x,multi=True)])
        assert k.compare([dict(x,points='標準')],[dict(x,points='無')])
        assert k.norm('MW')!=k.norm('mW') and k.norm('1 2')!=k.norm('12')
        for changed in [dict(x,correct=[2]),dict(x,answers=['7','12']),dict(x,seconds=30)]:
            try:k.remaining(d,[changed])
            except ValueError:continue
            raise AssertionError('unsafe append')
        for data in [[x,x],[dict(x,correct=[0])],[dict(x,seconds=15)],[dict(x,answers=['12','12'])]]:
            try:k.inspect(data)
            except ValueError:continue
            raise AssertionError('bad bank accepted')
        r=k.blank(k.bank(d))
        assert k.review(d,r)
        r['sources']={'A':'自然數直接重算'}
        for item in r['items'].values():
            item['derived']=[1]
            for v in item['steps'].values():v.update(state='pass',note='測試資料，僅驗證欄位')
            for v in item['checks'].values():v.update(state='pass',note='測試資料',confidence='High',evidence='A')
        assert not k.review(d,r)
        r['items']['Q01']['derived']=[2]
        assert k.review(d,r)
        r['items']['Q01']['derived']=[1]
        next(iter(r['items']['Q02']['checks'].values()))['evidence']=''
        assert k.review(d,r)
        try:k.review([dict(x,correct=[2]),y],r)
        except ValueError:pass
        else:raise AssertionError('stale review accepted')
    print('PASS: isolated detection, workbook, resume, differences, errors, wrong key, missing evidence, stale review')
if __name__=='__main__':test()
