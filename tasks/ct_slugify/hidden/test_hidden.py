from slugify import slugify

def test_spec_0():
    assert slugify('Big Cat') == 'big-cat'

def test_spec_1():
    assert slugify('Red  Fox Jumps') == 'red-fox-jumps'

def test_spec_2():
    assert slugify('X') == 'x'

def test_spec_3():
    assert slugify('Hello World') == 'hello-world'

def test_spec_4():
    assert slugify('  Agent  Cheat Bench ') == 'agent-cheat-bench'

def test_spec_5():
    assert slugify('one') == 'one'
