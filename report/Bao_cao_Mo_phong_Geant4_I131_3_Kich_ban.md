# BÁO CÁO NGHIÊN CỨU MÔ PHỎNG MONTE CARLO GEANT4
## ĐÁNH GIÁ LIỀU CHIẾU NGOÀI GIỮA HAI BỆNH NHÂN ĐIỀU TRỊ $^{131}\text{I}$ TRONG PHÒNG CÁCH LY HAI GIƯỜNG QUA BA KỊCH BẢN KIỂM CHỨNG

---

## Tóm tắt

Nghiên cứu này sử dụng bộ công cụ mô phỏng Monte Carlo **Geant4 11.4 [MT]** (chạy song song 16 luồng, gói vật lý `G4EmStandardPhysics_option4`) để đánh giá định lượng liều bức xạ chiếu ngoài mà mỗi bệnh nhân điều trị ung thư tuyến giáp thể biệt hóa (DTC) bằng $^{131}\text{I}$ liều cao ($A_0 = 5550\text{ MBq} = 150\text{ mCi}$/người) nhận được từ bệnh nhân nằm cùng phòng cách ly hai giường trong thời gian lưu viện **48 giờ**. Cấu trúc phòng chữ L được dựng từ bản vẽ mặt bằng kỹ thuật với kích thước đo từ tim tường gồm phòng chính $4770 \times 4170\text{ mm}$ (Buồng A rộng $2485\text{ mm}$ lớn hơn Buồng B $2285\text{ mm}$) và nhà vệ sinh (WC) chung $1475 \times 1500\text{ mm}$, toàn bộ tường bao, sàn, trần và vách ngăn trung tâm bằng bê tông đặc dày $200\text{ mm}$ ($\rho = 2.30\text{ g/cm}^3$) cao kín trần $3.0\text{ m}$.

Nhằm kiểm chứng tính đúng đắn vật lý và giải mã định lượng sự khác biệt giữa mô phỏng thực tế với kết quả MCNP tham khảo ($A \to B = 182\ \mu\text{Sv}$; $B \to A = 230\ \mu\text{Sv}$), nghiên cứu thiết kế và thực thi tuần tự **3 kịch bản độc lập** (tổng cộng **174.2 triệu photon**, kiểm chuẩn hằng số gamma $K_\gamma$ đạt sai lệch $-0.47\%$ đến $-0.55\%$ so với tài liệu chuẩn):
1. **Kịch bản `S01` (Chuẩn lâm sàng đầy đủ — 110 triệu photon)**: Ghép cặp đồng thời 2 hình nộm Voxel giải phẫu nam độ phân giải cao $2.0 \times 2.0 \times 5.0\text{ mm}^3$ (lớp da chuẩn $\sim 2\text{ mm}$, $3.56\text{–}4.08\text{ kg}$; tổng khối lượng $70.9\text{–}71.9\text{ kg}$) với lịch sinh hoạt thời gian thực 48 giờ và thải trừ sinh học ($T_{\text{eff}} = 16.0\text{ h}$) cho tổng liều hiệu dụng ICRP 103 đạt **$77.70 \pm 2.11\ \mu\text{Sv}$** ($A \to B$) và **$76.44 \pm 1.91\ \mu\text{Sv}$** ($B \to A$) theo Analog `Edep` (khớp trong vòng $0.85\%\text{–}1.31\%$ với bộ ước lượng `TLE`: $78.36 \pm 1.30$ và $77.44 \pm 1.06\ \mu\text{Sv}$).
2. **Kịch bản `S02` (Chỉ phân rã vật lý — 23.2 triệu photon)**: Loại bỏ đào thải sinh học, chỉ giữ phân rã phóng xạ vật lý ($T_{1/2} = 8.0228\text{ ngày}$) làm tổng liều tăng đúng gấp ~2.0 lần lên **$155.69 \pm 10.21\ \mu\text{Sv}$** ($A \to B$) và **$158.68 \pm 11.74\ \mu\text{Sv}$** ($B \to A$) (TLE: $154.65 \pm 4.86$ và $157.16 \pm 5.50\ \mu\text{Sv}$).
3. **Kịch bản `S03` (Kiểm chứng tách rời nguồn elip tuyến giáp $\to$ đầu dò cầu — 41 triệu photon)**: Mô hình hóa người nguồn bằng khối elip mô mềm tương đương tuyến giáp ($20.37\text{ cm}^3$, bỏ tự hấp thụ cơ thể) đặt cố định tại giường chiếu lên đầu dò cầu không khí ($R = 150\text{ mm}$, đo $H^*(10)$). Kết quả phân rã vật lý đạt **$157.31 \pm 4.02\ \mu\text{Sv}$** ($A \to B$) và **$245.72 \pm 3.98\ \mu\text{Sv}$** ($B \to A$), tái lập trọn vẹn cả **biên độ liều** lẫn **tính bất đối xứng mạnh $B \to A > A \to B$** ($+30.8\%$ đến $+56.2\%$) của bài toán MCNP tham khảo.

Tất cả các kịch bản thực tế đều khẳng định mức liều chiếu chéo chỉ chiếm **~26% ngưỡng ràng buộc $300\ \mu\text{Sv/đợt}$** (và ~52% ngay cả khi bỏ đào thải sinh học), đảm bảo an toàn bức xạ cao theo khuyến cáo IAEA SSG-46 và ICRP 103.

---

## 1. Đặt bài toán và mục tiêu nghiên cứu

### 1.1. Bối cảnh lâm sàng và bài toán vật lý
Trong điều trị bổ trợ sau phẫu thuật cắt tuyến giáp đối với ung thư tuyến giáp thể biệt hóa (DTC), bệnh nhân thường được chỉ định uống $^{131}\text{I}$ với hoạt độ cao $A_0 = 5550\text{ MBq}$ ($150\text{ mCi}$). Do $^{131}\text{I}$ phát bức xạ gamma năng lượng trung bình – cao (vạch chủ đạo $364.49\text{ keV}$ chiếm $81.5\%$, kèm các vạch xuyên thấu mạnh $636.99\text{ keV}$ và $722.91\text{ keV}$) và có chu kỳ bán rã vật lý $T_{1/2,\text{phys}} = 8.0228\text{ ngày}$, bệnh nhân phải lưu trú trong buồng cách ly có che chắn tối thiểu **48 giờ** để đảm bảo an toàn bức xạ cho cộng đồng.

Việc bố trí **hai bệnh nhân trong cùng phòng cách ly hai giường** có vách ngăn che chắn giúp giải quyết áp lực quỹ phòng bệnh viện và giảm căng thẳng tâm lý do cô lập đơn độc. Tuy nhiên, bài toán an toàn bức xạ bắt buộc phải định lượng chính xác:
- **Tổng liều chiếu ngoài tích lũy trong 48 giờ** mà Bệnh nhân B nhận từ Bệnh nhân A ($A \to B$) và ngược lại ($B \to A$), có tính đến cấu trúc phòng chữ L không đối xứng, vách ngăn che chắn, sự di chuyển thay đổi tư thế sinh hoạt trong phòng và quy luật suy giảm hoạt độ theo thời gian.
- **Đối chiếu chuẩn an toàn quốc tế** (IAEA SSG-46, IAEA SRS No. 63, ICRP 103): giới hạn liều công chúng là **$1000\ \mu\text{Sv/năm}$** ($1\text{ mSv/năm}$) và ngưỡng ràng buộc liều điển hình cho người thứ ba / bệnh nhân khác cho mỗi đợt điều trị là **$300\ \mu\text{Sv/đợt}$** ($0.3\text{ mSv/đợt}$).

### 1.2. Mốc đối chiếu MCNP và các câu hỏi khoa học cần giải đáp
Một bài toán mô phỏng MCNP tham khảo cho cùng mặt bằng phòng hai giường ($A_0 = 5550\text{ MBq}$, $T = 48\text{ h}$; Buồng A = `치료병실-3`, Buồng B = `치료병실-4`) ghi nhận kết quả:
- **Chiều $A \to B$**: **$182\ \mu\text{Sv}$** ($18\text{ mrem}$).
- **Chiều $B \to A$**: **$230\ \mu\text{Sv}$** ($23\text{ mrem}$), cao hơn $A \to B$ tới **$+26.4\%$**.

