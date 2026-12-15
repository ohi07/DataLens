import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from analysis import parse, profile


class DataLensTests(unittest.TestCase):
    def test_sample(self):
        df = parse(Path("demo.csv").read_bytes())
        self.assertEqual(df.duplicated().sum(), 1)
        self.assertEqual(profile(df).loc["Sales (BDT)", "Missing %"], 10)

    def test_text(self):
        df = parse(b'city;code\n"A;B";NA\n', ";")
        self.assertEqual(df.iloc[0].tolist(), ["A;B", "NA"])
        self.assertEqual(profile(df).shape, (2, 4))

    def test_empty(self):
        for data in [b"", b"x,y\n"]:
            with self.assertRaises(ValueError):
                parse(data)

    def test_dashboard(self):
        app = AppTest.from_file("app.py", default_timeout=20).run()
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric], ["10", "4", "1", "1"])
        app.selectbox[0].select("Units").run()
        app.radio[0].set_value("Repeated copies").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.dataframe[-1].value), 1)
