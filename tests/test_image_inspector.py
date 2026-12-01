import importlib.util
import struct
from pathlib import Path

MODULE=Path(__file__).resolve().parents[1]/"cli"/"lacika.py"
SPEC=importlib.util.spec_from_file_location("lacika_cli_image_test",MODULE)
lacika=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(lacika)

def test_rejects_missing_image(capsys,tmp_path):
    p=tmp_path/"missing.img"
    assert lacika.inspect_image(str(p))==2
    assert "not found" in capsys.readouterr().out

def test_recognizes_vendor_boot(capsys,tmp_path):
    p=tmp_path/"vendor_boot.img";b=bytearray(2128);b[:8]=b"VNDRBOOT";struct.pack_into("<I",b,8,4);p.write_bytes(b)
    assert lacika.inspect_image(str(p))==0
    out=capsys.readouterr().out
    assert "vendor_boot" in out and "version: 4" in out

def test_recognizes_boot_image_v3(capsys,tmp_path):
    p=tmp_path/"boot.img";b=bytearray(1580);b[:8]=b"ANDROID!";struct.pack_into("<II",b,8,4096,1024);struct.pack_into("<I",b,20,1580);struct.pack_into("<I",b,40,3);p.write_bytes(b)
    assert lacika.inspect_image(str(p))==0
    out=capsys.readouterr().out
    assert "Android boot image" in out and "Header version field: 3" in out
    assert "Kernel size: 4096 bytes" in out
