"""Kiểm tra mô phỏng, tính toán và dữ liệu lỗi mà không ghi đè CSV."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
import pandas as pd

from generate_stock_data import tao_du_lieu
from stock_analysis import DATA_FILE, doc_du_lieu, phan_tich, ve_bieu_do


def doc_ban_thu(bang):
    csv = StringIO(bang.to_csv(index=False))
    with redirect_stdout(StringIO()):
        return doc_du_lieu(csv)


class KiemTra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(DATA_FILE, encoding="utf-8-sig")
        cls.gia = doc_ban_thu(cls.df)
        cls.kq = phan_tich(cls.gia)

    def test_tai_lap(self):
        pd.testing.assert_frame_equal(tao_du_lieu(), self.df, check_dtype=False)

    def test_kich_thuoc(self):
        self.assertEqual(self.df.shape, (1205, 7))
        self.assertEqual(self.gia.shape, (241, 5))
        self.assertEqual(self.kq["loi_suat"].shape, (240, 5))
        self.assertEqual(self.kq["truot"].shape, (221, 5))

    def test_gia(self):
        self.assertTrue(self.kq["chuan_hoa"].iloc[0].eq(100).all())
        self.assertAlmostEqual(self.kq["loi_suat"]["BANK"].iloc[0], 300 / 27400)
        self.assertAlmostEqual(self.kq["tong_quan"].loc["TECH", "Thay đổi (%)"], 55.58, 2)

    def test_bien_dong(self):
        self.assertEqual(self.kq["ma"], "STEEL")
        self.assertAlmostEqual(self.kq["bien_dong"].iloc[0, 2], 46.05, 2)
        tb = self.kq["trung_binh"]
        self.assertEqual(tb.idxmax(), pd.Timestamp("2026-04-03"))
        self.assertAlmostEqual(tb.max(), 52.89, 2)

    def test_sut_giam(self):
        self.assertTrue((self.kq["sut_giam"] <= 0).all().all())
        self.assertAlmostEqual(self.kq["mdd"].loc["STEEL"].iloc[0], (178/274 - 1)*100)
        self.assertEqual(self.kq["mdd"].loc["STEEL", "Ngày xảy ra"], "18/11/2026")

    def test_tuong_quan(self):
        q = self.kq["tuong_quan"]
        np.testing.assert_allclose(q, q.T)
        np.testing.assert_allclose(np.diag(q), 1)
        self.assertAlmostEqual(q.loc["BANK", "RETAIL"], 0.3644, 4)

    def test_trung_binh_dong(self):
        for n in (20, 50):
            ma = self.kq[f"ma{n}"]
            self.assertEqual(ma.isna().sum(), n - 1)
            self.assertAlmostEqual(ma.iloc[-1], self.gia["STEEL"].tail(n).mean())

    def test_hinh(self):
        with TemporaryDirectory() as tmp:
            ve_bieu_do(self.kq, Path(tmp))
            anh = list(Path(tmp).glob("*.png"))
            self.assertEqual(len(anh), 6)
            self.assertTrue(all(p.stat().st_size > 0 for p in anh))

    def test_trung_hoan_toan(self):
        lap = pd.concat([self.df, self.df.head(1)])
        pd.testing.assert_frame_equal(doc_ban_thu(lap), self.gia)

    def test_trung_mau_thuan(self):
        lap = pd.concat([self.df, self.df.head(1).assign(**{"Khối lượng": 1})])
        with self.assertRaisesRegex(ValueError, "Nhiều bản ghi"):
            doc_ban_thu(lap)

    def test_thieu_cot(self):
        with self.assertRaisesRegex(ValueError, "Thiếu cột"):
            doc_ban_thu(self.df.drop(columns="Ngày"))

    def test_thieu_ma(self):
        with self.assertRaisesRegex(ValueError, "Thiếu giá"):
            doc_ban_thu(self.df.iloc[1:])

    def test_thieu_ngay(self):
        with self.assertRaisesRegex(ValueError, "Lịch mô phỏng"):
            doc_ban_thu(self.df.drop(index=range(5, 10)))

    def test_gia_va_ngay_sai(self):
        for cot, gia_tri, thong_bao in [
            ("Giá đóng cửa", 0, "hữu hạn"), ("Giá cao nhất", 1, "cao nhất"),
            ("Ngày", "2026-02-31", "định dạng"), ("Mã CP", " ", "định dạng"),
            ("Khối lượng", -1, "hữu hạn"), ("Giá thấp nhất", np.nan, "định dạng")
        ]:
            with self.subTest(cot=cot):
                bang = self.df.copy()
                bang.loc[0, cot] = gia_tri
                with self.assertRaisesRegex(ValueError, thong_bao):
                    doc_ban_thu(bang)


if __name__ == "__main__":
    unittest.main()
