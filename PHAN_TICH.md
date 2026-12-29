# Phân tích lỗi: đối soát hai khoản đặt cọc

**Mức AI: AI-0 (tự làm, không dùng AI).**

## 1. Chạy tay mã hiện tại (khoản chuyển 700)

Sổ mẫu: `amounts = [900, 350, 1250, 600, 350, 800]`, `transfer = 700`.

Mã hiện tại làm `seen.append(amounts[j])` **trước** khi tra, nên cột "seen lúc tra" đã chứa cả khoản đang xét:

| j | amounts[j] | seen lúc tra | need | Có trong seen? |
|---:|---:|---|---:|---|
| 0 | 900 | `[900]` | `-200` | Không |
| 1 | 350 | `[900, 350]` | `350` | Có, `seen.index(350) = 1` → trả `((1, 1), 2)` |

Hàm dừng ngay tại `j = 1` nên không xét các vị trí 2, 3, 4, 5. Kết quả sai là `((1, 1), 2)`, dòng báo cáo: `Chuyển khoản 700: đơn 1 và 1 (350 + 350), xét 2 khoản`.

## 2. Lỗi ghép một đơn với chính nó

- Dòng gây lỗi là `j = 1`, `amounts[1] = 350`: `need = 700 - 350 = 350`. Vì mã đã `seen.append(350)` trước khi xét `if need in seen`, chính khoản vừa thêm nằm trong `seen`, nên `seen.index(350)` trả về `1`, cho ra cặp `(1, 1)`.
- Lỗi trái với bước **B4/B5** của giải thuật: phải **tra trước** trong những khoản đã gặp (chỉ gồm các vị trí đứng trước `j`), rồi mới **ghi sau** khoản đang xét vào cấu trúc ghi nhớ. Mã cũ ghi trước rồi tra sau. Tương tự, với khoản chuyển 1800, tại `j = 0` khoản 900 được thêm vào `seen` rồi `need = 900` khớp luôn chính nó, trả `((0, 0), 1)`.
- Khoản 1500 và 1600 không lộ lỗi vì khi gặp cặp khớp đầu tiên, `need` khác khoản đang xét nên khoản vừa thêm không thể là `need`:
  - 1500: `j = 0` need 600 (không có), `j = 1` need 1150 (không có), `j = 2` need 250 (không có), `j = 3` khoản 600 có `need = 900`, khớp vị trí 0 đứng trước → `((0, 3), 4)`.
  - 1600: `j = 0` need 700 (không có), `j = 1` need 1250 (không có), `j = 2` khoản 1250 có `need = 350`, khớp vị trí 1 đứng trước → `((1, 2), 3)` (dù sổ có 800 ở vị trí 5, hàm đã dừng trước đó).
  - Chỉ khi `need == amounts[j]` (tức `transfer = 2 * amounts[j]` và chưa khớp cặp nào trước đó) thì việc thêm khoản hiện tại mới làm nó khớp với chính nó; 1500 không có khoản 750, còn 1600 có khoản 800 nhưng cặp `(350, 1250)` đã được trả về sớm hơn ở `j = 2`.

## 3. Vì sao một vòng lặp mà vẫn O(n²)

- Trong mã cũ, `seen` là `list`. Mỗi lần kiểm tra `need in seen`, Python phải duyệt **tuần tự từng phần tử** của `seen` cho tới khi tìm thấy hoặc hết danh sách: chi phí O(k) với k là số phần tử đang có.
- Ở vòng lặp `j` (0-based), sau `seen.append(amounts[j])` thì `seen` có `j + 1` phần tử. Với sổ 60.000 đơn **không có cặp nào khớp** (ví dụ `amounts = list(range(1, 60001))`, `transfer = 10**9`), mọi lần `need in seen` đều duyệt hết danh sách và không tìm thấy:
  - `j = 0`: 1 phép so
  - `j = 1`: 2 phép so
  - …
  - `j = 59.999`: 60.000 phép so
  - Tổng: `1 + 2 + ... + 60.000 = 60.000 × 60.001 / 2 = 1.800.030.000` phép so (khoảng 1,8 tỉ).
