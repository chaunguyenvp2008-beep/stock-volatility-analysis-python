"""
Tạo bộ dữ liệu giá cổ phiếu MÔ PHỎNG (không phải giá thị trường thật).
Mục đích: có dữ liệu để thực hành phân tích với NumPy, Pandas, Matplotlib.

Ý tưởng mô phỏng (đơn giản):
- Mỗi ngày, giá thay đổi một tỷ lệ ngẫu nhiên gọi là "lợi suất".
- Lợi suất logarit của mỗi mã = xu hướng + phần chung của thị trường (nhân với hệ số beta) + phần riêng của mã.
- Có một giai đoạn thị trường biến động mạnh (9/3 - 17/4/2026) để có thể quan sát
  sự thay đổi mức độ biến động theo thời gian.
"""
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
OUT_FILE = BASE_DIR / "stock_data.csv"

# mã: (giá ban đầu VNĐ, lợi suất kỳ vọng/năm, độ biến động/năm, beta, khối lượng cơ sở)
CO_PHIEU = {
    "TECH":   (45000,  0.25, 0.42, 1.4, 2_000_000),
    "BANK":   (28000,  0.12, 0.28, 1.0, 5_000_000),
    "STEEL":  (22000, -0.05, 0.38, 1.2, 4_000_000),
    "RETAIL": (60000,  0.10, 0.20, 0.7,   800_000),
    "ENERGY": (35000,  0.08, 0.32, 0.9, 1_500_000),
}

SD_THI_TRUONG = 0.008      # độ lệch chuẩn lợi suất ngày của thị trường (bình thường)
SD_THI_TRUONG_SOC = 0.020  # trong giai đoạn biến động mạnh



def tao_du_lieu(seed=2026):
    """Dùng cùng seed và môi trường để kiểm chứng lại dữ liệu."""
    rng = np.random.default_rng(seed)
    ngay = pd.bdate_range("2026-01-02", "2026-12-04")
    n = len(ngay)

    # Độ lệch chuẩn của "cú sốc thị trường" theo từng ngày
    sd_ngay = np.where((ngay >= "2026-03-09") & (ngay <= "2026-04-17"),
                       SD_THI_TRUONG_SOC, SD_THI_TRUONG)
    thi_truong = rng.normal(0, 1, n) * sd_ngay

    bang = []
    for ma, (gia0, mu, sigma, beta, kl_co_so) in CO_PHIEU.items():
        sigma_ngay = sigma / np.sqrt(252)
        sd_rieng = np.sqrt(max(sigma_ngay**2 - (beta * SD_THI_TRUONG) ** 2, 1e-8))

        # Lợi suất logarit = xu hướng + phần chung của thị trường + phần riêng của mã
        xu_huong = mu / 252 - 0.5 * sigma_ngay**2
        nhieu_rieng = rng.normal(0, sd_rieng, n)
        r = xu_huong + beta * thi_truong + nhieu_rieng

        dong_cua = np.round(gia0 * np.exp(np.cumsum(r)), -2)
        dong_cua_truoc = np.concatenate(([gia0], dong_cua[:-1]))
        mo_cua = np.round(dong_cua_truoc * np.exp(rng.normal(0, 0.003, n)), -2)

        cao = np.round(np.maximum(mo_cua, dong_cua) * (1 + np.abs(rng.normal(0, 0.006, n))), -2)
        thap = np.round(np.minimum(mo_cua, dong_cua) * (1 - np.abs(rng.normal(0, 0.006, n))), -2)
        # Bảo đảm: cao nhất >= mở/đóng và thấp nhất <= mở/đóng sau khi làm tròn
        cao = np.maximum(cao, np.maximum(mo_cua, dong_cua))
        thap = np.minimum(thap, np.minimum(mo_cua, dong_cua))

        # Khối lượng giao dịch có xu hướng lớn hơn khi giá biến động mạnh
        khoi_luong = kl_co_so * (1 + 20 * np.abs(r)) * rng.lognormal(0, 0.3, n)
        khoi_luong = np.round(khoi_luong, -2).astype(int)

        bang.append(pd.DataFrame({
            "Ngày": ngay.strftime("%Y-%m-%d"),
            "Mã CP": ma,
            "Giá mở cửa": mo_cua.astype(int),
            "Giá cao nhất": cao.astype(int),
            "Giá thấp nhất": thap.astype(int),
            "Giá đóng cửa": dong_cua.astype(int),
            "Khối lượng": khoi_luong,
        }))

    df = pd.concat(bang, ignore_index=True).sort_values(["Ngày", "Mã CP"])
    return df.reset_index(drop=True)


if __name__ == "__main__":
    df = tao_du_lieu()
    df.to_csv(OUT_FILE, index=False, encoding="utf-8-sig")
    print(f"Đã tạo {len(df)} dòng dữ liệu tại {OUT_FILE}")
