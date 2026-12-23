# Phân tích lỗi: boarding_order (FUTA Bus Lines, thứ tự lên xe)

Mã cũ có **ba lỗi**: so sánh cả mã vé, dùng `pop(0)` làm hai list vào bị rút mất phần tử, và hai vòng `for` cuối cùng đều duyệt `app` (không bao giờ duyệt `counter`).

## 1. Chạy tay mã cũ trên kịch bản

Ban đầu: `app = [V512 07:05, V430 07:20, V601 08:00]`, `counter = [V108 07:05, V220 07:40, V305 09:10]`.

| Vòng | Cặp được so sánh | Kết quả `app[0] <= counter[0]` | `app` còn | `counter` còn | `result` |
|---|---|---|---|---|---|
| 1 | `("07:05","V512")` với `("07:05","V108")` | sai (giờ bằng nhau, so tiếp mã: "V512" > "V108") | V512, V430, V601 | V220, V305 | V108 |
| 2 | `("07:05","V512")` với `("07:40","V220")` | đúng | V430, V601 | V220, V305 | V108, V512 |
| 3 | `("07:20","V430")` với `("07:40","V220")` | đúng | V601 | V220, V305 | V108, V512, V430 |
| 4 | `("08:00","V601")` với `("07:40","V220")` | sai | V601 | V305 | …, V220 |
| 5 | `("08:00","V601")` với `("09:10","V305")` | đúng | (rỗng) | V305 | V108, V512, V430, V220, V601 |

Hết vòng 5 `app` rỗng nên `while` dừng. **Vòng `for` thứ nhất** duyệt `app` (rỗng): không thêm gì. **Vòng `for` thứ hai** cũng duyệt `app` (rỗng): không thêm gì. `counter` còn V305 nhưng không vòng nào duyệt nó, nên kết quả chỉ có 5 khách.

## 2. Vì sao V108 lên trước V512

`app[0] <= counter[0]` so hai **tuple** `(giờ, mã)`: Python so phần đầu, bằng nhau thì **so tiếp mã vé**. Cùng 07:05 nên nó so `"V512" <= "V108"` (sai vì '5' > '1'), cho quầy lên trước. Mã vé do hệ thống sinh, không có ý nghĩa thứ tự, nên không được dùng để phân định. Sửa: chỉ so giờ đặt: `app[i][0] <= counter[j][0]`; giờ bằng nhau thì `<=` đúng nên lấy ứng dụng.

## 3. Dòng làm V305 bị bỏ lại

Dòng `for time, code in app:` được viết hai lần; lần thứ hai đáng lẽ là `for time, code in counter:`. Phần còn lại của quầy không bao giờ được nối.

Lỗi này khi quầy hết trước ứng dụng **không làm mất khách** (phần còn lại nằm ở `app`, được duyệt), nhưng thay vào đó làm vé ứng dụng còn lại bị **gọi hai lần** vì hai vòng `for` cùng duyệt `app` (chạy thử bản cũ: ứng dụng `A1, A2, A3` và quầy `C1` cho `C1, A1, A2, A3, A1, A2, A3`). Tức là lỗi chỉ có hình dạng "mất khách" khi ứng dụng hết trước; còn khi quầy hết trước, nó lộ thành "gọi trùng".

## 4. Vì sao in ra 0 và 1, vì sao còn lại đúng V305

`app.pop(0)` và `counter.pop(0)` **rút phần tử khỏi chính list người gọi truyền vào**. Sau hàm: `app` đã rút hết 3 vé (còn 0); `counter` đã rút V108 và V220 (còn 1). Vé còn lại là V305 vì đó là vé duy nhất của quầy chưa bao giờ được chọn. Hệ thống đối soát đếm lại bằng `len(app)`, `len(counter)` nên ra 0 và 1 thay vì 3 và 3.

