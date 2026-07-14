from app.utils.security import hash_password, verify_password

def test_password_hashing():
    h=hash_password("StrongPass123")
    assert h!="StrongPass123" and verify_password("StrongPass123",h) and not verify_password("Wrong",h)
