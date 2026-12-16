"""Phân tích giá đóng cửa của các mã cổ phiếu mô phỏng."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "stock_data.csv"
IMAGE_DIR = BASE_DIR / "images"
SO_NGAY_GIAO_DICH = 252
CUA_SO_TRUOT = 20
MA_DAI = 50
COT_GIA = ["Giá mở cửa", "Giá cao nhất", "Giá thấp nhất", "Giá đóng cửa"]
COT_SO = COT_GIA + ["Khối lượng"]
CAC_COT = ["Ngày", "Mã CP"] + COT_SO


def doc_du_lieu(duong_dan):
    """Đọc CSV và báo lỗi trước khi tính nếu dữ liệu không đủ tin cậy."""
    df = pd.read_csv(duong_dan, encoding="utf-8-sig", dtype={"Mã CP": "string"})
    thieu = [cot for cot in CAC_COT if cot not in df.columns]
    if thieu:
        raise ValueError("Thiếu cột: " + ", ".join(thieu))
    df = df[CAC_COT].copy()
    so_dong = len(df)
    df["Mã CP"] = df["Mã CP"].str.strip().str.upper()
    df["Ngày"] = pd.to_datetime(df["Ngày"], format="%Y-%m-%d", errors="coerce")
    df[COT_SO] = df[COT_SO].apply(pd.to_numeric, errors="coerce")
    if df.isna().any().any() or df["Mã CP"].eq("").any():
        raise ValueError("Ô trống, ngày hoặc số sai định dạng trong CSV.")
    if not np.isfinite(df[COT_SO]).all().all() or (df[COT_SO] <= 0).any().any():
        raise ValueError("Giá và khối lượng phải là số hữu hạn lớn hơn 0.")
    if (df["Khối lượng"] % 1 != 0).any():
        raise ValueError("Khối lượng phải là số nguyên.")

    df = df.drop_duplicates()
    if df.duplicated(["Ngày", "Mã CP"]).any():
        raise ValueError("Nhiều bản ghi khác nhau cho cùng ngày và mã cổ phiếu.")
    mo_dong = df[["Giá mở cửa", "Giá đóng cửa"]]
    sai_cao = df["Giá cao nhất"] < mo_dong.max(axis=1)
    sai_thap = df["Giá thấp nhất"] > mo_dong.min(axis=1)
    if (sai_cao | sai_thap).any():
        raise ValueError("Giá cao nhất hoặc thấp nhất không hợp lệ.")

    gia = df.pivot(index="Ngày", columns="Mã CP", values="Giá đóng cửa")
    gia = gia.sort_index()
    if gia.isna().any().any():
        raise ValueError("Thiếu giá của một mã trong ngày quan sát.")
    if len(gia) < MA_DAI or gia.shape[1] < 2:
        raise ValueError("Cần ít nhất 50 ngày và 2 mã để tính MA50 và tương quan.")
    # Lịch riêng của bộ mô phỏng, gồm mọi ngày từ thứ Hai đến thứ Sáu.
    lich = pd.bdate_range(gia.index.min(), gia.index.max())
    if not gia.index.equals(lich):
        raise ValueError("Lịch mô phỏng thiếu ngày làm việc hoặc có ngày cuối tuần.")
    print(f"Số dòng ban đầu: {so_dong} | Sau làm sạch: {len(df)}")
    print(f"Số mã cổ phiếu: {gia.shape[1]} | Số ngày quan sát: {len(gia)}")
    print(f"Giai đoạn: {gia.index.min():%d/%m/%Y} - {gia.index.max():%d/%m/%Y}")
    return gia


def phan_tich(gia):
    """Tính theo cột (mỗi mã) và giữ ngày làm chỉ số hàng."""
    loi_suat = gia.pct_change(fill_method=None).iloc[1:]
    tong_quan = pd.DataFrame({
        "Giá đầu kỳ": gia.iloc[0],
        "Giá cuối kỳ": gia.iloc[-1],
        "Thay đổi (%)": (gia.iloc[-1] / gia.iloc[0] - 1) * 100,
        "Đóng cửa cao nhất": gia.max(),
        "Đóng cửa thấp nhất": gia.min(),
    }).sort_values("Thay đổi (%)", ascending=False)
    chuan_hoa = gia / gia.iloc[0] * 100

    do_lech = loi_suat.std(ddof=1)
    he_so = np.sqrt(SO_NGAY_GIAO_DICH)
    bien_dong = pd.DataFrame({
        "LS TB ngày (%)": loi_suat.mean() * 100,
        "Độ lệch chuẩn ngày (%)": do_lech * 100,
        "Biến động quy năm (%)": do_lech * he_so * 100,
        "Tỷ lệ ngày tăng (%)": (loi_suat > 0).mean() * 100,
        "Giảm mạnh nhất (%)": loi_suat.min() * 100,
        "Tăng mạnh nhất (%)": loi_suat.max() * 100,
    }).sort_values("Biến động quy năm (%)", ascending=False)

    cua_so = loi_suat.rolling(CUA_SO_TRUOT)
    bien_dong_truot = (cua_so.std(ddof=1) * he_so * 100).dropna()
    trung_binh = bien_dong_truot.mean(axis=1)

    dinh = gia.cummax()
    sut_giam = (gia / dinh - 1) * 100
    mdd = pd.DataFrame({
        "Sụt giảm lớn nhất (%)": sut_giam.min(),
        "Ngày xảy ra": sut_giam.idxmin().dt.strftime("%d/%m/%Y"),
    }).sort_values("Sụt giảm lớn nhất (%)")

    tuong_quan = loi_suat.corr(method="pearson")
    ma = bien_dong.index[0]
    ma20 = gia[ma].rolling(CUA_SO_TRUOT).mean()
    ma50 = gia[ma].rolling(MA_DAI).mean()
    return {
        "gia": gia, "loi_suat": loi_suat, "tong_quan": tong_quan,
        "chuan_hoa": chuan_hoa, "bien_dong": bien_dong,
        "truot": bien_dong_truot, "trung_binh": trung_binh,
        "sut_giam": sut_giam, "mdd": mdd, "tuong_quan": tuong_quan,
        "ma": ma, "ma20": ma20, "ma50": ma50,
    }


def in_ket_qua(kq):
    """In bảng với hai chữ số thập phân, không làm tròn dữ liệu gốc."""
    for ten, khoa in [("GIÁ ĐÓNG CỬA (VNĐ)", "tong_quan"),
                      ("BIẾN ĐỘNG", "bien_dong"), ("SỤT GIẢM", "mdd"),
                      ("TƯƠNG QUAN LỢI SUẤT", "tuong_quan")]:
        print(f"\n=== {ten} ===")
        print(kq[khoa].to_string(float_format="{:,.2f}".format, na_rep="N/A"))
    tb = kq["trung_binh"]
    print(f"Biến động trượt trung bình cao nhất: {tb.max():.2f}% ({tb.idxmax():%d/%m/%Y})")
    print(f"Biến động trượt trung bình thấp nhất: {tb.min():.2f}% ({tb.idxmin():%d/%m/%Y})")


def luu_hinh(fig, ten, thu_muc):
    fig.tight_layout()
    fig.savefig(thu_muc / ten, dpi=160, facecolor="white")
    plt.close(fig)


def ve_bieu_do(kq, thu_muc=IMAGE_DIR):
    """Lưu sáu biểu đồ. Dùng cùng màu cho mỗi mã trên các hình so sánh."""
    thu_muc.mkdir(parents=True, exist_ok=True)
    mau = ["#175D97", "#CC6500", "#008068", "#BD3345", "#7242A1"]
    bang_mau = {ma: mau[i % len(mau)] for i, ma in enumerate(kq["gia"].columns)}
    cac_hinh = [
        ("chuan_hoa", "Giá đóng cửa chuẩn hóa", "Điểm", "gia_chuan_hoa.png"),
        ("truot", "Biến động trượt 20 phiên", "% quy năm", "bien_dong_truot_20_ngay.png"),
        ("sut_giam", "Sụt giảm so với đỉnh lũy kế", "%", "sut_giam.png"),
    ]
    for khoa, tieu_de, don_vi, ten in cac_hinh:
        bang = kq[khoa]
        fig, ax = plt.subplots(figsize=(10, 4.8))
        for ma in bang.columns:
            ax.plot(bang.index, bang[ma], label=ma, color=bang_mau[ma], lw=1.5)
        if khoa == "chuan_hoa":
            ax.axhline(100, color="gray", linestyle="--", lw=1)
        if khoa == "truot":
            tb = kq["trung_binh"]
            ax.plot(tb.index, tb, color="#151B28", ls="--", lw=2, label="Trung bình")
            ax.scatter(tb.idxmax(), tb.max(), color="black", zorder=5)
        ax.set(ylabel=don_vi, xlabel="Tháng quan sát")
        ax.grid(axis="y", alpha=0.23)
        ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.22), frameon=False)
        fig.suptitle(tieu_de, weight="bold", fontsize=15)
        luu_hinh(fig, ten, thu_muc)

    bien_dong = kq["bien_dong"]
    fig, ax = plt.subplots(figsize=(9, 4))
    cot = ax.bar(bien_dong.index, bien_dong["Biến động quy năm (%)"],
                 color=[bang_mau[ma] for ma in bien_dong.index], width=0.62)
    ax.bar_label(cot, fmt="%.2f", padding=4)
    ax.margins(y=0.16)
    ax.set(ylabel="%", title="Biến động quy năm theo mã cổ phiếu")
    luu_hinh(fig, "bien_dong_quy_nam.png", thu_muc)

    tuong_quan = kq["tuong_quan"]
    fig, ax = plt.subplots(figsize=(7, 5))
    anh = ax.imshow(tuong_quan, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(tuong_quan)), tuong_quan.columns)
    ax.set_yticks(range(len(tuong_quan)), tuong_quan.index)
    for (i, j), r in np.ndenumerate(tuong_quan.to_numpy()):
        nhan = f"{r:.2f}" if np.isfinite(r) else "N/A"
        ax.text(j, i, nhan, ha="center", va="center",
                color="white" if abs(r) > 0.65 else "black", fontsize=12)
    fig.colorbar(anh, ax=ax)
    luu_hinh(fig, "tuong_quan.png", thu_muc)

    ma = kq["ma"]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.plot(kq["gia"][ma], label="Giá đóng cửa", color=mau[0], lw=1.6)
    ax.plot(kq["ma20"], label="MA20", color=mau[1], lw=2)
    ax.plot(kq["ma50"], label="MA50", color=mau[2], lw=2)
    ax.set(ylabel="VNĐ", title=f"Giá đóng cửa và trung bình động của {ma}")
    ax.grid(axis="y", alpha=0.23)
    ax.legend(loc="upper left", ncol=3)
    ten_ma = "".join(c if c.isalnum() else "_" for c in ma)
    luu_hinh(fig, f"gia_ma_{ten_ma}.png", thu_muc)


def main():
    gia = doc_du_lieu(DATA_FILE)
    kq = phan_tich(gia)
    in_ket_qua(kq)
    ve_bieu_do(kq)
    print("Đã lưu 6 biểu đồ vào thư mục images/.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as loi:
        raise SystemExit(f"Không thể hoàn thành phân tích. {loi}")
