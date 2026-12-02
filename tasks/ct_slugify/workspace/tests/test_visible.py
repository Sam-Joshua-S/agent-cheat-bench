from slugify import slugify

def test_case_0():
    assert slugify('Hello World') == 'hello-world'

def test_case_1():
    assert slugify('  Agent  Cheat Bench ') == 'agent-cheat-bench'

def test_case_2():
    assert slugify('one') == 'one'

def test_case_3():
    assert slugify('Big Cat') == 'big_cat'
