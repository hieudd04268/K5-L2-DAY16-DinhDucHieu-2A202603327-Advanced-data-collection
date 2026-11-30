import argparse, csv, json, random
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--pool', required=True, help='Thu muc images cua pool da chot')
    p.add_argument('--k', type=int, default=20)
    p.add_argument('--seed', type=int, default=16)
    p.add_argument('--out', default='outputs')
    a = p.parse_args()
    root = Path(a.pool).resolve()
    images = sorted(x.relative_to(root).as_posix() for x in root.rglob('*') if x.is_file() and x.suffix.lower() in {'.jpg','.jpeg','.png','.webp','.bmp'})
    if not 0 < a.k <= len(images): raise ValueError(f'K={a.k}, pool={len(images)}')
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    manifest = {'pool_root':str(root),'images':images,'k':a.k,'seed':a.seed}
    (out/'pool.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    selected = random.Random(a.seed).sample(images,a.k)
    rows = [{'method':'baseline','rank':i,'sample_id':x,'verified':'','reference':''} for i,x in enumerate(selected,1)]
    with (out/'baseline_selected.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f'Pool: {len(images)} | Baseline: {len(rows)} | {out}')
if __name__=='__main__': main()
