"""Save immutable role snapshots and append shot reviews in the project."""
from pathlib import Path
import argparse,json,hashlib,shutil
from PIL import Image
from datetime import datetime, timezone

def save(source,out):
    data=json.loads(source.read_text('utf-8-sig'))
    refs=data['refs']
    if not (refs.get('face') or refs.get('model')):
        raise ValueError('档案缺少身份来源')
    if not isinstance(data.get('locks'),dict): raise ValueError('需要 locks 对象')
    files={}
    for role,paths in refs.items():
        if role not in ('model','face','body','skin','nails','toenails','master') or not isinstance(paths,list):
            raise ValueError('仅接受角色素材路径数组 '+role)
        for path in paths:
            p=(source.parent/path).resolve()
            with Image.open(p) as im:
                suffix={'JPEG':'.jpg','PNG':'.png','WEBP':'.webp'}[im.format]
                im.load()
            digest=hashlib.sha256(p.read_bytes()).hexdigest()
            files[path]=(p,digest+suffix)
    out.mkdir(parents=True,exist_ok=False)
    for p,name in files.values():
        dest=out/name
        if not dest.exists(): shutil.copyfile(p,dest)
        if hashlib.sha256(dest.read_bytes()).hexdigest()!=dest.stem:
            raise ValueError('复制校验失败')
    data['refs']={r:[files[x][1] for x in paths] for r,paths in refs.items()}
    data['version']='4.5'
    target=out/'profile.json'
    target.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
    print(target)

def validate44(row,legacy=False):
    required='shot round mode issue change result remaining'.split()
    if not all(k in row for k in required): raise ValueError('复盘记录缺字段')
    if legacy and row.get('version')=='4.2': return
    if not row.get('grade') or not row.get('variant'): raise ValueError('请记录 variant 和 grade')
    current=row.get('version')=='4.5' or 'purpose' in row or str(row['shot']).startswith('B')
    states=['通过','合理遮挡','轻微偏差','必须返修']
    if current:
        if row.get('version')!='4.5' or row.get('purpose') not in ('portrait','commerce'):
            raise ValueError('V4.5 请写明 version 和 purpose')
        if str(row['shot']).startswith('B') and row['purpose']!='commerce':
            raise ValueError('B 编号需要商品复核')
        states+=['未检查','无法确认']
    if row.get('status') not in states:
        raise ValueError('需逐帧评级')
    keys='identity skin left right support kit space grade'.split()
    if not (legacy and row.get('version')=='4.3'):
        keys+='silhouette anatomy handsFeet gait garment series'.split()
        if row.get('mode')=='repair': keys.append('protected')
    if current:
        keys+=['scale','baseline','occludedBody']
        if row['purpose']=='commerce':
            keys+=['source','color','structure']
    checks=row.get('checks')
    for k in keys:
        if not isinstance(checks,dict) or not isinstance(checks.get(k),str) or checks[k].strip() in ('','待查','未检查','无法确认','通过'):
            raise ValueError('需要具体依据或遮挡说明 '+k)

def review(source,out):
    rows=json.loads(source.read_text('utf-8-sig'))
    if not isinstance(rows,list): rows=[rows]
    required='shot round mode issue change result remaining'.split()
    for row in rows: validate44(row,legacy=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('a',encoding='utf8') as f:
        for row in rows:
            clean={k:row[k] for k in required}
            for key in ('purpose','retouch','aspect','product_view','requires_reference','substitution','motion','route','grade','variant','checks','status','state','view','phase','posture','resolution','marks','perspective','shoe_view','compare','occlusion','proportion'):
                if row.get(key): clean[key]=row[key]
            if 'verified' in row: clean['verified']=row['verified']
            clean.update(version=row.get('version','4.4'),time=datetime.now(timezone.utc).isoformat())
            print(json.dumps(clean,ensure_ascii=False),file=f)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('action',choices=['save','review'])
    cli.add_argument('source',type=Path)
    cli.add_argument('out',type=Path)
    a=cli.parse_args()
    (save if a.action=='save' else review)(a.source,a.out)
