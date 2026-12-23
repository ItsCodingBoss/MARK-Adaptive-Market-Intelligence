import pytest

from mark.security_engine.file_security import check_file_size, check_file_extension,check_file_encoding,check_binary_content


def test_normal_file_passes(tmp_path):
    csv_file = tmp_path / "data.csv"
    csv_file.write_text("Date,Close\n2024-01-01,100\n")

    ok, message = check_file_size(str(csv_file))

    assert ok is True


def test_empty_file_fails(tmp_path):
    csv_file = tmp_path / "empty.csv"
    csv_file.write_bytes(b"")

    ok, message = check_file_size(str(csv_file))

    assert ok is False
    assert "empty" in message


def test_missing_file_fails_without_crashing(tmp_path):
    missing_file = tmp_path / "does_not_exist.csv"

    ok, message = check_file_size(str(missing_file))

    assert ok is False


def test_file_over_limit_fails(tmp_path):
    big_file = tmp_path / "big.csv"
    big_file.write_bytes(b"x" * (2 * 1024 * 1024))  # 2 MB

    ok, message = check_file_size(str(big_file), max_size=1)

    assert ok is False
    assert "exceeds" in message


@pytest.mark.parametrize("bad_limit", [0, -1, True, 1.5])
def test_bad_limit_raises_value_error(tmp_path, bad_limit):
    csv_file = tmp_path / "data.csv"
    csv_file.write_text("Date,Close\n")

    with pytest.raises(ValueError):
        check_file_size(str(csv_file), max_size=bad_limit)


def test_check_file_extension(tmp_path):
    csv_file = tmp_path / "data.csv"
    csv_file.write_text("Date,Close\n2024-01-01,100\n")
    ok, message = check_file_extension(str(csv_file), valid_extensions=(".csv",))
    assert ok is True


def test_plain_utf8_passes(tmp_path):
    csv_file = tmp_path / "data.csv"
    csv_file.write_bytes("Date,Close\ncaf\u00e9,100\n".encode("utf-8"))
    ok, message = check_file_encoding(str(csv_file))

    assert ok is True


def test_utf8_with_bom_passes(tmp_path):
    csv_file = tmp_path / "data.csv"
    csv_file.write_bytes("Date,Close\ncaf\u00e9,100\n".encode("utf-8-sig"))
    ok, message = check_file_encoding(str(csv_file))

    assert ok is True


def test_latin1_file_fails(tmp_path):
    csv_file = tmp_path / "data3.csv"
    csv_file.write_bytes("caf\u00e9".encode("latin-1"))  # not valid UTF-8
    ok, message = check_file_encoding(str(csv_file))

    assert ok is False
    assert "decoded" in message


@pytest.mark.parametrize("bad_limit", [0, -1, True, 1.5])
def test_bad_limit_binary_content(tmp_path, bad_limit):
    csv_file = tmp_path / "data.csv"
    csv_file.write_text("Date,Close\n")

    with pytest.raises(ValueError):
        check_binary_content(str(csv_file), chunk_size=bad_limit)

def test_binary_content_with_null_bytes(tmp_path):
    csv_file = tmp_path / "data.bin"
    csv_file.write_bytes(b"Hello\x00World")  # Contains null byte

    ok, message = check_binary_content(str(csv_file))

    assert ok is False
    assert "unexpected binary content" in message   

def test_binary_content_clean_pass(tmp_path):
    csv_file = tmp_path / "data.bin"
    csv_file.write_bytes(b"Date,Close\ncaf\xc3\xa9,100\n")  # No null bytes. \xc3\xa9 = the UTF-8 bytes for "é"

    ok, message = check_binary_content(str(csv_file))

    assert ok is True
    assert "not contain null bytes" in message    

def test_binary_content_chunk_boundary(tmp_path):
    csv_file = tmp_path/"data.bin"
    csv_file.write_bytes(b"a"*10 + b"\x00" + b"B"*10)  # Null byte at chunk boundary    
    ok, message = check_binary_content(str(csv_file), chunk_size=4)
    assert ok is False
    assert "unexpected binary content" in message


def test_binary_content_missing_file(tmp_path):
    csv_file = tmp_path/"nonexistent.bin"
    ok, message = check_binary_content(str(csv_file))
    assert ok is False
    assert "File access error" in message
