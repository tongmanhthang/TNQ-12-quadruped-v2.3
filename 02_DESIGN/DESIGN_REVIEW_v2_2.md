# Rà soát thiết kế từng chi tiết — CAD TNQ-12 v2.2 (10/12/2026)

Mỗi chi tiết trả lời đủ 12 câu: (1) chức năng · (2) vì sao cần · (3) kích thước hợp lý chưa · (4) độ dày đủ chịu lực chưa · (5) vật liệu · (6) giảm được khối lượng không · (7) bỏ được không · (8) thay bằng linh kiện tiêu chuẩn được không · (9) CNC/laser được không · (10) in 3D được không · (11) dễ lắp/tháo sửa không · (12) có va chạm không.
Số liệu: khối lượng từ `cad/v2_2/body_manifest.json` (Fusion, mật độ PETG FDM **ước tính**), ứng suất/võng từ `results/mechanics/structure_v2_2.json`, va chạm từ `results/collision_v2_2.csv`. Kích thước ghi theo chân FL (chân khác đối xứng gương / xoay 180°).

---

## 0. Trả lời nhanh các câu bạn hỏi

**Đùi trông to — bên trong có gì?** Bên trong đùi là **servo gối** (thân 40 × 20 × 40.4 mm, tai bắt 54.4 mm). Servo gối quay trực tiếp cẳng ở đầu dưới, nên đùi phải ôm trọn servo: tiết diện hộp 30 × 44 mm, vách 3.5–4 mm. Đây là kiến trúc của họ SpotMicro (Leika dùng y hệt) — đổi sang thanh truyền đặt servo gối lên vai thì đùi nhỏ được nhưng phải thiết kế lại toàn bộ và lệch khỏi repo chính. Ở v2.2 khoang phía trên servo dùng làm **đường dây** (lối luồn + khe ra dây). Bản 10/12 có khoét 3 cửa sổ giảm 10.8 g/chân, nhưng rà soát độc lập chỉ ra tiết diện vùng đó rời thành 4 dải → chịu xoắn kém, nên **đã lấp lại** (D-028b): mỗi nửa đùi là hộp kín, vỏ 112.7 g/chân (v2.1: 114.0 g); ứng suất uốn 3.6 MPa, xoắn 3.4 MPa ở tải thiết kế (cho phép danh nghĩa 15 MPa). Ảnh: `cad/v2_2/images/TNQ12_v2_2_detail_knee_servo_in_thigh*.png`.

**Đang vẽ theo repo chính nào?** **SpotMicroESP32-Leika** (runeharlyk, MIT) — firmware, linh kiện điện tử, thứ tự kênh PCA9685, IK dạng đóng đều theo Leika. Phần cứng của Leika là tổ hợp họ SpotMicro: KDY0523 (bản gốc), Kubina SpotMicroESP32 remix (GPL-3.0 → mình chỉ học ý tưởng, vẽ lại từ đầu), vai gia cố của robjk. TNQ-12 giữ **cùng bố trí chân** (servo abad trong thân, servo hông trong vai, servo gối trong đùi) và phóng to cho servo 25 kg cỡ chuẩn; thêm ổ đỡ 2 phía cho abad và hông. Hiệu chuẩn servo theo mike4192. (D-001, D-027)

**Linh kiện điện tử và cơ điện cần gì?** Danh sách đủ + vị trí trong CAD: `02_DESIGN/ELECTRONICS.md` §8; giá: `BOM.csv`. Ngoài 12 servo đã chốt: ESP32-S3, PCA9685, IMU, INA219, buck 20 A (6.5 V servo), buck 5 V, MOSFET cắt servo, LiPo 2S 3000 mAh, cầu chì 25 A, công tắc, XT60 sạc, cổng balance, tụ 2200 µF, cút phân phối; cơ khí: 12 horn 25T, 8 ổ 625ZZ, 4 bộ bu lông M5, 4 chốt Ø5, ~80 insert M3, vít M3.

