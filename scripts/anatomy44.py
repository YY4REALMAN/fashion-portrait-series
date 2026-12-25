"""Per-frame posture, timing and continuity controls. No image inference."""
PHASES={
 '起步':'重心向前脚过渡，另一脚刚离地，避免两脚同时悬空',
 '行走':'前脚接地承重，后脚前掌轻推，后跟抬起，髋膝自然屈伸',
 '慢行':'缩短步幅，后脚离地向支撑腿靠近，上身放松',
 '回头':'下肢沿原方向小步行进，头先转、肩略跟随，膝足不随头扭转',
 '收步':'前脚稳踏，后脚跟进，重心回中，衣摆略有惯性',
 '停步':'重心落在一腿，另一膝微松，鞋底稳定接地，衣摆回落'}
def direct(a,r):
    k=r['id']
    cat=r.get('category','')
    walk=cat=='walk'
    full=r['framing']=='full'
    pose='行走' if walk else ('坐姿' if k in ('A05','A06') or '短坐' in r['pose'] else
          '站姿' if full else '局部')
    r['posture']=pose
    anatomy='头肩颈衔接自然，手掌相对脸和前臂尺度可信，按景深处理近大远小。'
    if full:
        anatomy+='沿髋膝踝推演衣物下的双腿，鞋楦适配脚踝与成人足长，前后鞋同码，保留鞋头、后跟与接地阴影。'
    if walk:
        phase=a.phase or ('回头' if '转肩' in r['pose'] else '行走')
        if a.phase:
            r['motion']='途中'+phase
            r['pose']='，'.join([r['view'],r['motion'],r['gaze']])
        r['phase']=phase
        anatomy+=PHASES[phase]+'。'
        anatomy+=('肩放松，手臂自然垂落或持物。' if phase=='停步' else
                  '步幅符合衣摆活动范围，手臂顺势摆动，提物侧少摆，避免剪刀步。')
    if pose=='坐姿':
        anatomy+='重心落在座面，髋膝折叠按透视缩短，分清鞋底接地或悬空，不套用站姿比例。'
    r['anatomy']=anatomy
    r['capture']='焦点随主体，按距离自然衰减锐度，保留环境反光和亮暗层次。'
    if walk and r['phase']!='停步':
        r['capture']+='脸和支撑脚清晰，仅摆动末端可有轻微运动模糊。'
    if k.startswith('FRE') and not a.grade_test:
        r['capture']+='保留现场已有生活痕迹，避免刻意摆齐。'
    r['continuity']='锁定衣摆相对胯部的位置、腰线、鞋底厚度和配件连接点。禁止为显高改短衣物。遮挡部位不补画。'
    r['review']+=' 四轮核查缩略图轮廓、骨架与支撑、局部接触和衣长、组内同尺度对照。记录触发项与复核结论。'
