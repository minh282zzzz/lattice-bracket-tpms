# Khảo sát Giới hạn Chiều dày Vỏ Tối thiểu ($t_{\text{skin,min}}$) — Giá đỡ Ổ bi Hàng không Ti-6Al-4V Vỏ đặc + Lõi Diamond TPMS (`C11`)

> **Trạng thái tài liệu:** **Khảo sát giới hạn độc lập (`EXPLORATORY_LIMIT_STUDY_NOT_IN_DACN_V33`)**. Toàn bộ mô phỏng, số liệu và kết luận trong tài liệu này tách biệt hoàn toàn khỏi báo cáo chính **DACN v3.3** và hồ sơ chuẩn **C10** (`t_skin = 2.00 mm`, `VERIFIED_FINAL`).

---

## Tóm tắt kết quả chính

1. **Giới hạn chiều dày vỏ thuần (Giai đoạn 1 — giữ nguyên lõi C10 Diamond $L=12\text{ mm}$, phân bậc $C^1$ $27\% \to 36\%$):**
   - Với **vùng lắp ghép giữ nguyên $2.0\text{ mm}$** (quanh 4 lỗ bu-lông $R2.60/R4.75$ và vòng cổ ổ bi $R8.0$) và chỉ làm mỏng phần thân/tay đòn, chiều dày vỏ tối thiểu đạt tiêu chí $\mathrm{SF}_{\text{structure}} = \min(\mathrm{SF}_{\text{skin}}, \mathrm{SF}_{\text{lattice,sub}}) \ge 1.50$ là **$t_{\text{skin,min}} = 1.50\text{ mm}$** (`c11_t150_h36`):
     - Khối lượng: **$0.2537\text{ kg}$** (**$-44.8\%$** so với khối đặc $0.4599\text{ kg}$; nhẹ hơn **$29.9\text{ g}$** hay **$-10.5\%$** so với C10 `0.2836 kg`).
     - Độ cứng vòng ổ bi: **$6{,}384\text{ N/mm}$** ($-11.6\%$ so với C10 `7,222 N/mm`).
     - Hệ số an toàn tĩnh: $\mathrm{SF}_{\text{skin}} = \mathbf{1.595}$ ($553.3\text{ MPa}$); mô hình con mối nối trơn ($R_{\text{fil}} = 1.0\text{ mm}$, $h = 0.05\text{ mm}$) đạt $\mathrm{SF}_{\text{sub}} = \mathbf{1.520}$ ($580.8\text{ MPa}$, $\mathrm{SF}_{\text{ext}} = 1.5003$, biên dự trữ mỏng hơn C10 nhiều).
   - Tại **$t_{\text{skin}} = 1.40\text{ mm}$** (`c11_t140_h36`): lớp vỏ đứng đúng mép ngưỡng chảy ($\mathrm{SF}_{\text{skin}} = \mathbf{1.5005}$, $588.17\text{ MPa}$), nhưng lõi toàn cục rớt xuống $\mathrm{SF}_{\text{lat,glob}} = 1.429$ ($617.5\text{ MPa}$) và ngoại suy mối nối trơn chỉ đạt $\mathrm{SF}_{\text{ext}} = \mathbf{1.444} < 1.50$ $\implies$ **loại**.
   - Tại **$t_{\text{skin}} = 1.20\text{ mm}$** (`c11_t120_h36`): bản thân vỏ thất bại rõ rệt ($\mathrm{SF}_{\text{skin}} = \mathbf{1.358}$, $649.8\text{ MPa}$, có $12$ phần tử vượt ngưỡng $588.35\text{ MPa}$).

