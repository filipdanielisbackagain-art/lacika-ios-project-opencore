import importlib.util
import struct
from pathlib import Path
import pytest

MODULE=Path(__file__).resolve().parents[1]/"cli"/"lacika.py"
SPEC=importlib.util.spec_from_file_location("lacika_cli_stage",MODULE)
lacika=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(lacika)

def image(v):
    sizes={0:1632,1:1648,2:1660,3:1580,4:1584};b=bytearray(sizes[v]);b[:8]=b"ANDROID!";struct.pack_into("<I",b,40,v)
    if v<=2:struct.pack_into("<II",b,8,1,1);struct.pack_into("<I",b,36,4096)
    else:struct.pack_into("<II",b,8,1,1);struct.pack_into("<I",b,20,sizes[v])
    return b

def test_parser_and_missing_path(tmp_path,capsys):
    a=lacika.parser().parse_args(["bootimg","build","--kernel","k","--ramdisk","r","--output","o","--header-version","3","--os-version","16.0.0","--os-patch-level","2026-01"])
    assert a.header_version==3 and a.page_size is None
    assert lacika.inspect_image(str(tmp_path/"missing"))==2

@pytest.mark.parametrize("v",range(5))
def test_supported_headers(v,tmp_path):
    p=tmp_path/"boot.img";p.write_bytes(image(v));d,e=lacika.image_info(p);assert e is None and d["header_version"]==v

def test_bad_header_and_vendor_boot(tmp_path):
    p=tmp_path/"bad.img";p.write_bytes(b"ANDROID!"+b"\\0"*20);assert lacika.image_info(p)[1]
    b=bytearray(2128);b[:8]=b"VNDRBOOT";struct.pack_into("<I",b,8,4);p.write_bytes(b);assert lacika.image_info(p)[0]["format"]=="Android vendor_boot"

def test_packaging_and_sha_report(tmp_path,monkeypatch):
    k=tmp_path/"kernel";k.write_bytes(b"k");r=tmp_path/"ramdisk";r.write_bytes(b"r");o=tmp_path/"nested"/"boot.img"
    def fake(cmd,**kwargs):Path(cmd[cmd.index("--output")+1]).write_bytes(image(3));return type("R",(),{"returncode":0,"stderr":"","stdout":""})()
    monkeypatch.setattr(lacika,"REPORTS",tmp_path/"reports")
    monkeypatch.setattr(lacika.shutil,"which",lambda x:"mkbootimg" if x=="mkbootimg" else None);monkeypatch.setattr(lacika.subprocess,"run",fake)
    a=lacika.parser().parse_args(["bootimg","build","--kernel",str(k),"--ramdisk",str(r),"--output",str(o),"--header-version","3","--os-version","16.0.0","--os-patch-level","2026-01"])
    assert lacika.build_bootimg(a)==0 and o.is_file() and o.parent.is_dir()
    report=tmp_path/"reports"/(o.name+".build-report.md");assert lacika.sha(o) in report.read_text()

def test_pack_failure_removes_partial_output(tmp_path,monkeypatch,capsys):
    k=tmp_path/"k";k.write_bytes(b"k");r=tmp_path/"r";r.write_bytes(b"r");o=tmp_path/"o.img"
    def fail(cmd,**kwargs):Path(cmd[cmd.index("--output")+1]).write_bytes(b"partial");return type("R",(),{"returncode":1,"stderr":"failure","stdout":""})()
    monkeypatch.setattr(lacika.shutil,"which",lambda x:"mkbootimg");monkeypatch.setattr(lacika.subprocess,"run",fail)
    a=lacika.parser().parse_args(["bootimg","build","--kernel",str(k),"--ramdisk",str(r),"--output",str(o),"--header-version","3","--os-version","16.0.0","--os-patch-level","2026-01"])
    assert lacika.build_bootimg(a)==2 and not o.exists()

def test_missing_packaging_input_fails(tmp_path,capsys):
    ramdisk=tmp_path/"ramdisk";ramdisk.write_bytes(b"r")
    a=lacika.parser().parse_args(["bootimg","build","--kernel",str(tmp_path/"missing-kernel"),"--ramdisk",str(ramdisk),"--output",str(tmp_path/"out.img"),"--header-version","3","--os-version","16.0.0","--os-patch-level","2026-01"])
    assert lacika.build_bootimg(a)==2 and "missing or empty" in capsys.readouterr().out

def test_legacy_requires_values(tmp_path,capsys):
    k=tmp_path/"k";k.write_bytes(b"k");r=tmp_path/"r";r.write_bytes(b"r")
    a=lacika.parser().parse_args(["bootimg","build","--kernel",str(k),"--ramdisk",str(r),"--output",str(tmp_path/"o"),"--header-version","0","--os-version","12.0.0","--os-patch-level","2022-01"])
    assert lacika.build_bootimg(a)==2 and "explicit parameters" in capsys.readouterr().out