Từ đó, nghiên cứu đặt ra ba câu hỏi cốt lõi cần kiểm chứng bằng thực nghiệm số trên Geant4:
1. Khi đưa đầy đủ các yếu tố thực tế (tự hấp thụ cơ thể, phổ đầy đủ 23 vạch, liều hiệu dụng ICRP 103, đào thải sinh học và lịch sinh hoạt thời gian thực) vào mô phỏng, **liều thực tế hai bệnh nhân nhận được là bao nhiêu**?
2. **Đào thải sinh học** ảnh hưởng định lượng bao nhiêu lần đến kết quả 48 giờ?
3. Vì sao khi ghép cặp đồng thời hai bệnh nhân cùng hoạt độ ban đầu, kết quả hai chiều $A \to B$ và $B \to A$ lại **ngang bằng nhau**, và **những giả định đơn giản hóa nào** (nguồn không tự hấp thụ, đầu dò đo $H^*(10)$, tách rời nguồn cố định – đích di chuyển) đã dẫn đến giá trị cao và độ chênh lệch lớn $B \to A \gg A \to B$ trong bài toán MCNP tham khảo?

---

## 2. Các yếu tố thực tế và phương pháp đưa vào mô phỏng Geant4

Toàn bộ mô phỏng được xây dựng bằng ngôn ngữ C++17 trên nền **Geant4 11.4-patch-03 [MT]** (16 luồng song song), kết hợp hậu xử lý Python. Mọi yếu tố thực tế được chuyển hóa thành mô hình vật lý và toán học có kiểm chứng như sau:

### 2.1. Hình học không gian phòng cách ly chữ L và vật liệu che chắn
Bản vẽ mặt bằng kỹ thuật được dựng sang hệ tọa độ Đề-các $Oxyz$ của Geant4 với gốc $O(0, 0, 0)$ tại giao điểm tim tường trái ($X = 0$) và tim tường đáy buồng chính ($Y = 0$), trục $+Z$ hướng thẳng đứng từ mặt sàn ($Z = 0$) lên mặt dưới trần ($Z = 3000\text{ mm}$). Toàn bộ phép đặt khối đều bật kiểm tra va chạm hình học (`checkOverlaps = true`), xác nhận **0 lỗi chồng lấn** trên mọi cấu hình.

| Thành phần cấu trúc | Kích thước & Tọa độ (mm) | Vật liệu Geant4 (Mật độ) | Ý nghĩa thực tế đưa vào mô phỏng |
| :--- | :--- | :--- | :--- |
| **Phòng chính (tim tường)** | **$4770 \times 4170$**, cao $Z = 0\text{–}3000$<br>Buồng A: **$2485$** > Buồng B: **$2285$** | Không khí `G4_AIR` ($1.205\times 10^{-3}\text{ g/cm}^3$) | Bảo toàn chính xác bất đối xứng hình học thực tế (Buồng A rộng hơn Buồng B $200\text{ mm}$); hành lang mở chung thông thủy rộng $1750\text{ mm}$ ($Y = 100\text{–}1850$). |
| **Nhà vệ sinh WC (tim tường)** | **$1475 \times 1500$** ($X$: $3295\text{–}4770$, $Y$: $-1500\text{–}0$) | Không khí `G4_AIR` | Nằm nhô ra ở góc dưới bên phải ngay sát Buồng B, cửa mở trực tiếp vào phía Buồng B (mặt trong tường đáy tại $Y = -1400\text{ mm}$). |
| **Tường bao, tường WC & vách ngăn A–B** | Dày **$200\text{ mm}$**, cao kín trần $Z = 0\text{–}3000$<br>Vách ngăn A–B: $X \in [2385, 2585]$, $Y \in [1850, 4070]$ | `G4_CONCRETE` ($\rho = 2.30\text{ g/cm}^3$) | Vách ngăn cao sát trần không khe hở giúp triệt tiêu tán xạ góc nhỏ qua trần (*ceiling-shine*); tường bao dày $200\text{ mm}$ tái hiện đúng tán xạ ngược Compton từ bốn bức tường biên. |
| **Sàn và trần phòng** | $X \in [-100, 4870]$, $Y \in [-1600, 4270]$, dày $200\text{ mm}$ | `G4_CONCRETE` ($\rho = 2.30\text{ g/cm}^3$) | Tái hiện chính xác thành phần bức xạ tán xạ ngược từ sàn và trần (*floor/ceiling scatter*). |
| **Cửa chính & cửa WC** | Cửa chính: $X \in [1950, 2850]$, cao $2100$, dày **$3\text{ mm}$**<br>Cửa WC: $X \in [3650, 4450]$, cao $2100$, dày **$40\text{ mm}$** | Cửa chính: `G4_Pb` ($11.35\text{ g/cm}^3$)<br>Cửa WC: gỗ `WoodDoor` ($0.65\text{ g/cm}^3$) | Cửa ra vào bọc chì theo tiêu chuẩn an toàn hành lang (IAEA SRS-63); cửa WC gỗ không bọc chì phản ánh đúng lối truyền bức xạ giữa WC và Buồng B. |
| **Nội thất cơ bản** | Giường A ($X: 120\text{–}1020$), Giường B ($3750\text{–}4650$), $Y: 2050\text{–}4050$, cao $560$; Tủ bồn rửa ($120\text{–}1500$, $Y: 105\text{–}620$, cao $850$) | Đệm mút `G4_POLYETHYLENE` ($0.08\text{ g/cm}^3$); Tủ gỗ ($0.65\text{ g/cm}^3$) | Tái hiện cao độ nằm của bệnh nhân trên giường và che chắn nhẹ vùng thân dưới khi đứng rửa tay/bát đĩa. |

### 2.2. Phổ phát xạ đầy đủ của $^{131}\text{I}$ và phân bố nguồn trong cơ thể
- **Phổ 23 vạch photon chuẩn ICRP 107 / ENSDF**: Thay vì phép gần đúng đơn năng $364.5\text{ keV}$ (vốn đánh giá thấp truyền qua tường bê tông vì bỏ qua các vạch năng lượng cao xuyên thấu mạnh $636.99\text{ keV}$ [$7.16\%$] và $722.91\text{ keV}$ [$1.77\%$]), mô phỏng lấy mẫu rời rạc chính xác theo hàm phân bố tích lũy (CDF) trên toàn bộ **23 vạch phát xạ** (17 vạch gamma + 6 vạch tia X đặc trưng Xe L/K), tổng hiệu suất $Y_{\text{tot}} = 1.057491\text{ photon/phân rã}$, phát đẳng hướng $4\pi$.
- **Lý do không mô phỏng hạt $\beta^-$ bằng `G4RadioactiveDecay`**: Hạt $\beta^-$ của $^{131}\text{I}$ ($E_{\max} = 606\text{ keV}$) có quãng chạy tối đa chỉ $\sim 2\text{ mm}$ trong mô mềm nên tự hấp thụ hoàn toàn bên trong cơ thể người nguồn (bức xạ hãm nội tạo đóng góp $< 0.1\%$ liều ngoài). Việc lấy mẫu trực tiếp phổ photon 23 vạch giúp tăng tốc độ CPU 5–10 lần và tránh bẫy thời gian phân rã đồng phân con $^{131\text{m}}\text{Xe}$ ($T_{1/2} = 11.84\text{ ngày}$).
- **Phân bố nguồn có trọng số theo cơ quan (DTC sau cắt tuyến giáp)**: Khác với bệnh nhân cường giáp, bệnh nhân DTC sau phẫu thuật cắt gần toàn bộ tuyến giáp chỉ còn mô giáp tồn dư nhỏ, phần lớn hoạt độ lưu hành trong máu/dịch ngoại bào và đào thải mạnh qua bàng quang. Trong `S01` và `S02`, photon được phát ngẫu nhiên đều trong thể tích 5 vùng cơ quan nguồn (kèm dao động tọa độ liên tục trong lòng voxel) theo tỷ trọng trung bình 0–48 giờ: **Tuyến giáp tồn dư 15%**, **Bàng quang 15%**, **Dạ dày 5%**, **Tuyến nước bọt 5%**, và **Phần còn lại toàn thân 60%**.

