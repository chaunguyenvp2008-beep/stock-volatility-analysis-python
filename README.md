# Phân tích biến động giá cổ phiếu bằng Python

Dự án cá nhân phần 5.5 – Phân tích dữ liệu cơ bản với NumPy, Pandas và Matplotlib.

> **Lưu ý quan trọng:** `stock_data.csv` là dữ liệu **mô phỏng** (5 mã hư cấu: TECH, BANK, STEEL, RETAIL, ENERGY),
> tạo bằng `generate_stock_data.py` cho mục đích học tập. Đây **không phải** giá thị trường thật và
> kết quả **không phải** khuyến nghị đầu tư.

## Cấu trúc thư mục

| Tệp / thư mục | Vai trò |
|---|---|
| `generate_stock_data.py` | Tạo dữ liệu mô phỏng (seed cố định nên luôn ra cùng kết quả) |
| `stock_data.csv` | Dữ liệu đầu vào: 5 mã x 241 ngày = 1.205 dòng |
| `stock_analysis.py` | Chương trình phân tích chính |
| `images/` | Các biểu đồ kết quả |

## Cách chạy

```bash
pip install pandas numpy matplotlib
python generate_stock_data.py   # (tuỳ chọn) tạo lại dữ liệu
python stock_analysis.py        # phân tích + lưu biểu đồ vào images/
```

## Các chỉ số được tính

- Thay đổi giá cả kỳ, giá cao nhất / thấp nhất mỗi mã
- Lợi suất ngày = (giá hôm nay − giá hôm qua) / giá hôm qua
- Biến động (độ lệch chuẩn lợi suất) theo ngày và quy năm (× √252)
- Độ biến động trượt 20 ngày, đường trung bình động MA20 / MA50
- Mức sụt giảm lớn nhất (Max Drawdown)
- Ma trận tương quan lợi suất giữa các mã

## Dùng dữ liệu thật

Chỉ cần thay `stock_data.csv` bằng dữ liệu của bạn (xuất từ trang chứng khoán) với đúng các cột:
`Ngày, Mã CP, Giá mở cửa, Giá cao nhất, Giá thấp nhất, Giá đóng cửa, Khối lượng`
(mỗi dòng là một mã trong một ngày; ngày dạng `YYYY-MM-DD`).
