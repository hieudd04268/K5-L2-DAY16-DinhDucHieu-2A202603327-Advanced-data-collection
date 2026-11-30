import argparse, csv, json, math
from pathlib import Path
import cv2
import torch
import ultralytics
from ultralytics import YOLO
from tqdm import tqdm

def iou(a,b):
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    union=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter
    return inter/union if union>0 else 0

def dedup(dets, threshold=.5):
    kept=[]
    for d in sorted(dets,key=lambda x:-x['confidence']):
        if all(iou(d['bbox_xyxy'],q['bbox_xyxy'])<threshold for q in kept): kept.append(d)
    return kept

def detect(model,img,device,conf,imgsz,x=0,y=0):
    r=model.predict(img,classes=[0],conf=conf,imgsz=imgsz,device=device,verbose=False)[0]
    return [{'bbox_xyxy':[a+x,b+y,c+x,d+y],'confidence':float(s)} for (a,b,c,d),s in zip(r.boxes.xyxy.cpu().tolist(),r.boxes.conf.cpu().tolist())]

def main():
    p=argparse.ArgumentParser(); p.add_argument('--out',default='outputs'); p.add_argument('--model',default='yolo26n.pt'); p.add_argument('--device',default=None); p.add_argument('--conf',type=float,default=.30); p.add_argument('--imgsz',type=int,default=640); p.add_argument('--small-height',type=float,default=32); p.add_argument('--overlap',type=float,default=.20); p.add_argument('--match-iou',type=float,default=.50); a=p.parse_args()
    if not 0<=a.overlap<1: raise ValueError('overlap must be in [0,1)')
    out=Path(a.out); manifest=json.loads((out/'pool.json').read_text(encoding='utf-8')); root=Path(manifest['pool_root']); device=a.device if a.device is not None else ('0' if torch.cuda.is_available() else 'cpu')
    model=YOLO(a.model)
    if model.names[0]!='person': raise ValueError('Model class 0 must be person')
    full=[]; results=[]
    for name in tqdm(manifest['images']):
        img=cv2.imread(str(root/name))
        if img is None: raise RuntimeError(f'Cannot read {name}')
        h,w=img.shape[:2]; tw=math.ceil(w/(2-a.overlap)); th=math.ceil(h/(2-a.overlap))
        original=detect(model,img,device,a.conf,a.imgsz); tiles=[]
        for y in sorted({0,h-th}):
            for x in sorted({0,w-tw}):
                tiles.extend(detect(model,img[y:y+th,x:x+tw],device,a.conf,a.imgsz,x,y))
        tiles=dedup(tiles); candidates=[]
        for d in tiles:
            b=d['bbox_xyxy']; match=max((iou(b,q['bbox_xyxy']) for q in original),default=0)
            if b[3]-b[1]<a.small_height and match<a.match_iou: candidates.append(dict(d,max_iou_full=match))
        full.append(dict(sample_id=name,image=name,width=w,height=h,detections=original))
        results.append(dict(sample_id=name,image=name,full_count=len(original),tile_count=len(tiles),suspected_missed=len(candidates),score=sum(d['confidence'] for d in candidates),candidates=candidates,tile_detections=tiles))
    ranked=sorted(results,key=lambda d:(-d['score'],d['sample_id'])); top=ranked[:manifest['k']]
    for name,obj in [('predictions_full.json',full),('proposed_all.json',ranked),('proposed_topk.json',top),('config.json',dict(vars(a),device=device,ultralytics_version=ultralytics.__version__,tile_nms_iou=.5))]: (out/name).write_text(json.dumps(obj,indent=2),encoding='utf-8')
    rows=[dict(method='proposed',rank=i,sample_id=d['sample_id'],verified='',reference='') for i,d in enumerate(top,1)]
    with (out/'proposed_selected.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    vis=out/'visualizations'; vis.mkdir(exist_ok=True); fullmap={d['sample_id']:d for d in full}
    for i,d in enumerate(top,1):
        img=cv2.imread(str(root/d['image']))
        for boxes,color in [(fullmap[d['sample_id']]['detections'],(0,255,0)),(d['candidates'],(0,0,255))]:
            for q in boxes:
                x1,y1,x2,y2=map(int,q['bbox_xyxy']); cv2.rectangle(img,(x1,y1),(x2,y2),color,2)
        cv2.imwrite(str(vis/f'{i:02d}.jpg'),img)
    print(f'Pool: {len(results)} | Positive score: {sum(d["score"]>0 for d in results)} | Selected: {len(top)}')
if __name__=='__main__': main()
