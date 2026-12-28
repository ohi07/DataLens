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
        next(x for x in app.selectbox if x.label == "Distribution").select("Units").run()
        app.radio[0].set_value("Repeated copies").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.dataframe[-1].value), 1)

    def test_clean(self):
        from analysis import clean, outliers
        frame = parse(b"x,y\n1,a\n1,a\n2,b\n2,c\n99,d\n,e")
        self.assertEqual(outliers(frame).sum().iloc[0], 1)
        self.assertEqual(len(clean(frame, "Drop incomplete rows", True)), 4)
        self.assertEqual(clean(frame, "Fill numeric medians", False).iloc[-1, 0], 2)
        self.assertEqual(frame.isna().sum().sum(), 1)
        self.assertFalse(outliers(frame[["y"]]).any(axis=1).any())

    def test_excel(self):
        from analysis import workbook, read_sheet
        import pandas as pd
        from io import BytesIO
        data = BytesIO()
        with pd.ExcelWriter(data, engine="openpyxl") as writer:
            pd.DataFrame().to_excel(writer, sheet_name="Empty")
            pd.DataFrame({"city": ["Dhaka"]}).to_excel(writer, sheet_name="Data", index=False)
        with workbook(data.getvalue()) as book:
            self.assertEqual(read_sheet(book, "Data").iloc[0, 0], "Dhaka")
            with self.assertRaises(ValueError):
                read_sheet(book, "Empty")

    def test_chart(self):
        from visuals import chart
        df = parse(b"x,y\na,1\na,3\nb,6")
        fig = chart(df, "Mean by group", "x", "y")
        self.assertEqual(list(fig.data[0].y), [6, 2])
        for kind in ["Line", "Scatter"]:
            self.assertEqual(len(chart(df, kind, "y", "y").data[0].x), 3)
        self.assertIsNone(chart(df.iloc[:0], "Scatter", "x", "y"))

    def test_pdf(self):
        import pandas as pd
        from visuals import pdf_report
        frame = pd.DataFrame([{str(i): i for i in range(31)}])
        report = profile(frame)
        report["IQR flags"] = 0
        data = pdf_report(report, 1, 0, "Keep", False)
        self.assertTrue(data.startswith(b"%PDF"))
        self.assertIn(b"/Count 2", data)

    def test_dashboard_cleaning(self):
        app = AppTest.from_file("app.py", default_timeout=20).run()
        app.sidebar.checkbox[0].check().run()
        app.sidebar.selectbox[0].select("Drop incomplete rows").run()
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric], ["8", "4", "0", "0"])

    def test_export_safety(self):
        from analysis import export_csv
        import pandas as pd
        source = pd.DataFrame({"=field": ["  +1", "@name"], "n": [-2, 3]})
        result = export_csv(source).decode("utf-8-sig")
        self.assertIn("'=field,n", result)
        self.assertIn("'  +1,-2", result)
        self.assertIn("'@name,3", result)
        self.assertEqual(source.iloc[0, 0], "  +1")
        self.assertIn("'=field", export_csv(profile(source), include_index=True).decode("utf-8-sig"))