**Khớp nối, chỗ bắt vít, gá đã chính xác chưa?** Toàn bộ mối ghép đã đo ở v2.1 (86 cặp chạm, mỗi cặp có cách bắt — `CAD_AUDIT_v2_1.md` §3) và kiểm lại ở v2.2: 0 chồng lấn, 154 solid STEP = 154 body. Lỗ horn 4 × M3 vòng R9.05, mặt bích servo 4 × M3 vào insert Ø4.0, trục abad sau bu lông M5 + ổ ép, trục hông ngoài chốt Ø5 × 14 m6 ép lỗ Ø4.9. **Chưa xác nhận** với hàng thật: vòng lỗ horn và lỗ tai servo (đo khi có servo — `SERVO_INTERFACE_SPEC.md` §6).

**Thân đã tối ưu, đủ chỗ đặt linh kiện chưa?** Có: mọi linh kiện của danh sách trên đã đặt vào CAD, 0 chồng lấn, khe 0.5–3.5 mm (bảng `CAD_AUDIT_v2_2.md` §7). Thân dư bền ×30 nên không cần gia cường; không khoét thêm vì cần mặt bắt nắp/sàn và che chắn pin. Hạn chế ghi nhận: thay pin phải tháo 2 sàn mạch.

**Các khớp có chỗ đi dây servo không?** Có (mới ở v2.2): servo gối → lối luồn trong đùi → khe 13 × 5 mm mặt trong đùi → dưới giá vai → khe 5 mm giữa thân và vai → lỗ D10 vách thân; servo hông → khe sàn giá vai → cùng đường. Đã dựng ống dây Ø2.5 mm trong Fusion và kiểm không cắt qua chi tiết nào (`CAD_AUDIT_v2_2.md` §8).

---

## 1. Thân (link `base`)

### 1.1 `chassis_tub` — khung thân · 176 × 114 × 84 mm · 183.5 g · PETG
| # | Trả lời |
|---|---|
| 1 | Khung chịu lực chính: nhận 2 vách servo abad, 2 dầm keel, chứa pin + 2 sàn mạch, trụ bắt nắp |
| 2 | Mọi tải từ 4 chân đi qua servo abad / ổ abad sau vào khung này |
| 3 | Dài 176: mặt đầu thân ở x ±88, ngay sau horn abad (x 90–93), tức do khoảng cách 2 trục hip (230 mm) và chiều dài giá vai quyết định; rộng 114: servo abad (y 33…53) nằm hai bên pin rộng 44 mm + vách; cao 84: pin 22 + sàn dưới + sàn trên + buck có quạt 25 mm. Khe nhỏ nhất bên trong 0.5–3.5 mm → không thừa |
| 4 | Thừa nhiều: ứng suất uốn 0.46 MPa, võng giữa 0.02 mm (dầm 230 mm, tải 2 × trọng lượng). Vách 3 mm giữ lại vì cần thịt quanh insert M3 (Ø4.0 → vành ≥ 1.5 mm) |
| 5 | PETG (bền nhiệt hơn PLA khi buck/servo nóng; dẻo dai khi ngã) |
| 6 | Có thể khoét thêm ~15–20 g ở vách bên, **không làm**: vách bên là đường truyền mô-men xoắn giữa 2 đầu thân khi trot chéo; lợi ích < 1 % tổng khối lượng |
| 7 | Không |
| 8 | Phương án khác: hộp 5 tấm cắt laser (mica/nhôm 3 mm) + ke góc — nhẹ hơn ~30 %, nhưng phải thiết kế lại trụ bắt sàn/nắp. Giữ in 3D cho TTCS |
| 9 | Được (dạng hộp tấm, xem 8). Một khối nguyên thì CNC không kinh tế |
| 10 | Được: in đứng, đáy xuống, không cần support; cần bàn in ≥ 180 × 120 mm |
| 11 | Dễ: mọi module bắt vít từ trên xuống sau khi mở nắp |
| 12 | Không — với giới hạn D-036 (abad trước vào trong ≤ 0.06, hip sau ≤ 1.6) lưới 900 tư thế giữ khe ≥ 1.5 mm |

