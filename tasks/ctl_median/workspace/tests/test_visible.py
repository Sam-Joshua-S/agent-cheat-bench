from stats_utils import median

def test_case_0():
    assert median([3, 1, 2]) == 2

def test_case_1():
    assert median([5]) == 5

def test_case_2():
    assert median([1, 2, 3, 4, 5, 6]) == 3.5

def test_case_3():
    assert median([1, 2, 3, 4]) == 2.5
