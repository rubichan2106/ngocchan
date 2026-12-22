# Kịch bản: `S04_source_100pct_thyroid_45M`

- **Phân loại (Category)**: `source`
- **Thời điểm lưu**: `2026-12-21 22:30:47`
- **Mô tả / Ghi chú**: Tap trung 100% hoat do I-131 tai tuyen giap trong hinh nom nguon (bo chia 5 co quan theo ty le), giu nguyen dao thai sinh hoc va moi thong so khac cua S01; 45.4 trieu photon.

## 1. Thông số cấu hình đã sử dụng
- **Hình học phòng**: Main 4770x4170 mm (A=2485 > B=2285), WC 1475x1500 mm (wall centerlines), H=3000 mm
- **Che chắn & Vật liệu**: All walls/partition/floor/ceiling: 200 mm G4_CONCRETE (rho=2.30 g/cm3); Main door 3 mm Pb; WC door 40 mm wood
- **Hình nộm Voxel**: Male BuiltinVoxel 2x2x5 mm^3 (Skin ~2 mm: 3.56 kg stand / 4.08 kg sit; Total: 71.88 / 70.92 kg)
- **Nguồn bức xạ $^{131}\text{I}$**: Full 23-line I-131 ICRP 107 (Y=1.05749); 100% activity localized in Thyroid inside source phantom (0% bladder/stomach/salivary/wholeBody)
- **Tổng số hạt mô phỏng**: `45,400,000` photon (`44,400,000` phòng + `1,000,000` kiểm chuẩn $K_\gamma$ trên `28` cấu hình)
- **Tệp đầu vào đã sao lưu**: `inputs/run_S04_100pct_thyroid.mac` và `inputs/schedule_48h.json`

## 2. Kết quả chính (Mô hình `THW_LeePark_16h`, Phương án B thời gian thực)

| Chiều chiếu | Analog Edep ($\mu$Sv) | TLE Kerma ($\mu$Sv) | Kiểm chuẩn $K_\gamma$ |
| :---: | :---: | :---: | :---: |
| **$A \to B$** | `72.291 ± 4.426` | `72.320 ± 2.205` | `PASS` (`0.0519277`) |
| **$B \to A$** | `70.497 ± 3.763` | `71.313 ± 2.164` | Sai lệch `-0.521728%` |

## 3. Cấu trúc file trong thư mục này
- `all_configs_summary.csv`: Bảng suất liều 28 cấu hình (Analog Edep + TLE Kerma).
- `final_48h_dose_report.txt` & `.csv`: Báo cáo tích phân liều 48 giờ theo 4 mô hình động học sinh học.
- `kgamma_validation.txt` & `.csv`: Kết quả kiểm chuẩn hằng số gamma $K_\gamma$.
- `organs/`: Chứa đầy đủ `28` file chi tiết liều từng cơ quan ICRP 103 (`config_*.csv`).
- `inputs/`: Bản sao bất biến của macro Geant4 và lịch sinh hoạt `schedule_48h.json` tại thời điểm chạy.
- `METADATA.json`: Siêu dữ liệu máy đọc được phục vụ so sánh tự động giữa các kịch bản.
