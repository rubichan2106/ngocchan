# Danh Mục Lưu Trữ & So Sánh Các Kịch Bản Mô Phỏng Geant4 ($^{131}\text{I}$)

> Mỗi kịch bản được lưu trong một thư mục độc lập dưới `results/<scenario_id>/`, kèm bản sao `inputs/` và `METADATA.json`. Công cụ `scripts/save_scenario.py` **tuyệt đối không ghi đè** kịch bản cũ.

| Mã kịch bản (`scenario_id`) | Phân loại | Mô hình suy giảm | Tổng photon | $K_\gamma$ | $A \to B$ Edep ($\mu$Sv) | $A \to B$ TLE ($\mu$Sv) | $B \to A$ Edep ($\mu$Sv) | $B \to A$ TLE ($\mu$Sv) | Ghi chú kịch bản |
| :--- | :---: | :---: | ---: | :---: | :---: | :---: | :---: | :---: | :--- |
| [`S01_baseline_concrete200_male2mm_110M`](./S01_baseline_concrete200_male2mm_110M/README.md) | `baseline` | `THW_LeePark_16h` | 110,000,000 | PASS | 77.696 ± 2.108 | 78.356 ± 1.304 | 76.437 ± 1.912 | 77.440 ± 1.056 | Kich ban goc chuan: Phong 4770x4170 (A=2485 > B=2285), WC 1475x1500 (tim tuong), toan bo tuong be tong 200 mm kin tran 3 m, hinh nom nam 2x2x5 mm (da ~2 mm, 3.56-4.08 kg, tong ~71-72 kg), 110 trieu photon (16 luong), thai tru sinh hoc thuc te, uong thuoc 09:00 sang Ngay 1. |
| [`S02_biokinetics_physical_decay_only_23M`](./S02_biokinetics_physical_decay_only_23M/README.md) | `biokinetics` | `PhysDecay_8.0228d` | 23,200,000 | PASS | 155.689 ± 10.206 | 154.647 ± 4.865 | 158.679 ± 11.745 | 157.164 ± 5.501 | Bo qua dao thai sinh hoc, chi giu suy giam phong xa vat ly I-131 (T1/2 = 8.0228 ngay = 192.547 h). Giu nguyen hinh hoc, vat lieu, hinh nom nam 2x2x5 mm va lich 48h; giam so hat xuong 23.2 trieu photon (~3 phut). |
| [`S03_decoupled_thyroid_ellipsoid_detector_41M`](./S03_decoupled_thyroid_ellipsoid_detector_41M/README.md) | `verification_decoupled` | `S03a_PhysDecay_H10/Eiso` | 41,000,000 | PASS | 157.308 ± 4.023 | 72.591 ± 2.198 | 245.719 ± 3.977 | 121.451 ± 2.148 | Kiem chung tach roi (Nguon elip tuyen giap 20.4 cm3 -> Dau do cau R=150 mm). Cot trai=H*(10), cot phai=E_ISO (PhysDecay 8.0228d, S03a). B->A cao hon A->B +56.20%; xem chi tiet Const/Phys/Teff trong README. |
| [`S04_source_100pct_thyroid_45M`](./S04_source_100pct_thyroid_45M/README.md) | `source` | `THW_LeePark_16h` | 45,400,000 | PASS | 72.291 ± 4.426 | 72.320 ± 2.205 | 70.497 ± 3.763 | 71.313 ± 2.164 | Tap trung 100% hoat do I-131 tai tuyen giap trong hinh nom nguon (bo chia 5 co quan theo ty le), giu nguyen dao thai sinh hoc va moi thong so khac cua S01; 45.4 trieu photon. |

## Quy ước đặt tên kịch bản tiếp theo
- `S01_baseline_...`: Kịch bản chuẩn đối chiếu gốc (bê tông 200 mm, phòng 4770×4170, WC 1475×1500, hình nộm nam 2×2×5 mm).
- `S02_shielding_...`: Thay đổi vật liệu / độ dày vách ngăn (ví dụ vách lõi chì Pb, bê tông 250/350 mm, vách có khe trần...).
- `S03_schedule_...`: Thay đổi lịch sinh hoạt / thời điểm uống thuốc (ví dụ uống buổi chiều, tách giờ sofa, tăng/giảm đi lại).
- `S04_source_...`: Thay đổi phân bố trọng số cơ quan nguồn hoặc phổ phát xạ.
- `S05_phantom_...`: Thay đổi giới tính / cấu hình hình nộm (nữ, ICRP 110 AM/AF...).
