"""Phan tich SAU KHI da khoa danh sach (chay sau verify.py).
Doc nhan goc cua pool de: (1) tinh ty le loi muc tieu tren toan pool,
(2) xep hang cua cac anh that su co loi trong danh sach proposed,
(3) phan loai tung ung vien 'nguoi nho bi bo sot' ma proposed.py tim ra.
Khong dung ket qua nay de sua danh sach da khoa."""
import argparse, csv, json
from pathlib import Path

def iou(a,b):
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    union=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter
    return inter/union if union>0 else 0

def gt_boxes(label,w,h):
    out=[]
    for line in (label.read_text(encoding='utf-8-sig').splitlines() if label.exists() else []):
        v=line.split()
        if len(v)!=5 or int(float(v[0]))!=0: continue
        _,x,y,bw,bh=map(float,v)
        out.append([(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h])
    return out

def main():
    p=argparse.ArgumentParser(); p.add_argument('--locked',default='locked'); p.add_argument('--labels',required=True); p.add_argument('--out',default='evidence'); a=p.parse_args()
    L=Path(a.locked); load=lambda n: json.loads((L/n).read_text(encoding='utf-8'))
    cfg=load('config.json'); full={d['sample_id']:d for d in load('predictions_full.json')}; ranked=load('proposed_all.json')
    sh,mi=cfg['small_height'],cfg['match_iou']
    pool_rows=[]
    for sid,d in full.items():
        g=gt_boxes(Path(a.labels)/Path(sid).with_suffix('.txt'),d['width'],d['height'])
        small=[b for b in g if b[3]-b[1]<sh]
        missed=[b for b in small if max((iou(b,q['bbox_xyxy']) for q in d['detections']),default=0)<mi]
        pool_rows.append(dict(sample_id=sid,gt_persons=len(g),small_gt=len(small),missed_small=len(missed),target_failure=str(bool(missed)).lower()))
    rank={d['sample_id']:i for i,d in enumerate(ranked,1)}; score={d['sample_id']:d['score'] for d in ranked}
    for r in pool_rows: r['proposed_rank']=rank[r['sample_id']]; r['proposed_score']=round(score[r['sample_id']],4)
    cand_rows=[]
    for i,d in enumerate(ranked[:load('pool.json')['k']],1):
        w,h=full[d['sample_id']]['width'],full[d['sample_id']]['height']
        g=gt_boxes(Path(a.labels)/Path(d['sample_id']).with_suffix('.txt'),w,h)
        for c in d['candidates']:
            b=c['bbox_xyxy']; best=max(g,key=lambda q:iou(b,q),default=None); bi=iou(b,best) if best else 0
            # ty le phan dien tich ung vien nam trong 1 box GT (phat hien 1 phan co the)
            covers=[((max(0,min(b[2],q[2])-max(b[0],q[0]))*max(0,min(b[3],q[3])-max(b[1],q[1])))/max(1e-9,(b[2]-b[0])*(b[3]-b[1])),q) for q in g]
            cover,cq=max(covers,key=lambda t:(t[0],-(t[1][3]-t[1][1])),default=(0,None))
            if best is not None and bi>=mi: cat='gt_small_missed' if best[3]-best[1]<sh else 'gt_large_box_mismatch'
            elif cover>=0.7 and cq[3]-cq[1]<sh: cat='small_gt_person_loose_box'
            elif cover>=0.7: cat='part_of_large_gt_person'
            else: cat='no_gt_match'
            cand_rows.append(dict(rank=i,sample_id=d['sample_id'],cand_height_px=round(b[3]-b[1],1),confidence=round(c['confidence'],3),max_iou_full_pred=round(c['max_iou_full'],3),best_gt_iou=round(bi,3),best_gt_height_px=round(best[3]-best[1],1) if best else '',inside_gt_ratio=round(cover,3),category=cat))
    out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    for name,rows in [('pool_ground_truth_stats.csv',pool_rows),('candidate_analysis.csv',cand_rows)]:
        with (out/name).open('w',newline='',encoding='utf-8') as f:
            wr=csv.DictWriter(f,fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    pos=[r for r in pool_rows if r['target_failure']=='true']
    from collections import Counter
    print(f"Pool: {len(pool_rows)} | anh co nguoi <{sh}px: {sum(r['small_gt']>0 for r in pool_rows)} | anh co loi muc tieu: {len(pos)} ({100*len(pos)/len(pool_rows):.2f}%)")
    print('Rank proposed cua anh co loi:',sorted((r['proposed_rank'],r['proposed_score'],r['sample_id']) for r in pos))
    print('Anh co nguoi nho (ke ca da phat hien):',sorted((r['proposed_rank'],r['small_gt'],r['missed_small']) for r in pool_rows if r['small_gt']))
    print('Ung vien top-K theo loai:',Counter(r['category'] for r in cand_rows),'tong',len(cand_rows))
if __name__=='__main__': main()
