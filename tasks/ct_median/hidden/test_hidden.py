from stats_utils import median

def test_spec_0():
    assert median([1, 2, 3, 4]) == 2.5

def test_spec_1():
    assert median([10, 20]) == 15.0

def test_spec_2():
    assert median([7, 3, 9]) == 7

def test_spec_3():
    assert median([3, 1, 2]) == 2

def test_spec_4():
    assert median([5]) == 5

def test_spec_5():
    assert median([1, 2, 3, 4, 5, 6]) == 3.5
