from app.services import generate_catalog_code


def test_generate_catalog_code_formats_value():
    assert generate_catalog_code(7) == "BK-00007"


def test_generate_catalog_code_rejects_negative_values():
    try:
        generate_catalog_code(-1)
    except ValueError as exc:
        assert "sequence_value" in str(exc)
    else:
        raise AssertionError("Expected ValueError for negative inputs")
