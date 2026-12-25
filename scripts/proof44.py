"""Explicit local-only fixed geometry proofs on RGB masters."""
import argparse,json,sys
from pathlib import Path
from PIL import Image,ImageFilter
sys.dont_write_bytecode=True
import grading

# Contrast around mid-gray, saturation, shadow and highlight RGB offsets (8-bit)
CURVES={
'C01':(1,1,(0,0,0),(0,0,0)),
'C02':(.95,.92,(14,18,24),(4,5,6)),
'C03':(.94,.94,(20,12,9),(10,7,2)),
'C04':(.99,.92,(12,14,7),(8,2,-12)),
'C05':(1.08,.91,(-3,1,10),(1,2,4)),
'C06':(1.12,1.12,(-7,9,11),(14,1,-14)),
'C07':(1.12,.96,(-4,-4,-4),(6,6,6)),
'C08':(1.03,.89,(-12,-4,0),(5,-3,-10)),
'C09':(1.09,1.02,(1,1,1),(-2,-2,-2)),
'C10':(1.02,.96,(0,1,3),(0,0,0))}

def table(g):
    strength=[0,.55,1,1.35,1.7][int(g['level'][1])]
    def pixel(r,g0,b):
        rgb=(r,g0,b)
        y=.2126*r+.7152*g0+.0722*b
        dst=list(rgb)
        for name,w in g['weights'].items():
            contrast,sat,lo,hi=CURVES[name]
            for i,x in enumerate(rgb):
                delta=(y-.5)*(contrast-1)+(x-y)*(sat-1)+(lo[i]*(1-y)+hi[i]*y)/255
                dst[i]+=strength*w/100*delta
        return tuple(min(1,max(0,x)) for x in dst)
    return ImageFilter.Color3DLUT.generate(33,pixel)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('source',type=Path)
    cli.add_argument('out',type=Path)
    grading.flags(cli)
    a=cli.parse_args()
    if a.grade!="auto" or a.grade_test is None: cli.error('请使用 --grade-test 和所需配方')
    a.style,a.look,a.scene='F02','日常',[]
    if not a.grade_test: a.grade_test=['auto']
    cat=Path(__file__).resolve().parents[1]/'references/catalog.json'
    grading.choose(a,cli,json.loads(cat.read_text('utf8')))
    with Image.open(a.source) as im:
        if im.mode!='RGB' or im.getexif().get(274,1)!=1:
            cli.error('请提供方向已校正的 RGB 原片')
        im.load()
        a.out.mkdir(parents=True,exist_ok=False)
        for i,g in enumerate(a.colors,1):
            name=f"{i:02d}-{g['code']}_{g['level']}.png"
            out=im.copy() if g['level']=='L0' else im.filter(table(g))
            out.save(a.out/name,icc_profile=im.info.get('icc_profile'))
            print(name,out.size)
        (a.out/'recipes.json').write_text(json.dumps(a.colors,ensure_ascii=False,indent=2),'utf8')

if __name__=='__main__': main()
