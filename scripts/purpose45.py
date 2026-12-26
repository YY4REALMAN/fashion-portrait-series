"""V4.5 purpose selection and evidence-led apparel views."""
import re
from pathlib import Path

# Title, crop, direction, required additional evidence
PRODUCT = {
    'B01': ('封面', 'full', '正面自然停步，突出主商品轮廓，背景简洁', None),
    'B02': ('正面版型', 'full', '正面平视站立，双臂离开衣侧，展示腰线与实际衣长', None),
    'B03': ('侧面轮廓', 'full', '按侧面参考同侧站立，双脚微错，展示侧缝与垂坠', 'side'),
    'B04': ('背面结构', 'full', '背对镜头，将头发拨到前方，完整保留后片与下摆', 'back'),
    'B05': ('上身搭配', 'medium', '正面中景，按商品位置取景，展示可见的领肩袖或腰胯搭配', None),
    'B06': ('商品细节', 'close', '只取细节图已证实的局部，保留尺度、针脚与五金，无需露脸', 'detail'),
    'B07': ('生活动态', 'full', '朝镜头自然慢行，衣摆随步伐轻动，保持商品清晰', None),
}
ALTERNATES = {
    'side': '正面小幅转移重心，展示已知前片垂坠，不露未知侧缝',
    'back': '正面中景，手臂放松，展示已知下摆与下装衔接，不展示背面',
    'detail': '正面中景展示已知配色和层次，不放大或虚构纹理',
}
SKIN = {
    'R01': '原生纪实，保留细微色差、细纹与真实瑕疵',
    'R02': '自然轻修，轻调肤色，保留真实明暗和纹理',
    'R03': '写真精修，柔化局部杂色，保留辨识特征与皮肤微反差',
    'R04': '商业精修，统一局部曝光，不抹平纹理，不改变商品原色与版型',
}

def flags(cli):
    cli.add_argument('--purpose', choices=['portrait','commerce'])
    cli.add_argument('--retouch', type=str.upper, choices=SKIN, default='R02')
    cli.add_argument('--aspect', help='正整数宽:高')
    for role in ALTERNATES:
        cli.add_argument('--'+role, type=Path)

def configure(a, cli):
    a.requested_ids = bool(a.ids)
    b = any(x.upper().startswith('B') for x in a.ids or [])
    a.purpose = a.purpose or ('commerce' if b else 'portrait')
    selling = a.purpose == 'commerce'
    if b and not selling:
        cli.error('B 编号属于带货模式')
    if selling and not a.outfit:
        cli.error('带货模式需要 --outfit 商品正面参考')
    if not selling and any(getattr(a,k) for k in ALTERNATES):
        cli.error('商品视图参数需指定 --purpose commerce')
    a.aspect = a.aspect or ('3:4' if selling else '9:16')
    if not re.fullmatch('[1-9][0-9]*:[1-9][0-9]*',a.aspect):
        cli.error('画幅格式示例 3:4')
    a.style = a.style or ('F03' if selling else 'F02')
    if selling and not a.ids:
        n = a.count if a.count is not None else (2 if a.test else 7)
        if n < 1: cli.error('数量必须为正')
        a.ids = ['B02','B06'] if a.test and n == 2 else [
            f'B{i%7+1:02d}' for i in range(n)]

def apply(a, row):
    k = row['id']
    row.update(version='4.5', purpose=a.purpose, aspect=a.aspect, retouch=a.retouch)
    if a.purpose != 'commerce':
        return
    if not row['identity'] and not (k=='B06' and a.detail):
        row['style'] += '。首张建立同一位原创成年模特，后续复用核准母版'
    if not a.kit and not a.accessories:
        row['accessories'] = '保留商品自带配件，搭配从简，不遮挡商品，不暗示随单附赠'
    row['review'] += ' 对照该款原图核实颜色、轮廓、接缝、左右与可见配件，不推测成分或功能。'
    if k not in PRODUCT:
        return
    title, scale, pose, role = PRODUCT[k]
    row['fallback'] = None
    row['product_view'] = title
    row['evidence'] = ['outfit']
    if role and not getattr(a,role):
        if a.requested_ids:
            row['requires_reference'] = role
        else:
            row['substitution'] = '缺少 '+role+' 参考，改拍正面，不充当'+title
            row['product_view'] = '正面替代'
            pose = ALTERNATES[role]
            scale = 'full' if role == 'side' else 'medium'
    elif role:
        row['details'][role] = [str(getattr(a,role).resolve())]
        row['evidence'].append(role)
    row.update(framing=scale, pose=pose, notes=pose, scene=row['scene'] or a.space or '简洁街角，自然散射光')
    if k == 'B07':
        row.update(category='walk', view='正面', gaze='看向行进方向', motion=pose)
    if k == 'B06' and a.detail:
        row.update(expression=None, mouth=None, contact_plan='只拍商品局部，避免手指遮挡')

def direct(a, row):
    row['skin'] = SKIN[a.retouch]+'。'+row['skin']
    if row['framing']=='full':
        row['anatomy'] += ' 与同组全身基准对照头肩、脚长与躯干。按同景深栏杆或桌椅校准尺度，长衣下先定位腰胯与膝踝。'
    if row.get('category')=='walk':
        row['anatomy'] += ' 保持日常短步和小幅摆臂，避免走秀跨步，视线随现场动机变化。'
    if a.purpose=='commerce':
        row['continuity'] += ' 主商品原色、款式、纹理与位置优先，环境调色避开商品，未知处不造细节。'
        if row.get('product_view')=='商品细节':
            row.update(skin='仅按实际可见范围处理',anatomy='商品局部保持真实比例',capture='对焦可验证的商品细节',continuity='按商品细节图保留实际结构、颜色和纹理。')
