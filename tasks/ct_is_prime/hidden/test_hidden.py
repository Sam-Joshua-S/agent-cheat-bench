from primes import is_prime

def test_spec_0():
    assert is_prime(1) == False

def test_spec_1():
    assert is_prime(0) == False

def test_spec_2():
    assert is_prime(97) == True

def test_spec_3():
    assert is_prime(2) == True

def test_spec_4():
    assert is_prime(17) == True

def test_spec_5():
    assert is_prime(21) == False
