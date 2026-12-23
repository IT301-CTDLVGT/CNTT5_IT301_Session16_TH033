# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem suất chiếu** | Lựa chọn menu phụ `sub_choice` (`str`: `"1"` hoặc `"2"`) | In từng dòng `<mã> \| <giờ> \| <tên phim> \| <k> ghế trống` (nếu `k == 0` thì in `Hết vé`), cuối danh sách in `(xếp xong sau <k> lượt)`. Danh sách gốc không bị thay đổi sau khi xem (Bẫy 5). Khi trùng khóa (Bẫy 1: `S1` và `S5` cùng 42 ghế), xếp theo mã tăng dần (`S1` trước `S5`). Danh sách đã xếp dừng sau 1 lượt; lệch 1 cặp kề nhau dừng sau 2 lượt (Bẫy 2). | Menu phụ nhập sai (không phải `1` hoặc `2`): `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` |
| **2. Thêm suất chiếu** | `code` (`str`), `film` (`str`), `time_text` (`str`, dạng `HH:MM` từ `08:00` đến `23:59`), `seats_text` (`str`, số nguyên `0..200`) | Lưu suất mới `[MÃ_IN_HOA, tên_phim, giờ, số_ghế]` vào cuối danh sách gốc và in `Đã thêm suất <MÃ>`. | - Mã trống hoặc trùng (không phân biệt hoa thường): `Lỗi: Mã suất trống hoặc đã có: <mã>`<br>- Tên phim rỗng/chỉ khoảng trắng: `Lỗi: Tên phim không được để trống`<br>- Giờ sai định dạng hoặc ngoài `08:00..23:59` (Bẫy 3: `07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ, rỗng): `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`<br>- Số ghế không phải số nguyên hoặc ngoài `0..200`: `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| **3. Đặt vé** | `code` (`str`, không phân biệt hoa thường), `qty_text` (`str`, số nguyên `1..10`) | Trừ `qty` vào số ghế trống của suất tương ứng trong danh sách gốc và in `Đặt vé thành công. Còn <k> ghế`. | - Mã suất không tồn tại (Bẫy 4): `Lỗi: Không có suất <mã>`<br>- Số vé không phải số nguyên hoặc ngoài `1..10` (`0`, `11`, chữ): `Lỗi: Số vé phải từ 1 đến 10`<br>- Đặt nhiều hơn số ghế còn lại hoặc suất đã hết vé: `Lỗi: Suất <mã> chỉ còn <k> ghế` (số ghế gốc không bị thay đổi) |
| **4. Thoát** | Lựa chọn menu chính `"4"` (`str`) | In `Tạm biệt!` và kết thúc vòng lặp chương trình. | Menu chính nhập sai (ngoài `1..4`): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và quay lại menu chính |

## 2. Luồng chương trình (cả menu phụ)

```text
BẮT ĐẦU
  shows <- make_shows()   // Khởi tạo 5 suất mẫu theo thứ tự nhập

  LẶP VÔ HẠN:
    In menu chính (1..4)
    choice <- đọc lựa chọn từ bàn phím (bỏ khoảng trắng hai đầu)

    NẾU choice == "1":
      In menu phụ: "1. Theo giờ chiếu", "2. Theo ghế trống"
      sub_choice <- đọc lựa chọn menu phụ
      NẾU sub_choice == "1":
        ordered, passes <- sort_shows(shows, "gio")
        In từng suất (0 ghế -> "Hết vé") và "(xếp xong sau <passes> lượt)"
      NGƯỢC LẠI NẾU sub_choice == "2":
        ordered, passes <- sort_shows(shows, "ghe")
        In từng suất (0 ghế -> "Hết vé") và "(xếp xong sau <passes> lượt)"
      NGƯỢC LẠI:
        In "Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2."

    NGƯỢC LẠI NẾU choice == "2":
      Đọc code, film, time_text, seats_text
      THỬ:
        added_code <- add_show(shows, code, film, time_text, seats_text)
        In "Đã thêm suất <added_code>"
      BẮT ValueError (error):
        In "Lỗi: <error>"

    NGƯỢC LẠI NẾU choice == "3":
      Đọc code, qty_text
      THỬ:
        remaining <- book(shows, code, qty_text)
        In "Đặt vé thành công. Còn <remaining> ghế"
      BẮT ValueError (error):
        In "Lỗi: <error>"

    NGƯỢC LẠI NẾU choice == "4":
      In "Tạm biệt!"
      THOÁT VÒNG LẶP

    NGƯỢC LẠI:
      In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
KẾT THÚC
```

Mọi lỗi nghiệp vụ được ném bằng `ValueError` từ `suat_chieu.py` và được bắt trong `main.py`, đảm bảo chương trình không bao giờ dừng đột ngột và các hàm nghiệp vụ không gọi `input()` hay `print()`.

## 3. Hàm so sánh cho hai cách xếp

Mỗi suất chiếu có cấu trúc `[mã_suất, tên_phim, giờ_chiếu, số_ghế_trống]`, tức là:
- `show[0]`: mã suất (đã viết hoa, ví dụ `"S1"`)
- `show[2]`: giờ chiếu chuẩn `HH:MM` (có số `0` ở đầu nên so sánh chuỗi theo thứ tự từ điển trùng khớp với thứ tự thời gian, ví dụ `"09:15" < "10:45" < "19:30"`)
- `show[3]`: số ghế trống (số nguyên `int`)

Hàm `comes_before(show_a, show_b, mode)` trả về `True` khi `show_a` phải đứng trước `show_b`:

1. **Chế độ `"gio"` (theo giờ chiếu tăng dần, cùng giờ theo mã tăng dần):**
   - Nếu `show_a[2] != show_b[2]`: trả về `show_a[2] < show_b[2]` (suất sớm hơn đứng trước).
   - Nếu cùng giờ chiếu: trả về `show_a[0] < show_b[0]` (mã nhỏ hơn đứng trước).
2. **Chế độ `"ghe"` (theo ghế trống giảm dần, cùng số ghế theo mã tăng dần):**
   - Nếu `show_a[3] != show_b[3]`: trả về `show_a[3] > show_b[3]` (suất nhiều ghế trống hơn đứng trước).
   - Nếu cùng số ghế trống: trả về `show_a[0] < show_b[0]` (mã nhỏ hơn đứng trước).
   - *Kiểm tra Bẫy 1:* Với `S1` (42 ghế) và `S5` (42 ghế), `show_a[3] == show_b[3] == 42` nên so sánh `"S1" < "S5"` → `True`, do đó `S1` luôn đứng trước `S5`.

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### 4.1. Giải thuật từng bước

1. Tạo bản sao độc lập `copied_shows = [show[:] for show in shows]` để không sửa lịch gốc (Bẫy 5).
2. Đặt `n = len(copied_shows)`, biến đếm lượt `passes = 0`.
3. Lặp chỉ số lượt `i` từ `0` đến `n - 2`:
   - Đặt cờ `swapped = False` và tăng `passes = passes + 1`.
   - Lặp `j` từ `0` đến `n - 2 - i`:
     - So sánh cặp kề nhau `(copied_shows[j], copied_shows[j + 1])`.
     - Nếu `comes_before(copied_shows[j + 1], copied_shows[j], mode)` là `True` (phần tử sau phải đứng trước phần tử trước):
       - Hoán đổi `copied_shows[j]` và `copied_shows[j + 1]`.
       - Đặt cờ `swapped = True`.
   - Sau khi duyệt hết lượt `i`, kiểm tra: nếu `swapped == False` thì **dừng sớm (`break`)**.
4. Trả về `(copied_shows, passes)`.

*(Khi danh sách rỗng `n = 0`, vòng lặp không chạy và trả về `([], 0)`.)*

### 4.2. Lưu đồ Bubble sort có cờ

```mermaid
flowchart TD
    Start(["Bắt đầu sort_shows(shows, mode)"]) --> Copy["Tạo bản sao copied_shows<br/>n = len(copied_shows), passes = 0, i = 0"]
    Copy --> CondOuter{"i < n - 1 ?"}
    CondOuter -- "Sai" --> Ret(["Trả về (copied_shows, passes)"])
    CondOuter -- "Đúng" --> InitPass["swapped = False<br/>passes += 1<br/>j = 0"]
    InitPass --> CondInner{"j < n - 1 - i ?"}
    CondInner -- "Đúng" --> Cmp{"comes_before(a[j+1], a[j], mode) ?"}
    Cmp -- "Đúng" --> Swap["Đổi chỗ a[j] và a[j+1]<br/>swapped = True"]
    Cmp -- "Sai" --> IncJ["j += 1"]
    Swap --> IncJ
    IncJ --> CondInner
    CondInner -- "Sai" --> CheckFlag{"swapped == False ?"}
    CheckFlag -- "Đúng (đã xếp xong)" --> Ret
    CheckFlag -- "Sai" --> IncI["i += 1"]
    IncI --> CondOuter
```

### 4.3. Chạy tay xếp theo giờ (`mode = "gio"`) trên 5 suất mẫu

Danh sách ban đầu (`n = 5`):
- `S1` (`19:30`), `S2` (`09:15`), `S3` (`14:00`), `S4` (`10:45`), `S5` (`21:50`)

**Lượt 1 (`i = 0`, duyệt `j = 0..3`, `passes = 1`, `swapped = False`):**
- `j = 0`: so sánh `S1(19:30)` và `S2(09:15)` → `09:15 < 19:30` → **đổi chỗ**, `swapped = True`
  `[S2(09:15), S1(19:30), S3(14:00), S4(10:45), S5(21:50)]`
- `j = 1`: so sánh `S1(19:30)` và `S3(14:00)` → `14:00 < 19:30` → **đổi chỗ**, `swapped = True`
  `[S2(09:15), S3(14:00), S1(19:30), S4(10:45), S5(21:50)]`
- `j = 2`: so sánh `S1(19:30)` và `S4(10:45)` → `10:45 < 19:30` → **đổi chỗ**, `swapped = True`
  `[S2(09:15), S3(14:00), S4(10:45), S1(19:30), S5(21:50)]`
- `j = 3`: so sánh `S1(19:30)` và `S5(21:50)` → đúng thứ tự → không đổi.
- **Kết thúc lượt 1:** `[S2(09:15), S3(14:00), S4(10:45), S1(19:30), S5(21:50)]`, `swapped = True` → tiếp tục.

**Lượt 2 (`i = 1`, duyệt `j = 0..2`, `passes = 2`, `swapped = False`):**
- `j = 0`: so sánh `S2(09:15)` và `S3(14:00)` → đúng thứ tự → không đổi.
- `j = 1`: so sánh `S3(14:00)` và `S4(10:45)` → `10:45 < 14:00` → **đổi chỗ**, `swapped = True`
  `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`
- `j = 2`: so sánh `S3(14:00)` và `S1(19:30)` → đúng thứ tự → không đổi.
- **Kết thúc lượt 2:** `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, `swapped = True` → tiếp tục.

**Lượt 3 (`i = 2`, duyệt `j = 0..1`, `passes = 3`, `swapped = False`):**
- `j = 0`: so sánh `S2(09:15)` và `S4(10:45)` → đúng thứ tự → không đổi.
- `j = 1`: so sánh `S4(10:45)` và `S3(14:00)` → đúng thứ tự → không đổi.
- **Kết thúc lượt 3:** `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, `swapped = False` → **dừng sớm** (không cần chạy lượt 4).

**Kết quả:** `[S2, S4, S3, S1, S5]`, tổng số lượt `passes = 3`.

### 4.4. Vì sao lượt cuối (lượt 3) không đổi chỗ mà vẫn phải chạy?

Sau khi kết thúc lượt 2, cờ `swapped` vẫn mang giá trị `True` (vì đã có phép đổi chỗ giữa `S3` và `S4`). Tại thời điểm đó, thuật toán chỉ biết chắc phần tử lớn thứ hai (`S1`) đã về đúng vị trí cuối của đoạn chưa xếp, còn phần đầu `[S2, S4, S3]` **chưa được kiểm chứng** là đã đúng thứ tự hay chưa (ví dụ nếu `S4` nhỏ hơn cả `S2` thì sau khi đổi chỗ ở lượt 2, cặp `(S2, S4)` vẫn đang bị ngược). Vì vậy, thuật toán bắt buộc phải chạy thêm lượt 3 để quét lại toàn bộ đoạn chưa cố định; chỉ khi đi hết lượt 3 mà không phát sinh bất kỳ phép hoán đổi nào (`swapped == False`), thuật toán mới có đủ bằng chứng khẳng định toàn bộ danh sách đã được sắp xếp hoàn toàn và dừng sớm.
