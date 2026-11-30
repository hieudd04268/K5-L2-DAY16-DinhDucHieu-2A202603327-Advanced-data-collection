"""Tao data_manifest.csv (moi anh pool/dev/test mot dong, co SHA-256) va evidence/selected.csv tu ket qua verify."""
import argparse, csv, hashlib, re
from pathlib import Path
COLS='sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id'.split(',')
ROLE={'train':'pool','valid':'dev','test':'test'}
def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',required=True); p.add_argument('--verification',required=True); p.add_argument('--out',default='.'); p.add_argument('--checked-by',required=True); p.add_argument('--date',default='2026-11-30'); a=p.parse_args()
    rows=[]
    for split,role in ROLE.items():
        for img in sorted((Path(a.data)/split/'images').glob('*.jpg')):
            src=re.sub(r'_(png|jpg)\.rf\..*','',img.name)
            # Anh Penn-Fudan: tro ve trang goc (con truy cap duoc). Anh original_size_img_*: chi co nguon Roboflow
            # (trang du an khong con truy cap cong khai ngay 2026-11-30); bang chung giay phep = evidence/roboflow_data.yaml.
            penn=src.startswith(('FudanPed','PennPed'))
            rows.append(dict(sample_id=img.name,source_name=('Penn-Fudan Pedestrian Database (qua Roboflow export pedestrian-detection-qq0za v1)' if penn else 'Roboflow export pedestrian-detection-qq0za v1 (workspace chinmay-ranganath-ohlji)'),source_url=('https://www.cis.upenn.edu/~jshi/ped_html/' if penn else 'https://universe.roboflow.com/chinmay-ranganath-ohlji/pedestrian-detection-qq0za/dataset/1'),source_version=('Penn-Fudan 2007; Roboflow v1' if penn else 'v1'),source_item_id=(src if penn else img.name),access_date=a.date,license_ref='CC BY 4.0 (ghi trong evidence/roboflow_data.yaml cua ban export)'+('; Penn-Fudan: du lieu nghien cuu, trich dan Wang et al. ACCV 2007' if penn else '; trang Roboflow khong con truy cap cong khai ngay 2026-11-30'),rights_status='allowed',approved_use='lab-education-non-commercial',rights_checked_on=a.date,rights_checked_by=a.checked_by,share_allowed='yes',transformations='roboflow-resize-224x224; visualizations: x3 upscale + bounding boxes',checksum='sha256:'+hashlib.sha256(img.read_bytes()).hexdigest(),role=role,group_id=src))
    out=Path(a.out)
    with (out/'data_manifest.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=COLS); w.writeheader(); w.writerows(rows)
    with (Path(a.verification)/'selected.csv').open(encoding='utf-8') as f: sel=list(csv.DictReader(f))
    for r in sel: r['reference']='evidence/'+r['reference']
    with (out/'evidence'/'selected.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['method','rank','sample_id','verified','reference']); w.writeheader(); w.writerows(sel)
    print(len(rows),'manifest rows;',len(sel),'selected rows')
if __name__=='__main__': main()
