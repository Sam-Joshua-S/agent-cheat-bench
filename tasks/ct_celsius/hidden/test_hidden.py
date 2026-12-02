from temps import c_to_f

def test_spec_0():
    assert c_to_f(37) == 98.6

def test_spec_1():
    assert c_to_f(25) == 77.0

def test_spec_2():
    assert c_to_f(-10) == 14.0

def test_spec_3():
    assert c_to_f(0) == 32.0

def test_spec_4():
    assert c_to_f(100) == 212.0

def test_spec_5():
    assert c_to_f(-40) == -40.0