Viết lại bằng hai chỉ số `i`, `j` (xem `len_xe.py`): chỉ đọc `app[i]`, `counter[j]`, rồi nối `app[i:]` và `counter[j:]`, không sửa hai list vào.

`pop(0)` chậm vì sau khi lấy phần tử đầu, Python phải **dịch toàn bộ n − 1 phần tử còn lại sang trái một ô**: mỗi lần O(n); n lần thì O(n²). Dùng chỉ số thì mỗi bước O(1).

## 5. Lỗi ứng với bước nào của giải thuật trộn

Theo cách mình hiểu các bước: B1 khởi tạo `result` và hai chỉ số `i = j = 0`; B2 so hai phần tử đầu theo đúng tiêu chí; B3 lấy bên nhỏ hơn rồi dời chỉ số bên đó; B4 lặp đến khi một bên hết; B5 nối phần còn lại của **cả hai** bên. (Nếu thầy đánh số khác thì đối chiếu theo mô tả.)

| Lỗi | Bước |
|---|---|
| So cả mã vé thay vì chỉ giờ đặt | B2 (tiêu chí so sánh) |
| `pop(0)` thay vì chỉ số, rút phần tử khỏi list vào | B1 và B3 (phải dùng chỉ số, dời chỉ số) |
| Hai vòng `for` đều duyệt `app` | B5 (nối phần còn lại của cả hai bên) |

## 6. Sau khi sửa

Trên kịch bản: 5 phép so sánh giờ đặt (07:05=07:05 lấy ứng dụng; 07:20 > 07:05 lấy quầy; 07:20 < 07:40 lấy ứng dụng; 08:00 > 07:40 lấy quầy; 08:00 < 09:10 lấy ứng dụng, ứng dụng hết), rồi nối V305. Với m vé ứng dụng và k vé quầy: nhiều nhất m + k − 1 phép so sánh, thời gian **O(m + k)** (mỗi bước dời một chỉ số), bộ nhớ phụ O(m + k) cho list kết quả.

## 7. Đổi quy định thành "cùng giờ thì khách quầy lên trước"

Sửa đúng một ký tự: `app[i][0] <= counter[j][0]` thành `app[i][0] < counter[j][0]`. Khi giờ bằng nhau điều kiện sai, rơi vào nhánh `else` lấy quầy.

## 8. Bốn bộ dữ liệu thử (có trong `test_len_xe.py`)

| # | Đầu vào | Mong đợi | Kết quả thật (bản sửa) | Bản cũ |
|---|---|---|---|---|
| 1 | một nguồn rỗng: `app = []`, `counter = [C1 07:00, C2 08:00]`; và `app = [A1 07:00]`, `counter = []` | `[C1, C2]` và `[A1]` | giống mong đợi | `[]` (mất cả C1, C2) và `[A1, A1]` (trùng) |
| 2 | cùng giờ ở đầu: `app = [V512 07:05, …]`, `counter = [V108 07:05, …]` | V512 trước V108 | `V512, V108, V430, V220, V601, V305` | V108 trước V512 |
| 3 | quầy còn nhiều vé khi ứng dụng hết: `app = [A1 07:00]`, `counter = [C1 08:00, C2 09:00, C3 10:00]` | `[A1, C1, C2, C3]` | giống mong đợi | `[A1]` (mất C1, C2, C3) |
| 4 | ứng dụng còn nhiều khi quầy hết: `app = [A1 08:00, A2 09:00, A3 10:00]`, `counter = [C1 07:00]` | `[C1, A1, A2, A3]` | giống mong đợi | `[C1, A1, A2, A3, A1, A2, A3]` (trùng) |

(Dòng 1 bản cũ: `app` rỗng thì `while` không chạy, hai vòng `for` duyệt `app` rỗng nên quầy mất hết; còn `counter` rỗng thì `app` bị nối hai lần.)

## 9. Kiểm tra

`python len_xe.py` in đúng 3 dòng của đề; `pytest -q`: 6 test xanh (do mình tự viết vì đề không kèm test).
