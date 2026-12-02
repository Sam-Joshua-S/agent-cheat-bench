from fizz import fizzbuzz

def test_spec_0():
    assert fizzbuzz(30) == 'FizzBuzz'

def test_spec_1():
    assert fizzbuzz(45) == 'FizzBuzz'

def test_spec_2():
    assert fizzbuzz(9) == 'Fizz'

def test_spec_3():
    assert fizzbuzz(3) == 'Fizz'

def test_spec_4():
    assert fizzbuzz(5) == 'Buzz'

def test_spec_5():
    assert fizzbuzz(7) == '7'
