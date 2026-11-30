import argparse,csv,json
from pathlib import Path
import cv2

def iou(a,b):
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    union=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter
    return inter/union if union>0 else 0

def main():
    p=argparse.ArgumentParser(); p.add_argument('--locked',default='locked'); p.add_argument('--labels',required=True); p.add_argument('--person-id',type=int,required=True); p.add_argument('--out',default='verification'); p.add_argument('--allow-missing-empty',action='store_true'); a=p.parse_args()
    src=Path(a.locked); out=Path(a.out); out.mkdir(parents=True,exist_ok=True); vis=out/'images'; vis.mkdir(exist_ok=True)
    load=lambda n:json.loads((src/n).read_text(encoding='utf-8'))
    pool=load('pool.json'); cfg=load('config.json'); full={x['sample_id']:x for x in load('predictions_full.json')}; root=Path(pool['pool_root']); k=pool['k']; rows=[]; details=[]; summary=[]
    for method in ('baseline','proposed'):
        with (src/f'{method}_selected.csv').open(encoding='utf-8-sig',newline='') as f: selected=list(csv.DictReader(f))
        if len(selected)!=k or len({r['sample_id'] for r in selected})!=k or [int(r['rank']) for r in selected]!=list(range(1,k+1)): raise ValueError(f'Invalid selection: {method}')
        hits=0
        for r in selected:
            sid=r['sample_id']; d=full[sid]; w,h=d['width'],d['height']; label=Path(a.labels)/Path(sid).with_suffix('.txt'); small=[]; missed=[]
            if not label.exists() and not a.allow_missing_empty: raise FileNotFoundError(label)
            for line in (label.read_text(encoding='utf-8-sig').splitlines() if label.exists() else []):
                if not line.strip(): continue
                vals=line.split()
                if len(vals)!=5: raise ValueError(f'Expected YOLO detection label: {label}')
                c,x,y,bw,bh=map(float,vals)
                if c!=a.person_id: continue
                if not (0<=x<=1 and 0<=y<=1 and 0<bw<=1 and 0<bh<=1): raise ValueError(f'Invalid normalized box: {label}')
                b=[(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h]
                if bh*h<cfg['small_height']:
                    small.append(b)
                    if max((iou(b,q['bbox_xyxy']) for q in d['detections']),default=0)<cfg['match_iou']: missed.append(b)
            hit=bool(missed); hits+=hit; filename=f'{method}_{int(r["rank"]):02d}.jpg'; img=cv2.imread(str(root/sid))
            if img is None: raise RuntimeError(f'Cannot read {sid}')
            for boxes,color in [([q['bbox_xyxy'] for q in d['detections']],(0,255,0)),(small,(255,0,0)),(missed,(0,0,255))]:
                for b in boxes:
                    x1,y1,x2,y2=map(round,b); cv2.rectangle(img,(x1,y1),(x2,y2),color,2)
            if not cv2.imwrite(str(vis/filename),img): raise RuntimeError(filename)
            rows.append(dict(method=method,rank=r['rank'],sample_id=sid,verified=str(hit).lower(),reference=f'images/{filename}'))
            details.append(dict(method=method,rank=r['rank'],sample_id=sid,small_gt=len(small),missed_small=len(missed),verified=str(hit).lower(),label_missing=not label.exists()))
        summary.append(dict(method=method,hits=hits,k=k,hit_rate_percent=100*hits/k))
    def save(name,items):
        with (out/name).open('w',encoding='utf-8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(items[0])); writer.writeheader(); writer.writerows(items)
    save('selected.csv',rows); save('details.csv',details); save('summary.csv',summary)
    delta=summary[1]['hit_rate_percent']-summary[0]['hit_rate_percent']; (out/'summary.json').write_text(json.dumps({'methods':summary,'delta_pp':delta},indent=2),encoding='utf-8')
    for s in summary: print(f"{s['method']}: {s['hits']}/{k} = {s['hit_rate_percent']:.2f}%")
    print(f'Delta: {delta:+.2f} percentage points')
if __name__=='__main__': main()
