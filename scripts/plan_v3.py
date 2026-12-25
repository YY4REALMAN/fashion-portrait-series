"""Compose a shot plan without reading or modifying any user's photos."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CAT=json.loads((ROOT/'references/catalog.json').read_text(encoding='utf8'))

def flags(parser):
    parser.add_argument('--proportion',choices=['slender','original'],default='slender')
    parser.add_argument('--mode',choices=['hybrid','image','text'])
    parser.add_argument('--policy',choices=['strict','adapt','free'],default='strict')
    parser.add_argument('--scene',nargs='+')
    parser.add_argument('--expression',nargs='+')
    parser.add_argument('--style',default='F02')
    parser.add_argument('--closed-mouth',action='store_true')
    parser.add_argument('--no-bag',action='store_true')

def settings(a,cli,ids):
    if a.pose_text and a.mode not in (None,'text'):
        cli.error('--pose-text 与选择的模式冲突')
    a.mode='text' if a.pose_text else a.mode or 'hybrid'
    for key in ('scene','expression','style'):
        vals=[a.style] if key=='style' else getattr(a,key) or [None]
        if len(vals) not in (1,len(ids)):
            cli.error(key+' 需给一个或逐张给出')
        for v in vals:
            if v is not None and v not in CAT[key]:
                cli.error('未知编号 '+v)
        if key!='style':
            setattr(a,key,vals if len(vals)>1 else vals*len(ids))
    if a.closed_mouth and any(e in ('E08','E09') for e in a.expression):
        cli.error('闭唇与说话或露齿冲突，请按用户要求改选表情')

def guide_path(k):
    return ROOT/'assets/guides'/('v32' if k in ('A04','A07') else '')/(k+'.png')

def shot(a,i,k,pic,pose,check,notes):
    mode=a.mode
    guide=guide_path(k)
    visual=guide if mode=='hybrid' else pic if mode=='image' else None
    reason=None
    if a.policy=='free':
        visual=None
        reason='自由创作仅参考动作主题'
    elif mode!='text' and not (visual and visual.is_file()):
        visual=None
        reason='无对应视觉参考，使用文字'
    s,e=a.scene[i],a.expression[i]
    exp=CAT['expression'].get(e)
    if s and k in ("A01","A02","A03","A04","A05","A06","A07"):
        notes=pose
    if a.no_bag:
        for src,dst in [('一手提包','另一手自然下垂'),('左手提包','左手自然下垂'),('左手垂提包','左手自然下垂'),
                        ('包在身旁、',''),('包在凳上、',''),('包在旁。',''),
                        ('包带长度','腰线'),('包宽和垂落高度、',''),('肩带所在侧','袖口'),('腰带扣和腰线','腰线')]:
            pose,check,notes=(v.replace(src,dst) for v in (pose,check,notes))
    if e and e not in ("E02","E08","E09","E10") and k in ("A01","A02","A03","A04","A05","A06","A07"):
        import re
        def clear(v):
            return re.sub('脸向镜头直视|抬眼看镜头|微歪直视|直视镜头|直视|眼望镜头|眼望画面左方|低头看叶|低头看手|头和眼朝画面左|视线侧移|目光侧移|头侧转|侧看|回望','',v).replace('，、','，').replace('，，','，')
        pose=clear(pose)
        notes=pose
        check=check.replace('不要继承角色卡的侧看。','').replace('低头侧脸','指定脸向')
    if e=='E10' and k not in ('A03','A07'):
        pose=pose.replace('直视','侧看').replace('抬眼看镜头','抬眼侧看').replace('低头看叶','微低头侧看')
        check=check.replace('不要继承角色卡的侧看。','')
        notes=pose
    if k=='A06' and a.policy=='adapt':
        pose=pose.replace('禁止膝搭膝。','')
        notes=notes.replace('禁止膝搭膝。','')
    if a.policy=='free':
        pose='自由选择重心、动作与视线，机位名称仅供灵感。'
        check='对照原卡、穿搭与本次自定动作检查。'
        notes='自由创作'
    if a.policy!='free':
        if k in ('A04','A07','A09','A11'):
            pose+=' 主摄退开，腰高近水平，肩颈舒展，支撑腿自然伸直，保留原卡头肩比例及衣图腰线、衣摆长度。'
            check+=' 对照原卡检查头肩放大、腰线下移、腿部缩短和鞋子畸变。'
        elif k=='A05':
            pose+=' 保持高位斜俯，退开取全椅，髋部微倾，头不前探。'
            check+=' 检查头膝透视和小腿缩短。'
        elif k=='A06':
            pose+=' 侧拍拉开距离，伸展腿沿对角线，膝踝错开。'
            check+=' 检查近鞋过大和大腿透视缩短。'
    if a.proportion=='original' and k in ('A04','A07') and mode=='hybrid' and visual:
        visual=ROOT/'assets/guides'/(k+'.png')
    style=CAT['style'][a.style]
    if a.style=='F02':
        style+='。朋友用手机主摄记录动作中途，现场漫射光和正常景深，肩线自然错开，保留真实衣褶和零散发丝，避免正面展示式定格。'
        if a.policy!='free':
            style+=dict(A04='刚靠上石台或栏台，重心还在转移，身体斜向台面，肩颈放松。',A07='靠墙时指尖轻转叶柄，手腕放松，肩背受力自然。').get(k,'')
        check+=' 检查动作是否有自然缘由，避免僵直对称。'
    if a.policy!='free' and k in ('A04','A07','A09','A11') and a.proportion=='slender':
        pose+=' 完整站姿争取视觉7.5–8头身，含发顶的头高约占人物全高13%，自然长腿，头不前探，保留真实肩胯宽和腿围。'
        check+=' 估算发顶至鞋底与发顶至下巴之比，兼查腰线与膝踝，拒绝拉伸。'
    return dict(sequence=i+1,mode=mode if visual else 'text',fallback=reason,
        composition_only=str(visual) if visual else None,
        policy=a.policy,scene=CAT['scene'].get(s),expression=exp,
        mouth='闭唇不露齿' if a.closed_mouth else None,
        accessories='不带包' if a.no_bag else '以本次服装为准',
        style=style,pose=pose,review=check,notes=notes)
