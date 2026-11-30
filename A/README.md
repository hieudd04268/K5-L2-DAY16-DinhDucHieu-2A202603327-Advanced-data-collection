# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Tìm thêm ảnh chứa người nhỏ mà mô hình đã bỏ sót. So sánh cách tìm của nhóm với chọn ngẫu nhiên. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề A. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Trong `protocol.target_failure`, định nghĩa người nhỏ và thế nào là một ca bỏ sót. Nếu dùng mô hình phát hiện, ghi phiên bản, ngưỡng tin cậy và ngưỡng IoU (độ chồng giữa hai khung bao) dùng để xác minh.
- Chọn cùng `K` ảnh từ cùng kho ứng viên cho hai cách. Dùng chọn ngẫu nhiên làm đối chứng. Tách tập dùng để phát triển phương pháp khỏi kho ứng viên. Nếu giả lập kho chưa gán nhãn, chỉ mở nhãn sau khi đã chốt danh sách.
- Điền `evidence/selected.csv`. Đặt `method=baseline` cho chọn ngẫu nhiên và `method=proposed` cho cách của nhóm. Đánh `rank` từ 1 đến `K` riêng cho mỗi cách. `verified=true` khi ảnh có lỗi mục tiêu đã xác minh, `false` khi đã kiểm và ảnh không có lỗi đó.
- Báo tỷ lệ ảnh có lỗi mục tiêu cho từng cách và mức chênh theo điểm phần trăm. Nếu đối chứng bằng 0, chỉ báo chênh lệch. Minh họa ít nhất **3 ảnh** đúng hoặc sai bằng tư liệu được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "A",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Lấy mẫu ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Tìm ảnh tương tự",
      "seed": null
    },
    "split_rule": "Tách tập dev khỏi kho ứng viên theo cảnh.",
    "verification_rule": "Đối chiếu nhãn gốc và dự đoán sau khi khóa danh sách. Ngưỡng tin cậy 0,30 và IoU 0,50.",
    "k": 2,
    "target_failure": "Ảnh có ít nhất một người cao dưới 32 px mà detector bỏ sót."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,img-02,false,README.md