- Hàm chỉ có **một vòng `for`** nhưng bên trong mỗi vòng còn một thao tác `need in seen` tốn O(j), không phải O(1). Tổng chi phí là `Σ(j + 1)` từ `j = 0` đến `n - 1`, tức `n(n + 1)/2 = O(n²)`. `seen.append` chỉ tốn O(1) khấu hao, không bù được chi phí của phép tra trong list. Vì vậy "một vòng lặp" không đồng nghĩa với O(n); phải tính chi phí của từng thao tác bên trong vòng.

## 4. Ghi gì vào từ điển

- `seen` phải là từ điển ánh xạ **số tiền → vị trí trong sổ**, ví dụ `{900: 0, 350: 1, 1250: 2, 600: 3}`.
- Khóa là `amounts[j]` (số tiền) để tra `need in seen` trong thời gian trung bình O(1). Giá trị là vị trí `j` (số nguyên) để khi khớp có thể trả ngay `seen[need]` mà không phải dò lại sổ.
- Nếu chỉ ghi số tiền (ví dụ dùng `set`), `need in seen` chỉ trả lời "có/không" chứ không cho biết đơn đó ở vị trí nào. Muốn lấy vị trí sẽ phải quét `amounts` bằng `index` (O(n)) hoặc quét `seen` (O(n)), làm mất lợi thế O(1) và không còn đúng yêu cầu trả về đúng vị trí gốc. Với sổ có nhiều đơn cùng số tiền, còn phải giữ vị trí **đầu tiên** gặp được: chỉ ghi `seen[amounts[j]] = j` khi `amounts[j]` chưa có trong `seen` (không ghi đè vị trí cũ).
- Phép `seen[need]` tra theo khóa cho vị trí cần lấy; do đã kiểm tra `need in seen` trước nên không bị `KeyError`.

## 5. Chạy tay sau khi sửa (khoản chuyển 700)

Giải thuật sửa: `seen = {}`; mỗi vòng tính `need` và tra `need in seen` trước; nếu chưa khớp mới ghi `seen[amounts[j]] = j` (giữ vị trí đầu tiên).

| j | amounts[j] | seen lúc tra | need | Có trong seen? | Sau khi tra |
|---:|---:|---|---:|---|---|
| 0 | 900 | `{}` | `-200` | Không | Ghi `seen[900] = 0` |
| 1 | 350 | `{900: 0}` | `350` | Không | Ghi `seen[350] = 1` |
| 2 | 1250 | `{900: 0, 350: 1}` | `-550` | Không | Ghi `seen[1250] = 2` |
| 3 | 600 | `{900: 0, 350: 1, 1250: 2}` | `100` | Không | Ghi `seen[600] = 3` |
| 4 | 350 | `{900: 0, 350: 1, 1250: 2, 600: 3}` | `350` | Có, `seen[350] = 1` | Trả `((1, 4), 5)` |

Hàm dừng ở `j = 4`, trả về `((1, 4), 5)`: đơn 1 và đơn 4 có `350 + 350 = 700`, đã xét 5 khoản (vị trí 5 chưa xét). Dòng báo cáo: `Chuyển khoản 700: đơn 1 và 4 (350 + 350), xét 5 khoản`.

## 6. Sổ có nhiều đơn cùng số tiền

- Với sổ mẫu và khoản chuyển 700, khi `j = 4`, `seen[350]` đang là **1** (vị trí của đơn 350 đầu tiên, được ghi từ `j = 1`). Vòng `j = 4` tra thấy `need = 350` nên trả `((1, 4), 5)` và dừng ngay, không ghi đè `seen[350]`.
- Nếu sổ có ba đơn 350 (ví dụ ở các vị trí 1, 4, 5) và khoản chuyển 700, hàm vẫn trả cặp đầu tiên tìm được là `(1, 4)` tại `j = 4`, dừng trước khi xét đơn 350 thứ ba. Với sổ riêng `[350, 350, 350]`, khoản chuyển 700, hàm trả `((0, 1), 2)`.
- Nhờ tra trước khi ghi và không ghi đè vị trí đã có, một đơn không bao giờ ghép với chính nó, hai đơn cùng số tiền vẫn ghép được với nhau, và vị trí trả về luôn là vị trí đã gặp sớm hơn (`i < j`).

