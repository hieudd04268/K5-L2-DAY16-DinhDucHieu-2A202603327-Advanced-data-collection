"""Ve hinh minh hoa (phong to x3) cho bao cao. Mau: xanh la = du doan anh day du (conf>=0.30),
xanh duong = nhan goc nguoi, vang = ung vien proposed (tile, <32px, khong khop), do = nguoi nho bi bo sot da xac minh."""
import argparse, json
from pathlib import Path
import cv2, numpy as np

def gt(label,w,h):
    o=[]
    for l in (label.read_text(encoding='utf-8-sig').splitlines() if label.exists() else []):
        v=l.split()
        if len(v)==5 and int(float(v[0]))==0:
            _,x,y,bw,bh=map(float,v); o.append([(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h])
    return o

def main():
    p=argparse.ArgumentParser(); p.add_argument('--locked',default='locked'); p.add_argument('--labels',required=True); p.add_argument('--out',default='evidence/figures'); p.add_argument('--scale',type=int,default=3)
    p.add_argument('--cases',nargs='+',required=True,help='tag=sample_id'); a=p.parse_args()
    L=Path(a.locked); pool=json.loads((L/'pool.json').read_text(encoding='utf-8')); full={d['sample_id']:d for d in json.loads((L/'predictions_full.json').read_text(encoding='utf-8'))}
    cand={d['sample_id']:d['candidates'] for d in json.loads((L/'proposed_all.json').read_text(encoding='utf-8'))}
    out=Path(a.out); out.mkdir(parents=True,exist_ok=True); s=a.scale; tiles=[]
    for case in a.cases:
        tag,sid=case.split('=',1); img=cv2.imread(str(Path(pool['pool_root'])/sid)); h,w=img.shape[:2]
        img=cv2.resize(img,(w*s,h*s),interpolation=cv2.INTER_CUBIC); g=gt(Path(a.labels)/Path(sid).with_suffix('.txt'),w,h)
        def iou(a_,b):
            i=max(0,min(a_[2],b[2])-max(a_[0],b[0]))*max(0,min(a_[3],b[3])-max(a_[1],b[1])); u=(a_[2]-a_[0])*(a_[3]-a_[1])+(b[2]-b[0])*(b[3]-b[1])-i; return i/u if u else 0
        missed=[b for b in g if b[3]-b[1]<32 and max((iou(b,q['bbox_xyxy']) for q in full[sid]['detections']),default=0)<.5]
        for boxes,color,t in [(g,(255,128,0),2),([q['bbox_xyxy'] for q in full[sid]['detections']],(0,200,0),2),([c['bbox_xyxy'] for c in cand[sid]],(0,255,255),2),(missed,(0,0,255),3)]:
            for b in boxes: cv2.rectangle(img,(round(b[0]*s),round(b[1]*s)),(round(b[2]*s),round(b[3]*s)),color,t)
        cv2.imwrite(str(out/f'{tag}.jpg'),img); tiles.append(img)
    cv2.imwrite(str(out/'panel.jpg'),np.hstack(tiles)); print('Saved',len(tiles),'figures to',out)
if __name__=='__main__': main()
