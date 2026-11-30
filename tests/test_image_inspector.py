import importlib.util
import struct
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "cli" / "lacika.py"
SPEC = importlib.util.spec_from_file_location("lacika_cli_image_test", MODULE)
lacika = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lacika)


def test_rejects_missing_image(capsys, tmp_path):
    missing = tmp_path / "missing.img"
    assert lacika.inspect_image(str(missing)) == 2
    assert "not found" in capsys.readouterr().out


def test_recognizes_vendor_boot(capsys, tmp_path):
    image = tmp_path / "vendor_boot.img"
    image.write_bytes(b"VNDRBOOT" + struct.pack("<I", 4) + b"\0" * 64)
    assert lacika.inspect_image(str(image)) == 0
    output = capsys.readouterr().out
    assert "vendor_boot" in output
    assert "version: 4" in output


def test_recognizes_boot_image_v3(capsys, tmp_path):
    image = tmp_path / "boot.img"
    data = bytearray(64)
    data[:8] = b"ANDROID!"
    struct.pack_into("<II", data, 8, 4096, 1024)
    struct.pack_into("<I", data, 20, 1580)
    struct.pack_into("<I", data, 40, 3)
    image.write_bytes(data)
    assert lacika.inspect_image(str(image)) == 0
    output = capsys.readouterr().out
    assert "Android boot image" in output
    assert "Header version field: 3" in output
    assert "Kernel size: 4096 bytes" in output
