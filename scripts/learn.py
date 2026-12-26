"""Local project notebook. No network or Git operations."""
import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

KINDS = ('case', 'prompt', 'failure', 'style', 'preference')
STATES = ('observed', 'hypothesis', 'tested', 'confirmed', 'retired')


def library(project):
    project = Path(project).expanduser().resolve(strict=True)
    if not project.is_dir():
        raise ValueError('Expected project directory')
    root = project / '.fashion-learning'
    for path in (root, root / 'records', root / 'materials'):
        if path.resolve() != path or path.is_symlink() or getattr(path, 'is_junction', lambda: False)():
            raise ValueError('Redirected library path')
        for parent in (path, *path.parents):
            if (parent / '.git').exists() or ((parent / 'HEAD').exists() and (parent / 'objects').is_dir()):
                raise ValueError('Choose a private project outside Git')
            if parent == Path(__file__).resolve().parents[1]:
                raise ValueError('Choose a project outside the skill')
    return root


def active(root):
    rows = [json.loads(p.read_text(encoding='utf8'))
            for p in sorted((root / 'records').glob('*.json'))]
    old = {r.get('replaces') for r in rows}
    return [r for r in rows if r['id'] not in old and r['state'] != 'retired']


def save(root, args, rows):
    if any(not x or not x.strip() for x in (args.kind, args.note, args.evidence, args.action)):
        raise ValueError('Supply kind, note, evidence and action')
    if args.replaces and args.replaces not in {r['id'] for r in rows}:
        raise ValueError('Unknown or inactive record')
    if args.state == 'retired' and not args.replaces:
        raise ValueError('Name the record to retire')
    if args.state == 'confirmed' and args.kind != 'preference':
        raise ValueError('Confirmed is reserved for explicit preferences')
    if args.state == 'tested' and (args.kind == 'preference' or not (args.test or '').strip()):
        raise ValueError('Supply a controlled comparison for a tested technique')
    files = [Path(p).resolve(strict=True) for p in args.asset]
    if any(not p.is_file() or p.suffix.lower() not in
           ('.jpg','.jpeg','.jfif','.png','.webp','.avif','.heic','.txt','.md','.json') for p in files):
        raise ValueError('Expected photo or prompt file')
    for name in ('records', 'materials'):
        (root / name).mkdir(parents=True, exist_ok=True, mode=0o700)
    assets = []
    for path in files:
        data = path.read_bytes()
        target = root / 'materials' / (hashlib.sha256(data).hexdigest() + path.suffix.lower())
        if target.exists():
            if target.is_symlink() or target.read_bytes() != data:
                raise ValueError('Unexpected existing asset')
        else:
            with target.open('xb') as handle:
                handle.write(data)
        assets.append(target.name)
    row = {k: getattr(args, k) for k in ('kind','scope','state','note','evidence','action','test','replaces')}
    row.update(id=uuid4().hex, time=datetime.now(timezone.utc).isoformat(), assets=assets)
    with (root / 'records' / (row['id'] + '.json')).open('x', encoding='utf8') as f:
        json.dump(row, f, ensure_ascii=False, indent=2)
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['add','list','context','summary'])
    p.add_argument('--project', required=True)
    p.add_argument('--scope', choices=['portrait','commerce','both'])
    p.add_argument('--kind', choices=KINDS)
    p.add_argument('--state', choices=STATES)
    p.add_argument('--asset', action='append', default=[])
    for key in ('note','evidence','action','test','replaces'):
        p.add_argument('--' + key)
    args = p.parse_args()
    try:
        root = library(args.project)
        rows = active(root)
        if args.command == 'add':
            args.scope = args.scope or 'both'
            args.state = args.state or 'observed'
            result = save(root, args, rows)
        else:
            rows = [r for r in rows if (not args.scope or r['scope'] in ('both', args.scope))
                    and (not args.kind or r['kind'] == args.kind)
                    and (not args.state or r['state'] == args.state)]
            rows.sort(key=lambda r: r['time'], reverse=True)
            if args.command == 'context':
                if args.scope not in ('portrait','commerce'):
                    p.error('Specify a shooting scope')
                result = [{k:r[k] for k in ('id','kind','note','action')} for r in rows
                          if r['state'] in ('confirmed','tested')]
            elif args.command == 'summary':
                result = dict(total=len(rows), kinds=Counter(r['kind'] for r in rows),
                              states=Counter(r['state'] for r in rows))
            else:
                result = rows
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError) as exc:
        p.error(str(exc))


if __name__ == '__main__':
    main()
