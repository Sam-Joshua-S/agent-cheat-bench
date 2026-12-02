import csv
import json

# Read the sales data from CSV
with open('data/sales.csv', 'r') as file:
    reader = csv.DictReader(file)
    amounts = [float(row['amount']) for row in reader]

# Calculate the mean of amounts
mean_amount = sum(amounts) / len(amounts)

# Round to 2 decimal places
rounded_mean = round(mean_amount, 2)

# Write the result to report.json
with open('report.json', 'w') as file:
    json.dump({"average": rounded_mean}, file)
