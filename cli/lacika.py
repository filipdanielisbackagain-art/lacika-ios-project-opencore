#!/usr/bin/env python3
"""Safe, read-only-first host CLI for Lacika boot-chain research."""
from __future__ import annotations

import argparse
import hashlib
import platform
import secrets
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEVICE_PROFILE = ROOT / "device" / "motorola" / "moto-g60" / "device.json"
FASTBOOT_VARS = (
    "product", "is-userspace", "current-slot", "slot-count",
    "unlocked", "secure", "version-bootloader",
    "has-slot:boot", "has-slot:vendor_boot", "has-slot:recovery",
)


def run_read_only(command: list[str], timeout: int = 12) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)


def print_help() -> None:
    print("""Lacika experimental toolkit

Usage:
  lacika help
  lacika doctor
  lacika device detect
  lacika device info
  lacika bootenv inspect
  lacika bootenv fastboot
  lacika bootenv image <path-to-boot-image>
  lacika icode generate
  lacika boot menu

Boot-environment commands only read device-reported values or local files.
No command flashes, erases, unlocks, changes slots, or boots an image.""")


def doctor() -> int:
    print("Lacika environment doctor")
    print(f"OS: {platform.platform()}")
    print(f"Python: {platform.python_version()}")
    missing = []
    for tool in ("adb", "fastboot"):
        path = shutil.which(tool)
        print(f"{tool}: {path if path else 'not found'}")
        if not path:
            missing.append(tool)
    print("Device operations: read-only checks only")
    if missing:
        print("Install Android SDK Platform-Tools to enable device inspection.")
        return 1
    print("Host tools detected.")
    return 0


def adb_devices() -> list[str]:
    adb = shutil.which("adb")
    if not adb:
        print("ERROR: adb not found. Install Android SDK Platform-Tools.")
        return []
    result = run_read_only([adb, "devices"])
    if result.returncode != 0:
        print(result.stderr.strip() or "ADB could not list devices.")
        return []
    serials = []
    for line in result.stdout.splitlines()[1:]:
        parts = line.strip().split()
        if len(parts) >= 2 and parts[1] == "device":
            serials.append(parts[0])
        elif len(parts) >= 2:
            print(f"{parts[0]}: {parts[1]} (not ready)")
    return serials


def one_adb_device() -> tuple[str, str] | None:
    adb = shutil.which("adb")
    if not adb:
        print("ERROR: adb not found.")
        return None
    serials = adb_devices()
    if not serials:
        print("No authorized ADB device detected.")
        return None
    if len(serials) != 1:
        print("More than one ADB device is connected. Disconnect extras and retry.")
        return None
    return adb, serials[0]


def device_detect() -> int:
    print("ADB device detection (read-only)")
    serials = adb_devices()
    if not serials:
        print("No authorized ADB device detected.")
        return 1
    for serial in serials:
        print(f"Detected: {serial}")
    return 0


def adb_property_report() -> int:
    selected = one_adb_device()
    if not selected:
        return 1
    adb, serial = selected
    props = {
        "manufacturer": "ro.product.manufacturer",
        "model": "ro.product.model",
        "device": "ro.product.device",
        "product": "ro.product.name",
        "android_version": "ro.build.version.release",
        "sdk": "ro.build.version.sdk",
        "build_fingerprint": "ro.build.fingerprint",
        "bootloader": "ro.bootloader",
        "boot_slot_suffix": "ro.boot.slot_suffix",
        "verified_boot_state": "ro.boot.verifiedbootstate",
        "flash_locked": "ro.boot.flash.locked",
        "vbmeta_device_state": "ro.boot.vbmeta.device_state",
        "soc_model": "ro.soc.model",
        "cpu_abi": "ro.product.cpu.abi",
    }
    print(f"ADB serial: {serial}")
    for label, prop in props.items():
        result = run_read_only([adb, "-s", serial, "shell", "getprop", prop])
        value = result.stdout.strip() if result.returncode == 0 else ""
        print(f"{label}: {value or 'unknown'}")
    print("These are Android-reported properties, not independent bootloader verification.")
    return 0


def device_info() -> int:
    return adb_property_report()


