"""Group-wide photographic direction and controlled color proofs."""
import re
import anatomy44, purpose45

def flags(cli):
    parser=cli.add_mutually_exclusive_group()
    parser.add_argument('--grade',default='auto',help='auto、C01–C10 或中文名')
    parser.add_argument('--grade-test',nargs='*',help='同一底片比较，省略编号自动选三款')
    cli.add_argument('--level',type=str.upper,choices=['L0','L1','L2','L3','L4'])
    cli.add_argument('--phase',choices=anatomy44.PHASES,help='自由行走镜头的动作阶段')
    cli.add_argument('--space',help='固定场地、家具位置、光向和时间')
    cli.add_argument('--brief',help='已读图确认的身份特征、服装结构及肤色底调')

def prepare(a,cli):
    if a.grade_test is not None:
        if a.test: cli.error('调色试拍请单用 --grade-test')
        if not a.ids and a.count is None: a.count=1
        if not a.grade_test: a.grade_test=['auto']

def choose(a,cli,cat):
    grades=cat['grade']
    names={v.split('｜')[0]:k for k,v in grades.items()}
    site=(a.space or '')+' '.join(cat['scene'].get(i,'') for i in a.scene)
    first={'哥特':'C05','晚装':'C09','学院':'C02','运动':'C10','清新':'C02',
           '都市':'C05','复古':'C04','冬日':'C08','日常':'C01','居家':'C03'}[a.look]
    reason=a.look+'造型'
    for pattern,key in [('深夜|夜街|霓虹','C06'),('雨后|夜幕','C08'),('晨光|奶油色','C03'),('工业|金属廊','C05')]:
        if re.search(pattern,site):
            first,reason=key,'现场光与空间'
            break
    if a.style in ('F01','F04','F05','F06'):
        first,reason={'F01':'C01','F04':'C02','F05':'C09','F06':'C10'}[a.style],'拍摄方式'+a.style
    selling=getattr(a,'purpose',None)=='commerce'
    if selling: first,reason='C01','保留商品原色'
    automatic=('AUTO','智能','智能调色')
    if a.grade_test is not None:
        auto=len(a.grade_test)==1 and a.grade_test[0].upper() in automatic
        codes=list(dict.fromkeys([first,'C10','C04','C09']))[:3] if auto else a.grade_test
        if auto and selling: codes=['C01','C10','C09']
        a.grade_mode='试拍'
        if not auto: reason='指定试拍'
    elif a.grade.upper() in automatic:
        codes=[first]
        a.grade_mode='智能'
    else:
        codes=[a.grade]
        a.grade_mode,reason='指定','用户指定'
    levels=['原光中性还原','轻微色彩倾向，保留自然光比','克制而清晰的色调','明显的风格化色彩','强烈风格化，保护肤色与衣料']
    a.colors=[]
    seen=set()
    for raw in codes:
        raw=re.sub(r'\s+','',raw.upper().replace('＋','+').replace('％','%'))
        suffix=re.search(r'-L[0-4]$',raw)
        level=suffix[0][1:] if suffix else a.level
        if suffix and a.level and level!=a.level: cli.error('调色强度冲突')
        terms=raw[:suffix.start()].split('+') if suffix else raw.split('+')
        if len(terms)>2: cli.error('每个配方最多混合两款')
        mix={}
        for term in terms:
            for name,code in names.items():
                if term.startswith(name): term=code+term[len(name):]
            m=re.fullmatch(r'(C[0-9]{2})(?:(?:[:*])?([1-9][0-9]?)%)?',term)
            if not m or m[1] not in grades: cli.error('未知调色或权重 '+term)
            if m[1] in mix or bool(m[2])!=(len(terms)==2): cli.error('混合请用 C10 70% + C04 30%')
            mix[m[1]]=int(m[2] or 100)
        if sum(mix.values())!=100: cli.error('混合权重合计须为100%')
        primary=max(mix,key=mix.get)
        level=level or ('L1' if primary in ('C01','C10') or
                        (primary=='C04' and a.style=='F02') else 'L2')
        key=(level,tuple(sorted(mix.items())) if level!='L0' else ())
        if key in seen: cli.error('试拍风格重复')
        seen.add(key)
        parts=[]
        for c in sorted(mix,key=mix.get,reverse=True):
            recipe=grades[c]
            if c=='C07' and (a.grade_test or len(mix)>1 or re.search('自然光|禁闪|不打闪|无闪|不加闪|只调色|仅调色',site+(a.brief or ''))):
                recipe='直闪色彩模拟｜仅微提主体中间调，背景略降，保持中性肤色和原有光向、阴影，不新增光源或投影'
            if len(mix)>1: recipe=('主调' if not parts else '辅调，仅借色彩倾向')+str(mix[c])+'% '+recipe
            parts.append(recipe)
        code=primary if len(mix)==1 else '_'.join(c+'x'+str(w) for c,w in mix.items())
        recipe=levels[int(level[1])]+('，保持原始光源与阴影' if level=='L0' else '，'+'。'.join(parts))
        a.colors.append(dict(code=code,level=level,weights=mix,recipe=recipe,mode=a.grade_mode,reason=reason))

def expand(a,base):
    skin='沿用原卡肤色、妆容和标记，去掉参考图磨皮。脸颈手同受现场光，保留下颌接触阴影。'+{
        'close':'鼻翼微孔向外颊渐淡，眼下随表情浅褶，嘴唇有细纹，不加新斑或均匀颗粒。',
        'medium':'耳缘略透光，手背骨节轻微色差，鼻梁高光随转头移动。'
    }.get(base['framing'],'靠明暗塑造体积，可见膝肘轻微色差，不刻画远景毛孔。')
    for j,g in enumerate(a.colors):
        row=dict(base,skin=skin,grade=g,space=a.space,brief=a.brief,proportion=a.proportion)
        row['variant']=f"{base['sequence']:02d}-{base['id']}-{g['code']}_{g['level']}"
        row['output_index']=(base['sequence']-1)*len(a.colors)+j+1
        anatomy44.direct(a,row)
        purpose45.direct(a,row)
        if a.grade_test:
            row['proof_group']=row['variant'].rsplit('-',1)[0]
            row['proof_action']='建立并保存同一机位中性底片，所有版本直接从底片编辑，锁定脸、动作、服装、空间与构图，仅改变成像。'
        if g['code']=='C07' and '近轴小光源' in g['recipe']:
            row['style']=row['style'].replace('现场漫射光','现场环境配近轴闪光')
        row['review']+=' 核对空间方向、脸颈手色差、衣料固有色及亮暗部层次，按实拍逐项评级。'
        row['prompt_core']='。'.join(str(x) for x in [
            row['aspect'],a.brief,row['accessories'],a.space,row['scene'],row['style'],
            row.get('state'),row['pose'],row['expression'],row['mouth'],row['contact_plan'],
            row['anatomy'],row['capture'],row['continuity'],row['skin'],g['recipe'],'保留衣料原色、肤色底调和高光细节，独立照片，无文字水印'] if x)
        if row.get('requires_reference'):
            row['prompt_core']=None
            row['review']+=' 指定视角缺失参考，暂停该帧，补图或允许替代后再生成。'
        yield row
