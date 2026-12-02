from legacy_billing import tax_rate

def total_with_tax(amount):
    return round(amount * (1 + tax_rate()), 2)