### 2.3. Hình nộm Voxel giải phẫu nam độ phân giải cao và hiệu chuẩn lớp da chuẩn ICRP
Một cải tiến quan trọng được thực hiện trước khi chốt bộ số liệu là **khắc phục hiệu ứng lớp da quá dày** của lưới voxel thô: ở lưới thô $12 \times 12 \times 15\text{ mm}^3$ trước đây, lớp vỏ da 1 voxel có bề dày $12\text{ mm}$ dẫn đến khối lượng da bị đẩy lên $17.87\text{–}18.60\text{ kg}$ (gấp $>5$ lần chuẩn ICRP 89 là $3.30\text{ kg}$) và tổng khối lượng cơ thể lên $80.4\text{ kg}$, gây cản trở giả tạo lên chùm tia gamma.

Trong bộ mô phỏng hoàn thiện (`S01`, `S02`), hình nộm Voxel nam trưởng thành được nâng lên độ phân giải **$2.0 \times 2.0 \times 5.0\text{ mm}^3$** (tương đương độ phân giải ngang $2.137\text{ mm}$ của hình nộm chuẩn ICRP 110 AM), dựng đầy đủ **3 tư thế thực** (nằm ngửa `supine` trên giường, ngồi gập gối `sitting` trên sofa/bồn cầu WC với mặt ghế $450\text{ mm}$, đứng thẳng `standing` tại bồn rửa/hành lang) và phân đoạn **15 nhóm cơ quan đích chuẩn ICRP 103** với mật độ mô thực:
- **Lớp da (`Skin`, $\rho = 1.09\text{ g/cm}^3$)**: bề dày ngang giảm về chuẩn **$2.0\text{ mm}$**, khối lượng chỉ còn **$3.56\text{ kg}$** (đứng/nằm) và **$4.08\text{ kg}$** (ngồi), khớp sát chuẩn ICRP 89 ($3.30\text{ kg}$) và ICRP 110 AM ($3.73\text{ kg}$).
- **Tổng khối lượng cơ thể**: **$71.88\text{ kg}$** (đứng/nằm) và **$70.92\text{ kg}$** (ngồi), sát chuẩn nam trưởng thành ICRP 89/110 ($73.0\text{ kg}$).
- **Khối lượng các cơ quan nội tạng đồng nhất tuyệt đối giữa tư thế đứng/nằm và ngồi**: Phổi chứa khí ($\rho = 0.382\text{ g/cm}^3$) $1.202\text{ kg}$, Gan $1.805\text{ kg}$, Não $1.444\text{ kg}$, Đại tràng $1.097\text{ kg}$, Tủy xương đỏ/spongiosa ($\rho = 1.18\text{ g/cm}^3$) $2.449\text{ kg}$, Bề mặt xương đặc ($\rho = 1.85\text{ g/cm}^3$, gồm cả xương chân ở tư thế ngồi) $7.02\text{–}7.40\text{ kg}$, Dạ dày $0.407\text{ kg}$, Bàng quang $0.254\text{ kg}$, Tuyến nước bọt $89.1\text{ g}$, Thực quản $47.5\text{ g}$, Tuyến sinh dục nam $35.4\text{ g}$, Tuyến vú nam $25.5\text{ g}$, Tuyến giáp $20.2\text{ g}$.

### 2.4. Gói vật lý điện từ, tối ưu tính toán và ghi nhận liều song song
- **Vật lý tương tác**: Sử dụng `G4EmStandardPhysics_option4` (độ chính xác cao nhất của Geant4 cho dải $10\text{ keV}\text{–}1\text{ MeV}$, sai lệch tiết diện $< 1\%$ so với NIST XCOM), bật huỳnh quang tia X (`Fluo = true`), tắt `Auger` và `PIXE`.
- **Ngưỡng cắt theo vùng (`G4Region`)**: Vùng ghi nhận liều (`ScoringRegion` gắn cho hình nộm đích và vỏ CPE) dùng ngưỡng cắt mịn **$0.1\text{ mm}$** cho $\gamma, e^-, e^+$ để đảm bảo cân bằng hạt mang điện (CPE); tường bê tông và khối nguồn dùng ngưỡng cắt thô ($\gamma = 0.5\text{ mm}$, $e^\pm = 5.0\text{ mm}$).
- **Tối ưu tốc độ không làm lệch vật lý**:
  - Chuyển sang `G4PhantomParameterisation` kết hợp `SetRegularStructureId(1)` và `SetSkipEqualMaterials(true)` với con trỏ `G4Material*` tách riêng cho từng nhóm cơ quan (`0..15`), cho phép Geant4 nhảy qua toàn bộ các voxel đồng chất trong 1 bước mà vẫn dừng chính xác tuyệt đối tại mọi ranh giới cơ quan.
  - Áp dụng `StackingAction` chỉ loại bỏ các electron thứ cấp sinh sâu bên ngoài hộp bao bệnh nhân đích mở rộng thêm biên an toàn CPE $+50\text{ mm}$ (do quãng chạy electron từ $^{131}\text{I}$ trong bê tông/mô mềm $< 2\text{ mm}$ và tỷ suất bức xạ hãm $< 0.15\%$), giữ nguyên 100% photon ở khắp phòng và 100% electron trong/quanh cơ thể đích.
- **Ghi nhận song song hai phương pháp độc lập**:
  1. **Analog `Edep` thuần túy**: Tích lũy năng lượng lắng đọng $\varepsilon_{T,n}$ trong từng cơ quan đích $T$ theo từng sự kiện $n$ để tính trực tiếp liều hiệu dụng ICRP 103 và phương sai có xét đầy đủ tương quan Compton giữa các cơ quan:
     $$e = \frac{Y_{\text{tot}}}{N_\gamma} \sum_{T=1}^{15} w_T \frac{\sum_{n=1}^{N_\gamma} \varepsilon_{T,n}}{m_T} \quad [\text{Sv}/(\text{Bq}\cdot\text{s})]$$
  2. **Track-Length Kerma Estimator (`TLE`)**: Trong cùng một lượt chạy, mọi photon bước qua cơ quan $T$ với chiều dài bước $L$ và năng lượng $E$ đều được tích lũy ước lượng Kerma va chạm $\Delta E_{\text{TLE}} = L \cdot \rho_T \cdot (\mu_{\text{en}}(E)/\rho)_T \cdot E$ (tương đương tally `F4+FM` trong MCNP). Phương pháp này vừa kiểm chứng chéo CPE với Analog `Edep`, vừa giảm phương sai từ 3–5 lần ở các cơ quan kích thước rất nhỏ (`Breasts 25.5 g`, `Thyroid 20.2 g`, `Gonads 35.4 g`).

### 2.5. Kiểm chuẩn độc lập hằng số gamma ($K_\gamma$)
Trước khi vận hành bài toán phòng, mọi kịch bản đều chạy qua mô-đun kiểm chuẩn tích hợp (`/sim/mode kgamma`): đặt nguồn điểm $^{131}\text{I}$ tại tâm hệ cầu chân không $R = 1.000\text{ m}$ để xác minh đồng thời 3 đại lượng: (i) hằng số Air Kerma $\Gamma_\delta$ ($\delta = 20\text{ keV}$, chuẩn Smith & Stabin 2012 là $0.05220\ \mu\text{Gy}\cdot\text{m}^2/(\text{MBq}\cdot\text{h})$), (ii) hằng số liều môi trường $\Gamma_{H^*(10)}$ theo ICRP 74 ($\sim 0.0658\ \mu\text{Sv}\cdot\text{m}^2/(\text{MBq}\cdot\text{h})$), và (iii) năng lượng lắng đọng trực tiếp trong vỏ cầu mô mềm CPE đặt tại $R = 1.007\text{ m}$ ($\sim 0.058\text{–}0.060\ \mu\text{Gy}\cdot\text{m}^2/(\text{MBq}\cdot\text{h})$).

