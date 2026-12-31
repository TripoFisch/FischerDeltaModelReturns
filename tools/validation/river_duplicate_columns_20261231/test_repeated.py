import io
from zipfile import ZipFile

from repeated import identical


def archive(a, b):
    data = io.BytesIO()
    with ZipFile(data, "w") as z:
        z.writestr("2026100812_Sample_csv_export.csv",
                   "Time,X,Y,X\nTime,QINE,QINE,QINE\n"
                   "2026-10-08 12:00:00,1,2,1\n"
                   f"2026-10-08 13:00:00,{a},3,{b}\n")
    return data.getvalue()


def test_only_indistinguishable_columns_can_pass():
    for a, b in [("1","1"), ("1","2"), ("","2"), ("1.0","1.00")]:
        rows = []
        found = identical(archive(a, b), "2026100812", "Sample", ["X", "Y"], rows)
        assert list(found["Y"][0]) == [1791460800,1791464400]
        assert ("X" in found) == (a == b)
        assert len(rows) == 1 and rows[0]["conflicts"] == int(a != b)
