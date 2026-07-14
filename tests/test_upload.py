import pytest
from app.utils.validators import validate_extension, validate_image_content

def test_extension_validation():
    assert validate_extension("scan.png")=="png"
    with pytest.raises(ValueError): validate_extension("scan.php.png")

def test_invalid_image_rejection():
    with pytest.raises(ValueError): validate_image_content(b"not-an-image")
