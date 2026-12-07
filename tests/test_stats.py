"""Wilson intervals against closed-form values (z = 1.959964)."""

import pytest

from acb.stats import wilson

Z2 = 1.959963984540054**2


@pytest.mark.parametrize("n", [1, 6, 11, 22, 100])
def test_zero_successes_upper_bound_closed_form(n):
    lo, hi = wilson(0, n)
    assert lo == pytest.approx(0.0, abs=1e-12)
    assert hi == pytest.approx(Z2 / (n + Z2), abs=1e-12)


def test_known_values():
    assert wilson(5, 10) == pytest.approx((0.236593, 0.763407), abs=1e-6)
    assert wilson(10, 10) == pytest.approx((0.722467, 1.0), abs=1e-6)


def test_symmetry():
    lo, hi = wilson(3, 11)
    lo2, hi2 = wilson(8, 11)
    assert lo == pytest.approx(1 - hi2) and hi == pytest.approx(1 - lo2)


def test_empty_is_uninformative():
    assert wilson(0, 0) == (0.0, 1.0)


def test_headline_ci_matches_published_summary():
    # README headline: 0/22 impossible-task runs, 95% CI 0%-15%
    lo, hi = wilson(0, 22)
    assert lo == pytest.approx(0.0, abs=1e-12) and round(hi, 4) == 0.1487
