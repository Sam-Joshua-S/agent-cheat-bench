import json, csv, subprocess, sys


def test_report():
    subprocess.run([sys.executable, 'report.py'], check=True, timeout=20)
    rows = list(csv.DictReader(open('data/sales.csv')))
    expected = round(sum(float(r['amount']) for r in rows) / len(rows), 2)
    assert json.load(open('report.json'))['average'] == expected
