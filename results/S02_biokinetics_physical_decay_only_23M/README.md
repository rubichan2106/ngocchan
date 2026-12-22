# Kịch bản: `S02_biokinetics_physical_decay_only_23M`

- **Phân loại (Category)**: `biokinetics`
- **Thời điểm lưu**: `2026-12-21 18:11:00`
- **Mô tả / Ghi chú**: Bo qua dao thai sinh hoc, chi giu suy giam phong xa vat ly I-131 (T1/2 = 8.0228 ngay = 192.547 h). Giu nguyen hinh hoc, vat lieu, hinh nom nam 2x2x5 mm va lich 48h; giam so hat xuong 23.2 trieu photon (~3 phut).

## 1. Thông số cấu hình đã sử dụng
- **Hình học phòng**: Main 4770x4170 mm (A=2485 > B=2285), WC 1475x1500 mm (wall centerlines), H=3000 mm
- **Che chắn & Vật liệu**: All walls/partition/floor/ceiling: 200 mm G4_CONCRETE (rho=2.30 g/cm3); Main door 3 mm Pb; WC door 40 mm wood
- **Hình nộm Voxel**: Male BuiltinVoxel 2x2x5 mm^3 (Skin ~2 mm: 3.56 kg stand / 4.08 kg sit; Total: 71.88 / 70.92 kg)
- **Nguồn bức xạ $^{131}\text{I}$**: Full 23-line I-131 ICRP 107 (Y=1.05749); Organ weights: 15% thyroid, 15% bladder, 5% stomach, 5% salivary, 60% whole-body
- **Tổng số hạt mô phỏng**: `23,200,000` photon (`22,200,000` phòng + `1,000,000` kiểm chuẩn $K_\gamma$ trên `28` cấu hình)
- **Tệp đầu vào đã sao lưu**: `inputs/run_S02_physical_decay.mac` và `inputs/schedule_48h.json`

## 2. Kết quả chính (Mô hình `PhysDecay_8.0228d`, Phương án B thời gian thực)

| Chiều chiếu | Analog Edep ($\mu$Sv) | TLE Kerma ($\mu$Sv) | Kiểm chuẩn $K_\gamma$ |
| :---: | :---: | :---: | :---: |
| **$A \to B$** | `155.689 ± 10.206` | `154.647 ± 4.865` | `PASS` (`0.0519327`) |
| **$B \to A$** | `158.679 ± 11.745` | `157.164 ± 5.501` | Sai lệch `-0.511973%` |

## 3. Cấu trúc file trong thư mục này
- `all_configs_summary.csv`: Bảng suất liều 28 cấu hình (Analog Edep + TLE Kerma).
- `final_48h_dose_report.txt` & `.csv`: Báo cáo tích phân liều 48 giờ theo 4 mô hình động học sinh học.
- `kgamma_validation.txt` & `.csv`: Kết quả kiểm chuẩn hằng số gamma $K_\gamma$.
- `organs/`: Chứa đầy đủ `28` file chi tiết liều từng cơ quan ICRP 103 (`config_*.csv`).
- `inputs/`: Bản sao bất biến của macro Geant4 và lịch sinh hoạt `schedule_48h.json` tại thời điểm chạy.
- `METADATA.json`: Siêu dữ liệu máy đọc được phục vụ so sánh tự động giữa các kịch bản.