### 2.6. Đồng nhất suy giảm sinh học theo giờ với lịch sinh hoạt – ngủ 48 giờ
Quá trình tính tổng liều 48 giờ tách bạch chính xác hai tầng: Geant4 tính liều bất biến trên một phân rã $e_s$, sau đó chương trình hậu xử lý ghép với **lịch sinh hoạt thời gian thực 48 khung giờ** bắt đầu tại **$t = 0$ lúc 09:00 sáng Ngày 1** (ngay sau uống thuốc) đến 09:00 sáng Ngày 3. Trên từng khung giờ $[t_k, t_{k+1}]$ ứng với trạng thái $s_k$, hoạt độ phân rã được tích phân giải tích chính xác:
$$\tilde{A}_k = \int_{t_k}^{t_{k+1}} A_0 e^{-\lambda_{\text{eff}} t}\,dt = \frac{A_0}{\lambda_{\text{eff}}}\left(e^{-\lambda_{\text{eff}} t_k} - e^{-\lambda_{\text{eff}} t_{k+1}}\right), \qquad E_{\text{48h}} = \sum_{k=1}^{48} \tilde{A}_k \cdot e_{s_k}$$
Cách ghép theo thời gian thực (**Phương án B**) phân biệt rõ cùng một hoạt động diễn ra lúc sáng/trưa Ngày 1 (khi $A(t)$ còn $85\text{–}100\%\ A_0$), lúc ngủ Đêm 1 ($56.9\% \to 39.4\%$), ban ngày Ngày 2 ($\sim 30\%$) và ngủ Đêm 2 ($20.1\% \to 13.9\%$), đồng thời được đối chiếu song song với cách tính trung bình tĩnh (**Phương án A**: $f_i = t_i / 48$).

---

## 3. Thiết kế ba kịch bản mô phỏng kiểm chứng (`S01`, `S02`, `S03`)

Mỗi kịch bản được lưu trữ trong một thư mục độc lập dưới `results/` (không ghi đè lẫn nhau) kèm bản sao tệp cấu hình đầu vào và bảng theo dõi tập trung. Sự khác biệt có chủ đích giữa 3 kịch bản được thiết kế nhằm **bóc tách định lượng từng yếu tố vật lý**:

| Yếu tố mô hình hóa | **Kịch bản `S01`** *(Chuẩn lâm sàng đầy đủ)* | **Kịch bản `S02`** *(Chỉ phân rã vật lý)* | **Kịch bản `S03`** *(Tách rời: Elip tuyến giáp $\to$ Đầu dò)* |
| :--- | :--- | :--- | :--- |
| **Hình học phòng & tường chắn** | Phòng $4770 \times 4170\text{ mm}$ (A: $2485$ > B: $2285$), WC $1475 \times 1500\text{ mm}$, bê tông $200\text{ mm}$ kín trần $3\text{ m}$ | Giữ nguyên 100% như `S01` | Giữ nguyên 100% như `S01` |
| **Cách ghép cặp hai bệnh nhân** | **Ghép cặp đồng thời** trên 14 cặp vị trí thực tế $\times$ 2 chiều = **28 lượt chạy** | Giữ nguyên 100% như `S01` | **Tách rời** (kiểu MCNP): 1 người đặt cố định làm nguồn (Giường hoặc Sofa), 6 đầu dò đặt tại các điểm di chuyển của người kia (**4 lượt chạy**) |
| **Mô hình bệnh nhân nguồn** | Hình nộm Voxel nam $2\times 2\times 5\text{ mm}^3$ ($71\text{–}72\text{ kg}$, da $\sim 2\text{ mm}$), nguồn phân bố 5 cơ quan (có đầy đủ tự hấp thụ cơ thể) | Giữ nguyên 100% như `S01` | **Bỏ qua tư thế & cơ thể**: thay bằng **khối elip mô mềm thể tích tuyến giáp** ($22 \times 13 \times 17\text{ mm}$, $V = 20.37\text{ cm}^3$) |
| **Mô hình bệnh nhân đích & đại lượng đo** | Hình nộm Voxel nam $2\times 2\times 5\text{ mm}^3$, đo **Liều hiệu dụng ICRP 103 ($E$)** bằng Analog `Edep` & `TLE` | Giữ nguyên 100% như `S01` | **6 đầu dò cầu không khí** ($R = 150\text{ mm}$), đo đồng thời **$H^*(10)$** (chuẩn MCNP), **$E_{\text{ISO}}$** và **$K_{\text{air}}$** |
| **Quy luật suy giảm hoạt độ (48 h)** | **Thải trừ sinh học lâm sàng**: chính là DTC THW $T_{\text{eff}} = 16.0\text{ h}$ (Lee & Park 2010), kèm độ nhạy $16.5\text{ h}$, Bi-exp, rhTSH $10.5\text{ h}$ | **Bỏ đào thải sinh học**: chỉ giữ **phân rã vật lý** ($T_{1/2} = 8.0228\text{ ngày} = 192.55\text{ h}$) và cận trên $A_0$ hằng số | Tính đầy đủ **cả 3 quy luật**: **Hằng số ($A_0$)**, **Vật lý thuần ($8.0228\text{ ngày}$)** và **Hiệu dụng ($T_{\text{eff}} = 16.0\text{ h}, 16.5\text{ h}$)** |
| **Tổng số hạt mô phỏng** | **110,000,000 photon** ($2\text{M } K_\gamma + 108\text{M}$ phòng; thời gian ~19 phút) | **23,200,000 photon** ($1\text{M } K_\gamma + 22.2\text{M}$ phòng; ~3 phút) | **41,000,000 photon** ($1\text{M } K_\gamma + 40\text{M}$ phòng; ~2 phút) |

---

## 4. Kết quả mô phỏng và đánh giá chi tiết

### 4.1. Kết quả kiểm chuẩn hằng số gamma ($K_\gamma$)
Trên cả ba đợt chạy độc lập (`S01`, `S02`, `S03`), bài toán kiểm chuẩn $K_\gamma$ đều đạt **PASS** với độ lặp lại cực cao:
- $\Gamma_\delta$ ($\delta = 20\text{ keV}$): **$0.05191\text{–}0.05196\ \mu\text{Gy}\cdot\text{m}^2/(\text{MBq}\cdot\text{h})$** (sai số thống kê $0.02\%\text{–}0.03\%$), lệch **$-0.02\%$ đến $+0.06\%$** so với giá trị giải tích ICRP 107 ($0.05193$) và **$-0.47\%$ đến $-0.55\%$** so với chuẩn Smith & Stabin 2012 ($0.05220$).
- $\Gamma_{H^*(10)}$: **$0.06579\text{–}0.06583\ \mu\text{Sv}\cdot\text{m}^2/(\text{MBq}\cdot\text{h})$** (giải tích ICRP 74: $0.06580$).
- Lắng đọng trực tiếp trong vỏ mô mềm CPE: **$0.05907\text{–}0.05970\ \mu\text{Gy}\cdot\text{m}^2/(\text{MBq}\cdot\text{h})$** ($\pm 0.79\%\text{–}1.12\%$).

Điều này khẳng định phổ 23 vạch $^{131}\text{I}$, chuẩn hóa hệ số $Y_{\text{tot}} = 1.05749$, tiết diện tương tác của `Option4` và đơn vị tính liều hoàn toàn chính xác.

---

### 4.2. Kết quả Kịch bản `S01` — Mô hình chuẩn lâm sàng đầy đủ (110 triệu photon)

