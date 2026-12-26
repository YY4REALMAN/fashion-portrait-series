"""V4 shot defaults, profile loading and per-frame reference selection."""
from pathlib import Path
import json, re
ROLES = ('face','body','skin','nails','wardrobe','toenails','shoes','accessories','master')
import storyboard, purpose45
def flags(cli):
    storyboard.options(cli)
    for r in ROLES:
        cli.add_argument('--'+r,type=Path,nargs='+')
    cli.add_argument('--profile',type=Path)
    cli.add_argument('--count',type=int)
    cli.add_argument('--test',action='store_true')
    cli.add_argument('--limit',type=int,choices=range(1,6),default=5)
    cli.add_argument('--closed-shoes',action='store_true')
    cli.add_argument('--history',type=Path)

def prepare(a,cli,entries):
    a.locks={}
    if a.profile:
        data=json.loads(a.profile.read_text('utf-8-sig'))
        if a.model or a.face:
            cli.error('新身份请移除旧档案，同人补图请在档案新版本中登记')
        refs=data['refs']
        def paths(r):
            return [a.profile.parent/x for x in refs.get(r,[])]
        a.model=paths('model') or paths('face')
        a.locks=dict(data.get('locks',{}))
        overrides=bool(a.outfit) or any(getattr(a,r) for r in ('body','skin','nails','toenails'))
        for r in ROLES:
            if r in ('wardrobe','accessories','shoes'):
                continue
            if getattr(a,r):
                a.locks.pop(r,None)
            elif r!='master' or not overrides:
                setattr(a,r,paths(r))
    a.model=a.model or a.face or []
    if not a.model and a.purpose=='portrait': cli.error('请提供 --model、--face 或 --profile')
    a.history_rows=[]
    if a.history and a.history.exists():
        for line in a.history.read_text('utf-8-sig').splitlines():
            try:
                rec=json.loads(line)
                if isinstance(rec,dict): a.history_rows.append(rec)
            except ValueError: pass
    ids=[]
    for token in a.ids or []:
        m=re.fullmatch(r'([AB])(\d+)[–—~-](?:\1)?(\d+)',token.upper())
        if m:
            lo,hi=map(int,m.groups()[1:])
            if lo>hi or hi-lo>=len(entries): cli.error('机位范围无效')
            ids.extend(f'{m[1]}{j:02d}' for j in range(lo,hi+1))
        else: ids.append(token.upper())
    if a.count is not None and a.count<1: cli.error('数量必须为正')
    if ids and a.count and len(ids)!=a.count: cli.error('数量和机位数不符，请按用户意图明确逐张编号')
    if set(ids)-set(entries): cli.error('未知机位 '+str(set(ids)-set(entries)))
    if not ids:
        a.policy='free'
        ids=[f'FRE{i+1:02d}' for i in range(a.count or (2 if a.test else 7))]
    a.frames=storyboard.make(a,len(ids)) if not a.ids else []
    return ids

CONTACT = {
    'A01':'双肘承重，分辨上下两手的腕部和指缘，避免融合。',
    'A02':'人物右掌托右颊，左手握机，拇指和其余手指隔机身对握，检查手机边缘。',
    'A03':'左掌托颊，右前臂贴桌，检查桌沿遮挡。',
    'A04':'右手扶台，核对掌根接触和交叉腿支撑。',
    'A05':'右掌撑椅，左手搭膝，俯视核对腕角与座面。',
    'A06':'区分后撑手与持物手，核实悬空脚和着地脚。',
    'A07':'右手拇食指轻捏叶柄，检查靠墙侧与重心。',
}
def finish(a,row):
    k=row['id']
    i=row['sequence']-1
    if k.startswith('FRE'):
        frame=a.frames[i].copy()
        if row['scene']:
            frame.pop('scene')
            frame.pop('route')
            frame['location_group']=list(dict.fromkeys(a.scene)).index(a.scene[i])+1
        if row['expression']:
            frame['gaze']=row['expression']
            frame.pop('state',None)
        row.update(frame)
        row['pose']='，'.join((row['view'],row['motion'],row['gaze']))
        if row['framing']=='full':
            row['pose']+='。完整保留鞋底与地面。'
            if row['category']=='stand' and a.proportion=='slender':
                row['pose']+='自然舒展，视觉7.5–8头身。'
    row['accessories']=('不带包。' if a.no_bag else '')+(a.kit or ('按配饰参考定款，逐件记录后全组复用' if a.accessories else '先核实衣装现有配饰，缺少参考时依人物与服装选配并锁定清单'))
    row['skin']='按原图中间调保留面颈手肤色，柔和明暗过渡，局部高光随受光变化。'+('近景保留鼻翼纹理、眼下细褶和细绒毛，避免磨皮与均匀颗粒。' if row['framing']=='close' else '按距离呈现皮肤，不硬画毛孔。')
    row['review']+=' 对比人物自身左右的配饰位置、衣装结构、面部标记和皮肤受光。'
    hint = CONTACT.get(k,'') if a.policy!='free' else ''
    if '后侧跟拍' in row['pose'] or '背影' in row['pose']:
        hint='背影回头按躯干和肩线认左右，逐侧追至袖口，持物时检查拇指对握。'
    row['contact_plan']='按人物自身左右分别明确手的动作、掌向、接触和遮挡，手腕顺接前臂，允许甲面被挡。'+hint
    row['review']+=' 放大左右手和接触处，查掌背、拇指、受力、穿插，核对可见髋膝踝与支点。遮挡不明单列。'
    row['locks']=a.locks
    if a.style=='F02' and k.startswith('FRE'):
        row['review']+=' 复查视线缘由、肩线和重心，避免重复摆拍。'
    purpose45.apply(a,row)
    row['prior_checks']=[str(x.get('issue','')) for x in a.history_rows if x.get('shot')==k][-3:]
    full=row['framing']=='full' or (row['framing']=='custom' and k not in ('A12','A13'))
    model=row['identity']
    pool=dict(row['details'],model=model,outfit=[row['outfit']] if row['outfit'] else [],
              angle=[row['composition_only']] if row['composition_only'] else [])
    order=['face','outfit']
    if full: order+=['body','shoes','toenails','wardrobe','nails','accessories']
    else: order+=['nails','wardrobe','accessories']
    if a.closed_shoes and 'toenails' in order: order.remove('toenails')
    if a.policy=='strict' and row['composition_only']:
        order.insert(2,'angle')
    order+=['skin','angle','master']
    chosen={}
    def add(role,path):
        if path in chosen: chosen[path].append(role)
        elif len(chosen)<a.limit: chosen[path]=[role]
    if a.purpose=='commerce':
        for role in row.get('evidence',['outfit']):
            add(role,pool[role][0])
        if a.master: order.insert(0,'master')
    if model and row.get('product_view')!='商品细节':
        add('model' if not pool.get('face') else 'face',(pool.get('face') or model)[0])
    if pool.get('face') and full and not pool.get('body'): order.insert(3,'model')
    for r in order:
        if pool.get(r) and r not in chosen.get(pool[r][0],[]): add(r,pool[r][0])
    for r in order+['model']:
        for path in pool.get(r,[])[1:]:
            if path not in chosen: add(r,path)
    row['references']=[dict(path=p,roles=roles) for p,roles in chosen.items()]
    row['describe_only']=[r for r,paths in pool.items() if any(p not in chosen for p in paths)]
    if row['composition_only'] and row['composition_only'] not in chosen:
        row.update(mode='text',composition_only=None,fallback='参考位已满，机位转文字')
    return row
