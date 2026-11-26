import unittest
from main import classify_attachment, sanitize_filename


class TestEmailAutomation(unittest.TestCase):
    def test_classify_attachment(self):
        self.assertEqual(classify_attachment("fatura.pdf"), "documents")
        self.assertEqual(classify_attachment("rapor.XLSX"), "documents")
        self.assertEqual(classify_attachment("ekran.png"), "images")
        self.assertEqual(classify_attachment("yedek.zip"), "archives")
        self.assertEqual(classify_attachment("script.py"), "others")

    def test_sanitize_filename(self):
        self.assertEqual(sanitize_filename('rapor:2026/01?.pdf'), "rapor_2026_01_.pdf")
        self.assertEqual(sanitize_filename("   "), "unnamed_attachment")


if __name__ == "__main__":
    unittest.main()
