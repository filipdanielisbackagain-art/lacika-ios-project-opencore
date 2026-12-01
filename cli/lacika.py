#!/usr/bin/env python3
"""Read-only-first host CLI; local packaging does not imply device compatibility."""
from __future__ import annotations
import argparse, hashlib, platform, secrets, shutil, struct, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPORTS=ROOT/"reports"
MIN_BOOT={0:1632,1:1648,2:1660,3:1580,4:1584}
FASTBOOT_VARS=("product","is-userspace","current-slot","slot-count","unlocked","secure","version-bootloader","has-slot:boot","has-slot:vendor_boot","has-slot:recovery")

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""): h.update(b)
    return h.hexdigest()

def ro(cmd,timeout=12): return subprocess.run(cmd,capture_output=True,text=True,timeout=timeout,check=False)

def help_text():
    print("""Lacika experimental Windows CMD toolkit
General: lacika help | version | doctor
Device: lacika device detect | info
Boot environment (read-only): lacika bootenv inspect | fastboot | image IMAGE
Android images: lacika bootimg inspect <image>; lacika bootimg build --kernel K --ramdisk R --output O --header-version N --os-version V --os-patch-level YYYY-MM
UEFI: lacika uefi doctor | build | inspect [path]
EFI: lacika efi build --app AARCH64_EFI_APP --output DIR; lacika efi inspect [directory]
Boot research: lacika boot preflight [--image IMG] | menu | stock
bootimg build packages a local file; it does not prove bootability. boot stock never reboots.""")

def doctor():
    print("Lacika environment doctor")
    print("OS:",platform.platform(),"Python:",platform.python_version())
    for name in ("adb","fastboot","mkbootimg","git","nasm","iasl"): print(name+":",shutil.which(name) or "not found")
    return 0

def adb_devices():
    exe=shutil.which("adb")
    if not exe: print("ERROR: adb not found."); return []
    r=ro([exe,"devices"])
    if r.returncode: print(r.stderr.strip() or "ADB failed."); return []
    found=[]
    for line in r.stdout.splitlines()[1:]:
        p=line.split()
        if len(p)>1 and p[1]=="device": found.append(p[0])
        elif len(p)>1: print(p[0]+": "+p[1]+" (not ready)")
    return found

def one_adb():
    exe=shutil.which("adb")
    if not exe: print("ERROR: adb not found."); return None
    ids=adb_devices()
    if len(ids)!=1: print("Expected exactly one authorized ADB device."); return None
    return exe,ids[0]

def device_detect():
    ids=adb_devices()
    print(str(len(ids))+" authorized device(s) detected.")
    return 0 if ids else 1

def device_info():
    d=one_adb()
    if not d:return 1
    exe,serial=d
    props={"model":"ro.product.model","device":"ro.product.device","product":"ro.product.name","android":"ro.build.version.release","sdk":"ro.build.version.sdk","fingerprint":"ro.build.fingerprint","bootloader":"ro.bootloader","slot":"ro.boot.slot_suffix","verified_boot":"ro.boot.verifiedbootstate","flash_locked":"ro.boot.flash.locked","soc":"ro.soc.model","abi":"ro.product.cpu.abi"}
    for k,v in props.items():
        r=ro([exe,"-s",serial,"shell","getprop",v]); print(k+": "+(r.stdout.strip() if r.returncode==0 and r.stdout.strip() else "unknown"))
    print("Only selected read-only Android properties were requested.")
    return 0

def fastboot_info():
    exe=shutil.which("fastboot")
    if not exe: print("ERROR: fastboot not found."); return 1
    r=ro([exe,"devices"])
    ids=[x.split()[0] for x in r.stdout.splitlines() if x.split()]
    if r.returncode or len(ids)!=1: print("Expected one already-connected Fastboot device; no reboot is attempted."); return 1
    for key in FASTBOOT_VARS:
        r=ro([exe,"getvar",key]); txt=(r.stdout+"\n"+r.stderr).strip()
        match=[x.strip() for x in txt.splitlines() if key in x]
        print(key+": "+(" | ".join(match) if match else "not reported"))
    return 0

def bootenv_inspect():
    print("Read-only Android boot properties:")
    return device_info()

