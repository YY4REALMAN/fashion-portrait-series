"""Triage measured projections. Marks come from visual inspection, never guessed."""
import argparse,json,math
from statistics import median
from pathlib import Path
from PIL import Image

def inspect(row,root):
    with Image.open(root/row['file']) as im:
        im.load()
        w,h=im.size
    m=row.get('marks',{})
    out={'variant':row['variant'],'size':[w,h],'metrics':{},'flags':[]}
    flag=out['flags'].append
    v=out['metrics']
    if row.get('posture') not in ('站姿','行走') or row.get('perspective')!='平视':
        out['skip']='按可见关节和支点人工复核，跳过站姿量尺'
        return out
    if not all(k in m for k in ('top','chin','ground')):
        out['skip']='缺少清楚的头顶、下巴或承重面'
        if not row.get('occlusion'): flag('补标或说明遮挡')
        return out
    def coord(x,limit):
        if type(x) not in (int,float) or not 0<=x<limit: raise ValueError('坐标超出画面')
        return x
    t,c,b=[coord(m[k],h) for k in ('top','chin','ground')]
    if not t<c<b: raise ValueError('头顶、下巴和地面顺序错误')
    head=c-t
    v['heads']=(b-t)/head
    v['coverage']=(b-t)/h
    if row.get('version')=='4.5':
        if v['coverage']<.67 and not row.get('environmental'):
            flag('人物占比较低，核实环境留白与视觉身高')
        for name in ('waist','knee','support_y'):
            if name in m:
                v[name]=(coord(m[name],h)-t)/(b-t)
        if 'waist' in v and 'knee' in v and not 0<v['waist']<v['knee']<1:
            flag('腰膝标注顺序异常')
    if row.get('proportion')=='slender' and not 7.15<=v['heads']<=8.4:
        flag('复核头肩、发量与躯干比例')
    def span(key):
        x,y=m[key]
        for pt in (x,y):
            if len(pt)!=2: raise ValueError('需两端点')
            coord(pt[0],w)
            coord(pt[1],h)
        d=math.dist(x,y)
        if d<=0: raise ValueError('测量长度须大于零')
        return d
    if row.get('shoe_view')=='侧面平底' and 'shoe' in m:
        v['shoe_head']=span('shoe')/head
        if v['shoe_head']<.93 or v['shoe_head']>1.52: flag('复核侧面鞋长、鞋型与脚踝')
        if 'other' in m:
            v['shoe_pair']=span('other')/span('shoe')
            if abs(v['shoe_pair']-1)>.18: flag('复核双鞋同码与远近缩短')
        if row['posture']=='行走' and 'ankles' in m:
            v['stride_shoe']=span('ankles')/span('shoe')
            if v['stride_shoe']>2.55: flag('复核日常步幅、承重及裙摆')
    for k in ('shoulders','hand','hem'):
        if k in m:
            v[k]=((coord(m[k],h)-t)/(b-t) if k=='hem' else span(k)/head)
    return out

def scan(rows,root):
    if not rows or len(set(x['variant'] for x in rows))!=len(rows): raise ValueError('清单为空或编号重复')
    results=[inspect(x,root) for x in rows]
    groups={}
    for r,x in zip(rows,results):
        if r.get('compare'):
            groups.setdefault(r['compare'],[]).append(x)
    for group in groups.values():
        for k,tol in dict(heads=.08,shoe_head=.13,shoulders=.15,hand=.18,hem=.07,waist=.045,knee=.05,support_y=.08).items():
            valid=[x for x in group if k in x['metrics']]
            if len(valid)<2: continue
            ref=median(x['metrics'][k] for x in valid)
            anchors=[x for r,x in zip(rows,results) if r.get('anchor') and x in valid]
            if len(anchors)>1: raise ValueError('同一比较组只选一个基准')
            if anchors: ref=anchors[0]['metrics'][k]
            for x in valid:
                delta=abs(x['metrics'][k]-ref)
                if delta>(tol if k in ('hem','waist','knee','support_y') else tol*ref)*(0.5 if len(valid)==2 and not anchors else 1):
                    x['flags'].append('同组差异需对照 '+k)
    for x in results:
        x['metrics']={k:round(v,3) for k,v in x['metrics'].items()}
    return results

def main():
    p=argparse.ArgumentParser()
    p.add_argument('manifest',type=Path)
    p.add_argument('--expected',type=int)
    p.add_argument('--final',action='store_true')
    p.add_argument('--purpose',choices=['portrait','commerce'])
    a=p.parse_args()
    rows=json.loads(a.manifest.read_text('utf-8-sig'))
    results=scan(rows,a.manifest.parent)
    print(json.dumps(results,ensure_ascii=False,indent=2))
    if a.final:
        if len(rows)!=a.expected: p.error('须用 --expected 指定交付总数且清单数量相符')
        if len({(a.manifest.parent/r['file']).resolve() for r in rows})!=len(rows):
            p.error('同一文件不能重复交付')
        import records
        for r,x in zip(rows,results):
            records.validate44(r)
            if a.purpose and (r.get('purpose')!=a.purpose or r.get('version')!='4.5'):
                p.error('验收模式或版本不符')
            if r.get('version')=='4.5':
                if r['status'] in ('未检查','无法确认','必须返修'):
                    p.error('未完成验收 '+r['variant'])
                if r['status']!='通过' and not str(r.get('resolution') or '').strip():
                    p.error('需解释偏差或遮挡 '+r['variant'])
                if r['purpose']=='commerce' and (r.get('requires_reference') or r.get('verified') is not True):
                    p.error('必须逐项核实实际展示的商品信息')
            w,h=x['size']
            u,v=map(int,r.get('aspect','3:4' if r.get('purpose')=='commerce' else '9:16').split(':'))
            if min(u,v)<=0 or w*v!=h*u: p.error('画幅不符 '+r['variant'])
            if r.get('posture') in ('站姿','行走'):
                if r.get('proportion') not in ('slender','original'): p.error('需注明身材模式')
                if not r.get('perspective'): p.error('需注明透视')
                if x.get('skip') and not str(r.get('occlusion') or '').strip(): p.error('缺少标注，需注明遮挡原因')
                if r.get('shoe_view')=='侧面平底' and not x.get('skip') and not r.get('occlusion'):
                    needed={'shoe','ankles'} if r['posture']=='行走' else {'shoe'}
                    if needed-set(r.get('marks',{})): p.error('侧面鞋长或步幅缺少标注')
            if r.get('posture') not in ('局部','坐姿','站姿','行走','其他'): p.error('需注明姿态')
            if r['posture'] in ('站姿','行走') and r.get('perspective')!='平视' and not r.get('occlusion'):
                p.error('需说明未量尺的透视或遮挡原因')
            if r['status']=='必须返修' or (x['flags'] and not str(r.get('resolution') or '').strip()):
                p.error('还有未处理项 '+x['variant'])
if __name__=='__main__': main()