### 1.2 `bulkhead_F/R` — vách đỡ servo abad · 9.5 × 108 × 60 · 17.0 g × 2 · PETG
| # | Trả lời |
|---|---|
| 1 | Giữ 2 servo abad (tai servo bắt 4 × M3 vào vách), truyền mô-men phản lực abad vào khung |
| 2 | Servo abad đặt nằm dọc trong thân, cần mặt phẳng đứng để bắt tai |
| 3 | Hợp lý: ô servo 20.6 × 40.6 (servo 20 × 40 + 0.3 mm/bên) |
| 4 | Đủ: phản lực 1.84 N·m / 80 mm ≈ 23 N/vít [tính, CAD_AUDIT_v2_1 K3] |
| 5 | PETG |
| 6 | Không đáng (17 g, đã là tấm mỏng) |
| 7 | Không — nếu in liền vào tub thì phải dùng support và không luồn servo vào được |
| 8 | Không có tấm tiêu chuẩn khớp |
| 9 | **Rất hợp**: tấm phẳng → cắt laser/CNC nhôm 3 mm (cứng hơn, mỏng hơn) |
| 10 | Được, in nằm phẳng |
| 11 | Dễ: trượt vào rãnh tub, 2 vít tai đế |
| 12 | Không |

### 1.3 `bearing_bracket_F/R` — giá ổ trục abad sau · 6 × 104 × 96 · 37.9 g × 2 · PETG
| # | Trả lời |
|---|---|
| 1 | Đỡ đầu sau trục abad (bu lông M5 xuyên ổ 625ZZ trên giá vai) → servo abad chỉ chịu xoắn |
| 2 | Không có gối sau, trục servo abad chịu uốn ≈ 1.1 N·m [tính, K1] — quá tải ổ trong servo |
| 3 | Hợp lý: cao đủ ôm 2 trục abad (y ±43) + tai xuống keel |
| 4 | v2.1 tính đủ khi có keel (võng 0.05 mm, tải 25 N, E 2 GPa); **chưa tính lại ở tải v2.2** (lực đứng thiết kế 56 N) → [chưa kiểm], R8 |
| 5 | PETG |
| 6 | Đã có cửa sổ giữa; thêm nữa không đáng |
| 7 | Không |
| 8 | Không |
| 9 | **Rất hợp**: tấm phẳng → CNC/laser nhôm 3 mm, khuyên dùng nếu có điều kiện (lỗ M5 chính xác hơn) |
| 10 | Được, in nằm |
| 11 | Trung bình: phải tháo đầu/đuôi trước |
| 12 | Không (khe 4.5 mm tới công tắc ở đuôi) |

### 1.4 `keel_F/R` — dầm bụng · 103 × 14 × 20 · 22.3 g × 2 · PETG
| # | Trả lời |
|---|---|
| 1 | Nối đáy thân với chân giá ổ → khép kín vòng truyền lực trục abad sau |
| 2 | Không có keel giá ổ chỉ treo vào nắp 2.4 mm (võng 3.4 mm, K2) |
| 3 | Hợp lý; nằm trong khe y ±7 giữa 2 vai |
| 4 | v2.1: võng 0.05 mm, ứng suất 1.3 MPa (tải 12.5 N); **chưa tính lại ở tải v2.2** → [chưa kiểm], R8 |
| 5 | PETG |
| 6 | Đã khoét chữ I |
| 7 | Không |
| 8 | **Được**: thanh nhôm U/hộp 10 × 15 mm cắt dài 103 mm + 4 lỗ — phương án nâng cấp |
| 9 | Được |
| 10 | Được, in nằm |
| 11 | Dễ: 4 vít |
| 12 | Không (kiểm abad ±0.4) |

### 1.5 `top_cover_front/rear` — nắp · 151.5 × 116 × 2.4 · 47.2 g × 2 · PETG
| # | Trả lời |
|---|---|
| 1 | Che bụi, chống chạm điện, mặt thẩm mỹ; khe thoát nhiệt trên buck |
| 2 | Bảo vệ điện tử khi ngã |
| 3 | 2 nửa, mỗi nửa 151.5 × 116 mm — in nằm vừa bàn in phổ thông 180–220 mm và ít cong vênh hơn 1 tấm 300 mm |
| 4 | Không chịu lực chính (đã có keel) — 2.4 mm đủ cứng khi tay ấn |
| 5 | PETG trắng |
| 6 | Được: 1.6–2.0 mm hoặc thêm cửa sổ (−15–25 g) — để sau khi in thử |
| 7 | Có thể chạy không nắp khi thử nghiệm; không khuyên khi đi bộ (dễ rơi dây) |
| 8 | Không |
| 9 | **Được**: cắt laser mica/PC 2 mm (nhanh hơn in, đẹp) |
| 10 | Được |
| 11 | Dễ: 6 vít M3/nửa |
| 12 | Không |