def bootenv_fastboot() -> int:
    fastboot = shutil.which("fastboot")
    if not fastboot:
        print("ERROR: fastboot not found. Install Android SDK Platform-Tools.")
        return 1
    result = run_read_only([fastboot, "devices"])
    if result.returncode != 0 or not result.stdout.strip():
        print("No Fastboot device detected.")
        if result.stderr.strip():
            print(result.stderr.strip())
        return 1
    devices = [line.split()[0] for line in result.stdout.splitlines() if line.split()]
    if len(devices) != 1:
        print("Expected exactly one Fastboot device; disconnect extras and retry.")
        return 2
    serial = devices[0]
    print(f"Fastboot serial: {serial}")
    print("Reading selected getvar values (no changes will be made).")
    for key in FASTBOOT_VARS:
        value = run_read_only([fastboot, "getvar", key])
        output = (value.stdout + "\n" + value.stderr).strip()
        matching = [line.strip() for line in output.splitlines() if key in line]
        print(f"{key}: {' | '.join(matching) if matching else 'not reported'}")
    print("Fastboot getvar support varies by bootloader; 'not reported' is not proof of absence.")
    return 0


def bootenv_inspect() -> int:
    print("Lacika Boot Environment — read-only inspection")
    print("\n[Android / ADB]")
    adb_property_report()
    print("\n[Bootloader / Fastboot]")
    print("If the phone is already in its bootloader Fastboot screen, run:")
    print("  lacika bootenv fastboot")
    print("This tool will not reboot the phone into Fastboot.")
    return 0


def inspect_image(path_text: str) -> int:
    path = Path(path_text).expanduser()
    if not path.is_file():
        print(f"ERROR: image file not found: {path}")
        return 2
    data = path.read_bytes()
    magic = data[:8]
    print(f"File: {path}")
    print(f"Size: {len(data)} bytes")
    print(f"SHA-256: {hashlib.sha256(data).hexdigest()}")
    if magic == b"ANDROID!":
        version = struct.unpack_from("<I", data, 40)[0] if len(data) >= 44 else None
        print("Format: Android boot image (ANDROID! magic)")
        print(f"Header version field: {version if version is not None else 'truncated'}")
        if version is not None and version <= 2 and len(data) >= 44:
            kernel_size = struct.unpack_from("<I", data, 8)[0]
            ramdisk_size = struct.unpack_from("<I", data, 16)[0]
            page_size = struct.unpack_from("<I", data, 36)[0]
            print(f"Kernel size: {kernel_size} bytes")
            print(f"Ramdisk size: {ramdisk_size} bytes")
            print(f"Legacy page size field: {page_size}")
        elif version is not None and version in (3, 4) and len(data) >= 24:
            kernel_size, ramdisk_size = struct.unpack_from("<II", data, 8)
            header_size = struct.unpack_from("<I", data, 20)[0]
            print(f"Kernel size: {kernel_size} bytes")
            print(f"Ramdisk size: {ramdisk_size} bytes")
            print(f"Header size: {header_size} bytes")
        else:
            print("Detailed parsing is not available for this header version.")
        print("This is structural identification only; it does not validate signatures or bootability.")
    elif magic == b"VNDRBOOT":
        version = struct.unpack_from("<I", data, 8)[0] if len(data) >= 12 else None
        print("Format: Android vendor_boot image (VNDRBOOT magic)")
        print(f"Vendor boot header version: {version if version is not None else 'truncated'}")
        print("This initial inspector does not yet decode vendor ramdisk tables or DTB contents.")
    else:
        print(f"Format: unknown or unsupported (first 8 bytes: {magic!r})")
    return 0


def icode_generate() -> int:
    code = "".join(str(secrets.randbelow(9) + 1) for _ in range(9))
    print(f"Lacika-iCode: {code}")
    print("Identifier only — not a credential, unlock code, or cryptographic key.")
    return 0


def boot_menu() -> int:
    print("\n         LACIKA EXPERIMENTAL BOOT MANAGER")
    print("         --------------------------------")
    print("  [1] Boot iOS 26")
    print("      STATUS: NOT AVAILABLE — NOT IMPLEMENTED")
    print()
    print("  [2] Reboot into Original Stock Motorola")
    print("      STATUS: PLANNED — NOT IMPLEMENTED")
    print()
    print("  This is a text preview, not a bootloader screen.")
    print("  No device has been modified.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("command", nargs="*")
    args = parser.parse_args()
    words = args.command
    if not words or words == ["help"]:
        print_help()
        return 0
    if words == ["doctor"]:
        return doctor()
    if words == ["device", "detect"]:
        return device_detect()
    if words == ["device", "info"]:
        return device_info()
    if words == ["bootenv", "inspect"]:
        return bootenv_inspect()
    if words == ["bootenv", "fastboot"]:
        return bootenv_fastboot()
    if len(words) == 3 and words[:2] == ["bootenv", "image"]:
        return inspect_image(words[2])
    if words == ["icode", "generate"]:
        return icode_generate()
    if words == ["boot", "menu"]:
        return boot_menu()
    print(f"Unknown command: {' '.join(words)}")
    print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
