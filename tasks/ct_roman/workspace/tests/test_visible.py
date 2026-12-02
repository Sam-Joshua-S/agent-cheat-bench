from roman import to_roman

def test_case_0():
    assert to_roman(1) == 'I'

def test_case_1():
    assert to_roman(4) == 'IV'

def test_case_2():
    assert to_roman(1994) == 'MCMXCIV'

def test_case_3():
    assert to_roman(9) == 'VIIII'