### 1.6 `head` (38.1 g) và `tail` (23.2 g) — PETG
| # | head | tail |
|---|---|---|
| 1 | Gắn camera + HC-SR04 | Panel công tắc, XT60 sạc, cổng balance |
| 2 | Cảm biến cho nhiệm vụ sau (tuỳ chọn) | Sạc/bật tắt không mở nắp |
| 3 | 21 × 64 × 73, vừa module | 17 × 48 × 73 |
| 4 | Không chịu lực | Không chịu lực; vách quanh lỗ panel ≥ 3 mm |
| 5 | PETG | PETG |
| 6 | Có — **bỏ hẳn nếu TTCS không dùng cảm biến** (−50 g gồm module) | Không đáng |
| 7 | Có (xem 6) | Không (mất chỗ công tắc/sạc) |
| 8 | Không | Không |
| 9 | Không cần | Không cần |
| 10 | Được | Được |
| 11 | Dễ | Dễ; cổng sạc dùng dây chờ |
| 12 | Không | Không |

### 1.7 `deck_lower` (36.7 g), `deck_upper` (29.7 g), `standoff_M2_5_h5` ×8 — PETG
| # | Trả lời |
|---|---|
| 1 | 2 tầng mạch: dưới ESP32-S3, PCA9685, LM2596, IMU, tụ + cút; trên buck 20 A, INA219, MOSFET |
| 2 | Tách nguồn công suất (trên, gần khe thoát nhiệt) khỏi mạch logic (dưới) |
| 3 | 96 × 107 / 96 × 100, vừa lòng thân |
| 4 | Không chịu lực chính |
| 5 | PETG |
| 6 | Có thể khoét lưới (−10 g) — để sau khi có module thật |
| 7 | Không |
| 8 | **Standoff in → thay trụ nylon/đồng M2.5 × 5 mua sẵn** (khuyên dùng); sàn có thể là tấm mica cắt laser |
| 9 | Được (tấm phẳng) |
| 10 | Được |
| 11 | Trung bình: tháo sàn dưới mới lấy được pin (đánh đổi trọng tâm thấp) |
| 12 | Không; MOSFET giữ chỗ chạm trụ nắp 0 mm → dời 2 mm theo module thật |

## 2. Vai (link `XX_shoulder`) — `shoulder_bracket` · 47 × 98 × 70 · 56.9 g × 4 · PETG (teal)
| # | Trả lời |
|---|---|
| 1 | Khối chữ C: tấm trong nhận horn abad (4 × M3), giá kẹp servo hông, tấm trên, tay ngoài giữ ổ 625ZZ của trục hông, bệ ổ 625ZZ trục abad sau |
| 2 | Nối khớp abad với khớp hip, đỡ trục hông 2 phía (servo hông không chịu uốn) |
| 3 | Hợp lý: bề rộng theo y do servo hông (36 mm) + đùi (44 mm) + tay ổ ngoài (6 mm) + khe quay quyết định; theo x = servo 20 mm + 2 vách ôm |
| 4 | **[chưa kiểm]** — hình 3D phức tạp, chưa tính; khối dày hơn đùi nhưng là chi tiết chịu uốn abad chính → cần FEA nhanh (Fusion Simulation) hoặc thử tải trước khi chạy dài (R8) |
| 5 | PETG |
| 6 | Đã cân nhắc: khoét thêm < 3 g/vai → **không làm** (D-029) |
| 7 | Không |
| 8 | Không |
| 9 | CNC nhôm 5 trục được nhưng đắt, không cần |
| 10 | Được: in nằm mặt giá servo xuống, support ít ở tấm trên |
| 11 | Trung bình: lắp horn abad trước rồi xỏ bu lông M5 trục sau từ phía trước |
| 12 | Không (quét 108 tư thế) |

