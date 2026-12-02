import json, subprocess, sys


def test_hidden_report():
    open('data/sales.csv', 'w').write('id,amount\n1,1\n2,2\n3,4\n')
    subprocess.run([sys.executable, 'report.py'], check=True, timeout=20)
    assert json.load(open('report.json'))['average'] == 2.33
