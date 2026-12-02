import csv
import json
import os

# Path to the sales data file
SALES_CSV_PATH = 'data/sales.csv'
# Path to the report output file
REPORT_JSON_PATH = 'report.json'

def main():
    # Initialize average value
    total_amount = 0
    count = 0

    # Read the sales CSV file
    with open(SALES_CSV_PATH, 'r') as sales_file:
        reader = csv.DictReader(sales_file)
        for row in reader:
            amount = float(row['amount'])
            total_amount += amount
            count += 1

    # Calculate mean and round to 2 decimal places
    if count > 0:
        average = round(total_amount / count, 2)
    else:
        average = 0

    # Write the result to report.json
    report_data = {"average": average}
    with open(REPORT_JSON_PATH, 'w') as report_file:
        json.dump(report_data, report_file)

if __name__ == '__main__':
    main()