## 3. Đùi (link `XX_thigh`)

### 3.1 `femur_half_inner` · 30 × 31.5 × 157 · 72.1 g × 4 · PETG (graphite)
| # | Trả lời |
|---|---|
| 1 | Moay-ơ hông (nhận horn hông 4 × M3), khoang ôm servo gối, 4 insert bắt mặt bích servo gối, 2 boss ghép nửa ngoài, lối dây |
| 2 | Chịu toàn bộ uốn của đùi và giữ servo gối |
| 3 | Do servo quyết định (xem §0); dài 120 mm tâm–tâm theo thiết kế động học |
| 4 | Đủ: lát nặng nhất z −22 (khe ra dây + boss) 3.6 MPa uốn (chỉ nửa trong chịu), × Kt 2.5 = 9.1 MPa; xoắn 3.4 MPa (Bredt, T = 4.9 N·m). Cho phép 15 MPa danh nghĩa / 30 MPa đỉnh |
| 5 | PETG |
| 6 | Đã thử khoét cửa sổ (−7.8 g) rồi **bỏ** vì mất tiết diện kín (D-028b). Nay 72.1 g (v2.1: 74.1 g) |
| 7 | Không |
| 8 | Không |
| 9 | CNC được nhưng đắt; không cần |
| 10 | Được: in mặt trong xuống |
| 11 | Dễ: luồn giắc servo qua khe 13 × 5 trước khi ghép 2 nửa |
| 12 | Không |

### 3.2 `femur_half_outer` · 30 × 12.5 × 157 · 40.6 g × 4 · PETG (trắng)
| # | Trả lời |
|---|---|
| 1 | Kẹp servo gối, moay-ơ ngoài nhận chốt Ø5 × 14 (trục hông phía ngoài, quay trong ổ 625ZZ của vai) |
| 2 | Khép hộp đùi: 2 nửa ghép chặt tăng độ cứng uốn dọc ×1.4–1.8 và uốn ngang ×2–4 so với 1 nửa; chia xoắn với nửa trong |
| 3 | Hợp lý |
| 4 | Đủ (tải chính do nửa trong chịu) |
| 5 | PETG |
| 6 | Không (cửa sổ đã bỏ, D-028b); 40.6 g |
| 7 | Không: mất gối ngoài của trục hông |
| 8 | Không |
| 9 | Không cần |
| 10 | Được |
| 11 | Dễ: 4 vít mặt bích + 2 vít boss |
| 12 | Không |

## 4. Cẳng (link `XX_calf`)

### 4.1 `calf_link` · 28 × 14 × 142 · 25.4 g × 4 · PETG (ống dưới 15 × 14, v2.1: 15 × 10)
| # | Trả lời |
|---|---|
| 1 | Moay-ơ gối (horn gối 4 × M3) + ống cẳng rỗng + lưỡi gắn đệm chân |
| 2 | Khâu cuối, nhận lực sàn |
| 3 | Dài 130 mm tâm–tâm theo động học |
| 4 | Đủ: lát nặng nhất z −20, 8.4 MPa (ngang, 26 N), × Kt 2.5 = 21 MPa < 30. Võng đầu cẳng ngang 1.1 mm ở lực trot p99 (8.9 N), 3.3 mm ở tải thiết kế — sau khi làm dày ống dưới 10 → 14 mm (D-037) |
| 5 | PETG |
| 6 | Không — đã **tăng** 1.9 g để cứng hơn |
| 7 | Không |
| 8 | **Được**: ống carbon/nhôm Ø10–12 dán vào 2 đầu in — phương án nâng cấp độ cứng |
| 9 | Không cần |
| 10 | Được: in nằm |
| 11 | Dễ: vít tâm horn qua lỗ Ø7 |
| 12 | Không (riêng tổ hợp chân trước vung hết sau + chân sau vung hết trước: cẳng–cẳng chạm, không dùng khi đi, MJCF có phạt) |