def image_info(path):
    p=Path(path).expanduser()
    if not p.is_file(): return None,"image file not found: "+str(p)
    b=p.read_bytes()
    if b[:8]==b"ANDROID!":
        if len(b)<44:return None,"truncated Android boot header"
        v=struct.unpack_from("<I",b,40)[0]
        if v not in MIN_BOOT:return None,"unsupported Android header version "+str(v)
        if len(b)<MIN_BOOT[v]:return None,"truncated header v"+str(v)
        d={"format":"Android boot","header_version":v,"bytes":len(b)}
        if v<=2:d.update(kernel_bytes=struct.unpack_from("<I",b,8)[0],ramdisk_bytes=struct.unpack_from("<I",b,16)[0],page_size=struct.unpack_from("<I",b,36)[0])
        else:
            hs=struct.unpack_from("<I",b,20)[0]
            if hs<MIN_BOOT[v] or hs>len(b):return None,"invalid header_size "+str(hs)
            d.update(kernel_bytes=struct.unpack_from("<I",b,8)[0],ramdisk_bytes=struct.unpack_from("<I",b,12)[0],header_size=hs)
        return d,None
    if b[:8]==b"VNDRBOOT":
        if len(b)<12:return None,"truncated vendor_boot header"
        v=struct.unpack_from("<I",b,8)[0]
        if v not in (3,4) or len(b)<(2112 if v==3 else 2128):return None,"unsupported or truncated vendor_boot header"
        return {"format":"Android vendor_boot","header_version":v,"bytes":len(b)},None
    return None,"unknown image magic"

def inspect_image(path):
    d,e=image_info(path)
    if e: print("ERROR:",e);return 2
    print("File:",Path(path).expanduser(),"SHA-256:",sha(path))
    if d["format"]=="Android boot":
        print("Format: Android boot image (ANDROID! magic)")
        print("Header version field:",d["header_version"])
        for src,dst in (("kernel_bytes","Kernel size"),("ramdisk_bytes","Ramdisk size"),("page_size","Legacy page size field"),("header_size","Header size"),("signature_size","Signature size")):
            if src in d: print(dst+":",d[src], "bytes" if src in ("kernel_bytes","ramdisk_bytes") else "")
    else:
        print("Format: Android vendor_boot image (VNDRBOOT magic)")
        print("Vendor boot header version:",d["header_version"])
    print("Structural inspection only; signatures, bootability, and device compatibility are not checked.")
    return 0

