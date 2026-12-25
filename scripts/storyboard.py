"""Plan a coherent walk after the photographer has identified the outfit."""
import random

# Each pair is a different itinerary within one neighbourhood.
ROUTES = {
 '哥特': ('唱片店门廊|试听区|旧厂房连廊|独立展厅','老剧场外墙|海报廊|侧厅|铸铁楼梯平台'),
 '晚装': ('剧场雨棚|铜门前厅|包厢走廊|露台','酒店落客区|石材大堂|旋梯平台|演奏厅外廊'),
 '学院': ('校园林荫道|图书馆门廊|阅览区|庭院','旧书店门面|书架过道|窗边阅读角|巷口'),
 '运动': ('球场边|看台|树荫步道|补给站','地铁出口|街角球鞋店|步行天桥|社区广场'),
 '清新': ('花店外|花架旁|面包房橱窗|小公园','电车站|街角杂货铺|院门|林荫路'),
 '都市': ('写字楼入口|电梯厅|空中连廊|街角广场','商场中庭|设计店橱窗|玻璃廊桥|下沉广场'),
 '复古': ('拱廊|古董店橱窗|旧公寓楼梯|庭院','艺术街区入口|画廊|露台|花市'),
 '冬日': ('雪后街巷|木屋檐下|集市摊位|灯串小径','车站门廊|羊毛店橱窗|热饮摊|冬日公园'),
 '居家': ('窗边|梳妆台|早餐桌|客厅','起居室|书架|窗台|阅读角'),
 '日常': ('街区入口|沿街店面|小广场|树下步道','社区小路|书报亭旁|转角小店|口袋公园')
}
# Group by subject action, not by frame index.
MOVES = {
 'walk':('full',['从侧前方跟拍走过一段光影','从后侧跟拍脚步放慢、转肩回应']),
 'stand':('full',['停步等同伴赶上，重心移到后脚','在转角侧身让路，双脚自然错开']),
 'contact':('full',['短坐歇脚，掌根撑座，双脚错开','在合适的支点旁稍停，前臂轻搭支点']),
 'face':('close',['风拂过脸，手指轻拢耳边碎发','听到趣事，指背轻靠下颌笑意刚起']),
 'hands':('close',['轻按衣料的一道褶皱后松手','掌心向内，轻揉另一手的指节']),
 'interaction':('medium',['向同伴轻招手示意跟上','向旁边示意刚发现的细节，手指自然并拢']),
 'mood':('medium',['听见身后声音，肩膀微转','听同伴说话，笑意渐收，肩颈放松'])
}
def options(cli):
    cli.add_argument('--look',choices=ROUTES,default='日常')
    cli.add_argument('--seed',type=int)
    cli.add_argument('--kit',help='本组最终配饰清单，含佩戴侧和数量，或填无')

def make(a,count):
    rng=random.Random(a.seed)
    last={r.get('motion') for r in a.history_rows[-7:]}
    prev={r.get('route') for r in a.history_rows[-7:]}
    routes=ROUTES[a.look]
    route=rng.choice([x for x in routes if x not in prev] or routes)
    sites=route.split('|')
    order=[]
    while len(order)<count:
        keys=list(MOVES)
        rng.shuffle(keys)
        if count==1: keys=['walk' if a.phase else ('face' if a.grade_test else 'stand')]
        elif count==2: keys=['face','walk']
        elif count<7: keys=['walk','face','stand','hands','interaction','contact']
        if order and keys[0]==order[-1]: keys=keys[1:]+keys[:1]
        order.extend(keys)
    order=order[:count]
    off=set(rng.sample(range(count),min(count,round(count*({'F01':.32,'F03':.32,'F06':.8}.get(a.style,.55))))))
    views=['斜前方','侧向偏轴','正面稍偏','沿环境纵深斜拍']
    rng.shuffle(views)
    out=[]
    for i,key in enumerate(order):
        scale,choices=MOVES[key]
        move=rng.choice([m for m in choices if m not in last] or choices)
        if a.grade_test and count==1:
            scale,move='medium','半身取到腰下，脸与手清晰，一手轻拢耳边发丝，保留衣料和背景明暗层次'
        idx=i*min(count,len(sites))//count
        out.append(dict(motion=move,framing=scale,category=key,view=views[i%4],
                        gaze='视线落在画外的行动目标' if i in off else '短暂回应镜头',
                        route=route,location_group=idx+1,scene=sites[idx]))
    if count==7 and a.style=='F02':
        off=set(rng.sample(range(7),4))
        states=['专注手边活动','瞬间抓拍','专注环境','听朋友说话']
        for i,f in enumerate(out):
            f['state']=states.pop() if i in off else ('回应朋友' if not any(x.get('state')=='回应朋友' for x in out) else '配合拍摄')
            f['gaze']='视线落在画外的行动目标' if i in off else '短暂回应镜头'
    return out
