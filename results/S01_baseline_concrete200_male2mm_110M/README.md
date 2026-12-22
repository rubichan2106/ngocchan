# Kịch bản: `S01_baseline_concrete200_male2mm_110M`

- **Phân loại (Category)**: `baseline`
- **Thời điểm lưu**: `2026-12-21 17:20:53`
- **Mô tả / Ghi chú**: Kich ban goc chuan: Phong 4770x4170 (A=2485 > B=2285), WC 1475x1500 (tim tuong), toan bo tuong be tong 200 mm kin tran 3 m, hinh nom nam 2x2x5 mm (da ~2 mm, 3.56-4.08 kg, tong ~71-72 kg), 110 trieu photon (16 luong), thai tru sinh hoc thuc te, uong thuoc 09:00 sang Ngay 1.

## 1. Thông số cấu hình đã sử dụng
- **Hình học phòng**: Main 4770x4170 mm (A=2485 > B=2285), WC 1475x1500 mm (wall centerlines), H=3000 mm
- **Che chắn & Vật liệu**: All walls/partition/floor/ceiling: 200 mm G4_CONCRETE (rho=2.30 g/cm3); Main door 3 mm Pb; WC door 40 mm wood
- **Hình nộm Voxel**: Male BuiltinVoxel 2x2x5 mm^3 (Skin ~2 mm: 3.56 kg stand / 4.08 kg sit; Total: 71.88 / 70.92 kg)
- **Nguồn bức xạ $^{131}\text{I}$**: Full 23-line I-131 ICRP 107 (Y=1.05749); Organ weights: 15% thyroid, 15% bladder, 5% stomach, 5% salivary, 60% whole-body
- **Tổng số hạt mô phỏng**: `110,000,000` photon (`108,000,000` phòng + `2,000,000` kiểm chuẩn $K_\gamma$ trên `28` cấu hình)
- **Tệp đầu vào đã sao lưu**: `inputs/run_all_configs.mac` và `inputs/schedule_48h.json`

## 2. Kết quả chính (Mô hình động học chuẩn DTC THW $T_{\text{eff}} = 16.0\text{ h}$, Phương án B thời gian thực)

| Chiều chiếu | Analog Edep ($\mu$Sv) | TLE Kerma ($\mu$Sv) | Kiểm chuẩn $K_\gamma$ |
| :---: | :---: | :---: | :---: |
| **$A \to B$** | `77.696 ± 2.108` | `78.356 ± 1.304` | `PASS` (`0.0519135`) |
| **$B \to A$** | `76.437 ± 1.912` | `77.440 ± 1.056` | Sai lệch `-0.548876%` |

## 3. Cấu trúc file trong thư mục này
- `all_configs_summary.csv`: Bảng suất liều 28 cấu hình (Analog Edep + TLE Kerma).
- `final_48h_dose_report.txt` & `.csv`: Báo cáo tích phân liều 48 giờ theo 4 mô hình động học sinh học.
- `kgamma_validation.txt` & `.csv`: Kết quả kiểm chuẩn hằng số gamma $K_\gamma$.
- `organs/`: Chứa đầy đủ `28` file chi tiết liều từng cơ quan ICRP 103 (`config_*.csv`).
- `inputs/`: Bản sao bất biến của macro Geant4 và lịch sinh hoạt `schedule_48h.json` tại thời điểm chạy.
- `METADATA.json`: Siêu dữ liệu máy đọc được phục vụ so sánh tự động giữa các kịch bản.