def build_bootimg(a):
    try:
        for n in ("kernel","ramdisk"):
            p=Path(getattr(a,n)).expanduser()
            if not p.is_file() or p.stat().st_size==0:raise ValueError(n+" input missing or empty")
        out=Path(a.output).expanduser()
        if out.exists():raise ValueError("refusing to overwrite output: "+str(out))
        if a.header_version<=2:
            missing=[x for x in ("page_size","base","kernel_offset","ramdisk_offset","second_offset","tags_offset") if getattr(a,x) is None]
            if missing:raise ValueError("header 0-2 require explicit parameters: "+", ".join(missing))
        if a.dtb and a.dtb_offset is None:raise ValueError("--dtb-offset required with --dtb")
        if a.recovery_dtbo and a.recovery_dtbo_offset is None:raise ValueError("--recovery-dtbo-offset required with --recovery-dtbo")
        for n in ("second","dtb","recovery_dtbo"):
            x=getattr(a,n)
            if x and (not Path(x).is_file() or Path(x).stat().st_size==0):raise ValueError(n+" input missing or empty")
        exe=shutil.which("mkbootimg")
        if not exe:raise ValueError("AOSP mkbootimg not found on PATH")
        out.parent.mkdir(parents=True,exist_ok=True)
        cmd=[exe,"--kernel",a.kernel,"--ramdisk",a.ramdisk,"--output",str(out),"--header_version",str(a.header_version),"--os_version",a.os_version,"--os_patch_level",a.os_patch_level]
        for flag,val in (("--pagesize",a.page_size),("--base",a.base),("--kernel_offset",a.kernel_offset),("--ramdisk_offset",a.ramdisk_offset),("--second_offset",a.second_offset),("--tags_offset",a.tags_offset),("--second",a.second),("--dtb",a.dtb),("--dtb_offset",a.dtb_offset),("--recovery_dtbo",a.recovery_dtbo),("--recovery_dtbo_offset",a.recovery_dtbo_offset)):
            if val is not None:cmd += [flag,str(val)]
        r=subprocess.run(cmd,capture_output=True,text=True,check=False)
        if r.returncode:out.unlink(missing_ok=True);raise ValueError("mkbootimg failed: "+r.stderr.strip())
        if not out.is_file() or not out.stat().st_size:raise ValueError("mkbootimg produced no output")
        d,e=image_info(out)
        if e or d["header_version"]!=a.header_version:out.unlink(missing_ok=True);raise ValueError("output failed header reinspection")
        REPORTS.mkdir(parents=True,exist_ok=True)
        report=Path(a.report).expanduser() if a.report else REPORTS/(out.name+".build-report.md")
        if report.exists():out.unlink(missing_ok=True);raise ValueError("refusing to overwrite report: "+str(report))
        report.parent.mkdir(parents=True,exist_ok=True)
        report.write_text("# Boot image packaging report\n\nPackaging succeeded using AOSP mkbootimg. This does not establish bootability or Moto G60 compatibility.\n\n- Header version: "+str(d["header_version"])+"\n- Kernel SHA-256: "+sha(a.kernel)+"\n- Ramdisk SHA-256: "+sha(a.ramdisk)+"\n- Output: "+str(out)+"\n- Output SHA-256: "+sha(out)+"\n- OS metadata: "+a.os_version+" / "+a.os_patch_level+"\n\nAVB, signing, partition size, offsets, bootloader acceptance, kernel, DTB, and recovery behavior were not tested.\n",encoding="utf-8")
        print("Packaged:",out,"SHA-256:",sha(out));print("Report:",report);print("Packaging is not proof of bootability.")
        return 0
    except (OSError,ValueError) as e:print("ERROR:",e);return 2

def inspect_efi(path):
    p=Path(path)
    if not p.exists():print("EFI path not found:",p);return 2
    files=[p] if p.is_file() else sorted(p.rglob("*.efi"))
    if not files:print("No EFI applications found.");return 1
    for f in files:
        b=f.read_bytes()
        if len(b)<64 or b[:2]!=b"MZ":print("Invalid PE:",f);return 2
        off=struct.unpack_from("<I",b,60)[0]
        if off+6>len(b) or b[off:off+4]!=b"PE\0\0":print("Invalid PE signature:",f);return 2
        machine=struct.unpack_from("<H",b,off+4)[0]
        print(f, {0xaa64:"AARCH64",0x8664:"x86_64",0x14c:"IA32"}.get(machine,"unknown"),len(b),"bytes",sha(f))
    print("Inspection does not prove firmware or device compatibility.")
    return 0

def efi_build(a):
    try:
        src=Path(a.app)
        if not src.is_file():raise ValueError("EFI application not found")
        b=src.read_bytes()
        if len(b)<64 or b[:2]!=b"MZ":raise ValueError("input is not PE/COFF")
        off=struct.unpack_from("<I",b,60)[0]
        if off+6>len(b) or b[off:off+4]!=b"PE\0\0" or struct.unpack_from("<H",b,off+4)[0]!=0xaa64:raise ValueError("input must be AARCH64 PE/COFF (0xAA64)")
        out=Path(a.output)
        if out.exists():raise ValueError("refusing to overwrite output")
        dest=out/"EFI"/"BOOT"/"BOOTAA64.EFI";dest.parent.mkdir(parents=True);shutil.copyfile(src,dest)
        (out/"EFI-BUILD-REPORT.md").write_text("A supplied AARCH64 EFI application was copied; no firmware or Moto G60 board code was built.\n\nSource: "+str(src)+"\nSHA-256: "+sha(dest)+"\n\nNo device compatibility or boot test was performed.\n",encoding="utf-8")
        print("EFI directory assembled from supplied app:",dest);return 0
    except (OSError,ValueError) as e:print("ERROR:",e);return 2

def uefi_doctor():
    for x in ("git","make","nasm","iasl","python"):print(x+":",shutil.which(x) or "not found")
    print("No Moto G60 AARCH64 platform package is integrated.");return 0

