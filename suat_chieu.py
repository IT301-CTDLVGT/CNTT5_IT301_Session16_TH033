"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    cleaned = str(text).strip()
    error_message = "Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59"

    # Kiểm tra đúng độ dài 5 ký tự và dấu hai chấm ở giữa (HH:MM)
    if len(cleaned) != 5 or cleaned[2] != ":":
        raise ValueError(error_message)

    hour_part = cleaned[:2]
    minute_part = cleaned[3:]

    # Chỉ chấp nhận chữ số ASCII 0-9 cho giờ và phút
    if not (hour_part.isascii() and hour_part.isdigit() and minute_part.isascii() and minute_part.isdigit()):
        raise ValueError(error_message)

    hour = int(hour_part)
    minute = int(minute_part)

    # Kiểm tra miền hợp lệ từ 08:00 đến 23:59
    if not (8 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(error_message)

    return cleaned


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    normalized_code = str(code).strip().upper()
    for show in shows:
        if show[0].upper() == normalized_code:
            return show
    raise ValueError(f"Không có suất {normalized_code}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    normalized_code = str(code).strip().upper()

    # Kiểm tra mã suất rỗng hoặc đã tồn tại (không phân biệt hoa thường)
    if not normalized_code or any(show[0].upper() == normalized_code for show in shows):
        raise ValueError(f"Mã suất trống hoặc đã có: {normalized_code}")

    cleaned_film = str(film).strip()
    if not cleaned_film:
        raise ValueError("Tên phim không được để trống")

    # Kiểm tra giờ chiếu hợp lệ
    valid_time = check_time(time_text)

    # Kiểm tra số ghế trống là số nguyên từ 0 đến 200
    seats_error = "Số ghế phải là số nguyên từ 0 đến 200"
    seats_str = str(seats_text).strip()
    try:
        seats = int(seats_str)
    except ValueError as exc:
        raise ValueError(seats_error) from exc

    if not (0 <= seats <= 200):
        raise ValueError(seats_error)

    shows.append([normalized_code, cleaned_film, valid_time, seats])
    return normalized_code


def comes_before(show_a, show_b, mode):
    """Trả True nếu suất show_a đứng trước suất show_b theo chế độ mode."""
    if mode == "gio":
        # Giờ chiếu tăng dần; nếu cùng giờ thì theo mã suất tăng dần
        if show_a[2] != show_b[2]:
            return show_a[2] < show_b[2]
        return show_a[0] < show_b[0]

    if mode == "ghe":
        # Số ghế trống giảm dần; nếu cùng số ghế thì theo mã suất tăng dần
        if show_a[3] != show_b[3]:
            return show_a[3] > show_b[3]
        return show_a[0] < show_b[0]

    raise ValueError("Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.")


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    if mode not in ("gio", "ghe"):
        raise ValueError("Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.")

    # Sao chép sâu từng suất chiếu để không làm thay đổi lịch gốc
    copied_shows = [show[:] for show in shows]
    total = len(copied_shows)
    passes = 0

    # Bubble sort có cờ dừng sớm
    for i in range(total - 1):
        swapped = False
        passes += 1
        for j in range(total - 1 - i):
            if comes_before(copied_shows[j + 1], copied_shows[j], mode):
                copied_shows[j], copied_shows[j + 1] = copied_shows[j + 1], copied_shows[j]
                swapped = True
        if not swapped:
            break

    return copied_shows, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    # Tìm suất chiếu trước (không có sẽ báo lỗi Không có suất <mã>)
    target_show = find_show(shows, code)

    # Kiểm tra số lượng vé là số nguyên từ 1 đến 10
    qty_error = "Số vé phải từ 1 đến 10"
    qty_str = str(qty_text).strip()
    try:
        qty = int(qty_str)
    except ValueError as exc:
        raise ValueError(qty_error) from exc

    if not (1 <= qty <= 10):
        raise ValueError(qty_error)

    # Kiểm tra đủ ghế trống; nếu thiếu thì không thay đổi dữ liệu
    if qty > target_show[3]:
        raise ValueError(f"Suất {target_show[0]} chỉ còn {target_show[3]} ghế")

    target_show[3] -= qty
    return target_show[3]
