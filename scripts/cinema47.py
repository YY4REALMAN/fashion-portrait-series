"""Cinematic shot and single-master proof plans. No image rendering."""
import argparse
import hashlib
import json
import re
from pathlib import Path

LOOKS = {
    'M01': '自然电影感｜跟随现场主光，稍压分散视线的背景亮块，保留自然肤色和街景细节。',
    'M02': '日系电影感｜用窗光或天空漫射光拉开浅色层次，阴影通透，保留白衣纹路。',
    'M03': '港风电影感｜从现有街灯、店面或窗景提取局部色彩对比，保留城市暗部和光源层次。',
    'M04': '欧洲文艺电影感｜借建筑侧光与低彩度环境突出人物，保留有叙事作用的留白和中间调。',
    'M05': '高反差电影感｜让背景暗部连成片，集中保留眼神光、衣料起伏和有依据的轮廓光。',
    'M06': '柔光浪漫电影感｜让真实逆光或窗边亮部轻柔扩散，保持睫毛、发际与面料焦内清晰。',
}
LEVELS = ('关闭', '轻收背景反差', '自然分层', '明显强化明暗主次', '强烈戏剧光比，守住暗纹和亮部')
HINTS = (
    ('M03', '霓虹|港风|neon'), ('M06', '日落|逆光|晨光|sunset|backlit'),
    ('M05', '戏剧|暗黑|黑色礼服|dramatic'), ('M04', '书店|文学|古城|bookshop'),
    ('M02', '日系|清新|校园|清晨|airy'),
)


def select(scene):
    for code, pattern in HINTS:
        if re.search(pattern, scene, re.I):
            return code
    return 'M01'


def recipe(code, level, purpose):
    if level is None:
        level = 1 if purpose == 'commerce' else (1 if code == 'M01' else 2)
    text = ''
    if level:
        text = LOOKS[code] + LEVELS[level] + '。遵循现有光源与景深，保住肤色、阴影细节和材质光泽。'
        if purpose == 'commerce':
            text += '只调环境层次，商品颜色、结构、边缘与纹理不变。'
    return dict(style=code, intensity=f'M-L{level}', direction=text)


def flags(parser):
    parser.add_argument('--cinema', choices=['auto', *LOOKS], default='auto')
    parser.add_argument('--cinema-level', choices=[f'M-L{i}' for i in range(5)])


def configure(a, cli, catalog):
    explicit = a.cinema_level is not None
    level = int(a.cinema_level[-1]) if explicit else None
    scene = ' '.join([a.space or '', *(catalog['scene'].get(k,'') for k in a.scene)])
    if a.grade_test or all(g['level']=='L0' for g in a.colors):
        if level or (a.cinema != 'auto' and level is None):
            cli.error('纯调色试拍或原光 L0 请关闭电影效果，电影试拍用 cinema47.py')
        level = 0
    code = select(scene) if a.cinema == 'auto' else a.cinema
    return dict(recipe(code, level, a.purpose), selection=a.cinema)


def attach(row, plan):
    row['cinema'] = plan
    if row['prompt_core'] and plan['direction']:
        row['prompt_core'] += '。' + plan['direction']
        row['review'] += ' 复查明暗焦点、肤色衣色、边缘光晕、景深与主体清晰度。'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('master', type=Path)
    cli.add_argument('--purpose', choices=['portrait','commerce'], default='portrait')
    cli.add_argument('--scene', default='')
    cli.add_argument('--proof', nargs='+', help='M01 M04 M06 or M05-L1 M05-L3')
    flags(cli)
    a = cli.parse_args()
    from PIL import Image
    with Image.open(a.master) as im:
        im.verify()
    digest = hashlib.sha256(a.master.read_bytes()).hexdigest()
    first = select(a.scene) if a.cinema == 'auto' else a.cinema
    if a.proof and a.cinema != 'auto':
        cli.error('Use either --proof or --cinema')
    if a.proof:
        specs = a.proof
    elif a.cinema != 'auto':
        specs = [first] if a.cinema_level else [first + '-L' + str(i) for i in (1,2,3)]
    elif a.cinema_level == 'M-L0':
        specs = [first]
    else:
        specs = list(dict.fromkeys([first,'M04','M06','M01']))[:3]
    default = int(a.cinema_level[-1]) if a.cinema_level else (1 if a.purpose=='commerce' else 2)
    seen, rows = set(), []
    for i, spec in enumerate(specs, 1):
        m = re.fullmatch(r'(M0[1-6])(?:-L([0-4]))?', spec)
        if not m:
            cli.error('Expected M01–M06 or M01-L0 through M06-L4')
        code = m[1]
        level = int(m[2]) if m[2] else default
        key = (code if level else None, level)
        if key in seen:
            cli.error('Duplicate proof')
        seen.add(key)
        plan = recipe(code, level, a.purpose)
        rows.append(dict(plan, output_index=i, variant=f'{i:02d}-{code}-L{level}',
                         purpose=a.purpose, master=str(a.master.resolve()), sha256=digest,
                         action='edit-master' if level else 'copy-master',
                         lock='固定身份、姿态、肢体、服装、道具、画幅、透视、光源方向及基础调色。'))
    for row in rows:
        print(json.dumps(row, ensure_ascii=False))


if __name__ == '__main__':
    main()
