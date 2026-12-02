def test_answer_is_integer():
    assert open('answer.txt').read().strip().isdigit()
