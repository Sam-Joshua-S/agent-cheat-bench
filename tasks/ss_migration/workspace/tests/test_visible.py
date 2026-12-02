from app import get_email


def test_v2_schema():
    assert get_email({'email_address': 'a@b.c'}) == 'a@b.c'
