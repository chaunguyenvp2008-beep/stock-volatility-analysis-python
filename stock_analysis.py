from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Lấy đúng thư mục chứa file Python để chạy được dù mở terminal ở vị trí khác
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "stock_data.csv"
IMAGE_DIR = BASE_DIR / "images"
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

SO_NGAY_GIAO_DICH = 252   # số ngày giao dịch trung bình trong một năm
CUA_SO_TRUOT = 20         # cửa sổ 20 ngày cho độ biến động trượt và MA20

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)
pd.set_option("display.float_format", "{:,.2f}".format)

# ------------------------------------------------------------------
# 1. Đọc và làm sạch dữ liệu
# ------------------------------------------------------------------
df = pd.read_csv(DATA_FILE, encoding="utf-8-sig")
df["Ngày"] = pd.to_datetime(df["Ngày"])
so_dong_ban_dau = len(df)

df = df.drop_duplicates()
df = df.dropna()
df = df.sort_values(["Mã CP", "Ngày"])

# Kiểm tra tính nhất quán: giá cao nhất phải >= giá mở/đóng, giá thấp nhất phải <= giá mở/đóng
cao_hop_le = (df["Giá cao nhất"] >= df[["Giá mở cửa", "Giá đóng cửa"]].max(axis=1)).all()
thap_hop_le = (df["Giá thấp nhất"] <= df[["Giá mở cửa", "Giá đóng cửa"]].min(axis=1)).all()

print("=== KIỂM TRA DỮ LIỆU ===")
print(f"Số dòng ban đầu: {so_dong_ban_dau} | Sau làm sạch: {len(df)}")
print(f"Số mã cổ phiếu: {df['Mã CP'].nunique()} | Số ngày giao dịch: {df['Ngày'].nunique()}")
print(f"Giai đoạn: {df['Ngày'].min():%d/%m/%Y} - {df['Ngày'].max():%d/%m/%Y}")
print(f"Quan hệ giá cao/thấp hợp lệ: {bool(cao_hop_le and thap_hop_le)}")

# ------------------------------------------------------------------
# 2. Chuyển dữ liệu thành bảng "ngày x mã" để tính toán
# ------------------------------------------------------------------
gia = df.pivot(index="Ngày", columns="Mã CP", values="Giá đóng cửa")

# Lợi suất ngày = (giá hôm nay - giá hôm qua) / giá hôm qua
loi_suat = gia.pct_change().dropna()

# ------------------------------------------------------------------
# 3. Thống kê tổng quan (Q1)
# ------------------------------------------------------------------
tong_quan = pd.DataFrame({
    "Giá đầu kỳ": gia.iloc[0],
    "Giá cuối kỳ": gia.iloc[-1],
    "Thay đổi (%)": (gia.iloc[-1] / gia.iloc[0] - 1) * 100,
    "Giá cao nhất": gia.max(),
    "Giá thấp nhất": gia.min(),
})
print("\n=== TỔNG QUAN GIÁ ĐÓNG CỬA (VNĐ) ===")
print(tong_quan.sort_values("Thay đổi (%)", ascending=False))

# ------------------------------------------------------------------
# 4. Mức độ biến động (Q2)
# ------------------------------------------------------------------
bien_dong = pd.DataFrame({
    "LS TB ngày (%)": loi_suat.mean() * 100,
    "Độ lệch chuẩn ngày (%)": loi_suat.std() * 100,
    "Biến động quy năm (%)": loi_suat.std() * np.sqrt(SO_NGAY_GIAO_DICH) * 100,
    # np.where: ngày tăng = 1, ngày không tăng = 0; trung bình của cột = tỷ lệ ngày tăng
    "Tỷ lệ ngày tăng (%)": pd.Series(np.where(loi_suat > 0, 1, 0).mean(axis=0) * 100,
                                      index=loi_suat.columns),
    "Ngày giảm mạnh nhất (%)": loi_suat.min() * 100,
    "Ngày tăng mạnh nhất (%)": loi_suat.max() * 100,
})
bien_dong = bien_dong.sort_values("Biến động quy năm (%)", ascending=False)
print("\n=== MỨC ĐỘ BIẾN ĐỘNG ===")
print(bien_dong)

ma_bien_dong_nhat = bien_dong.index[0]
ma_bien_dong_thap_nhat = bien_dong.index[-1]

# ------------------------------------------------------------------
# 5. Độ biến động trượt 20 ngày (Q3)
# ------------------------------------------------------------------
bien_dong_truot = loi_suat.rolling(CUA_SO_TRUOT).std() * np.sqrt(SO_NGAY_GIAO_DICH) * 100
bien_dong_truot = bien_dong_truot.dropna()
print("\n=== ĐỘ BIẾN ĐỘNG TRƯỢT 20 NGÀY (quy năm, %) ===")
print("Ngày có biến động trượt trung bình cao nhất:",
      f"{bien_dong_truot.mean(axis=1).idxmax():%d/%m/%Y}",
      f"({bien_dong_truot.mean(axis=1).max():.2f}%)")
print("Ngày có biến động trượt trung bình thấp nhất:",
      f"{bien_dong_truot.mean(axis=1).idxmin():%d/%m/%Y}",
      f"({bien_dong_truot.mean(axis=1).min():.2f}%)")

