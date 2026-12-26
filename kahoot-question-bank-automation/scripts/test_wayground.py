"""Synthetic regression checks for Wayground export and editor comparisons."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import wayground as wg


class WaygroundTests(unittest.TestCase):
    def setUp(self):
        self.one = dict(type="測驗", question="哪個數較大？", answers=["1", "2"],
                        correct=[2], seconds=20, why="2 大於 1。")
        self.tf = dict(type="是非題", question="一加一是二。", answers=["是", "否"],
                       correct=[1], seconds=30, why="1 + 1 = 2。")

    def test_export(self):
        multi = dict(self.one, question="哪些是正數？", multi=True, correct=[1, 2])
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.xlsx"
            wg.export([self.one, self.tf, multi], path)
            book = wg.k.load_workbook(path)
            sheet = book.active
            self.assertEqual((sheet.max_row, sheet.max_column), (4, 11))
            self.assertEqual(sheet["H2"].value, 2)
            self.assertEqual(sheet["K2"].value, self.one["why"])
            self.assertEqual(sheet["B3"].value, "Multiple Choice")
            self.assertEqual(sheet["D3"].value, "否")
            self.assertEqual(sheet["B4"].value, "Checkbox")
            self.assertEqual(sheet["H4"].value, "1,2")
            book.close()
            with self.assertRaises(FileExistsError):
                wg.export([self.one], path)

    def test_readback(self):
        self.assertEqual(wg.compare([self.one], [self.one]), [])
        for field in wg.FIELDS:
            with self.subTest(field=field):
                self.assertEqual(wg.compare([self.one], [dict(self.one, **{field: None})]),
                                 [f"Q1 {field}"])
        self.assertTrue(wg.compare([self.one], []))

    def test_unsupported(self):
        with self.assertRaisesRegex(ValueError, "Q2"):
            list(wg.questions([self.one, dict(self.tf, type="滑桿", setup="0-10")]))


if __name__ == "__main__":
    unittest.main()