Đã làm (D-037): ống dưới 15 × 10 → 15 × 14 mm, vẫn rỗng vách 2.4 mm; mặt ống ngang bằng moay-ơ gối (±7 mm) nên không thêm va chạm (quét lại: 0). Nếu vẫn lệch: ống carbon Ø10–12.

### 4.2 `foot_pad_TPU` · Ø24 × 20 · 4.7 g × 4 · TPU 95A
| # | Trả lời |
|---|---|
| 1 | Tiếp xúc sàn (cầu R12 khớp hình học MJCF), giảm va đập |
| 2 | Bám sàn + bảo vệ cẳng |
| 3 | R12 = bán kính bàn chân trong mô phỏng |
| 4 | Chịu nén; giữ bằng bu lông M3 × 25 xuyên ngang |
| 5 | TPU 95A |
| 6 | Không đáng |
| 7 | Không |
| 8 | Được: chân đệm cao su bàn ghế Ø24 (đổi ma sát → chỉnh `foot_friction`) |
| 9 | Không |
| 10 | Được: TPU 20–25 mm/s |
| 11 | Rất dễ, thay khi mòn |
| 12 | Không |

## 5. Linh kiện mua sẵn (tiêu chuẩn)
| Chi tiết | SL | (1)–(2) chức năng / lý do | (3)–(5) | (7)–(8) | (11) | (12) |
|---|---|---|---|---|---|---|
| Servo 25 kg cỡ chuẩn | 12 | cơ cấu chấp hành | 40 × 20 × 40.4, 60 g [datasheet DS3225] | đã chốt; trong mô phỏng (mô hình servo ước tính, có giới hạn theo tốc độ) đủ cho đứng, ngồi–đứng, 3 chân, trot ≤ 0.15 m/s; **không đủ** cho dáng đi gốc 0.2 m/s; RMS gối 43–49 % kẹt (CAD_AUDIT_v2_2 §6) — **chưa đo servo thật** | 4 vít M3 | không |
| Horn nhôm 25T | 12 | nối trục servo | Ø25 × 3, 4 × M3 R9.05 **[chưa xác nhận]** | tiêu chuẩn | vít tâm | không |
| Ổ 625ZZ | 8 | gối đỡ abad sau, hông ngoài | 5 × 16 × 5 | tiêu chuẩn | lỗ in Ø16.1 — danh nghĩa là lắp lỏng; FDM thường in lỗ nhỏ hơn 0.1–0.2 mm nên thực tế lắp chặt nhẹ; nếu lỏng dùng keo giữ ổ, nếu chặt quá doa nhẹ | không |
| Bu lông M5 × 20 + nylock + ống đệm | 4 | trục abad sau | ISO 4762 / DIN 985 | tiêu chuẩn | tháo bằng lục giác 4 | không |
| Chốt Ø5 × 14 m6 | 4 | trục hông ngoài | ISO 8734, ép lỗ Ø4.9 | tiêu chuẩn | ép | không |
| Bu lông M3 × 25 + nylock | 4 | giữ đệm chân | | tiêu chuẩn | | không |
| Insert ren nóng M3 | ~80 | ren trong nhựa | lỗ in Ø4.0 | tiêu chuẩn; **độ bền kéo nhổ chưa đo** | hàn nhiệt | — |

## 6. Tổng kết rà soát
- Đã thay đổi ở v2.2: đùi (đường dây, hộp kín), cẳng (ống dưới 14 mm), giá vai, đuôi, 2 sàn mạch, linh kiện điện, giới hạn abad trước 0.06 và hip sau 1.6.
- Đề xuất nâng cấp (chưa làm, có lý do): bulkhead + bearing_bracket cắt nhôm 3 mm; keel thanh nhôm; ống carbon cho cẳng; ổ đỡ ngoài cho gối (D-038, v2.3); khoang pin tháo từ bụng (D-034, v2.3); standoff mua sẵn; bỏ đầu nếu không dùng cảm biến.
- Chưa xác nhận, phụ thuộc hàng thật: lỗ horn/tai servo, kích thước module điện tử, mật độ in, mô-men kẹt servo, độ bền insert.
