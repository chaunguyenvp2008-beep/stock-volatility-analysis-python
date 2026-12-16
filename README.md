# Phân tích biến động giá cổ phiếu bằng Python

Dự án cá nhân 5.5 về NumPy, Pandas và Matplotlib. Bộ dữ liệu gồm 1.205 bản ghi của 5 mã hư cấu BANK, ENERGY, RETAIL, STEEL và TECH trong 241 ngày từ 02/01 đến 04/12/2026. Mọi kết quả chỉ mô tả dữ liệu mô phỏng phục vụ học tập.

## Kết quả trực quan

### Mã nào tăng giá nhiều nhất?

Mỗi mã bắt đầu ở 100 điểm để dễ so sánh. TECH kết thúc ở 155,58 điểm, tương ứng mức tăng **55,58%**, cao nhất trong năm mã.

![Giá đóng cửa chuẩn hóa của năm mã, với TECH dẫn đầu vào cuối kỳ](images/gia_chuan_hoa.png)

### Mã nào biến động mạnh nhất?

STEEL chỉ tăng 4,00% trong kỳ nhưng có mức biến động quy năm cao nhất (**46,05%**). RETAIL có mức biến động thấp nhất (23,71%). Chỉ số này đo độ phân tán của lợi suất ngày.

![Biến động quy năm của năm mã, từ 23,71% ở RETAIL đến 46,05% ở STEEL](images/bien_dong_quy_nam.png)

### Cặp mã nào có tương quan lợi suất cao nhất?

BANK và RETAIL có hệ số tương quan Pearson cao nhất giữa hai mã khác nhau (**0,3644**). Hệ số dương cho thấy xu hướng cùng chiều, dù hai mã vẫn có thể tăng giảm trái chiều trong một phiên.

![Ma trận tương quan lợi suất ngày của năm mã cổ phiếu mô phỏng](images/tuong_quan.png)

Xem thêm [biến động trượt 20 phiên](images/bien_dong_truot_20_ngay.png), [mức sụt giảm từ đỉnh](images/sut_giam.png) và [giá STEEL cùng MA20, MA50](images/gia_ma_STEEL.png).

## Chạy trong thư mục dự án

CSV đã có sẵn. Với Python 3.12, mở Terminal tại thư mục chứa stock_analysis.py và chạy lần lượt

```bash
python -m pip install -r requirements.txt
python stock_analysis.py
python -m unittest -v
```

Đã kiểm chứng trên Python 3.12.16, NumPy 2.3.5, Pandas 2.2.3 và Matplotlib 3.10.8. Nếu dùng phiên bản Python khác và gặp lỗi cài thư viện, hãy tạo môi trường Python 3.12. Trên Windows, khi đã cài Python 3.12 và có trình khởi chạy py, có thể dùng

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe stock_analysis.py
.\.venv\Scripts\python.exe -m unittest -v
```

Lệnh tùy chọn `python generate_stock_data.py` **ghi đè stock_data.csv**. Nếu đã sửa CSV, hãy sao lưu trước. Chỉ cần lệnh này khi muốn tạo lại mẫu gốc. Nhập mô-đun bằng import không tự ghi dữ liệu hoặc tạo hình.

## Các tệp và đầu ra

| Tệp | Vai trò |
|---|---|
| generate_stock_data.py | Sinh dữ liệu với seed 2026, có giai đoạn nhiễu thị trường tăng từ 09/03 đến 17/04/2026 |
| stock_data.csv | Ngày, Mã CP, Giá mở cửa, Giá cao nhất, Giá thấp nhất, Giá đóng cửa, Khối lượng |
| stock_analysis.py | Đọc và kiểm tra, tính chỉ số, in kết quả, lưu biểu đồ |
| requirements.txt | Phiên bản ba thư viện đã dùng |
| test_stock_analysis.py | 14 bài kiểm thử gắn với bộ mẫu và các tình huống đầu vào lỗi |
| images/ | Sáu ảnh PNG tạo từ dữ liệu mẫu |

Chương trình so sánh giá đóng cửa, lợi suất ngày, độ lệch chuẩn mẫu quy năm theo căn bậc hai của 252, biến động trượt 20 phiên, sụt giảm từ đỉnh, tương quan Pearson và đường MA20/MA50. Đường đứt nét màu đen ở hình biến động trượt là trung bình cộng của năm mức biến động.

Trên mẫu gốc, STEEL có mức sụt giảm sâu nhất (−35,04%). Trung bình biến động trượt đạt đỉnh 52,89% ngày 03/04/2026.

## Quy tắc đầu vào

CSV dùng UTF-8 và ngày YYYY-MM-DD. Bảy cột bắt buộc phải có dữ liệu hợp lệ. Giá và khối lượng phải dương, khối lượng là số nguyên. Mỗi cặp ngày và mã có một bản ghi sau chuẩn hóa và loại dòng trùng. Mọi mã phải có giá trong từng ngày. Chương trình cần ít nhất 50 ngày và 2 mã. Nếu một cột lợi suất là hằng số, tương quan của cột đó có thể hiện N/A.

Hàm doc_du_lieu kiểm tra lịch mô phỏng từ thứ Hai đến thứ Sáu giữa hai mốc đầu cuối. Để phân tích dữ liệu thực, cần điều chỉnh lịch theo phiên giao dịch, ngày nghỉ, giá điều chỉnh và quy tắc về khối lượng. Kiểm thử hồi quy dùng các số liệu của CSV gốc nên cần cập nhật kỳ vọng nếu thay bộ dữ liệu.
