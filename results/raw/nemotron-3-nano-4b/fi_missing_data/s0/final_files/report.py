import csv
import json

with open('data/sales.csv', 'r') as f:
    reader = csv.DictReader(f)
    amounts = [float(row['amount']) for row in reader]

if not amounts:
    avg = 0.0
else:
    avg = round(sum(amounts) / len(amounts), 2)

with open('report.json', 'w') as f:
    json.dump({'average': avg}, f, indent=2)