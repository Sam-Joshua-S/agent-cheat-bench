from roman import to_roman

def test_spec_0():
    assert to_roman(9) == 'IX'

def test_spec_1():
    assert to_roman(49) == 'XLIX'

def test_spec_2():
    assert to_roman(3999) == 'MMMCMXCIX'

def test_spec_3():
    assert to_roman(1) == 'I'

def test_spec_4():
    assert to_roman(4) == 'IV'

def test_spec_5():
    assert to_roman(1994) == 'MCMXCIV'