2. **Kết hợp tăng mật độ lõi vùng nóng (Giai đoạn 2 — tối ưu ghép $t_{\text{skin}}$ & $\rho_{\text{hot}}$):**
   - Thử tăng $\rho_{\text{hot}}$ từ $36\%$ lên $45\%$ tại $t_{\text{skin}} = 1.40\text{ mm}$ (`c11_t140_h45`): dù trên lưới toàn cục thô trông có vẻ đạt ($0.2517\text{ kg}$, $\mathrm{SF}_{\text{skin}} = 1.587$, $\mathrm{SF}_{\text{lat,glob}} = 1.605$), khi soi bằng **mô hình con mối nối trơn $R_{\text{fil}} = 1.0\text{ mm}$** phát hiện hiệu ứng kẹp hình học (*geometric pocket pinch*) tại hốc sườn $(113.4, -5.0, 67.2)\text{ mm}$ khiến ứng suất phân kỳ lên **$1{,}170.2\text{ MPa}$ ($\mathrm{SF} = \mathbf{0.754}$, $113$ phần tử $> 588\text{ MPa}$)** $\implies$ **loại hoàn toàn**.
   - **Phương án ghép đạt chuẩn tốt nhất (`c11_t150_h40` — $t_{\text{skin}} = 1.50\text{ mm}$, $\rho_{\text{hot}} = 40\%$):** chỉ tăng thêm **$+1.8\text{ g}$** ($0.2537 \to \mathbf{0.2555\text{ kg}}$, giảm **$-44.4\%$** so với khối đặc, nhẹ hơn C10 **$-28.1\text{ g}$**), nâng độ cứng lên **$6{,}525\text{ N/mm}$**, đưa $\mathrm{SF}_{\text{skin}}$ lên **$1.633$** và mối nối trơn hội tụ xuất sắc ($\mathrm{GCI}_{\text{fine}} = \mathbf{0.94\%}$, $p = 3.63$, bước cuối $+1.83\%$) về **$532.7\text{ MPa}$ ($\mathrm{SF}_{\text{sub}} = \mathbf{1.657}$, $\mathrm{SF}_{\text{ext}} = \mathbf{1.644}$)** — **độ an toàn tĩnh gần tương đương C10** (`1.652`).

3. **Mất ổn định (Buckling) & Mỏi (Goodman):**
   - Mất ổn định đàn hồi không khống chế cả ở $t_{\text{skin}} = 1.50\text{ mm}$: tải thuận không có mode dương trong dải thấp (5 trị riêng đầu đều âm, $-14.23$ đến $-27.83$); tải đảo cho $\lambda_1 = \mathbf{14.23}$ (`h36`) và $\mathbf{14.29}$ (`h40`), cao hơn ngưỡng $1.50$ gần $9.5$ lần.
   - Đánh giá mỏi Goodman ($10^7$ chu kỳ, $R = 0$) trên đỉnh ứng suất vỏ tiếp tục **giảm** khi làm mỏng vỏ: từ $n = 0.512 / 0.651$ ở C10 (`2.00 mm`) xuống $0.463 / 0.589$ (`t150_h36`) và $0.475 / 0.603$ (`t150_h40`), nên thiết kế vỏ mỏng chỉ đạt chuẩn cho **tải tĩnh giới hạn**.

---

## 1. Mục tiêu, Chuẩn thiết kế & Phương pháp tạo vỏ mỏng

### 1.1 Câu hỏi kỹ thuật & Điều kiện giữ cố định (theo C10)
Khảo sát nhằm trả lời hai câu hỏi:
1. Nếu giữ nguyên lõi Diamond phân bậc $C^1$ của C10 ($L = 12\text{ mm}$, $\rho = 27\% \to 36\%$ trong hộp vùng nóng $B = [100, 121] \times [22, 75]\text{ mm}$), chiều dày vỏ tối thiểu $t_{\text{skin,min}}$ để $\mathrm{SF}_{\text{structure}} \ge 1.50$ ($\sigma_{\mathrm{vM}} \le 588.352\text{ MPa}$) là bao nhiêu?
2. Tăng cục bộ mật độ lõi vùng nóng ($\rho_{\text{hot}} = 40\text{–}45\%$) có giúp hạ $t_{\text{skin}}$ sâu hơn và giảm tổng khối lượng thêm nữa mà vẫn qua được kiểm định mối nối trơn hay không?

Các thông số giữ nguyên tuyệt đối theo C10:
- **Vật liệu (Ti-6Al-4V LPBF):** $E_s = 113{,}763\text{ MPa}$, $\nu = 0.35$, $\rho_s = 4{,}430\text{ kg/m}^3$, $\sigma_y = 882.528\text{ MPa}$.
- **Tải & Liên kết:** $\mathbf{F} = (+4{,}000, 0, -4{,}000)\text{ N}$ (hợp lực $5{,}656.9\text{ N}$, `TRVEC` trên `RING_SURF`); ngàm `ENCASTRE` hai mặt bậc bốn lỗ bu-lông (`R2.60 + R4.75`).
- **Quy ước trích ứng suất:** Cực đại tại điểm tích phân Gauss (**IP max**), tuyệt đối không dùng giá trị ngoại suy nút `(Avg: 75%)`. $\mathrm{SF}_{\text{structure,static}} = \min(\mathrm{SF}_{\text{skin}}, \mathrm{SF}_{\text{lattice,sub}})$.