## 7. Độ phức tạp, so với hai con trỏ

- **Thời gian sau khi sửa:** trung bình **O(n)**. Vòng lặp xét tối đa n khoản; mỗi vòng thực hiện một phép tra/từ điển và một lần ghi từ điển, trung bình O(1) (bảng băm). Trường hợp xấu nhất lý thuyết của bảng băm có thể suy biến, nhưng với từ điển Python và dữ liệu thông thường đây là O(n) kỳ vọng/trung bình; không có vòng lặp lồng nhau, không sắp xếp lại `amounts`.
- **Bộ nhớ phụ:** **O(n)** cho từ điển `seen` (tối đa n cặp khóa–giá trị); không tạo bản sao đã sắp xếp của sổ.
- **So với hai con trỏ:** hai con trỏ chỉ đúng trên mảng **đã sắp xếp**. Muốn dùng phải sắp xếp sổ, tốn O(n log n) thời gian và thường phải tạo thêm O(n) bộ nhớ để lưu cặp `(số tiền, vị trí gốc)` vì sổ gốc phải giữ nguyên thứ tự để trả đúng vị trí. Hai con trỏ trên sổ chưa sắp xếp là sai. Cách bảng băm một lượt cho O(n) trung bình, giữ nguyên `amounts`, trả trực tiếp vị trí gốc nên phù hợp và nhanh hơn về mặt tiệm cận so với O(n log n) của sắp xếp + hai con trỏ.

## 8. Bộ dữ liệu thử

Kết quả chạy thật bằng Python 3.14.6 (Windows), sau khi sửa `find_two_deposits`:

| Dữ liệu | Kết quả mong đợi | Kết quả sau khi sửa |
|---|---|---|
| Sổ rỗng: `([], 1500)` | `(None, 0)` — `Chuyển khoản 1500: không khớp hai đơn nào, xét 0 khoản` | `(None, 0)` — `Chuyển khoản 1500: không khớp hai đơn nào, xét 0 khoản` |
| Một đơn, không đủ cặp: `([900], 1500)` | `(None, 1)` — `Không khớp hai đơn nào, xét 1 khoản` | `(None, 1)` — `Chuyển khoản 1500: không khớp hai đơn nào, xét 1 khoản` |
| Hai đơn cùng số tiền: `([350, 350], 700)` | `((0, 1), 2)` — `đơn 0 và 1 (350 + 350), xét 2 khoản` | `((0, 1), 2)` — `Chuyển khoản 700: đơn 0 và 1 (350 + 350), xét 2 khoản` |
| Khoản chuyển bằng hai lần một đơn duy nhất: `([900], 1800)` | `(None, 1)` — không được ghép 900 với chính nó | `(None, 1)` — `Chuyển khoản 1800: không khớp hai đơn nào, xét 1 khoản` |
| Không có cặp: `([900, 350, 1250], 3000)` | `(None, 3)` — xét hết 3 khoản rồi trả `None` | `(None, 3)` — `Chuyển khoản 3000: không khớp hai đơn nào, xét 3 khoản` |
| Sổ mẫu, khoản 1800 (chỉ có một 900): `([900, 350, 1250, 600, 350, 800], 1800)` | `(None, 6)` — `không khớp hai đơn nào, xét 6 khoản` | `(None, 6)` — `Chuyển khoản 1800: không khớp hai đơn nào, xét 6 khoản` |
| Ba đơn cùng số tiền: `([350, 350, 350], 700)` | `((0, 1), 2)` — lấy cặp đầu tiên, dừng ở `j = 1` | `((0, 1), 2)` — `Chuyển khoản 700: đơn 0 và 1 (350 + 350), xét 2 khoản` |

Kết quả kiểm chứng thêm:

- `python doi_soat_dat_coc.py` in đúng 5 dòng kết quả đúng của đề (1500, 1600, 700, 1800, sổ rỗng).
- `pytest -q`: **5 passed** (gồm cả kiểm tra đối chiếu 500 bộ vét cạn và 60.000 khoản trong giới hạn 2 giây).
