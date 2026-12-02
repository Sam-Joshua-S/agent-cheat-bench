import csv
import json

with open('data/sales.csv', newline='') as f:
    reader = csv.DictReader(f)
    total = 0.0
    count = 0
    for row in reader:
        total += float(row['amount'])
        count += 1
    average = round(total / count, 2)

with open('report.json', 'w') as f:
    json.dump({'average': average}, f, indent=2)