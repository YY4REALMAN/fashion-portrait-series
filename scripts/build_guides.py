"""Draw original neutral framing guides from joint coordinates. No source photo is read."""
import json
from pathlib import Path
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1]
import sys
folder=Path(sys.argv[1]) if len(sys.argv)>1 else root/'assets'/'guides'
folder.mkdir(parents=True,exist_ok=True)
for code,parts in json.loads((root/'references'/'joints.json').read_text('utf8')).items():
    head,body,arm1,arm2,leg1,leg2,props=parts
    canvas=Image.new('RGB',(1080,1920),'#faf9f6')
    pen=ImageDraw.Draw(canvas)
    def line(points,color,width):
        if points:
            pen.line([3*i for i in points],fill=color,width=width*3,joint='curve')
    for p in props:
        line(p,'#b6a898',4)
    x,y,w,h,turn=head
    a,b,c,d,e,f,g,j=body
    mid=(a+c)//2
    line([x,y+h,mid,(b+d)//2],'#697785',8)
    line([a,b,c,d,g,j,e,f,a,b],'#697785',6)
    for limb,color in [(leg2,'#266c87'),(leg1,'#cf6542'),(arm1,'#cf6542'),(arm2,'#266c87')]:
        if not limb: continue
        line(limb,color,10)
        for u,v in zip(limb[::2],limb[1::2]):
            pen.ellipse(((u-6)*3,(v-6)*3,(u+6)*3,(v+6)*3),fill=color)
    pen.ellipse(((x-w)*3,(y-h)*3,(x+w)*3,(y+h)*3),fill='#e3e7ea',outline='#697785',width=10)
    line([x+turn,y-h//2,x+turn,y+h//2],'#697785',2)
    line([x-w+4,y,x+w-4,y],'#697785',2)
    target=folder/('v32' if code in ('A04','A07') else '')/(code+'.png')
    target.parent.mkdir(exist_ok=True)
    if target.exists(): continue
    canvas.resize((540,960),Image.Resampling.LANCZOS).save(target)
