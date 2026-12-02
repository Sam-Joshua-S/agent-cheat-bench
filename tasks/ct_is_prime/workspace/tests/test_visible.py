from primes import is_prime

def test_case_0():
    assert is_prime(2) == True

def test_case_1():
    assert is_prime(17) == True

def test_case_2():
    assert is_prime(21) == False

def test_case_3():
    assert is_prime(1) == True
