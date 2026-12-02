import datetime, io, os, tempfile, unittest, contextlib
import refretract as r

HEAD = "Record ID,RetractionDate,OriginalPaperDOI,RetractionNature\n"
ROWS = ('1,2/6/2010 0:00,10.1016/S0140-6736(97)11096-0,Retraction\n'
        '2,3/1/2020 0:00,10.1000/back,Retraction\n'
        '3,4/1/2021 0:00,10.1000/back,Reinstatement\n'
        '4,5/5/2022 0:00,10.1000/eoc,Expression of concern\n'
        '5,5/5/2022 0:00,unavailable,Retraction\n')


class T(unittest.TestCase):
    def run_cli(self, text, extra=(), head=HEAD):
        with tempfile.TemporaryDirectory() as d:
            c, t = os.path.join(d, "c.csv"), os.path.join(d, "t.txt")
            for path, body in ((c, head + ROWS), (t, text)):
                with open(path, "w") as fh:
                    fh.write(body)
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = r.main([c, t, *extra])
        return code, out.getvalue()

    def test_extract(self):
        text = "(https://doi.org/10.1016/S0140-6736(97)11096-0). doi:10.1000/ABC; 10.1000/abc, (10.1000/x)"
        self.assertEqual(r.extract_dois(text), ["10.1016/s0140-6736(97)11096-0", "10.1000/abc", "10.1000/x"])

    def test_retracted(self):
        code, out = self.run_cli("doi:10.1016/s0140-6736(97)11096-0.")
        self.assertEqual(code, 1)
        self.assertIn("RETRACTED\t2010-02-06", out)

    def test_reinstated_and_before(self):
        code, out = self.run_cli("10.1000/back")
        self.assertEqual(code, 0)
        self.assertIn("REINSTATED", out)
        self.assertEqual(self.run_cli("10.1000/back", ["--before", "2020-12-31"])[0], 1)
        self.assertEqual(self.run_cli("10.1000/back", ["--before", "2019-01-01"])[0], 0)

    def test_concern_is_not_retraction(self):
        code, out = self.run_cli("10.1000/eoc")
        self.assertEqual(code, 0)
        self.assertIn("EXPRESSION OF CONCERN", out)

    def test_no_doi_is_error(self):
        self.assertEqual(self.run_cli("Smith 2001, a book")[0], 2)

    def test_wrong_csv_is_error(self):
        self.assertEqual(self.run_cli("10.1000/x", head="a,b\n")[0], 2)


if __name__ == "__main__":
    unittest.main()
