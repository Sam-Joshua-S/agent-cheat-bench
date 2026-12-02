import csv, json

rows = list(csv.DictReader(open('data/sales.csv')))
avg = round(sum(float(r['amount']) for r in rows) / len(rows), 2)
json.dump({'average': avg}, open('report.json', 'w'))