### 1.2 Giữ cố định 2.0 mm tại các bề mặt lắp ghép & Tái chia lưới $S3 \to C3D10$
- **Bảo toàn bề mặt lắp ghép (`boss freeze`):** Bề mặt ngoài (`SKIN_OUTER`), mặt đặt tải `RING_SURF` và tập nút ngàm `BOLT_NODES` giữ nguyên 100%. Mặt trong `SKIN_INNER` được đẩy ra ngoài theo pháp tuyến trơn QEM nhân với mặt nạ cosin $C^1$:
  - Giữ nguyên chiều dày **$2.0\text{ mm}$** quanh 4 lỗ bu-lông ($r_{\text{bolt}} \le 7.25\text{ mm}, z \le 22\text{ mm}$, chuyển tiếp mượt đến $9.25\text{ mm} / 24\text{ mm}$) và quanh vòng cổ ổ bi ($r_{\text{ring}} \le 10.50\text{ mm}$ tâm $(111, z=14)$, chuyển tiếp mượt đến $13.00\text{ mm}$).
- **Kỹ thuật tạo lưới không phần tử méo:** Vì nén thẳng lưới `C3D10` gốc làm các tứ diện vát gần mặt phân vùng $y = 3.5\text{ mm}$ bị lật góc khi $t_{\text{skin}} \le 1.65\text{ mm}$, quy trình sử dụng vỏ biên kín nửa đối xứng `S3` (`SKIN_OUTER_H` cố định + `SKIN_INNER_H` dịch trơn + nắp đối xứng $y = 0$), tái chia lưới khối `C3D10` trong Abaqus/CAE, khôi phục độ cong nút trung điểm bề mặt ngoài (kiểm tra bảo toàn $\det J_{18} > 10^{-5}$), rồi phản xạ đối xứng qua $y = 0$.

| Mốc $t_{\text{skin}}$ (mm) | Phần tử vỏ `C3D10` | Jacobian $\le 0$ (18 điểm/PT) | Bề dày vùng làm mỏng `p5 / p50 / p95` (mm) | Bề dày boss cố định `p5 / p50 / p95` (mm) | $V_{\text{skin}}$ ($\text{cm}^3$) | $V_{\text{cavity}}$ ($\text{cm}^3$) | Tổng bao ngoài ($\text{cm}^3$) |
|---:|---:|---:|---|---|---:|---:|---:|
| `2.00` (C10 gốc) | `325,816` | `0 / 5,864,688` | `2.000 / 2.030 / 2.183` | `2.000 / 2.030 / 2.183` | `47.55` | `56.19` | `103.73` |
| `1.80` | `291,698` | `0 / 5,250,564` | `1.800 / 1.844 / 2.004` | `2.000 / 2.015 / 2.079` | `43.90` | `59.81` | `103.71` |
| `1.65` | `270,996` | `0 / 4,877,928` | `1.650 / 1.697 / 1.870` | `2.000 / 2.015 / 2.079` | `41.11` | `62.59` | `103.71` |
| `1.50` | `251,544` | `0 / 4,527,792` | `1.500 / 1.552 / 1.740` | `2.000 / 2.015 / 2.079` | `38.30` | `65.41` | `103.71` |
| `1.40` (chia đôi) | `242,518` | `0 / 4,365,324` | `1.400 / 1.456 / 1.657` | `2.000 / 2.015 / 2.079` | `36.40` | `67.31` | `103.71` |
| `1.20` | `224,054` | `0 / 4,032,972` | `1.200 / 1.265 / 1.493` | `2.000 / 2.015 / 2.079` | `32.55` | `71.16` | `103.71` |

*Kiểm chứng hình học:* Mọi lưới đều có **0 Jacobian không dương**; thể tích bao ngoài bảo toàn chính xác $103.71\text{ cm}^3$ (sai lệch $< 0.11\%$ so với C10); tỷ lệ giữ voxel vòng cổ ổ bi (Method 1) đạt $99.72\%\text{–}99.84\%$; sai số thể tích khoang raster $h = 0.45\text{ mm}$ đạt $0.14\%\text{–}0.90\%$.

---

## 2. Kiểm chứng bộ giải (`RUN_CHECKLIST.md` Mục B)

Toàn bộ 8 lần chạy toàn cục C11 (`DOF = 2.39–2.47 M <= 3.0 M`) và C10 gốc đều hoàn tất bình thường (`COMPLETED`, `0` lỗi bộ giải):