baseline,2,img-03,false,README.md
proposed,1,img-01,true,README.md
proposed,2,img-02,false,README.md
```

Kết quả ví dụ: đối chứng 0/2, cách của nhóm 1/2, chênh lệch **+50 điểm phần trăm**.

## Khung báo cáo nộp bài

> **Kết quả chính:** đối chứng ngẫu nhiên **1/20 = 5,0%**, cách của nhóm **1/20 = 5,0%**, chênh lệch **+0,0 điểm phần trăm**. Kho ứng viên chỉ có 4/165 ảnh (2,42%) chứa lỗi mục tiêu. Cách đề xuất **không tốt hơn** chọn ngẫu nhiên. Nguyên nhân chính: 23/32 ứng viên là đầu hoặc thân trên của người lớn bị tách ra khi chạy trên tile (xem phần Phân tích lỗi).

### Cấu trúc thư mục A

| Đường dẫn | Nội dung |
| --- | --- |
| `submission.json` | Mã nộp bài và giao thức thử nghiệm |
| `data_manifest.csv` | 237 dòng: 165 `pool`, 47 `dev`, 25 `test`, có SHA-256 từng ảnh |
| `evidence/selected.csv` | 2 × 20 ảnh đã chọn, cột `verified` lấy từ bước xác minh |
| `evidence/details.csv`, `evidence/summary.csv`, `evidence/summary.json` | Số người nhỏ, số ca bỏ sót của từng ảnh đã chọn; tỷ lệ và mức chênh |
| `evidence/pool_ground_truth_stats.csv` | Phân tích sau khi khóa: lỗi mục tiêu trên cả 165 ảnh pool và hạng của từng ảnh theo cách đề xuất |
| `evidence/candidate_analysis.csv` | Phân loại 32 ứng viên "người nhỏ bị bỏ sót" trong top-20 của cách đề xuất |
| `evidence/images/` | 40 ảnh xác minh (`baseline_XX.jpg`, `proposed_XX.jpg`): xanh lá = dự đoán, xanh dương = người nhỏ có nhãn, đỏ = người nhỏ bị bỏ sót |
| `evidence/figures/` | 4 ảnh minh họa phóng to ×3 và `panel.jpg` |
| `evidence/small_pedestrians_dev.csv` | Ảnh dev có người < 32 px |
| `evidence/roboflow_data.yaml` | `data.yaml` gốc của bản export Roboflow: bằng chứng nguồn và giấy phép CC BY 4.0 |
| `locked/` | Danh sách đã khóa, dự đoán của mô hình, cấu hình, `hashes.csv` (SHA-256 lúc khóa) |
| `prelabels/` | Nhãn sơ bộ YOLO26n (định dạng YOLO + confidence, mọi lớp COCO) cho 164/165 ảnh pool; `original_size_img_47` không có dự đoán nào nên không có tệp |
| `code/` | Toàn bộ script để chạy lại |

### Vấn đề và nghiên cứu

**Phạm vi.** Nhóm mô hình báo detector người thường bỏ sót người ở xa hoặc có kích thước nhỏ. Bài toán: trong một kho ảnh coi như chưa gán nhãn, chọn `K = 20` ảnh sao cho càng nhiều ảnh chứa đúng lỗi này càng tốt, để đưa đi gán nhãn và huấn luyện thêm.

**Giả thuyết.** Detector bỏ sót người nhỏ vì ảnh bị thu nhỏ trước khi đưa vào mạng. Nếu cắt ảnh thành các tile chồng nhau rồi phóng to từng tile, chính detector đó sẽ thấy được một phần người nhỏ. Ảnh có nhiều box nhỏ *chỉ xuất hiện khi chạy trên tile* thì nhiều khả năng chứa người nhỏ bị bỏ sót khi chạy trên ảnh đầy đủ. Đây là tín hiệu **bất đồng giữa hai chế độ suy luận** của cùng một mô hình, không cần nhãn.

**Tài liệu đã đọc.**
- F. C. Akyon, S. O. Altinuc, A. Temizel, *Slicing Aided Hyper Inference and Fine-tuning for Small Object Detection*, IEEE ICIP 2022 (arXiv:2202.06934). SAHI cho thấy suy luận trên các lát cắt chồng nhau rồi gộp lại làm tăng AP cho vật thể nhỏ. Nhóm dùng ý tưởng này làm **tín hiệu chọn dữ liệu**, không làm detector cuối.
- T.-Y. Lin và cộng sự, *Microsoft COCO: Common Objects in Context*, ECCV 2014, cùng quy ước "small" (diện tích < 32² px) trong đánh giá COCO. Đây là căn cứ cho ngưỡng 32 px. Nhóm dùng **chiều cao** < 32 px vì người là vật thể đứng và hẹp.
- Tài liệu Ultralytics về `predict` (`conf`, `imgsz`, `classes`) để cố định cấu hình suy luận.

**Lý do chọn.** Phương pháp không dùng nhãn của pool (đúng yêu cầu của đề), tất định (`seed = null`), dùng lại detector có sẵn và giải thích được trên từng ảnh.

### Dữ liệu và quyền sử dụng

- **Nguồn:** bản export Roboflow Universe của dự án `pedestrian-detection-qq0za` phiên bản 1 (workspace `chinmay-ranganath-ohlji`), một lớp `pedestrians`. Roboflow đã đưa mọi ảnh về **224 × 224**. Bản export ghi giấy phép **CC BY 4.0**; tệp `data.yaml` gốc được lưu làm bằng chứng tại `evidence/roboflow_data.yaml`.
  - 170 ảnh `FudanPed*`, `PennPed*` lấy từ **Penn-Fudan Database for Pedestrian Detection and Segmentation** (https://www.cis.upenn.edu/~jshi/ped_html/, trang vẫn truy cập được ngày 2026-11-30; trích dẫn: L. Wang, J. Shi, G. Song, I. Shen, *Object Detection Combining Recognition and Segmentation*, ACCV 2007). Trong manifest, `source_url` của các ảnh này trỏ về trang gốc.
  - 67 ảnh `original_size_img_*` chỉ có nguồn là bản export Roboflow. **Trang dự án Roboflow (https://universe.roboflow.com/chinmay-ranganath-ohlji/pedestrian-detection-qq0za/dataset/1) không còn truy cập công khai ngày 2026-11-30** (báo "page not found"; có thể dự án đã bị xóa hoặc chuyển sang riêng tư). URL vẫn được giữ trong manifest để ghi nguồn gốc. Giấy phép dựa trên `evidence/roboflow_data.yaml` ghi lại lúc tải.
- **Lý do chọn:** có nhãn box người để mô phỏng "kho chưa gán nhãn, mở nhãn sau"; có cảnh đường phố nhìn xa; giấy phép cho phép dùng và chia sẻ có ghi nguồn.
- **Chia tập:** giữ split gốc. `valid` (47 ảnh) = `dev`, chỉ dùng để xem phân bố chiều cao người và chọn ngưỡng 32 px (`code/check_size.py` → `evidence/small_pedestrians_dev.csv`: 1/47 ảnh có người < 32 px). `train` (165 ảnh) = `pool`. `test` (25 ảnh) không dùng, ghi `test` trong manifest. `group_id` trong manifest là mã ảnh nguồn (ví dụ `FudanPed00001`, `original_size_img_47`). Đã kiểm: không mã nguồn nào xuất hiện ở hai split, nên dev và pool độc lập theo ảnh gốc.
- **Mô hình:** `yolo26n.pt` (Ultralytics, huấn luyện sẵn trên COCO, class 0 = `person`), giấy phép AGPL-3.0. Chỉ dùng để suy luận trong lab.
- **Nhãn sơ bộ (`prelabels/`):** dự đoán của YOLO26n trên pool ở conf ≥ 0,25 cho mọi lớp COCO (922 box, trong đó 569 box person). Chỉ dùng để xem nhanh kho ảnh chưa gán nhãn. **Không** dùng để xếp hạng và **không** dùng làm nhãn xác minh.
- **Giới hạn:** pool nhỏ; người trong ảnh phần lớn lớn (cao trung bình 135 px; chỉ 11/302 người cao < 32 px, nằm ở 5/165 ảnh). Ảnh 224 px đã bị nén mạnh. Nhãn gốc có chỗ không nhất quán (ví dụ `original_size_img_11` gán một box bao cả đám đông). Trang Penn-Fudan không ghi giấy phép cụ thể (cơ sở dữ liệu phục vụ nghiên cứu, yêu cầu trích dẫn). Nhóm dựa vào giấy phép CC BY 4.0 ghi trong bản export, ghi nguồn khi chia sẻ ảnh minh họa, và cần kiểm lại điều khoản gốc nếu dùng ngoài lab. Vì trang Roboflow không còn truy cập được, nguồn gốc của 67 ảnh `original_size_img_*` (thời điểm chụp, người chụp) không kiểm thêm được. Không tự thu dữ liệu, không có người tham gia.

### Cài đặt và chạy lại

Môi trường: Python 3.12.10, `ultralytics` 8.4.220 lúc khóa (8.4.222 lúc chạy phân tích sau khóa), `torch` 2.15.0 (CPU), `opencv-python` 5.1.0.95, `numpy` 2.5.5, `pillow` 13.0.0, `tqdm` 4.70.1.

Chạy từ thư mục gốc repo, với dataset Roboflow (bản YOLO, v1) giải nén ở `data/pedestrian/` và `yolo26n.pt` ở thư mục gốc. Dataset và trọng số không đưa lên repo. Vì trang Roboflow không còn công khai, người chạy lại cần bản export nhóm đã tải (đối chiếu từng ảnh bằng cột `checksum` SHA-256 trong `data_manifest.csv`). Ảnh Penn-Fudan có thể tải lại từ trang gốc nhưng ở độ phân giải gốc, chưa resize 224 × 224.

```bash
pip install ultralytics opencv-python tqdm pillow
# 0. Dev: phân bố chiều cao người trên split valid để chọn ngưỡng
python A/code/check_size.py
# 1. Nhãn sơ bộ cho pool (tùy chọn, chỉ để xem)
yolo predict model=yolo26n.pt source=data/pedestrian/train/images save_txt=True save_conf=True conf=0.25
# 2. Đối chứng ngẫu nhiên, đồng thời ghi pool.json
python A/code/baseline.py --pool data/pedestrian/train/images --k 20 --seed 16 --out outputs
# 3. Cách đề xuất (không đọc nhãn)
python A/code/proposed.py --out outputs --model yolo26n.pt --conf 0.30 --imgsz 640 --small-height 32 --overlap 0.20 --match-iou 0.50
# 4. Khóa: chép outputs/ sang locked/, ghi SHA-256 vào locked/hashes.csv
# 5. Sau khi khóa mới mở nhãn để xác minh
python A/code/verify.py --locked locked --labels data/pedestrian/train/labels --person-id 0 --out verification
# 6. Phân tích sau khóa, hình minh họa, manifest
python A/code/analyze_failures.py --locked locked --labels data/pedestrian/train/labels --out A/evidence
python A/code/make_figures.py --locked locked --labels data/pedestrian/train/labels --out A/evidence/figures --cases case1_proposed08_true=original_size_img_47_jpg.rf.ac7dbd73137c73005d72d0feee43b0fb.jpg ...
python A/code/build_manifest.py --data data/pedestrian --verification verification --out A --checked-by "Dinh Duc Hieu"
```

Cấu hình đã khóa (`locked/config.json`): `conf = 0,30`, `imgsz = 640`, `small_height = 32`, `overlap = 0,20`, `match_iou = 0,50`, NMS gộp tile IoU 0,50, `device = cpu`.

Chi tiết cách đề xuất (`code/proposed.py`): với mỗi ảnh W × H, chạy YOLO26n (chỉ class person) trên ảnh đầy đủ; cắt 4 tile ⌈W/1,8⌉ × ⌈H/1,8⌉ ở 4 góc (chồng nhau khoảng 20%), chạy lại trên từng tile (mỗi tile được phóng lên 640), đổi tọa độ về ảnh gốc rồi NMS. Box tile nào cao < 32 px và có IoU < 0,50 với mọi box ảnh đầy đủ là một **ứng viên bỏ sót**. Điểm ảnh = tổng confidence các ứng viên. Chọn 20 ảnh điểm cao nhất (hòa thì xếp theo tên tệp).

**Bước demo chạy lại:** dùng `locked/` đã khóa và chạy bước 5. Kết quả in ra: `baseline: 1/20 = 5.00%`, `proposed: 1/20 = 5.00%`, `Delta: +0.00 percentage points`. Chạy `sha256sum locked/*.csv locked/*.json` và đối chiếu với `locked/hashes.csv` để thấy danh sách không bị sửa sau khi mở nhãn.

### Đối chứng và kết quả

- **Đối chứng:** chọn ngẫu nhiên đều 20 ảnh từ đúng 165 ảnh pool, `seed = 16`.
- **Điều kiện so sánh:** cùng pool, cùng `K = 20`, cùng detector và cùng quy tắc xác minh. Cả hai danh sách được khóa (SHA-256) trước khi mở nhãn. Đơn vị đếm: **ảnh**.

| Cách | Ảnh có lỗi mục tiêu / ảnh đã chọn | Tỷ lệ |
| --- | --- | --- |
| Đối chứng ngẫu nhiên (seed 16) | 1 / 20 | 5,0% |
| Bất đồng ảnh đầy đủ và tile (đề xuất) | 1 / 20 | 5,0% |
| **Chênh lệch** | | **+0,0 điểm phần trăm** |
| *Tham chiếu: tỷ lệ lỗi trên toàn pool (tính sau khóa)* | *4 / 165* | *2,42%* |
| *Trần tối đa với K = 20* | *4 / 20* | *20,0%* |

- Ảnh trúng của đối chứng: `original_size_img_7` (hạng 12, 1 người nhỏ bị bỏ sót).
- Ảnh trúng của cách đề xuất: `original_size_img_47` (hạng 8, 2 người nhỏ bị bỏ sót). Đây là ảnh duy nhất trong pool mà detector trên ảnh đầy đủ không tìm thấy người nào.
- Hạng của 4 ảnh có lỗi trong xếp hạng đầy đủ của cách đề xuất: **8, 142, 149, 163** trên 165. Ba ảnh sau có điểm 0 (tile cũng không thấy người nhỏ nào). Chỉ 21/165 ảnh có điểm > 0.
- Chọn ngẫu nhiên kỳ vọng 20 × 4/165 ≈ 0,48 ảnh trúng; cả hai cách đều được 1. Với 1/20 so với 1/20, **không thể** kết luận cách nào tốt hơn.

Bằng chứng: `evidence/selected.csv` (cột `reference` trỏ tới ảnh xác minh), `evidence/details.csv`, `evidence/summary.json`, `evidence/pool_ground_truth_stats.csv`.

**Minh họa (4 ảnh, phóng to ×3).** Xanh dương = nhãn gốc person; xanh lá = dự đoán YOLO26n trên ảnh đầy đủ; vàng = ứng viên của cách đề xuất; đỏ = người nhỏ bị bỏ sót đã xác minh. Ảnh từ Roboflow `pedestrian-detection-qq0za` (CC BY 4.0).

![panel](evidence/figures/panel.jpg)

| # | Ảnh | Cách / hạng | Kết quả | Giải thích |
| --- | --- | --- | --- | --- |
| 1 | `evidence/figures/case1_proposed08_true.jpg` (`original_size_img_47`) | proposed #8 | **Đúng** | Ảnh chụp từ trên cao, người rất nhỏ; ảnh đầy đủ không có dự đoán nào, tile bắt được 2 box (vàng). 2 người cao 27 px và 29,5 px bị bỏ sót (đỏ). |
| 2 | `evidence/figures/case2_proposed01_false.jpg` (`original_size_img_11`) | proposed #1 | **Sai** | 4 ứng viên vàng là **đầu** người trong đám đông. Trên tile phóng to, detector tạo thêm box person nhỏ quanh đầu. Nhãn gốc chỉ có một box gom cả đám đông, không có người < 32 px. |
| 3 | `evidence/figures/case3_proposed04_false.jpg` (`FudanPed00048`) | proposed #4 | **Sai** | Hai ứng viên là đầu và vai của người lớn (cao 112 px và 133 px) mà ảnh đầy đủ đã phát hiện đúng. |
| 4 | `evidence/figures/case4_baseline12_true_missed_by_proposed.jpg` (`original_size_img_7`) | baseline #12; proposed hạng 163 | **Đúng với đối chứng, cách đề xuất bỏ lỡ** | Một người nhỏ ở hậu cảnh (đỏ) mà cả ảnh đầy đủ lẫn tile đều không phát hiện, nên điểm đề xuất = 0. |

### Phân tích lỗi và bước tiếp theo

**Phân loại 32 ứng viên trong top-20 của cách đề xuất** (`evidence/candidate_analysis.csv`, phân tích sau khi khóa):

| Loại | Số ứng viên | Ý nghĩa |
| --- | --- | --- |
| `part_of_large_gt_person` | 23 | ≥ 70% diện tích box nằm trong một người có nhãn cao ≥ 32 px: đầu, thân trên, người bị cắt ở mép tile |
| `no_gt_match` | 8 | Không nằm trong nhãn nào: người không được gán nhãn, bóng hoặc dương tính giả |
| `small_gt_person_loose_box` | 1 | Đúng là người nhỏ có nhãn nhưng box lỏng (IoU < 0,50 với nhãn) |

**Ca sai điển hình:** `original_size_img_11` đứng hạng 1 với điểm cao nhất pool (1,81) nhưng không có lỗi mục tiêu. Khi tile được phóng lên 640, đầu người trong đám đông đủ lớn để detector tạo box "person" riêng. Đổi về tọa độ gốc, box này thấp hơn 32 px và IoU với box cả người chỉ khoảng 0,1, nên lọt qua bộ lọc "không khớp". Bộ lọc IoU không phân biệt được "một người khác, nhỏ" với "một phần của người lớn đã phát hiện".

**Giới hạn khác:**
1. Pool có rất ít ca dương (4/165). Với K = 20, mỗi ảnh trúng thêm đổi kết quả 5 điểm phần trăm; một lần chạy 1/20 so với 1/20 không đủ để kết luận.
2. 3/4 ảnh có lỗi có điểm 0: người quá nhỏ hoặc quá mờ trên ảnh 224 px nên ngay cả tile phóng to cũng không thấy. Tín hiệu bất đồng chỉ tìm được lỗi mà mô hình "gần thấy".
3. Nhãn gốc không nhất quán (box đám đông) làm phép xác minh có nhiễu.
4. Đơn vị đánh giá là ảnh, không đo được số người nhỏ tìm thêm.

**Hướng xử lý và kiểm chứng tiếp.** Mọi thay đổi phải chốt trên `dev`, rồi khóa danh sách mới trên một pool chưa xem nhãn (ảnh mới thu hoặc split `test`). Không dùng nhãn pool hiện tại để chỉnh rồi báo lại kết quả trên chính pool này.
1. Thay IoU bằng **IoA**: bỏ ứng viên có ≥ 70% diện tích nằm trong một box dự đoán trên ảnh đầy đủ (không cần nhãn). Chẩn đoán trên top-20 hiện tại: bộ lọc này loại 23/32 ứng viên (20 trong số đó là mảnh người lớn) và vẫn giữ cả hai ứng viên của ảnh trúng `original_size_img_47`. Chỉ là chẩn đoán, chưa phải kết quả.
2. Bỏ box chạm mép tile (người bị cắt) và yêu cầu tỷ lệ cao/rộng giống người đứng (ví dụ > 1,5).
3. Thêm tín hiệu không cần nhãn cho các ảnh điểm 0: dự đoán person confidence thấp (0,05–0,30) với box nhỏ, hoặc độ tương tự embedding (CLIP) với ảnh dev có người nhỏ như `original_size_img_18`.
4. Khi pool lớn hơn, lặp đối chứng ngẫu nhiên với nhiều seed để có phân phối số ảnh trúng và khoảng tin cậy.

### Demo và đóng góp

| Thành viên | Việc đã làm |
| --- | --- |
| Đinh Đức Hiếu (2A202603327) | Chọn dataset và kiểm quyền; phân tích kích thước trên dev; gán nhãn sơ bộ pool bằng YOLO26n; viết và chạy `baseline.py`, `proposed.py`; khóa danh sách bằng SHA-256; viết `verify.py` và xác minh; phân tích lỗi; viết báo cáo |

*(Nếu nhóm có thêm thành viên, bổ sung tên và phần việc vào bảng trên.)*

- **Bước đã demo:** chạy lại `verify.py` từ `locked/` → ra 1/20 so với 1/20, và đối chiếu `locked/hashes.csv`.
- **Giải thích một ca sai:** `original_size_img_11` (proposed #1). Tile phóng to khiến detector thấy từng đầu người như một "person" nhỏ; IoU giữa box đầu và box cả người rất thấp nên bị tính nhầm là người nhỏ bị bỏ sót. Nhãn gốc không có người < 32 px trong ảnh này → `verified = false`.
- **Thử thách bổ sung:** phân tích sau khóa trên toàn pool (`evidence/pool_ground_truth_stats.csv`) và phân loại ứng viên (`evidence/candidate_analysis.csv`).

