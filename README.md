# Cấu trúc Dữ liệu & Giải thuật — Nhóm 10 (Lớp 66K(AI), Trường Đại học Vinh)

![Poster tổng hợp Báo cáo 1 & Báo cáo 2 — Nhóm 10](assets/Poster_Tong_Hop_BC1_BC2_Nhom_10.jpg)

## Thông tin học phần & Nhóm thực hiện

| Thông tin | Chi tiết |
| :--- | :--- |
| **Trường** | Trường Đại học Vinh |
| **Học phần** | Cấu trúc dữ liệu và Giải thuật |
| **Lớp** | 66K(AI) |
| **Giảng viên hướng dẫn** | TS. Nguyễn Thị Uyên |
| **Nhóm thực hiện** | Nhóm 10 |

### Thành viên Nhóm 10

| STT | Họ và tên | Mã sinh viên |
| :---: | :--- | :---: |
| 1 | Nguyễn Lĩnh Long Nhật | `255748020110262` |
| 2 | Lô Vũ Phong | `255748020110243` |
| 3 | Nguyễn Hồng Quân | `255748020110254` |

---

## Video Thuyết trình Tổng hợp (YouTube)

Xem video thuyết trình đầy đủ Báo cáo 1 & Báo cáo 2 tại: **https://youtu.be/Rg9jhxKD-7E**

### Mục lục theo mốc thời gian (Chapters)
- `00:00` — Mở đầu & Giới thiệu Nhóm 10
- `00:10` — **Phần 1 — Báo cáo 1**: Đệ quy & Khử đệ quy Stack (Chương 1), 4 Thuật toán Sắp xếp & Thực nghiệm (Chương 2), Ngăn xếp & Biểu thức Hậu tố (Chương 3)
- `16:33` — **Phần 2 — Báo cáo 2 (Đề tài B13)**: Xóa $k$ chữ số để được số lớn nhất (Tham lam + Ngăn xếp đơn điệu $O(n)$), kiểm thử 145.657 ca & đo hiệu năng đến $n = 100.000$

---

## Nội dung mã nguồn hợp nhất

Toàn bộ **16 tệp mã nguồn thực hành** của cả hai báo cáo được chuẩn hóa và hợp nhất vào một tệp Python chuẩn duy nhất [`ctdl_gt_nhom10_all_in_one.py`](ctdl_gt_nhom10_all_in_one.py) (Python 3.9+, **không cần cài thư viện ngoài**):

1. **Phần 1 — Báo cáo 1 — Chương 1: Đệ quy & Khử đệ quy bằng Stack**
   - Bài toán Tháp Hà Nội (đệ quy trực tiếp $O(2^n)$)
   - Tính tổ hợp $C(n, k)$ bằng đệ quy có nhớ — Memoization $O(n \cdot k)$
   - Liệt kê hoán vị bằng quay lui — Backtracking $O(n \cdot n!)$
   - Khử đệ quy bài toán Tháp Hà Nội bằng Ngăn xếp (Stack) tường minh
2. **Phần 1 — Báo cáo 1 — Chương 2: 4 Thuật toán Sắp xếp, So sánh & Thực nghiệm**
   - `Selection Sort`, `Insertion Sort`, `Bubble Sort` (có cờ dừng sớm), `Quick Sort` (phân hoạch Lomuto)
   - Bảng so sánh trực quan số phép so sánh, số lần đổi chỗ/dịch chuyển và thời gian chạy
   - Thực nghiệm mở rộng với $n \in \{100, 500, 1000, 2000, 3000\}$ (`seed = 42`)
3. **Phần 1 — Báo cáo 1 — Chương 3: Ngăn xếp & Ứng dụng Biểu thức**
   - Cài đặt Ngăn xếp bằng Mảng (`NganXepMang`) và Danh sách liên kết đơn (`NganXepLienKet`)
   - Chuyển biểu thức Trung tố sang Hậu tố (thuật toán Shunting-Yard, hỗ trợ `+ - * / % ^`)
   - Định giá trị biểu thức Hậu tố (RPN) bằng Stack
   - Mở rộng biểu thức đại số có biến chữ (Tokenizer bằng Regex + đánh giá với bảng biến)
4. **Phần 2 — Báo cáo 2 — Đề tài B13: Xóa $k$ chữ số để được số lớn nhất**
   - Thuật toán Tham lam kết hợp Ngăn xếp đơn điệu (Monotonic Stack) độ phức tạp thời gian $O(n)$, bộ nhớ $O(n)$
   - Minh họa 4 tình huống tiêu biểu: `("3759", 2) -> "79"`, `("9871", 2) -> "98"`, `("10200", 1) -> "1200"`, `("12a34", 1) -> ValueError`
   - Bộ kiểm thử tự động: **12 ca chức năng** + **9 ca dữ liệu lỗi** + **145.636 ca đối chiếu vét cạn** (tổng **145.657 ca**)
   - Thực nghiệm đo thời gian (median/mean) & bộ nhớ đỉnh (`tracemalloc`) lên tới $n = 100.000$ chữ số và đối chiếu trực tiếp với vét cạn

---

## Hướng dẫn chạy chương trình

Yêu cầu: **Python 3.9+** (chỉ sử dụng thư viện chuẩn của Python).

```bash
# 1. Chạy menu tương tác (chọn từng chương, nhập N & k trực tiếp, chạy test/benchmark)
python ctdl_gt_nhom10_all_in_one.py

# 2. Chạy minh họa toàn bộ Báo cáo 1 + Báo cáo 2 (4 tình huống B13)
python ctdl_gt_nhom10_all_in_one.py --all

# 3. Chỉ chạy minh họa Báo cáo 1 (Chương 1, 2, 3)
python ctdl_gt_nhom10_all_in_one.py --bc1

# 4. Chỉ chạy minh họa Báo cáo 2 (4 tình huống B13 + kiểm thử nhanh)
python ctdl_gt_nhom10_all_in_one.py --bc2

# 5. Chạy demo 4 tình huống tiêu biểu Đề tài B13
python ctdl_gt_nhom10_all_in_one.py --demo

# 6. Chạy bộ kiểm thử đầy đủ Đề tài B13 (12 chức năng + 9 lỗi + 145.636 vét cạn)
python ctdl_gt_nhom10_all_in_one.py --test

# 7. Chạy thực nghiệm hiệu năng (4 thuật toán sắp xếp n=100..3.000 + B13 n=1.000..100.000)
python ctdl_gt_nhom10_all_in_one.py --bench
```

---

## Cấu trúc thư mục

```text
.
├── assets/
│   └── Poster_Tong_Hop_BC1_BC2_Nhom_10.jpg
├── ctdl_gt_nhom10_all_in_one.py
├── .gitignore
└── README.md
```