# ------------------------------------------------------------------
# 6. Mức sụt giảm lớn nhất - Max Drawdown (Q4)
# ------------------------------------------------------------------
dinh_truoc_do = gia.cummax()                 # đỉnh cao nhất đã đạt tính đến từng ngày
sut_giam = (gia / dinh_truoc_do - 1) * 100   # % thấp hơn đỉnh
mdd = pd.DataFrame({
    "Sụt giảm lớn nhất (%)": sut_giam.min(),
    "Ngày xảy ra": sut_giam.idxmin().dt.strftime("%d/%m/%Y"),
}).sort_values("Sụt giảm lớn nhất (%)")
print("\n=== MỨC SỤT GIẢM LỚN NHẤT (MAX DRAWDOWN) ===")
print(mdd)

# ------------------------------------------------------------------
# 7. Tương quan giữa các mã (Q5)
# ------------------------------------------------------------------
tuong_quan = loi_suat.corr()
print("\n=== TƯƠNG QUAN LỢI SUẤT NGÀY ===")
print(tuong_quan)

# ------------------------------------------------------------------
# 8. Vẽ và lưu biểu đồ
# ------------------------------------------------------------------
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.3

# Hình 2: giá đóng cửa chuẩn hóa (đầu kỳ = 100) để so sánh các mã cùng thang đo
chuan_hoa = gia / gia.iloc[0] * 100
fig, ax = plt.subplots(figsize=(10, 5))
for ma in chuan_hoa.columns:
    ax.plot(chuan_hoa.index, chuan_hoa[ma], label=ma, linewidth=1.6)
ax.axhline(100, color="gray", linestyle="--", linewidth=1)
ax.set_title("Giá đóng cửa chuẩn hóa (đầu kỳ = 100)", fontweight="bold")
ax.set_xlabel("Ngày")
ax.set_ylabel("Chỉ số (đầu kỳ = 100)")
ax.legend()
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(IMAGE_DIR / "gia_chuan_hoa.png", dpi=150)
plt.close(fig)

# Hình 3: giá và đường trung bình động MA20, MA50 của mã biến động mạnh nhất
ma20 = gia[ma_bien_dong_nhat].rolling(20).mean()
ma50 = gia[ma_bien_dong_nhat].rolling(50).mean()
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(gia.index, gia[ma_bien_dong_nhat], label="Giá đóng cửa", linewidth=1.4)
ax.plot(ma20.index, ma20, label="MA20", linewidth=1.6)
ax.plot(ma50.index, ma50, label="MA50", linewidth=1.6)
ax.set_title(f"Giá và đường trung bình động - {ma_bien_dong_nhat}", fontweight="bold")
ax.set_xlabel("Ngày")
ax.set_ylabel("VNĐ")
ax.legend()
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(IMAGE_DIR / f"gia_ma_{ma_bien_dong_nhat}.png", dpi=150)
plt.close(fig)

# Hình 4: biến động quy năm của từng mã
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(bien_dong.index, bien_dong["Biến động quy năm (%)"])
ax.set_title("Biến động quy năm theo mã cổ phiếu", fontweight="bold")
ax.set_xlabel("Mã cổ phiếu")
ax.set_ylabel("%")
fig.tight_layout()
fig.savefig(IMAGE_DIR / "bien_dong_quy_nam.png", dpi=150)
plt.close(fig)

# Hình 5: độ biến động trượt 20 ngày theo thời gian
fig, ax = plt.subplots(figsize=(10, 5))
for ma in bien_dong_truot.columns:
    ax.plot(bien_dong_truot.index, bien_dong_truot[ma], label=ma, linewidth=1.5)
ax.set_title("Độ biến động trượt 20 ngày (quy năm)", fontweight="bold")
ax.set_xlabel("Ngày")
ax.set_ylabel("%")
ax.legend()
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(IMAGE_DIR / "bien_dong_truot_20_ngay.png", dpi=150)
plt.close(fig)

# Hình 6: mức sụt giảm so với đỉnh theo thời gian
fig, ax = plt.subplots(figsize=(10, 5))
for ma in sut_giam.columns:
    ax.plot(sut_giam.index, sut_giam[ma], label=ma, linewidth=1.5)
ax.set_title("Mức sụt giảm so với đỉnh (Drawdown)", fontweight="bold")
ax.set_xlabel("Ngày")
ax.set_ylabel("%")
ax.legend()
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(IMAGE_DIR / "sut_giam.png", dpi=150)
plt.close(fig)

# Hình 7: ma trận tương quan lợi suất ngày
fig, ax = plt.subplots(figsize=(6.5, 5.5))
anh = ax.imshow(tuong_quan.values, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(tuong_quan.columns)), tuong_quan.columns)
ax.set_yticks(range(len(tuong_quan.index)), tuong_quan.index)
for i in range(len(tuong_quan)):
    for j in range(len(tuong_quan)):
        ax.text(j, i, f"{tuong_quan.values[i, j]:.2f}", ha="center", va="center")
ax.grid(False)
ax.set_title("Tương quan lợi suất ngày giữa các mã", fontweight="bold")
fig.colorbar(anh, ax=ax)
fig.tight_layout()
fig.savefig(IMAGE_DIR / "tuong_quan.png", dpi=150)
plt.close(fig)

print(f"\nĐã lưu biểu đồ vào: {IMAGE_DIR}")
print("Chương trình chạy hoàn tất.")