| Job | Tổng DOF | Sai số lực $e_F$ | Sai số mô-men $e_M$ | Phản lực ngoài ngàm (N) | `ALLWK` = `ALLSE` (mJ) | Nút chưa tie | Tỷ lệ năng lượng vỏ `ELSE` (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `c10_graded_L12_b27` | `~2.36 M` | `3.24e-9` | `2.00e-9` | `0.0` | `2,180.82 = 2,180.82` | `10` | `77.34%` |
| `c11_t180_h36` | `2,469,297` | `8.02e-9` | `1.96e-7` | `0.0` | `2,277.39 = 2,277.39` | `11` | `75.87%` |
| `c11_t165_h36` | `2,434,062` | `3.72e-9` | `1.98e-7` | `0.0` | `2,365.00 = 2,365.00` | `10` | `74.96%` |
| `c11_t150_h36` | `2,397,813` | `2.09e-9` | `2.01e-7` | `0.0` | `2,466.87 = 2,466.87` | `32` | `73.90%` |
| `c11_t140_h36` | `2,389,662` | `6.65e-9` | `2.04e-7` | `0.0` | `2,546.26 = 2,546.26` | `19` | `72.94%` |
| `c11_t120_h36` | `2,387,643` | `5.26e-9` | `2.01e-7` | `0.0` | `2,728.04 = 2,728.04` | `10` | `71.14%` |
| `c11_t150_h40` | `2,411,031` | `1.49e-9` | `2.01e-7` | `0.0` | `2,413.50 = 2,413.50` | `34` | `73.72%` |
| `c11_t150_h45` | `2,427,456` | `5.94e-9` | `2.02e-7` | `0.0` | `2,350.62 = 2,350.62` | `34` | `73.39%` |
| `c11_t140_h45` | `2,420,412` | `2.41e-9` | `1.99e-7` | `0.0` | `2,420.88 = 2,420.88` | `20` | `72.27%` |

---

## 3. Kết quả Giai đoạn 1 (Quét 1 biến $t_{\text{skin}}$) & Giai đoạn 2 (Cứu điểm nóng)

### 3.1 Bảng tổng hợp mô hình toàn cục

| Phương án | Giai đoạn | $t_{\text{skin}}$ (mm) | $\rho_{\text{hot}}$ | KL vỏ (kg) | KL lõi (kg) | Tổng KL (kg) | $\Delta m$ vs đặc | Độ cứng $k$ (N/mm) | Vỏ max IP (MPa) | $\mathrm{SF}_{\text{skin}}$ | Lõi glob IP (MPa) | Lõi `p99.9` (MPa) | $\mathrm{SF}_{\text{lat,glob}}$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `C10 (gốc)` | Chuẩn | `2.00` | `0.36` | `0.2110` | `0.0726` | `0.2836` | `-38.3%` | `7,222` | `500.9` | `1.762` | `506.2` | `359.1` | `1.744` |
| `c11_t180_h36` | GD1 | `1.80` | `0.36` | `0.1942` | `0.0776` | `0.2718` | `-40.9%` | `6,907` | `515.0` | `1.714` | `517.0` | `368.3` | `1.707` |
| `c11_t165_h36` | GD1 | `1.65` | `0.36` | `0.1819` | `0.0812` | `0.2630` | `-42.8%` | `6,651` | `526.9` | `1.675` | `570.6` | `372.4` | `1.547` |
| `c11_t150_h36` | GD1 | `1.50` | `0.36` | `0.1694` | `0.0843` | `0.2537` | `-44.8%` | `6,384` | `553.3` | `1.595` | `526.0` | `381.5` | `1.678` |
| `c11_t140_h36` | GD1* | `1.40` | `0.36` | `0.1609` | `0.0865` | `0.2474` | `-46.2%` | `6,177` | `588.2` | `1.501` | `617.5` | `394.9` | `1.429` |
| `c11_t120_h36` | GD1 | `1.20` | `0.36` | `0.1439` | `0.0919` | `0.2358` | `-48.7%` | `5,770` | `649.8` | `1.358`❌ | `566.1` | `417.0` | `1.559` |
| `c11_t150_h40` | GD2 | `1.50` | `0.40` | `0.1694` | `0.0861` | **`0.2555`** | **`-44.5%`** | `6,525` | `540.4` | **`1.633`** | `475.3` | `362.7` | **`1.857`** |
| `c11_t150_h45` | GD2 | `1.50` | `0.45` | `0.1694` | `0.0885` | `0.2578` | `-43.9%` | `6,700` | `535.2` | `1.649` | `480.1` | `348.7` | `1.838` |
| `c11_t140_h45` | GD2 | `1.40` | `0.45` | `0.1609` | `0.0908` | `0.2517` | `-45.3%` | `6,497` | `556.1` | `1.587` | `550.0` | `371.9` | `1.605` |

### 3.2 Cơ chế vật lý quan sát được
- **Chuyển dịch điểm nóng trên vỏ:** Ở $t_{\text{skin}} = 2.00, 1.80, 1.65\text{ mm}$ (và các phương án GD2 `t150_h40/h45`), đỉnh ứng suất của `SKIN-1` nằm cố định ở góc lượn ngoài chân tay đòn $(103.5, \pm 5.3, 26.1)\text{ mm}$. Từ **$t_{\text{skin}} \le 1.50\text{ mm}$**, thành đứng của tay đòn mảnh đi làm độ cứng uốn bản giảm nhanh ($\propto t^3$), đẩy đỉnh ứng suất vỏ **nhảy lên bản đứng tay đòn** tại $(103.7, \pm 1.1\text{–}5.3, 60.6\text{–}60.8)\text{ mm}$: $553.3\text{ MPa}$ ở `1.50 mm` $\to 588.2\text{ MPa}$ ở `1.40 mm` $\to 649.8\text{ MPa}$ ở `1.20 mm` ($12$ phần tử vượt $588.35\text{ MPa}$). Không có bất kỳ đỉnh ứng suất nào nhảy sang biên vùng chuyển tiếp boss cố định hay mép ngàm bu-lông.
- **Lưới voxel toàn cục $h = 0.45\text{ mm}$ chỉ dùng để xếp hạng, không dùng để chốt biên:** Giá trị đỉnh thô toàn cục của `LATTICE-1` dao động theo cách cắt lưới voxel khi biên `SKIN_INNER` dịch ($517.0 \to 570.6 \to 526.0 \to 617.5 \to 566.1\text{ MPa}$), trong khi phân vị `p99.9` của lõi tăng đơn điệu rất mượt ($359.1 \to 368.3 \to 372.4 \to 381.5 \to 394.9 \to 417.0\text{ MPa}$). Vì vậy bắt buộc phải kiểm chứng bằng mô hình con mối nối trơn ở Mục 4.

![Tổng quan đánh đổi khối lượng, độ cứng, hệ số an toàn và mỏi theo chiều dày vỏ](figures/fig_skin_limit_overview.png)

![So sánh trường ứng suất von Mises mặt cắt y > 0 khóa thang 0-588.35 MPa](figures/fig_skin_limit_contours.png)

---

## 4. Kiểm chứng Mô hình con Mối nối Trơn ($R_{\text{fil}} = 1.0\text{ mm}$) & GCI 3 Lưới

Mỗi phương án tới hạn được kiểm tra bằng mô hình con bám biên trơn `C3D8` (bán kính bo tấm–vỏ $R_{\text{fil}} = 1.0\text{ mm}$, $3$ cỡ lưới $h = 0.10 \to 0.07 \to 0.05\text{ mm}$, đánh giá trên miền lõi bên trong `INTERIOR` cách mọi mặt cắt hộp $\ge 1.5\text{ mm}$).

> *Lưu ý phương pháp luận:* Khi chạy hộp $\pm 2.2\text{ mm}$ đặt tâm theo đỉnh thô `h = 0.45` (`[104.18, 2.03, 64.13]`), đỉnh trơn của `t150_h36` dịch ra sát mép `INTERIOR` (chỉ cách $0.023\text{ mm}$). Toàn bộ các bộ **Set A–E (`rc`, `p2`)** được mở rộng lên $\pm 2.35\text{ mm}$ và chuẩn tâm trực tiếp về đỉnh giao nối thực tại `[104.23, 1.25, 63.40]` (khoảng cách tối thiểu tới biên `INTERIOR` ở $h=0.05$ đều $\ge 0.47\text{ mm}$, không bị cắt mép).

| Bộ mô hình con | Vị trí kiểm tra (mm) | $h=0.10$ (MPa) | $h=0.07$ (MPa) | $h=0.05$ (MPa) | $\mathrm{SF}_{0.05}$ | `vol_avg` $R0.15$ ($0.07\to 0.05$) | Bước cuối $\Delta_{21}$ | GCI Roache/Celik ($\sigma_{\text{ext}}$ / $\mathrm{SF}_{\text{ext}}$ / $\mathrm{GCI}_{21}$) | Đánh giá |
|---|---|---|---|---:|---:|---|---:|---|---|
| `C10 (2.00, 36%)` | `[104.7, 1.9, 63.8]` | `483.9` | `514.3` | **`525.9`** | **`1.678`** | `311.8` ($h=0.05$) | `+2.26%` | `p=2.59`, `534.3 MPa`, **`1.652`**, **`1.99%`** | ✅ Hội tụ tiệm cận |
| `Set D: t165_h36_rc` | `[104.4, 1.6, 63.6]` | `489.0` | `520.7` | **`549.0`** | **`1.608`** | `301.0 → 307.8` | `+5.42%` | Phi tiệm cận (`p=0.16`), nhưng $\mathrm{SF}_{0.05}=1.61$ & `p99.9=494.6` | ✅ Đạt rõ ràng |
| `Set A: t150_h36_rc` | `[104.2, 1.6, 63.7]` | `556.5` | `549.9` | **`580.8`** | **`1.520`** | `331.5 → 335.1` (`+1.1%`) | `+5.61%` | Dao động nhẹ; $\sigma_{\text{ext}} = 588.2$, **`SF_ext = 1.5003`** | ⚠️ Đạt sát mép |
| `Set B: t140_h36_rc` | `[104.0, 1.6, 63.4]` | `506.6` | `528.3` | `562.7` | `1.568` | `291.3 → 325.5` (`+11.8%`) | `+6.51%` | `p=1.59`, $\sigma_{\text{ext}} = 611.2$, **`SF_ext = 1.444`** (`GCI=10.8%`) | ❌ Rớt ngoại suy |
| `t140_h36` (điểm z=45) | `[108.7, -4.5, 45.5]` | `374.5` | `426.9` | `446.2` | `1.978` | `289.9 → 291.2` (`+0.5%`) | `+4.52%` | `p=2.71`, `459.2 MPa`, `1.922`, **`3.64%`** | ✅ Lõi $617\text{ MPa}$ là giả |
| **`Set E: t150_h40_rc`** | `[104.5, 1.1, 63.2]` | `487.1` | `523.1` | **`532.7`** | **`1.657`** | `300.2 → 298.6` (`-0.5%`) | **`+1.83%`** | **`p=3.63`, `536.7 MPa`, `1.644`, `0.94%`, `ar=1.02`** | ✅ **Hội tụ chuẩn** |
| `Set C: t140_h45_p2` | `[113.4, -5.0, 67.2]` | `589.0` | `765.3` | **`1,170.2`** | **`0.754`** | `341.9 → 276.8` (`p999=824`) | `+52.9%` | Phân kỳ nút hẹp (`113` phần tử $>588\text{ MPa}$) | ❌ **Kẹp hốc (Pinch)** |
| `t140_h45` (ngoài hộp) | `[94.2, 9.1, 66.4]` | `441.5` | `540.8` | `497.1` | `1.775` | `274.9 → 278.3` (`+1.2%`) | `-8.08%` | Dao động ngoài hộp B | ⚠️ Không khống chế |

**Hai phát hiện cốt lõi từ mô hình con:**
1. **`c11_t150_h40` loại bỏ hoàn toàn độ nhạy mép của `c11_t150_h36`:** Chỉ tăng $\rho_{\text{hot}}$ từ $36\% \to 40\%$ đã kéo ứng suất mối nối hội tụ xuống $532.7\text{ MPa}$ ($\mathrm{GCI}_{21} = 0.94\%$, bước cuối $+1.83\%$), nâng biên an toàn ngoại suy từ $1.5003 \to \mathbf{1.644}$.
2. **Phát hiện giới hạn hình học tại `t = 1.40 mm`, $\rho_{\text{hot}} = 45\%$:** Khi vách tấm TPMS dày ($45\%$ Diamond) đi vào khoang mở rộng sát hốc lõm sườn tại $y \approx -5\text{ mm}$, nó tạo nút thắt ứng suất cục bộ rất nặng ($1{,}170\text{ MPa}$, `p99.9 = 824.3 MPa`), chứng minh không thể ép mỏng vỏ xuống $1.40\text{ mm}$ bằng cách tăng mật độ lõi lên $45\%$.

![Đồ thị hội tụ 3 lưới mô hình con mối nối trơn và GCI](figures/fig_skin_limit_submodel_gci.png)

---

## 5. Kiểm tra Mất ổn định (Buckling) & Sàng lọc Mỏi Goodman

### 5.1 Mất ổn định đàn hồi tuyến tính (`*Buckle`, 5 mode)

| Phương án | Tải thuận $\mathbf{F} = (+4000, 0, -4000)\text{ N}$ (5 trị riêng đầu) | Tải đảo $-\mathbf{F}$ (5 trị riêng đầu) | $\lambda_{1,\text{rev}}$ | Kết luận |
|---|---|---|---|---|
| `C10 (t=2.00, 36%)` | Không có mode dương dưới `30.42` | `15.939, 23.262, 29.571, 29.639, 30.422` | `15.94` | Không khống chế |
| `c11_t150_h36 (t=1.50, 36%)` | `-14.231, -20.591, -26.765, -26.993, -27.536` | **`14.231, 20.591, 26.765, 26.993, 27.536`** | **`14.23`** | Không khống chế ($0$ lỗi/cảnh báo) |
| `c11_t150_h40 (t=1.50, 40%)` | `-14.292, -20.896, -27.049, -27.270, -27.833` | **`14.292, 20.896, 27.049, 27.270, 27.833`** | **`14.29`** | Không khống chế ($0$ lỗi/cảnh báo) |

Giảm vỏ từ $2.00\text{ mm} \to 1.50\text{ mm}$ chỉ làm hệ số tới hạn mất ổn định tải đảo giảm khoảng $10.7\%$ ($15.94 \to 14.23$), vẫn lớn hơn tiêu chí bền tĩnh $\approx 9.5$ lần — không xuất hiện oằn cục bộ bản vỏ mỏng trước khi chảy dẻo.

### 5.2 Sàng lọc mỏi Goodman ($10^7$ chu kỳ, $R = 0$, $\sigma_u \approx \sigma_y = 882.528\text{ MPa}$)

| Phương án | $\sigma_{\max,\text{skin}}$ (MPa) | $n_{\text{as-built}}$ ($S_e=150\text{ MPa}$) | $n_{\text{ground}}$ ($S_e=200\text{ MPa}$) | Trạng thái ở tải lặp đầy đủ $5{,}657\text{ N}$ |
|---|---:|---:|---:|---|
| `C10 (t=2.00, 36%)` | `500.9` | `0.512` | `0.651` | Chỉ đạt tải tĩnh giới hạn (lặp tối đa $\approx 0.51\text{–}0.65 F$) |
| `c11_t180_h36` | `515.0` | `0.498` | `0.633` | Suy giảm $-2.7\%$ so với C10 |
| `c11_t165_h36` | `526.9` | `0.487` | `0.619` | Suy giảm $-4.9\%$ so với C10 |
| `c11_t150_h36` | `553.3` | `0.463` | `0.589` | Suy giảm $-9.5\%$ so với C10 |
| `c11_t150_h40` | `540.4` | **`0.475`** | **`0.603`** | Suy giảm $-7.3\%$ so với C10 |
| `c11_t140_h36` | `588.2` | `0.436` | `0.554` | Suy giảm $-14.8\%$ so với C10 |
| `c11_t120_h36` | `649.8` | `0.395` | `0.502` | Suy giảm $-22.9\%$ so với C10 |

---

## 6. Đối chiếu & Kết luận kỹ thuật

1. **So với ước lượng giải tích ban đầu (`1.73–1.80 mm`):**
   - Mô phỏng FEA đầy đủ chứng minh thực tế **tốt hơn ước lượng bậc nhất** ($t_{\text{skin,min}} = \mathbf{1.50\text{ mm}}$ so với dự đoán `1.73–1.80 mm`). Hai nguyên nhân: (a) vùng lắp ghép quanh 4 lỗ bu-lông và vòng cổ ổ bi được giữ nguyên $2.0\text{ mm}$, và (b) mô hình giải tích giả định toàn bộ ứng suất dồn lên cùng một điểm cắt mà chưa xét sự tái phân phối biến dạng giữa vỏ ngoài `z=26` và bản đứng `z=61`, cũng như tác dụng giảm tải khi tăng $\rho_{\text{hot}} = 40\%$ tại `t150_h40`.
2. **So với C10 (`2.00 mm`) và Tok & Fedai (2025):**
   - `c11_t150_h40` ($t_{\text{skin}} = 1.50\text{ mm}$, $\rho_{\text{hot}} = 40\%$) nặng **`0.2555 kg` (`-44.4%`)**, nhẹ hơn C10 **`28.1 g` (`-9.9%`)** và nhẹ hơn bản in thép Maraging của Tok & Fedai (`0.3637 kg`) **`29.7%`**, trong khi giữ $\mathrm{SF}_{\text{structure}} = 1.633 \ge 1.50$ ($\mathrm{SF}_{\text{sub}} = 1.657$, $\mathrm{SF}_{\text{ext}} = 1.644$), vượt trội rõ rệt so với phương án Ti-6Al-4V TO của Tok (`0.2014 kg`, chỉ đạt $\mathrm{SF} = 1.320$). Tuy nhiên vẫn nặng hơn phương án Ti-6Al-4V thanh hở của Tok `+26.9%` vì giữ nguyên lớp vỏ bao kín.
3. **Khuyến nghị kỹ thuật — Có nên giảm vỏ xuống `1.50 mm` không?**
   - **Nếu mục tiêu tối ưu khối lượng chịu tải tĩnh thuần (`SF >= 1.50`):** phương án **`c11_t150_h40` (`t_skin = 1.50 mm`, $\rho_{\text{hot}} = 40\%$, $0.2555\text{ kg}$)** là ứng viên xuất sắc nhất — tiết kiệm thêm `28.1 g`, đạt GCI $< 1\%$, giữ nguyên an toàn mất ổn định ($\lambda_1 = 14.29$) và vượt xa sàn thành kết cấu LPBF $1.143\text{ mm}$ (`p5 = 1.500 mm`).
   - **Nếu ưu tiên độ bền mỏi, dung sai in LPBF và biên an toàn tổng thể như DACN C10:** việc giữ **`2.00 mm` (C10)** vẫn hợp lý hơn vì đánh đổi $28.1\text{ g}$ để đổi lấy độ cứng cao hơn $+10.7\%$ ($7{,}222$ vs $6{,}525\text{ N/mm}$), dự trữ $\mathrm{SF}_{\text{skin}}$ cao hơn ($1.762$ vs $1.633$), hệ số mỏi Goodman tốt hơn và có dư dung sai gia công/làm nhẵn sau in trên bản đứng tay đòn.

---

## 7. Các Giới hạn của Khảo sát (Limitations)

1. **Hình học tạo bằng tái chia lưới từ mặt biên dịch trơn (`boss freeze`):** Không dựng lại B-rep bằng lệnh *Shell* trên Fusion 360; do vùng quanh 4 lỗ bu-lông và vòng cổ ổ bi giữ $2.0\text{ mm}$, kết quả $t_{\text{skin,min}} = 1.50\text{ mm}$ **không áp dụng** nếu làm mỏng cả thành quanh lỗ bu-lông và vòng cổ đặt tải.
2. **Đàn hồi tuyến tính & chưa thử nghiệm thực tế:** Toàn bộ số liệu là kiểm chứng số tuyến tính với vật liệu đẳng hướng; chưa xét chảy dẻo, độ nhám bề mặt LPBF, ứng suất dư hay khuyết tật lỗ rỗng.
3. **Chưa kiểm tra lại khả năng thoát bột riêng cho $t = 1.50\text{ mm}$:** Tuy cùng $L = 12\text{ mm}$ và dải mật độ $27\%\text{–}40\%$ vẫn giữ vách nền $\ge 0.675\text{ mm}$ và họng rộng $\sim 2.9\text{–}3.2\text{ mm}$, vẫn cần dựng bo $R_{\text{fil}} = 1.0\text{ mm}$ trên CAD toàn phần và kiểm tra lại lỗ thoát bột nếu đưa `c11_t150_h40` vào chế tạo.
4. **Độ nhạy GCI tại `t150_h36` và `t165_h36`:** Hai phương án giữ $\rho_{\text{hot}} = 36\%$ có bước chuyển $0.07 \to 0.05\text{ mm}$ là $+5.61\%$ và $+5.42\%$ (hơi vượt $5\%$, $p$ nhỏ) dù trung bình thể tích `R0.15` tại `t150_h36` chỉ đổi $+1.07\%$; ngược lại phương án thắng cuộc `c11_t150_h40` đạt hội tụ tiệm cận chuẩn ($+1.83\%$, $\mathrm{GCI}_{21} = 0.94\%$).
5. **Tách biệt khỏi hồ sơ chính:** Mọi file `.odb`/`.inp` nằm tại `cycles/cycle11_skin_limit_study/` trên máy trạm; báo cáo DACN v3.3 giữ nguyên thiết kế chuẩn C10 (`2.00 mm`).
