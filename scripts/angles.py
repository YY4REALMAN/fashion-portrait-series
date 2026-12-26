"""Local angle library. Run with Python 3 and Pillow."""
import argparse, hashlib, json, re, sys
from pathlib import Path
from PIL import Image
sys.dont_write_bytecode=True
import plan_v3 as v3
import series_v4 as v4
import grading, purpose45, cinema47

root = Path(__file__).resolve().parents[1]
folder = root / "assets" / "angles"
folder.mkdir(parents=True, exist_ok=True)
def inspect(p):
    with Image.open(p) as im:
        ext = {"JPEG":"jpg","PNG":"png","WEBP":"webp"}[im.format]
        im.load()
    return ext, hashlib.sha256(p.read_bytes()).hexdigest()

def load():
    entries = {}
    for p in folder.glob("A*.json"):
        entries[p.stem] = json.loads(p.read_text(encoding="utf8"))
    return entries

def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=["list","add","check","plan","catalog"])
    cli.add_argument("--image",type=Path)
    cli.add_argument("--name")
    cli.add_argument("--notes")
    cli.add_argument("--slot")
    cli.add_argument("--model",type=Path,nargs="+")
    cli.add_argument("--outfit",type=Path)
    cli.add_argument("--ids",nargs="+")
    purpose45.flags(cli)
    grading.flags(cli)
    cinema47.flags(cli)
    v4.flags(cli)
    cli.add_argument("--pose-text",action="store_true")
    v3.flags(cli)
    a = cli.parse_args()
    if a.action=="catalog":
        print(json.dumps(dict(v3.CAT,product=purpose45.PRODUCT,retouch=purpose45.SKIN,cinema=cinema47.LOOKS),ensure_ascii=False,indent=2))
        return
    entries = load()
    if a.action == "add":
        if not a.image or not a.notes or not a.name:
            cli.error("需要 --image --name --notes")
        ext, digest = inspect(a.image)
        for k,v in entries.items():
            if v.get("sha256")==digest:
                sys.exit("已收录 "+k)
        n = max([13]+[int(k[1:]) for k in entries])+1
        key = a.slot or f"A{n:02d}"
        if a.slot and (key not in entries or entries[key].get("file")):
            cli.error("仅可补充已有文字位")
        target = folder / (key+"."+ext)
        data = a.image.read_bytes()
        if hashlib.sha256(data).hexdigest()!=digest:
            sys.exit("源图已变化")
        rec = dict(name=a.name,notes=a.notes,file=target.name,sha256=digest)
        if a.slot:
            rec["original"]=entries[key]
        with target.open("xb") as out:
            out.write(data)
        path = folder / (key+".json")
        if a.slot:
            temp = path.with_suffix(".pending")
            with temp.open("x",encoding="utf8") as out:
                json.dump(rec,out,ensure_ascii=False)
            temp.replace(path)
        else:
            with path.open("x",encoding="utf8") as out:
                json.dump(rec,out,ensure_ascii=False)
        print(key,target)
        return
    if a.action in ('plan','list','check'):
        entries.update({k:dict(name=v[0],notes=v[2]) for k,v in purpose45.PRODUCT.items()})
    ids = a.ids or sorted(entries,key=lambda k:(k[0],int(k[1:])))
    if a.action=="plan":
        grading.prepare(a,cli)
        purpose45.configure(a,cli)
        for key in purpose45.ALTERNATES:
            if getattr(a,key): inspect(getattr(a,key))
        ids=v4.prepare(a,cli,entries)
        for k in ids:
            if k in purpose45.PRODUCT:
                role=purpose45.PRODUCT[k][3]
                extra=getattr(a,role) if role else None
                if extra and extra.resolve()!=a.outfit.resolve() and a.limit<2:
                    cli.error('商品视图和正面主图需至少两个参考位')
        v3.settings(a,cli,ids)
        grading.choose(a,cli,v3.CAT)
        cinema = cinema47.configure(a,cli,v3.CAT)
        framing=json.loads((root/"references"/"framing.json").read_text(encoding="utf8"))
        details={role:[str(f.resolve()) for f in getattr(a,role) or []]
                 for role in v4.ROLES}
        for p in a.model+([a.outfit] if a.outfit else [])+[Path(f) for group in details.values() for f in group]:
            inspect(p)
    for i,k in enumerate(ids):
        if k not in entries and not (a.action=='plan' and k.startswith('FRE')):
            cli.error("未知编号 "+k)
        v=entries.get(k,dict(notes='自由分镜'))
        pic=folder/v["file"] if v.get("file") else None
        if a.action=="check" and k in json.loads((root/'references/joints.json').read_text('utf8')):
            with Image.open(v3.guide_path(k)) as im:
                if im.size!=(540,960): sys.exit('示意图尺寸错误 '+k)
                im.verify()
        if a.action in ("check","plan") and pic and inspect(pic)[1]!=v["sha256"]:
            sys.exit("图片校验失败 "+k)
        if a.action=="plan":
            scale,pose,check=framing.get(k,("custom",v["notes"],"按可见部位检查，先确认机位、头向、视线和手脚支点"))
            roles=v4.ROLES
            base=v4.finish(a,dict(id=k,identity=[str(p.resolve()) for p in a.model],
                outfit=str(a.outfit.resolve()) if a.outfit else None,
                **v3.shot(a,i,k,pic,pose,check,v["notes"]),
                details={r:details[r] for r in roles if details[r]},
                framing=scale))
            for row in grading.expand(a,base):
                cinema47.attach(row, cinema)
                print(json.dumps(row,ensure_ascii=False))
        else:
            print(k,v["name"],v["notes"],pic or ("构图示意图" if v3.guide_path(k).is_file() else "仅文字"))
if __name__=="__main__":
    main()
