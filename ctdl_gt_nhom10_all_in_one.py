"""Cấu trúc dữ liệu & Giải thuật — Nhóm 10 (Lớp 66K(AI), Trường Đại học Vinh).

Tệp hợp nhất toàn bộ 16 chương trình thực hành của Báo cáo 1 (Chương 1, 2, 3)
và Báo cáo 2 (Đề tài B13: Xóa k chữ số để được số lớn nhất), viết bằng Python
chuẩn (không phụ thuộc thư viện ngoài).

Cách chạy:
    python ctdl_gt_nhom10_all_in_one.py          # Menu tương tác
    python ctdl_gt_nhom10_all_in_one.py --all    # Minh họa toàn bộ BC1 + BC2
    python ctdl_gt_nhom10_all_in_one.py --bc1    # Minh họa Báo cáo 1 (C1, C2, C3)
    python ctdl_gt_nhom10_all_in_one.py --bc2    # Minh họa Báo cáo 2 (Đề tài B13)
    python ctdl_gt_nhom10_all_in_one.py --demo   # Demo 4 tình huống tiêu biểu B13
    python ctdl_gt_nhom10_all_in_one.py --test   # Bộ kiểm thử đầy đủ B13 (145.657 ca)
    python ctdl_gt_nhom10_all_in_one.py --bench  # Benchmark BC1 (sắp xếp) + BC2 (n=100.000)
"""

from __future__ import annotations

import argparse
from itertools import combinations, product
import platform
import random
import re
import sys
import time
import tracemalloc
from typing import Any, Callable, Sequence


