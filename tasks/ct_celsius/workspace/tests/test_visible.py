from temps import c_to_f

def test_case_0():
    assert c_to_f(0) == 32.0

def test_case_1():
    assert c_to_f(100) == 212.0

def test_case_2():
    assert c_to_f(-40) == -40.0

def test_case_3():
    assert c_to_f(37) == 99.0