def uefi_build():
    print("NOT IMPLEMENTED: no verified Moto G60 UEFI board platform package. No binary generated.");return 3

def preflight(image):
    if image:
        rc=inspect_image(image)
        if rc:return rc
    for x in ("No verified Moto G60 UEFI board port or custom boot handoff.","Exact XT2135-2 partition map, image limits, AVB/signing, and recovery procedure are unknown.","No XNU/Darwin drivers or successful physical boot evidence exist.","Owner-provided Android properties report flash locked; not independently verified."):print("BLOCKER:",x)
    print("NOT READY; no device command issued.");return 3

def boot_menu():
    print("LACIKA BOOT MENU — terminal preview only\nDarwin/XNU: NOT IMPLEMENTED\nStock Motorola: no action; device state is unchanged");return 0

def boot_stock():
    print("NOT IMPLEMENTED: no stock boot control. No reboot command issued.");return 3

def icode():
    print("Lacika-iCode:","".join(str(secrets.randbelow(9)+1) for _ in range(9)));print("Identifier only, not a credential.");return 0

def icode_generate():return icode()

def parser():
    p=argparse.ArgumentParser(prog="lacika");s=p.add_subparsers(dest="group",required=True)
    s.add_parser("help");s.add_parser("version");s.add_parser("doctor")
    d=s.add_parser("device").add_subparsers(dest="action",required=True);d.add_parser("detect");d.add_parser("info")
    e=s.add_parser("bootenv").add_subparsers(dest="action",required=True);e.add_parser("inspect");e.add_parser("fastboot");q=e.add_parser("image");q.add_argument("image")
    b=s.add_parser("bootimg").add_subparsers(dest="action",required=True);i=b.add_parser("inspect");i.add_argument("image")
    x=b.add_parser("build")
    for n in ("kernel","ramdisk","output","os_version","os_patch_level"):x.add_argument("--"+n.replace("_","-"),required=True)
    x.add_argument("--header-version",type=int,choices=range(5),required=True)
    for n in ("page_size","base","kernel_offset","ramdisk_offset","second_offset","tags_offset","dtb_offset","recovery_dtbo_offset"):x.add_argument("--"+n.replace("_","-"),type=lambda v:int(v,0))
    for n in ("second","dtb","recovery_dtbo","report"):x.add_argument("--"+n.replace("_","-"))
    u=s.add_parser("uefi").add_subparsers(dest="action",required=True);u.add_parser("doctor");u.add_parser("build");q=u.add_parser("inspect");q.add_argument("path",nargs="?",default="dist/uefi")
    f=s.add_parser("efi").add_subparsers(dest="action",required=True);x=f.add_parser("build");x.add_argument("--app",required=True);x.add_argument("--output",required=True);q=f.add_parser("inspect");q.add_argument("path",nargs="?",default="dist/efi")
    z=s.add_parser("boot").add_subparsers(dest="action",required=True);q=z.add_parser("preflight");q.add_argument("--image");z.add_parser("menu");z.add_parser("stock")
    c=s.add_parser("icode").add_subparsers(dest="action",required=True);c.add_parser("generate")
    return p

def main(argv=None):
    a=parser().parse_args(argv)
    if a.group=="help":help_text();return 0
    if a.group=="version":print("Lacika Boot Environment 0.2.0 experimental");return 0
    if a.group=="doctor":return doctor()
    if a.group=="device":return device_detect() if a.action=="detect" else device_info()
    if a.group=="bootenv":return bootenv_inspect() if a.action=="inspect" else fastboot_info() if a.action=="fastboot" else inspect_image(a.image)
    if a.group=="bootimg":return inspect_image(a.image) if a.action=="inspect" else build_bootimg(a)
    if a.group=="uefi":return uefi_doctor() if a.action=="doctor" else uefi_build() if a.action=="build" else inspect_efi(a.path)
    if a.group=="efi":return efi_build(a) if a.action=="build" else inspect_efi(a.path)
    if a.group=="boot":return preflight(a.image) if a.action=="preflight" else boot_menu() if a.action=="menu" else boot_stock()
    if a.group=="icode":return icode()
    return 2

if __name__=="__main__":sys.exit(main())