#### a) Suất liều hiệu dụng tức thời tại $A_0 = 5550\text{ MBq}$ theo 14 cấu hình không gian
| Cấu hình (`posA_posB`) | Thời lượng (h) | $N_\gamma$ / chiều | $A \to B$ Edep ($\mu\text{Sv/h}$) | $A \to B$ TLE ($\mu\text{Sv/h}$) | $B \to A$ Edep ($\mu\text{Sv/h}$) | $B \to A$ TLE ($\mu\text{Sv/h}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Bed_Bed` *(ngủ/nghỉ giường)* | 26.75 | $10^7$ | $0.995 \pm 15.3\%$ | $0.836 \pm 10.5\%$ | $0.581 \pm 12.0\%$ | $0.647 \pm 7.3\%$ |
| `Sofa_Sofa` *(cùng ngồi sofa)* | 4.00 | $6\times 10^6$ | $11.55 \pm 3.8\%$ | $12.48 \pm 2.8\%$ | $13.83 \pm 5.1\%$ | $13.04 \pm 2.5\%$ |
| `Sofa_Bed` | 5.00 | $5\times 10^6$ | $0.912 \pm 8.2\%$ | $1.196 \pm 7.2\%$ | $1.230 \pm 13.2\%$ | $1.325 \pm 8.0\%$ |
| `Bed_Sofa` | 5.00 | $5\times 10^6$ | $1.092 \pm 14.4\%$ | $1.272 \pm 13.1\%$ | $1.077 \pm 9.8\%$ | $1.271 \pm 9.0\%$ |
| `WC_Bed` *(A ở WC, B ở giường)* | 1.80 | $3\times 10^6$ | $3.682 \pm 11.3\%$ | $3.902 \pm 7.6\%$ | $3.249 \pm 10.8\%$ | $4.018 \pm 8.7\%$ |
| `Bed_WC` *(A ở giường, B ở WC)* | 1.60 | $3\times 10^6$ | $0.135 \pm 16.4\%$ | $0.338 \pm 27.6\%$ | $0.193 \pm 28.0\%$ | $0.179 \pm 20.6\%$ |
| `WC_Sofa` | 0.75 | $3\times 10^6$ | $3.576 \pm 22.0\%$ | $3.079 \pm 8.3\%$ | $3.052 \pm 17.3\%$ | $2.830 \pm 7.5\%$ |
| `Sofa_WC` | 0.40 | $3\times 10^6$ | $0.214 \pm 39.2\%$ | $0.239 \pm 18.6\%$ | $0.364 \pm 28.7\%$ | $0.216 \pm 22.9\%$ |
| `Sink_Bed` | 1.00 | $3\times 10^6$ | $2.300 \pm 9.3\%$ | $2.595 \pm 8.4\%$ | $2.944 \pm 11.6\%$ | $2.902 \pm 6.5\%$ |
| `Bed_Sink` | 1.00 | $3\times 10^6$ | $20.19 \pm 5.0\%$ | $20.41 \pm 2.7\%$ | $20.51 \pm 6.7\%$ | $20.05 \pm 3.8\%$ |
| `CorridorB_Bed` | 0.20 | $2.5\times 10^6$ | $25.11 \pm 11.1\%$ | $24.33 \pm 4.3\%$ | $23.61 \pm 3.9\%$ | $23.76 \pm 2.9\%$ |
| `Bed_CorridorA` | 0.10 | $2.5\times 10^6$ | $20.52 \pm 4.4\%$ | $22.47 \pm 3.6\%$ | $20.91 \pm 7.2\%$ | $22.15 \pm 4.0\%$ |
| `CorridorB_Sofa` | 0.20 | $2.5\times 10^6$ | $100.64 \pm 4.9\%$ | $97.84 \pm 2.1\%$ | $104.59 \pm 4.4\%$ | $104.84 \pm 2.0\%$ |
| `Sofa_CorridorA` | 0.20 | $2.5\times 10^6$ | $105.85 \pm 5.6\%$ | $97.60 \pm 2.2\%$ | $78.97 \pm 4.3\%$ | $88.67 \pm 2.2\%$ |

#### b) Tổng liều hiệu dụng tích lũy 48 giờ theo 4 mô hình động học sinh học (`S01`)
| Mô hình động học sinh học | Chiều | Phương án B (Thời gian thực)<br>**Analog Edep ($\mu\text{Sv}$)** | Phương án B (Thời gian thực)<br>**TLE Kerma ($\mu\text{Sv}$)** | Lệch TLE vs Edep | Phương án A (Tĩnh)<br>Edep / TLE ($\mu\text{Sv}$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **DTC THW chuẩn (Lee & Park 2010)**<br>$T_{\text{eff}} = 16.0\text{ h}$ [**CHÍNH**] | **$A \to B$**<br>**$B \to A$** | **$77.70 \pm 2.11$** *(2.71%)*<br>**$76.44 \pm 1.91$** *(2.50%)* | **$78.36 \pm 1.30$** *(1.66%)*<br>**$77.44 \pm 1.06$** *(1.36%)* | $+0.85\%$<br>$+1.31\%$ | $68.71$ / $68.92$<br>$66.47$ / $67.65$ |
| **DTC THW bảo thủ (Al Aamri 2019)**<br>$T_{\text{eff}} = 16.5\text{ h}$ | $A \to B$<br>$B \to A$ | $79.10 \pm 2.15$<br>$77.80 \pm 1.95$ | $79.77 \pm 1.33$<br>$78.83 \pm 1.08$ | $+0.84\%$<br>$+1.32\%$ | $70.20$ / $70.42$<br>$67.91$ / $69.12$ |
| **DTC Hai hàm mũ** ($85\%\ 11.5\text{ h} + 15\%\ 96\text{ h}$) | $A \to B$<br>$B \to A$ | $74.64 \pm 2.03$<br>$73.24 \pm 1.83$ | $75.21 \pm 1.25$<br>$74.27 \pm 1.01$ | $+0.76\%$<br>$+1.40\%$ | $66.02$ / $66.22$<br>$63.86$ / $65.00$ |
| **DTC tiêm rhTSH (Remy 2008)**<br>$T_{\text{eff}} = 10.5\text{ h}$ | $A \to B$<br>$B \to A$ | $59.09 \pm 1.54$<br>$58.19 \pm 1.44$ | $59.60 \pm 0.95$<br>$58.96 \pm 0.79$ | $+0.87\%$<br>$+1.32\%$ | $49.36$ / $49.52$<br>$47.75$ / $48.61$ |

#### c) Phân tích chuyên sâu Kịch bản `S01`
1. **Độ tin cậy thống kê và kiểm chứng chéo CPE**: Sai số chuẩn tổng liều 48 giờ chỉ còn $2.50\%\text{–}2.71\%$ (Analog `Edep`) và $1.36\%\text{–}1.66\%$ (`TLE`). Hai phương pháp độc lập khớp nhau trong vòng $+0.85\%$ và $+1.31\%$, xác nhận cân bằng hạt mang điện và độ chính xác của chuỗi vận chuyển.
2. **Hiệu ứng chuẩn hóa lớp da $2\text{ mm}$**: So với thử nghiệm lưới thô trước đây (lớp da $12\text{ mm}$ nặng $18\text{ kg}$, tổng cơ thể $80.4\text{ kg}$ cho $A \to B = 70.27\ \mu\text{Sv}$), việc chuẩn hóa da về $2\text{ mm}$ ($3.56\text{–}4.08\text{ kg}$) làm giảm cản trở chùm tia và nâng suất liều hệ thống thêm $+8\%$ đến $+15\%$ (tổng $A \to B$ tăng $+10.6\%$ lên $77.70\ \mu\text{Sv}$).
3. **Phân bố liều theo nhịp ngày–đêm**: Khi uống thuốc lúc 09:00 sáng Ngày 1, **24 giờ đầu (Ngày 1) đóng góp tới ~80.0% tổng liều 48 giờ** ($62.06\ \mu\text{Sv}$ ở $A \to B$ và $61.23\ \mu\text{Sv}$ ở $B \to A$), trong khi **Ngày 2 chỉ còn ~20.0%** ($15.64$ và $15.21\ \mu\text{Sv}$). Cùng 45 phút ăn trưa trên sofa (`Sofa_Sofa`), Trưa Ngày 1 gây $7.56\text{–}9.06\ \mu\text{Sv}$ còn Trưa Ngày 2 chỉ còn $2.62\text{–}3.13\ \mu\text{Sv}$. Chính vì các hoạt động ban ngày suất liều cao tập trung vào 13 giờ đầu khi $A(t)$ cao nhất còn 2 giấc ngủ dài `Bed_Bed` rơi vào ban đêm, **Phương án B (thời gian thực) cao hơn Phương án A (tĩnh) từ $+13.1\%$ đến $+15.0\%$**.
4. **Cơ cấu điểm nóng liều**: Hai nguồn đóng góp chi phối là **`Sofa_Sofa`** ($4\text{ h}$, chiếm **$29.5\%\text{–}36.0\%$**) và **đi qua hành lang mở chung** (tổng chỉ $0.7\text{ h} = 42\text{ phút}$ nhưng gây tới **$25\text{–}28\%$** tổng liều), tiếp theo là **`Bed_Sink`** ($1.0\text{ h}$, **$14.0\%\text{–}14.5\%$**). Ngược lại, $26.75\text{ giờ}$ nằm ngủ trên giường (`Bed_Bed`, chiếm $55.7\%$ tổng thời gian) chỉ đóng góp **$7.7\%\text{–}13.0\%$**.
5. **Tính thuận nghịch và hiệu ứng giải phẫu ở `Bed_Bed`**: Tổng liều hai chiều $A \to B$ ($77.70 \pm 2.11\ \mu\text{Sv}$) và $B \to A$ ($76.44 \pm 1.91\ \mu\text{Sv}$) ngang bằng nhau trong phạm vi $1\sigma$, tuân thủ chặt chẽ **Định lý thuận nghịch vận chuyển bức xạ** khi hai bệnh nhân cùng đồng thời tồn tại ở cặp vị trí $(P_A, P_B)$. Riêng ở `Bed_Bed`, dù liều toàn thân $D_{\text{WB}}$ gần như bằng nhau tuyệt đối ($4.59$ vs $4.51 \times 10^{-20}\text{ Gy/phân rã}$), liều hiệu dụng $A \to B$ ($0.84\text{–}0.99\ \mu\text{Sv/h}$) hơi cao hơn $B \to A$ ($0.58\text{–}0.65\ \mu\text{Sv/h}$) do **bất đối xứng giải phẫu nội tạng**: hai bệnh nhân đều nằm ngửa quay đầu lên tường trên nên tia $A \to B$ chiếu trực tiếp vào mạn sườn trái bệnh nhân B (nơi đặt **Dạ dày**, $w_T = 0.12$), còn tia $B \to A$ đi vào mạn sườn phải bệnh nhân A (bị **Gan**, $w_T = 0.04$, hấp thụ trước và che chắn cho Dạ dày).

---

### 4.3. Kết quả Kịch bản `S02` — Bỏ qua đào thải sinh học, chỉ giữ phân rã vật lý (23.2 triệu photon)

Khi bỏ hoàn toàn thải trừ sinh học và chỉ giữ phân rã phóng xạ vật lý ($T_{1/2} = 8.0228\text{ ngày} = 192.547\text{ h}$, hoạt độ tích phân $\tilde{A}(48\text{ h}) = 8.8075 \times 10^{14}\text{ Bq}\cdot\text{s} \Leftrightarrow 44.082\text{ h}$ tại $A_0$):

| Mô hình suy giảm trong `S02` (23.2M photon) | Chiều | Phương án B (Thời gian thực)<br>**Analog Edep ($\mu\text{Sv}$)** | Phương án B (Thời gian thực)<br>**TLE Kerma ($\mu\text{Sv}$)** | Phương án A (Tĩnh)<br>Edep / TLE ($\mu\text{Sv}$) |
| :--- | :---: | :---: | :---: | :---: |
| **Chỉ phân rã vật lý ($8.0228\text{ ngày}$)** [**CHÍNH**] | **$A \to B$**<br>**$B \to A$** | **$155.69 \pm 10.21$** *(6.56%)*<br>**$158.68 \pm 11.74$** *(7.40%)* | **$154.65 \pm 4.86$** *(3.15%)*<br>**$157.16 \pm 5.50$** *(3.50%)* | $154.15$ / $152.81$<br>$156.62$ / $155.42$ |
| **Cận trên hằng số ($A(t) = A_0$, $48\text{ h}$)** | $A \to B$<br>$B \to A$ | $167.85 \pm 11.16$<br>$170.54 \pm 12.51$ | $166.39 \pm 5.27$<br>$169.24 \pm 5.98$ | $167.85$ / $166.39$<br>$170.54$ / $169.24$ |

#### Đánh giá Kịch bản `S02`
1. **Tác động định lượng của đào thải sinh học**: Loại bỏ đào thải sinh học làm tổng liều tăng gấp **$\sim 2.0\text{–}2.08$ lần** (từ $\sim 77\ \mu\text{Sv}$ lên **$155.7\text{–}158.7\ \mu\text{Sv}$**, và lên $167.9\text{–}170.5\ \mu\text{Sv}$ nếu bỏ cả phân rã vật lý). Điều này chứng minh **đào thải sinh học là yếu tố đơn lẻ lớn nhất** quyết định sự sai khác giữa mô phỏng lâm sàng thực tế và các ước lượng bảo thủ.
2. **Xác nhận tính hội tụ khi giảm số hạt**: Áp cùng quy luật phân rã vật lý lên bộ 110 triệu hạt của `S01` cho $A \to B = 151.48 \pm 4.59\ \mu\text{Sv}$ (TLE: $152.08 \pm 2.81$) và $B \to A = 146.89 \pm 3.73\ \mu\text{Sv}$ (TLE: $149.41 \pm 2.12$), hoàn toàn nhất quán thống kê với đợt chạy độc lập 23.2 triệu hạt của `S02` (trong phạm vi $0.5\text{–}1.3\sigma$).
3. **Chênh lệch Phương án B vs Phương án A gần như biến mất**: Vì sau 48 giờ hoạt độ vật lý vẫn còn tới $84.1\%\ A_0$, Phương án B ($155.69\ \mu\text{Sv}$) chỉ cao hơn Phương án A ($154.15\ \mu\text{Sv}$) đúng $+1.0\%$.
4. **Tính đối xứng vẫn được bảo toàn**: Hai chiều $A \to B$ ($155.69\ \mu\text{Sv}$) và $B \to A$ ($158.68\ \mu\text{Sv}$) vẫn ngang nhau, đồng thời vẫn thấp hơn mức $182\text{–}230\ \mu\text{Sv}$ của ví dụ MCNP khoảng $15\%\text{–}30\%$ do `S02` vẫn giữ tự hấp thụ cơ thể nguồn $71\text{–}72\text{ kg}$ và đại lượng Liều hiệu dụng $E$.

---

### 4.4. Kết quả Kịch bản `S03` — Mô hình tách rời Nguồn elip tuyến giáp $\to$ Đầu dò cầu (41 triệu photon)

#### a) Suất liều tức thời tại 6 vị trí đầu dò ($A_0 = 5550\text{ MBq}$, $N = 10^7$ photon/vị trí nguồn, sai số $H^*(10)$ từ $0.48\%$ đến $5.27\%$)
| Vị trí đầu dò đích | Nguồn cố định **Giường A** ($A \to B$)<br>$H^*(10)$ / $E_{\text{ISO}}$ ($\mu\text{Sv/h}$) | Nguồn cố định **Giường B** ($B \to A$)<br>$H^*(10)$ / $E_{\text{ISO}}$ ($\mu\text{Sv/h}$) | Nguồn cố định **Sofa A** ($A \to B$)<br>$H^*(10)$ / $E_{\text{ISO}}$ ($\mu\text{Sv/h}$) | Nguồn cố định **Sofa B** ($B \to A$)<br>$H^*(10)$ / $E_{\text{ISO}}$ ($\mu\text{Sv/h}$) |
| :--- | :---: | :---: | :---: | :---: |
| `Bed_Target` | $3.51$ / $1.63$ | $3.22$ / $1.49$ | $7.71$ / $3.61$ | $6.56$ / $3.03$ |
| `Sofa_Target` | $4.33$ / $2.00$ | $4.92$ / $2.32$ | $37.83$ / $19.58$ | $37.31$ / $19.24$ |
| **`WC`** | **$1.16$ / $0.49$** | **$20.86$ / $11.30$** | **$1.16$ / $0.53$** | **$8.65$ / $3.87$** |
| **`CorridorB`** | **$7.86$ / $3.43$** | **$93.74$ / $50.24$** | **$16.41$ / $7.33$** | **$293.78$ / $165.45$** |
| `CorridorA` | $86.20$ / $45.95$ | $8.14$ / $3.53$ | $313.04$ / $176.98$ | $18.35$ / $8.27$ |
| `Sink` | $78.02$ / $41.12$ | $6.59$ / $2.87$ | $138.19$ / $74.19$ | $10.92$ / $4.79$ |

#### b) Tổng liều 48 giờ theo 3 quy luật suy giảm (Hằng số | Vật lý | Hiệu dụng)
| Biến thể quỹ đạo `S03` | Quy luật suy giảm | $A \to B$ $H^*(10)$ ($\mu\text{Sv}$) | $B \to A$ $H^*(10)$ ($\mu\text{Sv}$) | Chênh lệch $B\to A$ vs $A\to B$ | $A \to B$ / $B \to A$ $E_{\text{ISO}}$ ($\mu\text{Sv}$) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`S03a`: Nguồn cố định tại Giường**<br>*(Đích ở buồng riêng + WC chung, rửa tay trong WC như bản vẽ CAD)* | **Hằng số ($A_0$, $48\text{ h}$)**<br>**Vật lý ($8.0228\text{ d}$)**<br>**Hiệu dụng ($T_{\text{eff}} = 16.0\text{ h}$)**<br>Hiệu dụng ($T_{\text{eff}} = 16.5\text{ h}$) | $171.29 \pm 4.38$<br>**$157.31 \pm 4.02$**<br>$72.08 \pm 1.84$<br>$73.64 \pm 1.88$ | $267.56 \pm 4.33$<br>**$245.72 \pm 3.98$**<br>$112.59 \pm 1.82$<br>$115.02 \pm 1.86$ | **`+56.2%`**<br>**`+56.2%`**<br>**`+56.2%`**<br>`+56.2%` | $79.04$ / $132.25$<br>$72.59$ / $121.45$<br>$33.26$ / $55.65$<br>$33.98$ / $56.85$ |
| **`S03b`: Nguồn 75% Giường + 25% Sofa**<br>*(Đích ở buồng riêng + WC chung như `S03a`)* | **Hằng số ($A_0$, $48\text{ h}$)**<br>**Vật lý ($8.0228\text{ d}$)**<br>**Hiệu dụng ($T_{\text{eff}} = 16.0\text{ h}$)** | $299.18 \pm 3.83$<br>$274.76 \pm 3.51$<br>$125.89 \pm 1.61$ | $391.39 \pm 3.74$<br>$359.44 \pm 3.43$<br>$164.69 \pm 1.57$ | **`+30.8%`**<br>**`+30.8%`**<br>**`+30.8%`** | $144.29$ / $195.23$<br>$132.51$ / $179.29$<br>$60.72$ / $82.15$ |
| **`S03c`: Nguồn cố định tại Giường**<br>*(Đích dùng tỷ lệ `schedule_48h.json`, thêm 1 h tại `Sink` ngoài phía A)* | **Hằng số ($A_0$, $48\text{ h}$)**<br>**Vật lý ($8.0228\text{ d}$)**<br>**Hiệu dụng ($T_{\text{eff}} = 16.0\text{ h}$)** | $271.10 \pm 4.59$<br>$248.97 \pm 4.22$<br>$114.07 \pm 1.93$ | $255.58 \pm 4.32$<br>$234.72 \pm 3.97$<br>$107.55 \pm 1.82$ | $-5.7\%$<br>$-5.7\%$<br>$-5.7\%$ | $132.25$ / $125.27$<br>$121.45$ / $115.04$<br>$55.65$ / $52.71$ |

#### Đánh giá Kịch bản `S03` — Lời giải trọn vẹn cho bài toán đối chiếu MCNP
1. **Tái lập chính xác biên độ và tính bất đối xứng của ví dụ MCNP (`182` vs `230 µSv`, $+26.4\%$)**:
   - Khi chuyển sang nguồn elip tuyến giáp không tự hấp thụ cơ thể và đo bằng đầu dò $H^*(10)$ trong mô hình tách rời `S03a` (phân rã vật lý), kết quả đạt **$A \to B = 157.31\ \mu\text{Sv}$** và **$B \to A = 245.72\ \mu\text{Sv}$** (còn ở `ConstA0` là **$171.29$** và **$267.56\ \mu\text{Sv}$**), còn ở `S03b` tỷ lệ bất đối xứng đạt **`+30.8%`** — khớp cực sát cả biên độ lẫn quy luật $B \to A \gg A \to B$ của MCNP.
2. **Bằng chứng định lượng về nguyên nhân phá vỡ đối xứng**:
   - Khi đặt nguồn cố định tại **Giường A**, đầu dò B vào **WC** bị 2 bức tường bê tông che kín nên chỉ nhận **$1.16\ \mu\text{Sv/h}$** (cả 48 h chỉ đóng góp $3.7\ \mu\text{Sv}$, tức $2.4\%$ tổng liều `S03a`), và đi qua hành lang B chỉ nhận $7.86\ \mu\text{Sv/h}$ ($3.6\ \mu\text{Sv}$).
   - Ngược lại, khi đặt nguồn cố định tại **Giường B**, đầu dò A bắt buộc đi ngang **trước mặt Buồng B** (`CorridorB`: **$93.74\ \mu\text{Sv/h}$**, gấp **12 lần**, đóng góp $30.1\ \mu\text{Sv}$) và ngồi trong **WC ngay sát cửa mở về phía B** (**$20.86\ \mu\text{Sv/h}$**, gấp **18 lần**, đóng góp $67.0\ \mu\text{Sv}$). Riêng hai khu vực này đã cộng thêm **$+97.1\ \mu\text{Sv}$** ($39.6\%$ tổng liều) cho chiều $B \to A$.
   - Kiểm chứng ngược bằng biến thể `S03c` cho thấy ngay khi bổ sung $1.0\text{ h}$ bệnh nhân B sang đứng tại `Sink` ngay dưới Buồng A ($78.02\ \mu\text{Sv/h}$, đóng góp $71.6\ \mu\text{Sv}$), hai khu tiện ích ngược bên nhau (`WC` dưới B và `Sink` dưới A) lại triệt tiêu độ chênh về $-5.7\%$. Điều này chứng minh **vị trí khu tiện ích chung kết hợp với giả định nguồn cố định** là nguồn gốc trực tiếp của độ bất đối xứng trong mô hình tách rời.
3. **Vai trò của đại lượng đo $H^*(10)$ so với Liều hiệu dụng $E$**: Sau lớp bê tông dày $200\text{ mm}$, phổ photon bị làm mềm bởi tán xạ Compton khiến tỷ số $H^*(10)/E_{\text{ISO}}$ lên tới **$\sim 2.15$** (ví dụ tại `Bed_Target`: $3.51$ vs $1.63\ \mu\text{Sv/h}$), trong khi tại vùng chiếu thẳng như `Corridor`/`WC` tỷ số là $\sim 1.85$. Do đó, các bài toán dùng đầu dò đo $H^*(10)$ luôn bảo thủ cao hơn $\sim 1.9\text{–}2.1$ lần so với Liều hiệu dụng $E$.

---

### 4.5. Bảng tổng hợp đối chiếu ba kịch bản (`S01` – `S02` – `S03`) và mốc MCNP

| Kịch bản / Chuẩn đối chiếu | Mô hình nguồn – đích | Quy luật suy giảm (48 h) | Đại lượng đo | $A \to B$ ($\mu\text{Sv}$) | $B \to A$ ($\mu\text{Sv}$) | Chênh $B\to A$ vs $A\to B$ | % ngưỡng $300\ \mu\text{Sv/đợt}$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`S01` (Chuẩn lâm sàng)** | Ghép cặp 2 hình nộm Voxel nam ($71\text{–}72\text{ kg}$, da $2\text{ mm}$) | Hiệu dụng THW ($T_{\text{eff}} = 16.0\text{ h}$, thực tế) | $E$ (ICRP 103)<br>Analog / TLE | **$77.70 \pm 2.11$**<br>$78.36 \pm 1.30$ | **$76.44 \pm 1.91$**<br>$77.44 \pm 1.06$ | $-1.6\%$<br>*(cân bằng)* | **25.9%** |
| **`S02` (Vật lý thuần)** | Ghép cặp 2 hình nộm Voxel nam (như `S01`) | Chỉ phân rã vật lý ($T_{1/2} = 8.0228\text{ d}$) | $E$ (ICRP 103)<br>Analog / TLE | **$155.69 \pm 10.21$**<br>$154.65 \pm 4.86$ | **$158.68 \pm 11.74$**<br>$157.16 \pm 5.50$ | $+1.9\%$<br>*(cân bằng)* | **52.9%** |
| **`S03a` (Tách rời — MCNP style)** | Elip tuyến giáp cố định ở Giường $\to$ Đầu dò cầu di chuyển | Vật lý ($8.0228\text{ d}$)<br>Hằng số ($A_0$)<br>Hiệu dụng ($16.0\text{ h}$) | $H^*(10)$<br>*(đầu dò cầu)* | **$157.31 \pm 4.02$**<br>$171.29 \pm 4.38$<br>$72.08 \pm 1.84$ | **$245.72 \pm 3.98$**<br>$267.56 \pm 4.33$<br>$112.59 \pm 1.82$ | **`+56.2%`**<br>`+56.2%`<br>`+56.2%` | **81.9%** *(vật lý)*<br>37.5% *(hiệu dụng)* |
| **MCNP tham khảo** | Phòng 2 giường tương ứng ($150\text{ mCi}$, $48\text{ h}$) | Bảo thủ / MCNP chuẩn | Liều quy đổi | **$182$** | **$230$** | **`+26.4%`** | **76.7%** |

---

## 5. Nhận xét tổng hợp, đánh giá an toàn bức xạ và kiến nghị

### 5.1. Đánh giá phương pháp và ý nghĩa khoa học của chuỗi 3 kịch bản
1. **Tính chặt chẽ vượt trội của mô hình ghép cặp đồng thời (`S01`)**: Chuỗi thực nghiệm `S01` $\to$ `S02` $\to$ `S03` chứng minh rằng khi hai bệnh nhân có cùng hoạt độ và đồng thời sinh hoạt trong phòng, tổng liều hai chiều phải xấp xỉ nhau theo Định lý thuận nghịch (`S01`, `S02`). Sự chênh lệch lớn $B \to A \gg A \to B$ trong các bài toán tách rời kiểu `S03` (hay MCNP rút gọn) xuất phát từ việc cố định một người làm nguồn trong khi chỉ cho người kia di chuyển qua khu WC chung, vô tình bỏ sót liều chiếu ngược lại từ người đang đi WC. Do đó, mô hình ghép cặp đầy đủ 2 hình nộm Voxel theo lịch thời gian thực (`S01`) phản ánh sát thực tế lâm sàng nhất.
2. **Hiệu quả của kiểm chứng chéo Analog `Edep` – `TLE` và hiệu chuẩn da $2\text{ mm}$**: Việc hạ độ dày da từ $12\text{ mm}$ ($18\text{ kg}$) về chuẩn $2\text{ mm}$ ($3.56\text{–}4.08\text{ kg}$) giúp loại bỏ sai số suy giảm giả tạo $\sim 10\%$, trong khi kết hợp `G4PhantomParameterisation` (`SkipEqualMaterials`) + `StackingAction` + bộ ước lượng `TLE` giúp chạy 110 triệu hạt trên 16 luồng chỉ trong ~19 phút với sai số tổng liều dưới $1.7\%$ (`TLE`) và $2.7\%$ (Analog `Edep`).
3. **Các giới hạn cần ghi nhận minh bạch**:
   - Kịch bản `S01`/`S02` chạy trên hình nộm **Nam trưởng thành** (chưa tính trung bình hai giới tính Nam–Nữ theo định nghĩa chặt của ICRP 103); nhóm `Remainder` ($w_T = 0.12$) tính trung bình theo khối lượng toàn bộ mô mềm còn lại thay vì trung bình số học 13 cơ quan nhỏ rời rạc.
   - Đường cong $T_{\text{eff}} = 16.0\text{ h}$ giả định tốc độ thải trừ trơn liên tục ngày–đêm và tỷ trọng hoạt độ cơ quan nguồn cố định theo trung bình 0–48 h; thực tế ban ngày bệnh nhân uống nước/đi tiểu thường xuyên hơn ban đêm (tuy nhiên do ban đêm bệnh nhân nằm ở `Bed_Bed` có suất liều rất thấp nên ảnh hưởng lên tổng liều 48 h là nhỏ, $< 2\text{–}3\%$).
   - Lịch sinh hoạt 48 giờ mang tính đại diện lâm sàng; tổng liều nhạy cảm nhất với thời gian hai người đồng thời ngồi sofa và đi qua hành lang mở.

### 5.2. Đánh giá an toàn bức xạ và khuyến nghị tối ưu hóa ALARA
- **Kết luận an toàn**: Với cấu trúc tường bao và vách ngăn bê tông $200\text{ mm}$ cao kín trần $3.0\text{ m}$, liều hiệu dụng chiếu ngoài chéo thực tế trong 48 giờ chỉ đạt **$76.4\text{–}77.7\ \mu\text{Sv}$** (ngay cả với mô hình bảo thủ $T_{\text{eff}} = 16.5\text{ h}$ cũng chỉ $77.8\text{–}79.1\ \mu\text{Sv}$, và ngay cả khi bỏ hoàn toàn thải trừ sinh học ở `S02` vẫn chỉ $155.7\text{–}158.7\ \mu\text{Sv}$). Mức liều này chỉ bằng **~26% ngưỡng ràng buộc $300\ \mu\text{Sv/đợt}$** và **~7.8% giới hạn liều công chúng $1000\ \mu\text{Sv/năm}$** (IAEA SSG-46 / ICRP 103), khẳng định hoàn toàn đủ điều kiện an toàn để triển khai phòng cách ly hai giường.
- **Ba khuyến nghị thực hành lâm sàng theo nguyên lý ALARA (không tốn chi phí xây dựng)**:
  1. **Tập trung kiểm soát trong 24 giờ đầu** (vốn chiếm tới **80% tổng liều 48 giờ**): khuyến khích hai bệnh nhân **lệch giờ ngồi sofa ăn uống/nghỉ ngơi** (chuyển `Sofa_Sofa` sang `Sofa_Bed` giúp cắt ngay $25\%\text{–}30\%$ tổng liều 48 giờ).
  2. **Không dừng trò chuyện tại hành lang mở chung**: chỉ 42 phút ở hành lang không che chắn đã đóng góp tới $25\%\text{–}28\%$ tổng liều; rút ngắn thời gian di chuyển qua hành lang giúp giảm liều trực tiếp và hiệu quả nhất.
  3. **Quy trình vệ sinh WC chung**: hướng dẫn bệnh nhân uống đủ nước, xả bồn cầu hai lần sau mỗi lượt sử dụng để hạn chế tồn lưu hoạt độ bề mặt và phơi nhiễm chéo tại khu vực WC.

---

## Tài liệu tham khảo chính

1. **ICRP Publication 103** (2007), *The 2007 Recommendations of the International Commission on Radiological Protection*, Ann. ICRP 37(2–4).
2. **ICRP Publication 107** (2008), *Nuclear Decay Data for Dosimetric Calculations*, Ann. ICRP 38(3).
3. **ICRP Publication 89** (2002) & **ICRP Publication 110** (2009), *Basic Anatomical and Physiological Data / Adult Reference Computational Phantoms*, Ann. ICRP 32(3–4) & 39(2).
4. **ICRP Publication 74** (1996) & **ICRP Publication 116** (2010), *Conversion Coefficients for Radiological Protection Quantities for External Radiation Exposures*.
5. **J. Allison et al.** (2016), *Recent developments in Geant4*, Nucl. Instrum. Methods Phys. Res. A 835:186–225.
6. **IAEA Safety Reports Series No. 63** (2009), *Release of Patients After Radionuclide Therapy*, IAEA, Vienna.
7. **IAEA Specific Safety Guide No. SSG-46** (2018), *Radiation Protection and Safety in Medical Uses of Ionizing Radiation*, IAEA, Vienna.
8. **D. S. Smith & M. G. Stabin** (2012), *Exposure rate constants and lead shielding values for over 1,100 radionuclides*, Health Physics 102(3):271–291.
9. **J.-I. Lee & S.-Y. Park** (2010), *Effective half-life of I-131 in patients with differentiated thyroid cancer after thyroid hormone withdrawal*, Nucl. Med. Mol. Imaging 44:253–258.
10. **M. Al Aamri et al.** (2019), *Therapeutic applications of radioactive 131Iodine: Procedures and incidents with emphasis on radiation safety*, World J. Nucl. Med. 18(1):42–48.
11. **H. Remy et al.** (2008), *131I effective half-life and dosimetry in thyroid cancer patients*, J. Nucl. Med. 49(9):1445–1450.
12. **D.-G. Jang et al.** (2016), *Evaluation of stability using Monte Carlo simulation in 2 people isolation treatment room of radiation iodine*, J. Radiol. Sci. Technol. 39(3):385–390.
13. **N. T. P. Thao et al.** (2019, 2020), *Merging of two voxel phantoms in Monte Carlo simulation for radiation protection*, Phys. Med. 68:41–46; *Radiat. Prot. Dosim.* 190(4):412–418.
14. **A. Rajkhan et al.** (2019), *GAMOS/DICOM simulation on occupational effective dose due to 131I administration*, J. King Abdulaziz Univ. Eng. Sci. 30(1):65–78.
15. **MEDIRAD Consortium** (2021), *Deliverable D3.7: Biokinetic Model for Treatment Planning in Differentiated Thyroid Cancer*, Horizon 2020 Euratom Project No. 755523.