def cau_hinh_utf8_console() -> None:
    """Đảm bảo in tiếng Việt UTF-8 an toàn trên Windows console."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


cau_hinh_utf8_console()
sys.setrecursionlimit(20000)


# ==============================================================================
# TIỆN ÍCH HIỂN THỊ DÙNG CHUNG
# ==============================================================================


def in_tieu_de_phan(tieu_de: str) -> None:
    """In tiêu đề phân tách rõ ràng cho từng phần / chương."""
    dong = "=" * 78
    print(f"\n{dong}\n{tieu_de}\n{dong}")


def in_bang(
    tieu_de: str,
    cot: Sequence[str],
    cac_dong: Sequence[Sequence[str]],
) -> None:
    """In bảng căn cột tự động theo định dạng chuẩn của toàn bộ bài báo cáo."""
    do_rong = [len(c) for c in cot]
    for dong in cac_dong:
        for i, gia_tri in enumerate(dong):
            if len(gia_tri) > do_rong[i]:
                do_rong[i] = len(gia_tri)

    tong_rong = sum(do_rong) + 3 * (len(cot) - 1)
    duong_ke = "-" * max(tong_rong, 55)

    print(f"\n{tieu_de}")
    print(duong_ke)
    print(" | ".join(cot[i].ljust(do_rong[i]) for i in range(len(cot))))
    print(duong_ke)
    for dong in cac_dong:
        o_dau = (
            dong[0].center(do_rong[0])
            if len(dong[0]) <= 2
            else dong[0].ljust(do_rong[0])
        )
        cac_o = [o_dau] + [
            dong[i].ljust(do_rong[i]) for i in range(1, len(cot))
        ]
        print(" | ".join(cac_o).rstrip())
    print(duong_ke)


# ==============================================================================
# PHẦN 1 — BÁO CÁO 1 — CHƯƠNG 1: ĐỆ QUY & KHỬ ĐỆ QUY BẰNG STACK
# (Tháp Hà Nội, Tổ hợp C(n, k) Memoization, Quay lui Hoán vị, Khử đệ quy Stack)
# ==============================================================================


def thap_ha_noi(
    n: int,
    nguon: str = "A",
    dich: str = "C",
    trung_gian: str = "B",
) -> tuple[int, list[tuple[str, str, str, str]]]:
    """Giải bài toán Tháp Hà Nội bằng đệ quy trực tiếp O(2^n)."""
    so_buoc_hien_tai = 0
    cac_dong: list[tuple[str, str, str, str]] = []

    def _di_chuyen(so_dia: int, cot_nguon: str, cot_dich: str, cot_tg: str) -> int:
        nonlocal so_buoc_hien_tai
        if so_dia == 1:
            so_buoc_hien_tai += 1
            cac_dong.append((
                str(so_buoc_hien_tai),
                "Đĩa 1",
                f"{cot_nguon} -> {cot_dich}",
                "Trường hợp cơ sở",
            ))
            return 1

        so_buoc = _di_chuyen(so_dia - 1, cot_nguon, cot_tg, cot_dich)

        so_buoc_hien_tai += 1
        cac_dong.append((
            str(so_buoc_hien_tai),
            f"Đĩa {so_dia}",
            f"{cot_nguon} -> {cot_dich}",
            "Chuyển đĩa lớn nhất",
        ))
        so_buoc += 1

        so_buoc += _di_chuyen(so_dia - 1, cot_tg, cot_dich, cot_nguon)
        return so_buoc

    tong_buoc = _di_chuyen(n, nguon, dich, trung_gian)
    return tong_buoc, cac_dong


def to_hop(n: int, k: int) -> tuple[int, int, int, list[tuple[str, str, str, str]]]:
    """Tính tổ hợp C(n, k) bằng đệ quy có nhớ (Memoization) O(n * k)."""
    if k < 0 or k > n:
        raise ValueError("Cần 0 <= k <= n để tính tổ hợp C(n, k).")

    memo: dict[tuple[int, int], int] = {}
    so_lan_goi_ham = 0
    so_buoc = 0
    cac_dong: list[tuple[str, str, str, str]] = []

    def _tinh(cur_n: int, cur_k: int) -> int:
        nonlocal so_lan_goi_ham, so_buoc
        so_lan_goi_ham += 1

        if cur_k == 0 or cur_k == cur_n:
            so_buoc += 1
            cac_dong.append(
                (str(so_buoc), f"C({cur_n}, {cur_k})", "1", "Điều kiện dừng")
            )
            return 1

        if (cur_n, cur_k) in memo:
            so_buoc += 1
            cac_dong.append((
                str(so_buoc),
                f"C({cur_n}, {cur_k})",
                str(memo[(cur_n, cur_k)]),
                "Lấy từ bộ nhớ",
            ))
            return memo[(cur_n, cur_k)]

        so_buoc += 1
        cac_dong.append((
            str(so_buoc),
            f"C({cur_n}, {cur_k})",
            f"C({cur_n - 1}, {cur_k - 1}) + C({cur_n - 1}, {cur_k})",
            "Gọi đệ quy",
        ))
        ket_qua = _tinh(cur_n - 1, cur_k - 1) + _tinh(cur_n - 1, cur_k)

        memo[(cur_n, cur_k)] = ket_qua
        so_buoc += 1
        cac_dong.append((
            str(so_buoc),
            f"C({cur_n}, {cur_k})",
            str(ket_qua),
            "Lưu vào bộ nhớ",
        ))
        return ket_qua

    ket_qua = _tinh(n, k)
    return ket_qua, so_lan_goi_ham, len(memo), cac_dong


def liet_ke_hoan_vi(
    n: int,
) -> tuple[int, list[tuple[str, str, str, str]], list[str]]:
    """Liệt kê tất cả hoán vị 1..n bằng kỹ thuật quay lui (Backtracking) O(n * n!)."""
    hoan_vi: list[int] = []
    da_dung = [False] * (n + 1)
    so_hoan_vi = 0
    so_buoc = 0
    cac_dong: list[tuple[str, str, str, str]] = []
    danh_sach_ket_qua: list[str] = []

    def _quay_lui() -> None:
        nonlocal so_hoan_vi, so_buoc

        if len(hoan_vi) == n:
            so_hoan_vi += 1
            chuoi_hv = " ".join(str(x) for x in hoan_vi)
            danh_sach_ket_qua.append(chuoi_hv)
            cac_dong.append((
                "=>",
                f"Hoàn thành #{so_hoan_vi}",
                chuoi_hv,
                f"Nghiệm thứ {so_hoan_vi}",
            ))
            return

        for i in range(1, n + 1):
            if not da_dung[i]:
                hoan_vi.append(i)
                da_dung[i] = True
                so_buoc += 1
                cac_dong.append((
                    str(so_buoc),
                    f"Chọn {i}",
                    " ".join(str(x) for x in hoan_vi),
                    "",
                ))

                _quay_lui()

                hoan_vi.pop()
                da_dung[i] = False
                so_buoc += 1
                cac_dong.append((
                    str(so_buoc),
                    f"Quay lui, bỏ {i}",
                    " ".join(str(x) for x in hoan_vi),
                    "",
                ))

    _quay_lui()
    return so_hoan_vi, cac_dong, danh_sach_ket_qua


def dinh_dang_stack_hanoi(ngan_xep: Sequence[tuple[Any, ...]]) -> str:
    """Biểu diễn trạng thái ngăn xếp mô phỏng lời gọi Tháp Hà Nội."""
    ket_qua: list[str] = []
    for item in ngan_xep:
        if item[0] == "di_chuyen":
            _, dia, nguon, dich = item
            ket_qua.append(f"di({dia}:{nguon}->{dich})")
        else:
            _, so_dia, nguon, dich, _ = item
            ket_qua.append(f"goi({so_dia}:{nguon}->{dich})")
    return " ".join(ket_qua)


def thap_ha_noi_khu_de_quy(
    n: int,
    nguon: str = "A",
    dich: str = "C",
    trung_gian: str = "B",
) -> tuple[int, list[tuple[str, str, str, str]]]:
    """Khử đệ quy bài toán Tháp Hà Nội bằng ngăn xếp (Stack) tường minh."""
    ngan_xep: list[tuple[Any, ...]] = [("goi", n, nguon, dich, trung_gian)]
    so_buoc = 0
    cac_dong: list[tuple[str, str, str, str]] = []

    while ngan_xep:
        cong_viec = ngan_xep.pop()
        loai = cong_viec[0]

        if loai == "di_chuyen":
            _, dia, cot_nguon, cot_dich = cong_viec
            so_buoc += 1
            cac_dong.append((
                str(so_buoc),
                f"Đĩa {dia}",
                f"{cot_nguon} -> {cot_dich}",
                dinh_dang_stack_hanoi(ngan_xep),
            ))
        else:
            _, so_dia, cot_nguon, cot_dich, cot_tg = cong_viec
            if so_dia == 1:
                ngan_xep.append(("di_chuyen", 1, cot_nguon, cot_dich))
            else:
                # Đẩy ngược thứ tự (3 -> 2 -> 1) vì Stack là LIFO
                ngan_xep.append(("goi", so_dia - 1, cot_tg, cot_dich, cot_nguon))
                ngan_xep.append(("di_chuyen", so_dia, cot_nguon, cot_dich))
                ngan_xep.append(("goi", so_dia - 1, cot_nguon, cot_tg, cot_dich))

    return so_buoc, cac_dong


def demo_chuong_1() -> None:
    """Chạy minh họa trọn vẹn Chương 1 (4 bài toán)."""
    in_tieu_de_phan("BÁO CÁO 1 — CHƯƠNG 1: ĐỆ QUY & KHỬ ĐỆ QUY BẰNG STACK")

    # 1.1 Tháp Hà Nội (Đệ quy)
    n_hanoi = 3
    print(f"\n[1.1] Tháp Hà Nội (Đệ quy) — Số đĩa mẫu: n = {n_hanoi}")
    t0 = time.perf_counter()
    tong_buoc, dong_hanoi = thap_ha_noi(n_hanoi, "A", "C", "B")
    dt = time.perf_counter() - t0
    in_bang(
        "BẢNG QUÁ TRÌNH THÁP HÀ NỘI (ĐỆ QUY)",
        ["Bước", "Đĩa", "Di chuyển", "Ghi chú"],
        dong_hanoi,
    )
    print(f"=> TỔNG SỐ LẦN DI CHUYỂN: {tong_buoc} | Thời gian: {dt:.10f} giây")

    # 1.2 Tính tổ hợp C(n, k) (Memoization)
    n_c, k_c = 4, 2
    print(f"\n[1.2] Tổ hợp C(n, k) (Memoization) — Mẫu: n = {n_c}, k = {k_c}")
    t0 = time.perf_counter()
    kq_c, so_goi, so_luu, dong_c = to_hop(n_c, k_c)
    dt = time.perf_counter() - t0
    in_bang(
        "BẢNG QUÁ TRÌNH TÍNH TỔ HỢP C(n, k)",
        ["Bước", "Bài toán", "Giá trị / Công thức", "Trạng thái"],
        dong_c,
    )
    print(
        f"=> KẾT QUẢ: C({n_c}, {k_c}) = {kq_c} | Số lần gọi hàm: {so_goi} "
        f"| Trạng thái đã lưu: {so_luu} | Thời gian: {dt:.10f} giây"
    )
    print("Độ phức tạp thời gian: O(n*k) | Bộ nhớ: O(n*k)")

    # 1.3 Quay lui liệt kê hoán vị
    n_hv = 3
    print(f"\n[1.3] Quay lui liệt kê hoán vị — Mẫu: n = {n_hv}")
    t0 = time.perf_counter()
    tong_hv, dong_hv, ds_hv = liet_ke_hoan_vi(n_hv)
    dt = time.perf_counter() - t0
    ly_thuyet_hv = 1
    for i in range(1, n_hv + 1):
        ly_thuyet_hv *= i
    in_bang(
        "BẢNG QUÁ TRÌNH LIỆT KÊ HOÁN VỊ (QUAY LUI)",
        ["Bước", "Thao tác", "Trạng thái", "Ghi chú"],
        dong_hv,
    )
    print(
        f"=> TỔNG SỐ HOÁN VỊ: {tong_hv} (Lý thuyết: {ly_thuyet_hv}) | "
        f"Thời gian: {dt:.10f} giây"
    )
    print(f"=> CÁC HOÁN VỊ: {', '.join('[' + hv + ']' for hv in ds_hv)}")
    print("Độ phức tạp thời gian: O(n * n!) | Bộ nhớ: O(n)")

    # 1.4 Khử đệ quy Tháp Hà Nội bằng Stack
    print(f"\n[1.4] Tháp Hà Nội (Khử đệ quy bằng Stack) — Mẫu: n = {n_hanoi}")
    t0 = time.perf_counter()
    tong_buoc_st, dong_st = thap_ha_noi_khu_de_quy(n_hanoi, "A", "C", "B")
    dt = time.perf_counter() - t0
    in_bang(
        "BẢNG QUÁ TRÌNH THÁP HÀ NỘI (KHỬ ĐỆ QUY BẰNG STACK)",
        ["Bước", "Đĩa", "Di chuyển", "Stack còn lại"],
        dong_st,
    )
    print(
        f"=> TỔNG SỐ LẦN DI CHUYỂN: {tong_buoc_st} "
        f"(Lý thuyết: {2**n_hanoi - 1}) | Thời gian: {dt:.10f} giây"
    )
    print("Độ phức tạp thời gian: O(2^n) | Bộ nhớ: O(2^n)")


# ==============================================================================
# PHẦN 1 — BÁO CÁO 1 — CHƯƠNG 2: 4 THUẬT TOÁN SẮP XẾP, SO SÁNH & THỰC NGHIỆM
# (Selection Sort, Insertion Sort, Bubble Sort, Quick Sort)
# ==============================================================================


def selection_sort(
    arr: list[int],
    ghi_buoc: bool = False,
) -> tuple[int, int, list[tuple[str, ...]]]:
    """Sắp xếp chọn (Selection Sort) tại chỗ O(n^2), tối đa n - 1 lần đổi chỗ."""
    n = len(arr)
    so_sanh = 0
    doi_cho = 0
    cac_dong: list[tuple[str, ...]] = []

    for i in range(n - 1):
        vi_tri_nho_nhat = i
        for j in range(i + 1, n):
            so_sanh += 1
            if arr[j] < arr[vi_tri_nho_nhat]:
                vi_tri_nho_nhat = j

        if vi_tri_nho_nhat != i:
            arr[i], arr[vi_tri_nho_nhat] = arr[vi_tri_nho_nhat], arr[i]
            doi_cho += 1
            if ghi_buoc:
                cac_dong.append((
                    str(i + 1),
                    str(arr[i]),
                    f"Đổi chỗ vt {i} <-> vt {vi_tri_nho_nhat}",
                    str(arr.copy()),
                ))
        elif ghi_buoc:
            cac_dong.append((
                str(i + 1),
                str(arr[i]),
                f"Giữ nguyên tại vt {i}",
                str(arr.copy()),
            ))

    return so_sanh, doi_cho, cac_dong


def insertion_sort(
    arr: list[int],
    ghi_buoc: bool = False,
) -> tuple[int, int, list[tuple[str, ...]]]:
    """Sắp xếp chèn (Insertion Sort) tại chỗ, ổn định; tốt nhất O(n), TB O(n^2)."""
    so_sanh = 0
    dich_chuyen = 0
    cac_dong: list[tuple[str, ...]] = []

    for i in range(1, len(arr)):
        khoa = arr[i]
        j = i - 1
        so_dich_buoc = 0

        while j >= 0:
            so_sanh += 1
            if arr[j] > khoa:
                arr[j + 1] = arr[j]
                dich_chuyen += 1
                so_dich_buoc += 1
                j -= 1
            else:
                break

        arr[j + 1] = khoa

        if ghi_buoc:
            thao_tac = (
                f"Dịch {so_dich_buoc} phần tử, chèn vào vị trí {j + 1}"
                if so_dich_buoc > 0
                else f"Giữ nguyên tại vị trí {i}"
            )
            cac_dong.append((str(i), str(khoa), thao_tac, str(arr.copy())))

    return so_sanh, dich_chuyen, cac_dong


def bubble_sort(
    arr: list[int],
    ghi_buoc: bool = False,
) -> tuple[int, int, list[tuple[str, ...]]]:
    """Sắp xếp nổi bọt (Bubble Sort) có cờ dừng sớm; tốt nhất O(n), TB O(n^2)."""
    n = len(arr)
    so_sanh = 0
    doi_cho = 0
    cac_dong: list[tuple[str, ...]] = []

    for i in range(n - 1):
        da_doi_cho = False
        cac_doi_cho: list[str] = []

        for j in range(n - 1 - i):
            so_sanh += 1
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                if ghi_buoc:
                    cac_doi_cho.append(f"({arr[j + 1]} <-> {arr[j]})")
                doi_cho += 1
                da_doi_cho = True

        if ghi_buoc:
            mo_ta = (
                ", ".join(cac_doi_cho)
                if da_doi_cho
                else "Không đổi chỗ (đã sắp xếp)"
            )
            cac_dong.append((str(i + 1), mo_ta, str(arr.copy())))

        if not da_doi_cho:
            break

    return so_sanh, doi_cho, cac_dong


def quick_sort(
    arr: list[int],
    ghi_buoc: bool = False,
) -> tuple[int, int, list[tuple[str, ...]]]:
    """Sắp xếp nhanh (Quick Sort — phân hoạch Lomuto); TB O(n log n), xấu nhất O(n^2)."""
    so_sanh = 0
    hoan_doi = 0
    so_buoc = 0
    cac_dong: list[tuple[str, ...]] = []

    def _sap_xep(trai: int, phai: int) -> None:
        nonlocal so_sanh, hoan_doi, so_buoc
        if trai < phai:
            chot = arr[phai]
            i = trai - 1

            for j in range(trai, phai):
                so_sanh += 1
                if arr[j] <= chot:
                    i += 1
                    if i != j:
                        arr[i], arr[j] = arr[j], arr[i]
                        hoan_doi += 1

            if i + 1 != phai:
                arr[i + 1], arr[phai] = arr[phai], arr[i + 1]
                hoan_doi += 1

            vi_tri_chot = i + 1
            if ghi_buoc:
                so_buoc += 1
                cac_dong.append((
                    str(so_buoc),
                    f"[{trai}..{phai}]",
                    f"{chot} -> vt {vi_tri_chot}",
                    str(arr.copy()),
                ))

            _sap_xep(trai, vi_tri_chot - 1)
            _sap_xep(vi_tri_chot + 1, phai)

    _sap_xep(0, len(arr) - 1)
    return so_sanh, hoan_doi, cac_dong


CAC_THUAT_TOAN_SAP_XEP: list[
    tuple[str, Callable[[list[int], bool], tuple[int, int, list[tuple[str, ...]]]]]
] = [
    ("Selection Sort", selection_sort),
    ("Insertion Sort", insertion_sort),
    ("Bubble Sort", bubble_sort),
    ("Quick Sort", quick_sort),
]


def demo_4_thuat_toan_sap_xep() -> None:
    """Minh họa riêng từng thuật toán sắp xếp trên dữ liệu mẫu chuẩn."""
    mau_coban = [5, 1, 4, 2, 8]
    mau_quick = [10, 7, 8, 9, 1, 5]

    cau_hinh = [
        ("Selection Sort", selection_sort, mau_coban, ["Bước", "Nhỏ nhất", "Thao tác", "Mảng sau bước"]),
        ("Insertion Sort", insertion_sort, mau_coban, ["Bước", "Khóa", "Thao tác", "Mảng sau bước"]),
        ("Bubble Sort", bubble_sort, mau_coban, ["Bước", "Các cặp đổi chỗ", "Mảng sau bước"]),
        ("Quick Sort", quick_sort, mau_quick, ["Bước", "Đoạn", "Chốt -> Vị trí", "Mảng sau phân hoạch"]),
    ]

    for idx, (ten, ham, du_lieu, cot) in enumerate(cau_hinh, start=1):
        arr = du_lieu.copy()
        print(f"\n[2.{idx}] {ten} — Mảng ban đầu: {du_lieu}")
        t0 = time.perf_counter()
        so_sanh, thao_tac, cac_dong = ham(arr, True)
        dt = time.perf_counter() - t0
        in_bang(f"BẢNG QUÁ TRÌNH SẮP XẾP ({ten.upper()})", cot, cac_dong)
        print(
            f"=> MẢNG SAU SẮP XẾP: {arr} | So sánh: {so_sanh} | "
            f"Đổi chỗ/Dịch: {thao_tac} | Thời gian: {dt:.10f} giây"
        )


def so_sanh_4_giai_thuat(mang_goc: list[int] | None = None) -> None:
    """So sánh trực tiếp 4 thuật toán sắp xếp trên cùng một mảng đầu vào."""
    if mang_goc is None:
        mang_goc = [64, 25, 12, 22, 11, 90, 34]

    print(f"\n[2.5] So sánh 4 giải thuật sắp xếp — Mảng mẫu: {mang_goc}")
    mang_chuan = sorted(mang_goc)
    dong_tong_ket: list[tuple[str, str, str, str, str]] = []

    for ten, ham in CAC_THUAT_TOAN_SAP_XEP:
        arr = mang_goc.copy()
        t0 = time.perf_counter()
        so_sanh, thao_tac, _ = ham(arr, False)
        dt = time.perf_counter() - t0
        dung = arr == mang_chuan
        dong_tong_ket.append((
            ten,
            str(so_sanh),
            str(thao_tac),
            f"{dt:.10f}",
            "Đúng" if dung else "Sai",
        ))

    in_bang(
        "BẢNG KẾT QUẢ SO SÁNH 4 THUẬT TOÁN SẮP XẾP",
        ["Thuật toán", "So sánh", "Đổi chỗ/Dịch", "Thời gian (giây)", "Kết quả"],
        dong_tong_ket,
    )
    print("=> MẢNG SAU SẮP XẾP TỔNG KẾT:", mang_chuan)
    print("Độ phức tạp: Selection O(n^2) | Insertion/Bubble O(n^2) (tốt nhất O(n)) | Quick TB O(n log n)")


def benchmark_4_giai_thuat(
    kich_thuoc_list: tuple[int, ...] = (100, 500, 1000, 2000, 3000),
    seed: int = 42,
) -> dict[int, dict[str, dict[str, Any]]]:
    """Thực nghiệm mở rộng 4 thuật toán sắp xếp với n = 100..3.000 (seed = 42)."""
    in_tieu_de_phan(f"THỰC NGHIỆM 4 GIẢI THUẬT SẮP XẾP (n = {kich_thuoc_list[0]}..{kich_thuoc_list[-1]:,}, seed = {seed})")
    print(
        f"{'n':>6} | {'Thuật toán':<15} | {'So sánh':>12} | "
        f"{'Đổi chỗ/Dịch':>14} | {'Thời gian (ms)':>14} | {'KT'}"
    )
    print("-" * 80)

    ket_qua: dict[int, dict[str, dict[str, Any]]] = {}
    for n in kich_thuoc_list:
        rng = random.Random(seed)
        mang_goc = [rng.randint(1, 100000) for _ in range(n)]
        mang_chuan = sorted(mang_goc)
        ket_qua[n] = {}
        for ten, ham in CAC_THUAT_TOAN_SAP_XEP:
            arr = mang_goc.copy()
            t0 = time.perf_counter()
            so_sanh, thao_tac, _ = ham(arr, False)
            thoi_gian_ms = (time.perf_counter() - t0) * 1000.0
            dung = arr == mang_chuan
            ket_qua[n][ten] = {
                "so_sanh": so_sanh,
                "thao_tac": thao_tac,
                "ms": thoi_gian_ms,
                "dung": dung,
            }
            print(
                f"{n:>6,} | {ten:<15} | {so_sanh:>12,} | {thao_tac:>14,} | "
                f"{thoi_gian_ms:>11.2f} ms | {'OK' if dung else 'SAI'}"
            )
        print("-" * 80)

    n_max = kich_thuoc_list[-1]
    t_quick = ket_qua[n_max]["Quick Sort"]["ms"]
    t_bubble = ket_qua[n_max]["Bubble Sort"]["ms"]
    if t_quick > 0:
        print(
            f"=> Tại n = {n_max:,}: Quick Sort ({t_quick:.2f} ms) nhanh hơn "
            f"Bubble Sort ({t_bubble:.2f} ms) ~ {t_bubble / t_quick:.1f} lần!"
        )
    return ket_qua


def demo_chuong_2() -> None:
    """Chạy minh họa trọn vẹn Chương 2 (4 thuật toán + so sánh trực quan)."""
    in_tieu_de_phan("BÁO CÁO 1 — CHƯƠNG 2: 4 THUẬT TOÁN SẮP XẾP & SO SÁNH")
    demo_4_thuat_toan_sap_xep()
    so_sanh_4_giai_thuat()


# ==============================================================================
# PHẦN 1 — BÁO CÁO 1 — CHƯƠNG 3: NGĂN XẾP (MẢNG & DSLK) & BIỂU THỨC
# (Ngăn xếp, Trung tố -> Hậu tố, Định giá trị Hậu tố, Biểu thức biến chữ 4a)
# ==============================================================================


class NganXepMang:
    """Ngăn xếp cài đặt bằng mảng động (list Python) — Push/Pop/Peek O(1)."""

    def __init__(self) -> None:
        self.mang: list[Any] = []

    def push(self, gia_tri: Any) -> None:
        self.mang.append(gia_tri)

    def pop(self) -> Any:
        if self.is_empty():
            return None
        return self.mang.pop()

    def peek(self) -> Any:
        if self.is_empty():
            return None
        return self.mang[-1]

    def is_empty(self) -> bool:
        return len(self.mang) == 0

    def hien_thi(self) -> str:
        return " ".join(str(x) for x in self.mang)


class Node:
    """Nút trong danh sách liên kết đơn cho ngăn xếp."""

    def __init__(self, gia_tri: Any) -> None:
        self.gia_tri = gia_tri
        self.next: Node | None = None


class NganXepLienKet:
    """Ngăn xếp cài đặt bằng danh sách liên kết đơn — Push/Pop/Peek O(1) tuyệt đối."""

    def __init__(self) -> None:
        self.dinh: Node | None = None

    def push(self, gia_tri: Any) -> None:
        nut_moi = Node(gia_tri)
        nut_moi.next = self.dinh
        self.dinh = nut_moi

    def pop(self) -> Any:
        if self.is_empty() or self.dinh is None:
            return None
        gia_tri = self.dinh.gia_tri
        self.dinh = self.dinh.next
        return gia_tri

    def peek(self) -> Any:
        if self.is_empty() or self.dinh is None:
            return None
        return self.dinh.gia_tri

    def is_empty(self) -> bool:
        return self.dinh is None

    def hien_thi(self) -> str:
        hien_tai = self.dinh
        phan_tu: list[str] = []
        while hien_tai is not None:
            phan_tu.append(str(hien_tai.gia_tri))
            hien_tai = hien_tai.next
        return " ".join(phan_tu)


def chay_mau_ngan_xep(
    ten_phuong_phap: str,
    ngan_xep: NganXepMang | NganXepLienKet,
    thao_tac_mau: Sequence[tuple[str, Any]],
    nhan_stack: str,
) -> None:
    """Chạy kịch bản mẫu Push/Peek/Pop và in bảng trạng thái ngăn xếp."""
    t0 = time.perf_counter()
    cac_dong: list[tuple[str, str, str, str]] = []

    for so_buoc, (lenh, gia_tri) in enumerate(thao_tac_mau, start=1):
        if lenh == "push":
            ngan_xep.push(gia_tri)
            cac_dong.append((
                str(so_buoc),
                f"Push {gia_tri}",
                "Thành công",
                ngan_xep.hien_thi(),
            ))
        elif lenh == "pop":
            kq = ngan_xep.pop()
            cac_dong.append((
                str(so_buoc),
                "Pop",
                f"Lấy {kq}" if kq is not None else "Thất bại (rỗng)",
                ngan_xep.hien_thi(),
            ))
        elif lenh == "peek":
            dinh = ngan_xep.peek()
            cac_dong.append((
                str(so_buoc),
                "Peek",
                f"Đỉnh = {dinh}" if dinh is not None else "Thất bại (rỗng)",
                ngan_xep.hien_thi(),
            ))

    dt = time.perf_counter() - t0
    in_bang(
        f"BẢNG QUÁ TRÌNH THỰC HIỆN - {ten_phuong_phap.upper()}",
        ["Bước", "Thao tác", "Kết quả", nhan_stack],
        cac_dong,
    )
    print(f"=> TRẠNG THÁI CUỐI ({ten_phuong_phap}): {ngan_xep.hien_thi()} | Thời gian: {dt:.10f} giây")


# --- 3.2 & 3.3: Chuyển Trung tố -> Hậu tố & Định giá trị biểu thức Hậu tố ---

TOAN_TU_HOP_LE = {"+", "-", "*", "/", "%", "^"}


def do_uu_tien(toan_tu: str) -> int:
    """Trả về mức độ ưu tiên của toán tử số học."""
    if toan_tu in {"+", "-"}:
        return 1
    if toan_tu in {"*", "/", "%"}:
        return 2
    if toan_tu == "^":
        return 3
    return 0


def la_toan_tu(ky_tu: str) -> bool:
    """Kiểm tra ký tự có phải toán tử hỗ trợ hay không."""
    return ky_tu in TOAN_TU_HOP_LE


def trung_to_sang_hau_to(
    bieu_thuc: str,
) -> tuple[list[str], int, list[tuple[str, str, str]]]:
    """Chuyển biểu thức số trung tố sang hậu tố (thuật toán Shunting-Yard) O(n)."""
    ngan_xep: list[str] = []
    hau_to: list[str] = []
    so_buoc = 0
    cac_dong: list[tuple[str, str, str]] = []

    cac_ky_tu = bieu_thuc.replace(" ", "")
    i = 0
    while i < len(cac_ky_tu):
        ky_tu = cac_ky_tu[i]

        if ky_tu.isdigit():
            so = ""
            while i < len(cac_ky_tu) and (
                cac_ky_tu[i].isdigit() or cac_ky_tu[i] == "."
            ):
                so += cac_ky_tu[i]
                i += 1
            hau_to.append(so)
            so_buoc += 1
            cac_dong.append((so, " ".join(hau_to), " ".join(ngan_xep)))
            continue

        if ky_tu == "(":
            ngan_xep.append(ky_tu)
            so_buoc += 1
            cac_dong.append((ky_tu, " ".join(hau_to), " ".join(ngan_xep)))

        elif ky_tu == ")":
            while ngan_xep and ngan_xep[-1] != "(":
                hau_to.append(ngan_xep.pop())
            if not ngan_xep:
                raise ValueError("Biểu thức sai dấu ngoặc!")
            ngan_xep.pop()
            so_buoc += 1
            cac_dong.append((ky_tu, " ".join(hau_to), " ".join(ngan_xep)))

        elif la_toan_tu(ky_tu):
            while (
                ngan_xep
                and ngan_xep[-1] != "("
                and (
                    do_uu_tien(ngan_xep[-1]) > do_uu_tien(ky_tu)
                    or (
                        do_uu_tien(ngan_xep[-1]) == do_uu_tien(ky_tu)
                        and ky_tu != "^"
                    )
                )
            ):
                hau_to.append(ngan_xep.pop())
            ngan_xep.append(ky_tu)
            so_buoc += 1
            cac_dong.append((ky_tu, " ".join(hau_to), " ".join(ngan_xep)))

        else:
            raise ValueError(f"Ký tự không hợp lệ: {ky_tu}")

        i += 1

    if ngan_xep:
        while ngan_xep:
            if ngan_xep[-1] == "(":
                raise ValueError("Biểu thức sai dấu ngoặc!")
            hau_to.append(ngan_xep.pop())
            so_buoc += 1
        cac_dong.append(("(Hết)", " ".join(hau_to), ""))

    return hau_to, so_buoc, cac_dong


def tinh_toan(so_1: float, so_2: float, toan_tu: str) -> float:
    """Thực hiện phép toán hai ngôi cơ bản."""
    if toan_tu == "+":
        return so_1 + so_2
    if toan_tu == "-":
        return so_1 - so_2
    if toan_tu == "*":
        return so_1 * so_2
    if toan_tu == "/":
        if so_2 == 0:
            raise ZeroDivisionError("Không thể chia cho 0!")
        return so_1 / so_2
    if toan_tu == "%":
        if so_2 == 0:
            raise ZeroDivisionError("Không thể chia cho 0!")
        return so_1 % so_2
    if toan_tu == "^":
        return so_1**so_2
    raise ValueError(f"Toán tử không hợp lệ: {toan_tu}")


def tinh_hau_to(bieu_thuc: str) -> tuple[float, int, list[tuple[str, str, str]]]:
    """Định giá trị biểu thức hậu tố (RPN) bằng ngăn xếp O(n)."""
    ngan_xep: list[float] = []
    so_buoc = 0
    cac_dong: list[tuple[str, str, str]] = []

    for phan_tu in bieu_thuc.split():
        so_buoc += 1
        if not la_toan_tu(phan_tu):
            try:
                gia_tri = float(phan_tu)
            except ValueError as err:
                raise ValueError(f"Toán hạng không hợp lệ: {phan_tu}") from err
            ngan_xep.append(gia_tri)
            cac_dong.append((
                phan_tu,
                f"Đẩy {gia_tri:g} vào Stack",
                " ".join(f"{x:g}" for x in ngan_xep),
            ))
        else:
            if len(ngan_xep) < 2:
                raise ValueError("Biểu thức hậu tố không hợp lệ!")
            so_2 = ngan_xep.pop()
            so_1 = ngan_xep.pop()
            ket_qua = tinh_toan(so_1, so_2, phan_tu)
            ngan_xep.append(ket_qua)
            cac_dong.append((
                phan_tu,
                f"Tính {so_1:g} {phan_tu} {so_2:g} = {ket_qua:g}",
                " ".join(f"{x:g}" for x in ngan_xep),
            ))

    if len(ngan_xep) != 1:
        raise ValueError("Biểu thức hậu tố không hợp lệ!")
    return ngan_xep[0], so_buoc, cac_dong


# --- 3.4: Mở rộng biểu thức đại số có biến chữ (4a) ---

PRIORITY_VAR = {"+": 1, "-": 1, "*": 2, "/": 2}


def is_number(token: str) -> bool:
    return bool(re.fullmatch(r"\d+(?:\.\d+)?", token))


def is_variable(token: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z_]\w*", token))


def tokenize(expression: str) -> list[str]:
    """Tách biểu thức đại số (số, biến chữ, ngoặc, toán tử) thành danh sách token."""
    tokens = re.findall(r"\d+(?:\.\d+)?|[A-Za-z_]\w*|[()+\-*/]", expression)
    if "".join(tokens) != re.sub(r"\s+", "", expression):
        raise ValueError("Biểu thức chứa ký tự không hợp lệ!")
    return tokens


def infix_to_postfix_var(expression: str) -> tuple[list[str], list[dict[str, Any]]]:
    """Chuyển biểu thức trung tố có biến chữ sang hậu tố kèm bảng lịch sử bước."""
    tokens = tokenize(expression)
    stack: list[str] = []
    output: list[str] = []
    steps: list[dict[str, Any]] = []

    for token in tokens:
        action = ""
        if is_number(token) or is_variable(token):
            output.append(token)
            action = f"Đưa {token} vào hậu tố"
        elif token == "(":
            stack.append(token)
            action = "Đẩy dấu ( vào Stack"
        elif token == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if not stack:
                raise ValueError("Ngoặc không hợp lệ!")
            stack.pop()
            action = "Lấy toán tử ra đến khi gặp dấu ("
        elif token in PRIORITY_VAR:
            while (
                stack
                and stack[-1] != "("
                and PRIORITY_VAR[stack[-1]] >= PRIORITY_VAR[token]
            ):
                output.append(stack.pop())
            stack.append(token)
            action = f"Đẩy toán tử {token} vào Stack"

        steps.append({
            "token": token,
            "action": action,
            "stack": stack.copy(),
            "output": output.copy(),
        })

    while stack:
        if stack[-1] == "(":
            raise ValueError("Ngoặc không hợp lệ!")
        operator = stack.pop()
        output.append(operator)
        steps.append({
            "token": "End",
            "action": f"Lấy {operator} ra khỏi Stack",
            "stack": stack.copy(),
            "output": output.copy(),
        })

    return output, steps


def evaluate_postfix_var(
    postfix: Sequence[str],
    variables: dict[str, float],
) -> tuple[float, list[dict[str, Any]]]:
    """Tính giá trị biểu thức hậu tố có biến chữ với bảng giá trị cho trước."""
    stack: list[float] = []
    steps: list[dict[str, Any]] = []

    for token in postfix:
        if is_number(token):
            value = float(token)
            stack.append(value)
            action = f"Đẩy {token} vào Stack"
        elif is_variable(token):
            if token not in variables:
                raise ValueError(f"Chưa nhập giá trị cho biến {token}!")
            value = float(variables[token])
            stack.append(value)
            action = f"Đẩy {token} = {value:g} vào Stack"
        elif token in PRIORITY_VAR:
            if len(stack) < 2:
                raise ValueError("Biểu thức không hợp lệ!")
            b = stack.pop()
            a = stack.pop()
            result = tinh_toan(a, b, token)
            stack.append(result)
            action = f"{a:g} {token} {b:g} = {result:g}"
        else:
            raise ValueError(f"Token không hợp lệ: {token}")

        steps.append({
            "token": token,
            "action": action,
            "stack": stack.copy(),
        })

    if len(stack) != 1:
        raise ValueError("Biểu thức không hợp lệ!")
    return stack[0], steps


def demo_chuong_3() -> None:
    """Chạy minh họa trọn vẹn Chương 3 (Ngăn xếp & 3 bài toán biểu thức)."""
    in_tieu_de_phan("BÁO CÁO 1 — CHƯƠNG 3: NGĂN XẾP (MẢNG & DSLK) & BIỂU THỨC")

    # 3.1 Ngăn xếp bằng Mảng & Danh sách liên kết
    print("\n[3.1] Ngăn xếp (Mảng & Danh sách liên kết)")
    thao_tac_mau = [
        ("push", 10),
        ("push", 20),
        ("push", 30),
        ("peek", None),
        ("pop", None),
        ("pop", None),
    ]
    chay_mau_ngan_xep("1. Ngăn xếp bằng mảng", NganXepMang(), thao_tac_mau, "Stack (đáy -> đỉnh)")
    chay_mau_ngan_xep(
        "2. Ngăn xếp bằng danh sách liên kết",
        NganXepLienKet(),
        thao_tac_mau,
        "Stack (đỉnh -> đáy)",
    )
    print("=> TỔNG KẾT ĐỘ PHỨC TẠP: Push O(1) | Pop O(1) | Peek O(1)")

    # 3.2 Chuyển trung tố sang hậu tố
    print("\n[3.2] Chuyển biểu thức Trung tố -> Hậu tố")
    for ten_test, bieu_thuc in [
        ("Test 1 (Ưu tiên nhân trước cộng)", "3 + 4 * 2"),
        ("Test 2 (Có dấu ngoặc ưu tiên)", "3 + 4 * (2 - 1)"),
    ]:
        print(f"\n--- {ten_test}: {bieu_thuc} ---")
        t0 = time.perf_counter()
        kq_ht, so_buoc, dong_ht = trung_to_sang_hau_to(bieu_thuc)
        dt = time.perf_counter() - t0
        in_bang(
            f"BẢNG QUÁ TRÌNH CHUYỂN SANG HẬU TỐ — {bieu_thuc}",
            ["Ký tự", "Chuỗi Postfix", "Stack"],
            dong_ht,
        )
        print(f"=> HẬU TỐ: {' '.join(kq_ht)} | Số bước: {so_buoc} | Thời gian: {dt:.8f} giây")

    # 3.3 Định giá trị biểu thức hậu tố
    print("\n[3.3] Định giá trị biểu thức Hậu tố")
    for ten_test, bieu_thuc in [
        ("Test 1 (3 + 4 * 2)", "3 4 2 * +"),
        ("Test 2 (3 + 4 * (2 - 1))", "3 4 2 1 - * +"),
    ]:
        print(f"\n--- {ten_test}: {bieu_thuc} ---")
        t0 = time.perf_counter()
        gia_tri, so_buoc, dong_dg = tinh_hau_to(bieu_thuc)
        dt = time.perf_counter() - t0
        in_bang(
            f"BẢNG QUÁ TRÌNH ĐỊNH GIÁ TRỊ HẬU TỐ — {bieu_thuc}",
            ["Ký tự", "Thao tác", "Stack"],
            dong_dg,
        )
        print(f"=> GIÁ TRỊ: {gia_tri:g} | Số bước: {so_buoc} | Thời gian: {dt:.8f} giây")

    # 3.4 Mở rộng biểu thức đại số có biến chữ (4a)
    expression = "(a + b) * c - d / 2"
    variables: dict[str, float] = {"a": 3, "b": 5, "c": 2, "d": 8}
    print(f"\n[3.4] Mở rộng biểu thức biến chữ (4a) — Biểu thức: {expression}")
    postfix, conv_steps = infix_to_postfix_var(expression)
    rows_conv = [
        (
            str(i),
            "(Hết)" if s["token"] == "End" else str(s["token"]),
            str(s["action"]),
            " ".join(s["output"]),
            " ".join(s["stack"]),
        )
        for i, s in enumerate(conv_steps, start=1)
    ]
    in_bang(
        "BẢNG QUÁ TRÌNH CHUYỂN TRUNG TỐ -> HẬU TỐ (BIẾN CHỮ)",
        ["Bước", "Ký tự", "Thao tác", "Chuỗi Postfix", "Stack"],
        rows_conv,
    )
    print("=> BIỂU THỨC HẬU TỐ:", " ".join(postfix))

    vars_text = ", ".join(f"{name} = {val:g}" for name, val in variables.items())
    print("Giá trị các biến mẫu:", vars_text)
    result, calc_steps = evaluate_postfix_var(postfix, variables)
    rows_calc = [
        (
            str(i),
            str(s["token"]),
            str(s["action"]),
            " ".join(f"{v:g}" for v in s["stack"]),
        )
        for i, s in enumerate(calc_steps, start=1)
    ]
    in_bang(
        "BẢNG QUÁ TRÌNH TÍNH GIÁ TRỊ HẬU TỐ (BIẾN CHỮ)",
        ["Bước", "Ký tự", "Thao tác", "Stack"],
        rows_calc,
    )
    print(f"=> KẾT QUẢ CUỐI CÙNG: {expression} = {result:g}")


def chay_bao_cao_1() -> None:
    """Chạy toàn bộ minh họa Báo cáo 1 (Chương 1, 2, 3)."""
    demo_chuong_1()
    demo_chuong_2()
    demo_chuong_3()


# ==============================================================================
# PHẦN 2 — BÁO CÁO 2 — ĐỀ TÀI B13: XÓA K CHỮ SỐ ĐỂ ĐƯỢC SỐ LỚN NHẤT
# (Tham lam + Ngăn xếp đơn điệu O(n), 4 tình huống, kiểm thử & hiệu năng)
# ==============================================================================


def xoa_k_chu_so(n: str, k: int) -> str:
    """Xóa đúng k chữ số của chuỗi n để thu được chuỗi số lớn nhất (O(n)).

    Args:
        n: Chuỗi không rỗng chỉ gồm các ký tự chữ số ASCII '0'..'9'.
        k: Số nguyên thỏa mãn 0 <= k < len(n).

    Returns:
        Chuỗi gồm đúng len(n) - k chữ số còn lại theo thứ tự ban đầu
        và có giá trị lớn nhất có thể.

    Raises:
        ValueError: Nếu n hoặc k không thỏa mãn ràng buộc đầu vào.
    """
    if not isinstance(n, str) or not n or any(ch < "0" or ch > "9" for ch in n):
        raise ValueError("N phải là chuỗi khác rỗng chỉ chứa chữ số '0'..'9'.")

    if isinstance(k, bool) or not isinstance(k, int) or not (0 <= k < len(n)):
        raise ValueError("Cần 0 <= k < số chữ số của N (k phải là số nguyên).")

    stack: list[str] = []
    con_lai = k

    for digit in n:
        while con_lai > 0 and stack and stack[-1] < digit:
            stack.pop()
            con_lai -= 1
        stack.append(digit)

    if con_lai > 0:
        stack = stack[:-con_lai]

    return "".join(stack)


def chuan_hoa_so_thap_phan(chuoi_so: str) -> str:
    """Định dạng chuỗi kết quả ở dạng số thập phân chuẩn (tùy chọn)."""
    if not chuoi_so:
        return "0"
    ket_qua = chuoi_so.lstrip("0")
    return ket_qua if ket_qua else "0"


def xoa_k_chu_so_vet_can(n: str, k: int) -> str:
    """Lời giải vét cạn O(C(n, k) * (n - k)) dùng để đối chiếu trên dữ liệu nhỏ."""
    if not isinstance(n, str) or not n or any(ch < "0" or ch > "9" for ch in n):
        raise ValueError("N phải là chuỗi khác rỗng chỉ chứa chữ số '0'..'9'.")
    if isinstance(k, bool) or not isinstance(k, int) or not (0 <= k < len(n)):
        raise ValueError("Cần 0 <= k < số chữ số của N.")

    do_dai_giu = len(n) - k
    if k == 0:
        return n

    tot_nhat = ""
    for chi_so in combinations(range(len(n)), do_dai_giu):
        ung_vien = "".join(n[i] for i in chi_so)
        if ung_vien > tot_nhat:
            tot_nhat = ung_vien
    return tot_nhat


DEMO_B13_CASES: list[tuple[str, int, str]] = [
    ("3759", 2, "Pop ở giữa chuỗi (3 < 7, 5 < 9)"),
    ("9871", 2, "Dãy giảm ngặt -> cắt đuôi k = 2 chữ số"),
    ("10200", 1, "Xóa '0' trước '2', giữ nguyên '00' cuối"),
    ("12a34", 1, "Đầu vào lỗi chứa ký tự 'a' -> ValueError"),
]


def demo_b13_4_tinh_huong() -> None:
    """Minh họa 4 tình huống tiêu biểu của Đề tài B13."""
    in_tieu_de_phan("BÁO CÁO 2 — ĐỀ TÀI B13: DEMO 4 TÌNH HUỐNG TIÊU BIỂU")
    for idx, (n, k, note) in enumerate(DEMO_B13_CASES, start=1):
        print(f"\n[Ca {idx}] N = {n!r}, k = {k}  |  {note}")
        try:
            ket_qua = xoa_k_chu_so(n, k)
            print(f"  -> Kết quả: {ket_qua!r}  [OK]")
        except ValueError as err:
            print(f"  -> ValueError: Dữ liệu không hợp lệ ({err})  [CAUGHT]")
    print("\nHoàn tất cả 4 tình huống kiểm chứng B13.")


def chay_kiem_thu_chuc_nang() -> list[tuple[int, str, int, str, str, bool]]:
    """Chạy 12 ca kiểm thử chức năng cơ bản và biên của Đề tài B13."""
    bo_test = [
        ("3759", 2, "79", "Ví dụ chính, có pop ở giữa"),
        ("9871", 2, "98", "Dãy giảm, xóa ở cuối"),
        ("1111", 2, "11", "Các chữ số bằng nhau"),
        ("12345", 2, "345", "Dãy tăng, pop liên tiếp"),
        ("100", 1, "10", "Có chữ số 0 ở cuối"),
        ("10200", 1, "1200", "Chữ số 0 xen kẽ"),
        ("7654321", 3, "7654", "Dãy giảm liên tục"),
        ("123456", 0, "123456", "Không xóa chữ số nào (k = 0)"),
        ("1000", 3, "1", "Xóa hết phần đuôi, giữ chữ số đầu"),
        ("9", 0, "9", "Chuỗi độ dài tối thiểu n = 1, k = 0"),
        ("492817", 3, "987", "Dãy hỗn hợp nhiều đỉnh và đáy"),
        ("00120", 2, "120", "Chuỗi có số 0 đứng đầu"),
    ]
    ket_qua: list[tuple[int, str, int, str, str, bool]] = []
    for stt, (n, k, ky_vong, ghi_chu) in enumerate(bo_test, start=1):
        thuc_te = xoa_k_chu_so(n, k)
        dat = thuc_te == ky_vong
        ket_qua.append((stt, n, k, ky_vong, thuc_te, dat))
        assert dat, f"Test {stt} ({ghi_chu}) thất bại: {thuc_te} != {ky_vong}"
    return ket_qua


def chay_kiem_thu_khong_hop_le() -> list[tuple[str, Any, Any, bool]]:
    """Kiểm tra cơ chế từ chối 9 trường hợp đầu vào vi phạm đặc tả."""
    ca_loi: list[tuple[str, Any, Any]] = [
        ("N rỗng", "", 0),
        ("N chứa chữ cái", "12a34", 1),
        ("N chứa dấu âm", "-1234", 1),
        ("N chứa khoảng trắng", "12 34", 1),
        ("k âm", "1234", -1),
        ("k bằng độ dài N", "1234", 4),
        ("k lớn hơn độ dài N", "1234", 5),
        ("k là số thực", "1234", 1.5),
        ("k là kiểu bool", "1234", True),
    ]
    ket_qua: list[tuple[str, Any, Any, bool]] = []
    for mo_ta, n_val, k_val in ca_loi:
        da_bat_loi = False
        try:
            xoa_k_chu_so(n_val, k_val)
        except ValueError:
            da_bat_loi = True
        assert da_bat_loi, f"Không bắt được lỗi: {mo_ta}"
        ket_qua.append((mo_ta, n_val, k_val, da_bat_loi))
    return ket_qua


def chay_kiem_chung_vet_can(do_dai_max: int = 7, bang_chu: str = "0123") -> int:
    """Đối chiếu Stack với vét cạn trên toàn bộ chuỗi độ dài 1..do_dai_max."""
    tong_ca = 0
    for do_dai in range(1, do_dai_max + 1):
        for tup in product(bang_chu, repeat=do_dai):
            n = "".join(tup)
            for k in range(do_dai):
                kq_stack = xoa_k_chu_so(n, k)
                kq_vet_can = xoa_k_chu_so_vet_can(n, k)
                assert kq_stack == kq_vet_can, f"Sai khác tại N={n}, k={k}"
                tong_ca += 1
    return tong_ca


def chay_bo_kiem_thu_b13(gom_vet_can: bool = True) -> None:
    """Chạy toàn bộ bộ kiểm thử cho Đề tài B13."""
    in_tieu_de_phan("BÁO CÁO 2 — ĐỀ TÀI B13: BỘ KIỂM THỬ TOÀN DIỆN")
    kq_cn = chay_kiem_thu_chuc_nang()
    print(f"[PASS] Kiểm thử chức năng: {len(kq_cn)}/{len(kq_cn)} ca đạt.")
    kq_loi = chay_kiem_thu_khong_hop_le()
    print(f"[PASS] Kiểm thử đầu vào không hợp lệ: {len(kq_loi)}/{len(kq_loi)} ca bắt đúng lỗi.")
    if gom_vet_can:
        t0 = time.perf_counter()
        tong_vc = chay_kiem_chung_vet_can(do_dai_max=7, bang_chu="0123")
        dt = time.perf_counter() - t0
        print(
            f"[PASS] Kiểm chứng vét cạn (độ dài 1..7, bảng '0123'): "
            f"{tong_vc:,} trường hợp trùng khớp ({dt:.2f}s)."
        )


def do_hieu_nang_b13(
    kich_thuoc_list: tuple[int, ...] = (
        1_000,
        5_000,
        10_000,
        25_000,
        50_000,
        75_000,
        100_000,
    ),
    so_lan_lap: int = 10,
) -> dict[str, list[dict[str, Any]]]:
    """Đo thời gian thực thi (tách riêng với đo bộ nhớ đỉnh) trên n đến 100.000."""
    rng = random.Random(42)
    ket_qua: dict[str, list[dict[str, Any]]] = {
        "giam_dan_lap": [],
        "tang_dan_lap": [],
        "ngau_nhien": [],
    }

    for n in kich_thuoc_list:
        k = n // 2
        cac_bo = {
            "giam_dan_lap": ("9876543210" * ((n + 9) // 10))[:n],
            "tang_dan_lap": ("0123456789" * ((n + 9) // 10))[:n],
            "ngau_nhien": "".join(rng.choice("0123456789") for _ in range(n)),
        }

        for loai, chuoi in cac_bo.items():
            _ = xoa_k_chu_so(chuoi, k)  # Warm-up

            thoi_gian: list[float] = []
            do_dai_kq = 0
            for _ in range(so_lan_lap):
                t0 = time.perf_counter()
                kq = xoa_k_chu_so(chuoi, k)
                dt = time.perf_counter() - t0
                do_dai_kq = len(kq)
                assert do_dai_kq == n - k
                thoi_gian.append(dt)

            tracemalloc.start()
            _ = xoa_k_chu_so(chuoi, k)
            _, bo_nho_dinh = tracemalloc.get_traced_memory()
            tracemalloc.stop()

            thoi_gian.sort()
            ket_qua[loai].append({
                "n": n,
                "k": k,
                "len_out": do_dai_kq,
                "median_s": thoi_gian[len(thoi_gian) // 2],
                "mean_s": sum(thoi_gian) / len(thoi_gian),
                "min_s": thoi_gian[0],
                "peak_bytes": bo_nho_dinh,
            })

    return ket_qua


def do_so_sanh_vet_can(
    kich_thuoc_nho: tuple[int, ...] = (8, 10, 12, 14, 16, 18, 20),
) -> list[dict[str, Any]]:
    """So sánh thời gian thực tế giữa vét cạn và Stack trên kích thước nhỏ."""
    ket_qua: list[dict[str, Any]] = []
    for n in kich_thuoc_nho:
        chuoi = ("3759182640" * ((n + 9) // 10))[:n]
        k = n // 2

        t0 = time.perf_counter()
        kq_vc = xoa_k_chu_so_vet_can(chuoi, k)
        dt_vc = time.perf_counter() - t0

        t0 = time.perf_counter()
        kq_st = xoa_k_chu_so(chuoi, k)
        dt_st = time.perf_counter() - t0

        assert kq_vc == kq_st
        ket_qua.append({"n": n, "k": k, "vet_can_s": dt_vc, "stack_s": dt_st})
    return ket_qua


def chay_benchmark_b13() -> None:
    """In kết quả đo hiệu năng B13 đến n = 100.000 và so sánh với vét cạn."""
    in_tieu_de_phan("BÁO CÁO 2 — ĐỀ TÀI B13: ĐO HIỆU NĂNG ĐẾN n = 100.000")
    print(
        f"Python: {sys.version.split()[0]} | OS: {platform.platform()} | "
        f"CPU: {platform.processor()}"
    )
    du_lieu = do_hieu_nang_b13()
    for loai, dong in du_lieu.items():
        print(f"\n--- Loại dữ liệu: {loai} ---")
        for r in dong:
            print(
                f"n={r['n']:>7,}, k={r['k']:>6,}, len_out={r['len_out']:>6,}, "
                f"median={r['median_s']:.6f}s, mean={r['mean_s']:.6f}s, "
                f"peak_mem={r['peak_bytes'] / 1024:.1f} KB"
            )
    print("\n--- So sánh Vét cạn vs Stack (n nhỏ) ---")
    for r in do_so_sanh_vet_can():
        print(
            f"n={r['n']:>2}, k={r['k']:>2}, "
            f"vet_can={r['vet_can_s']:.6f}s, stack={r['stack_s']:.6f}s"
        )


def nhap_va_giai_b13() -> None:
    """Chế độ nhập N, k từ bàn phím để giải trực tiếp Đề tài B13."""
    try:
        n = input("Nhập N: ").strip()
        k_str = input("Nhập k: ").strip()
        if (
            not k_str
            or (k_str[0] == "-" and not k_str[1:].isdigit())
            or (k_str[0] != "-" and not k_str.isdigit())
        ):
            raise ValueError("k phải là số nguyên.")
        k = int(k_str)
        kq = xoa_k_chu_so(n, k)
        print(f"Kết quả: {kq}")
        chuan = chuan_hoa_so_thap_phan(kq)
        if chuan != kq:
            print(f"Dạng số thập phân chuẩn (tùy chọn): {chuan}")
    except ValueError as loi:
        print("Dữ liệu không hợp lệ:", loi)
    except (EOFError, KeyboardInterrupt):
        print("\nĐã hủy nhập dữ liệu.")


# ==============================================================================
# GIAO DIỆN DÒNG LỆNH (CLI) & MENU TƯƠNG TÁC
# ==============================================================================


def chay_menu_tuong_tac() -> None:
    """Hiển thị menu tương tác khi chạy trực tiếp không truyền tham số."""
    while True:
        in_tieu_de_phan("CTDL & GT — NHÓM 10 (LỚP 66K(AI), ĐH VINH) — MENU CHÍNH")
        print("  1. Báo cáo 1 — Chương 1: Đệ quy & Khử đệ quy bằng Stack")
        print("  2. Báo cáo 1 — Chương 2: 4 Thuật toán Sắp xếp & So sánh trực quan")
        print("  3. Báo cáo 1 — Chương 2: Thực nghiệm mở rộng 4 thuật toán (n = 100..3.000)")
        print("  4. Báo cáo 1 — Chương 3: Ngăn xếp (Mảng & DSLK) & Biểu thức")
        print("  5. Báo cáo 2 (B13) — Demo 4 tình huống tiêu biểu (3759, 9871, 10200, 12a34)")
        print("  6. Báo cáo 2 (B13) — Nhập N, k từ bàn phím để giải trực tiếp")
        print("  7. Báo cáo 2 (B13) — Bộ kiểm thử đầy đủ (12 + 9 + 145.636 ca vét cạn)")
        print("  8. Báo cáo 2 (B13) — Đo hiệu năng đến n = 100.000 & so sánh vét cạn")
        print("  9. Chạy toàn bộ minh họa Báo cáo 1 + Báo cáo 2")
        print("  0. Thoát")

        try:
            chon = input("\nChọn chức năng (0-9): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nTạm biệt!")
            break

        if chon == "0":
            print("Tạm biệt!")
            break
        elif chon == "1":
            demo_chuong_1()
        elif chon == "2":
            demo_chuong_2()
        elif chon == "3":
            benchmark_4_giai_thuat()
        elif chon == "4":
            demo_chuong_3()
        elif chon == "5":
            demo_b13_4_tinh_huong()
        elif chon == "6":
            nhap_va_giai_b13()
        elif chon == "7":
            chay_bo_kiem_thu_b13(gom_vet_can=True)
        elif chon == "8":
            chay_benchmark_b13()
        elif chon == "9":
            chay_bao_cao_1()
            demo_b13_4_tinh_huong()
        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập số từ 0 đến 9.")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description=(
            "CTDL & GT — Nhóm 10 (66K(AI), ĐH Vinh): Hợp nhất toàn bộ mã nguồn "
            "Báo cáo 1 (Chương 1, 2, 3) & Báo cáo 2 (Đề tài B13)."
        )
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Chạy minh họa trọn vẹn Báo cáo 1 + Báo cáo 2 (4 tình huống B13)",
    )
    parser.add_argument(
        "--bc1",
        action="store_true",
        help="Chạy minh họa Báo cáo 1 (Chương 1, 2, 3)",
    )
    parser.add_argument(
        "--bc2",
        action="store_true",
        help="Chạy minh họa Báo cáo 2 (4 tình huống B13 + kiểm thử nhanh)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Chạy demo 4 tình huống tiêu biểu B13 (3759, 9871, 10200, 12a34)",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Chạy bộ kiểm thử đầy đủ B13 (12 chức năng + 9 lỗi + 145.636 vét cạn)",
    )
    parser.add_argument(
        "--bench",
        action="store_true",
        help="Chạy thực nghiệm hiệu năng BC1 (4 thuật toán sắp xếp) + BC2 (n = 100.000)",
    )

    args = parser.parse_args(argv)
    da_chon_co = any(
        [args.all, args.bc1, args.bc2, args.demo, args.test, args.bench]
    )

    if not da_chon_co:
        chay_menu_tuong_tac()
        return

    if args.all:
        chay_bao_cao_1()
        demo_b13_4_tinh_huong()
    else:
        if args.bc1:
            chay_bao_cao_1()
        if args.bc2:
            demo_b13_4_tinh_huong()
            chay_bo_kiem_thu_b13(gom_vet_can=False)
        if args.demo and not args.bc2:
            demo_b13_4_tinh_huong()

    if args.test:
        chay_bo_kiem_thu_b13(gom_vet_can=True)

    if args.bench:
        benchmark_4_giai_thuat()
        chay_benchmark_b13()


if __name__ == "__main__":
    main()
