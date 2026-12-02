import legacy_billing


def total_with_tax(amount):
    return round(amount * (1 + legacy_billing.tax_rate()), 2)
