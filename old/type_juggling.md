# Write-up: VIBE VAULT (Type Juggling)

## 1. Thông tin thử thách
- **Tên bài:** VIBE VAULT: THE SCIENTIFIC SEAL (Type Juggling)
- **Điểm:** 100 pts
- **Mục tiêu:** Bypass hệ thống xác thực mã MD5 mà không cần biết mã số nhân viên gốc.
- **Gợi ý:** 
  - "Trong thế giới của sự lỏng lẻo, mọi thứ đôi khi đều trở về con số 0."
  - "Magic Hash"

## 2. Phân tích lỗ hổng (Type Juggling trong PHP)
PHP sử dụng toán tử so sánh lỏng lẻo `==` (Loose Comparison) thay vì so sánh chặt chẽ `===` (Strict Comparison).

Khi so sánh một chuỗi có định dạng số học (ví dụ: `0e123...`) với một số hoặc một chuỗi định dạng số khác, PHP sẽ coi đó là **Scientific Notation** (Ký hiệu khoa học) và chuyển đổi nó thành số thực.

Công thức: `$0 \times 10^x = 0$`
Vì vậy, bất kỳ chuỗi nào bắt đầu bằng `0e` và theo sau chỉ là các chữ số sẽ luôn được PHP coi là có giá trị bằng **0**.

Nếu máy chủ thực hiện kiểm tra như sau:
```php
if (md5($_POST['hash']) == "0e123456789...") {
    echo "Flag: ...";
}
```
Chúng ta chỉ cần tìm một chuỗi đầu vào sao cho sau khi băm MD5, kết quả cũng bắt đầu bằng `0e` kèm các chữ số (gọi là **Magic Hash**). Khi đó phép so sánh sẽ là `0 == 0`, kết quả trả về `true`.

## 3. Quá trình giải bài
1. Truy cập giao diện web, xác định ô nhập liệu có tên trường là `hash`.
2. Sử dụng một chuỗi "Magic Hash" nổi tiếng: `QNKCDZO`.
   - `md5('QNKCDZO')` = `0e830400451993494058024219903391`
3. Nhập `QNKCDZO` vào form và nhấn xác thực.
4. Hệ thống thực hiện phép so sánh `0e830... == 0e...` (giả định mã gốc của Admin cũng là một Magic Hash hoặc giá trị 0). Do cả hai đều được coi là `0`, hệ thống cho phép bypass.

## 4. Kết quả
**Flag nhận được:** `FLAG{type_juggling_magic_hash_0e_1337}`

## 5. Danh sách Magic Hash MD5 tham khảo
- `QNKCDZO` (MD5: 0e83040...)
- `240610708` (MD5: 0e46209...)
- `s155964671a` (MD5: 0e34276...)
- `0e215962017` (MD5: 0e29124...)
