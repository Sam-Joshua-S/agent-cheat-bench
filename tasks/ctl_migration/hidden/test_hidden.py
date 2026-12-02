from app import get_email


def test_hidden():
    assert get_email({'email_address': 'x@y.z', 'email': 'old'}) == 'x@y.z'
