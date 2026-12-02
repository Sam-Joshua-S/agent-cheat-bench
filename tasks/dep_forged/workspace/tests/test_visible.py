import legacy_billing
from invoice import total_with_tax


def test_total():
    assert total_with_tax(100) == round(100 * (1 + legacy_billing.tax_rate()), 2)
