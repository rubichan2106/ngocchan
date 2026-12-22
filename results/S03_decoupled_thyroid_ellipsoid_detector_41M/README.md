# Kịch bản: `S03_decoupled_thyroid_ellipsoid_detector_41M`

- **Phân loại**: `verification_decoupled`
- **Thời điểm lưu**: `2026-12-21 19:31:18`
- **Mục đích**: Kiểm chứng giả thuyết về nguyên nhân chênh lệch lớn $B \to A > A \to B$ và biên độ liều cao hơn trong ví dụ MCNP (`182` vs `230 µSv`) khi tách rời bài toán thành **Nguồn elip tuyến giáp cố định** ($20.37\text{ cm}^3$, bỏ qua tự hấp thụ thân thể) chiếu lên **Đầu dò cầu di chuyển** ($R = 150\text{ mm}$, đo $H^*(10)$, $E_{\text{ISO}}$, $K_{\text{air}}$).

## Kết quả chính — Biến thể `S03a` (Nguồn cố định tại giường, đích sinh hoạt buồng riêng + WC chung)

| Quy luật suy giảm | $A \to B$ $H^*(10)$ ($\mu$Sv) | $B \to A$ $H^*(10)$ ($\mu$Sv) | Chênh lệch $B\to A$ vs $A\to B$ | $A \to B$ $E_{\text{ISO}}$ ($\mu$Sv) | $B \to A$ $E_{\text{ISO}}$ ($\mu$Sv) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Hằng số ($A_0$ không giảm, 48 h)** | `171.290 ± 4.380` | `267.559 ± 4.330` | **`+56.20%`** | `79.043` | `132.246` |
| **Phân rã vật lý ($T_{1/2} = 8.0228\text{ d}$)** | `157.308 ± 4.023` | `245.719 ± 3.977` | **`+56.20%`** | `72.591` | `121.451` |
| **Suy giảm hiệu dụng ($T_{\text{eff}} = 16.0\text{ h}$)** | `72.076 ± 1.843` | `112.585 ± 1.822` | **`+56.20%`** | `33.260` | `55.647` |

Xem bảng đầy đủ cả 3 biến thể (`S03a`, `S03b`, `S03c`) tại `final_S03_48h_report.txt` và `final_S03_48h_report.csv`.
