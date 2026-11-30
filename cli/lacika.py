#!/usr/bin/env python3
"""Safe, read-only-first host CLI for Lacika boot-chain research."""
from __future__ import annotations

import argparse
import json
import platform
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEVICE_PROFILE = ROOT / "device" / "motorola" / "moto-g60" / "device.json"


def run_read_only(command: list[str], timeout: int = 12) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)


def print_help() -> None:
    print("""Lacika experimental toolkit

Usage:
  lacika help
  lacika doctor
  lacika device detect
  lacika device info
  lacika icode generate
  lacika boot menu

These commands are implemented as host-side/read-only utilities.
No command currently flashes, installs, unlocks, or boots iOS/XNU.""")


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
        print("Install Android SDK Platform-Tools to enable ADB/Fastboot inspection.")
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


def device_detect() -> int:
    print("ADB device detection (read-only)")
    serials = adb_devices()
    if not serials:
        print("No authorized ADB device detected.")
        return 1
    for serial in serials:
        print(f"Detected: {serial}")
    return 0


def device_info() -> int:
    adb = shutil.which("adb")
    if not adb:
        print("ERROR: adb not found.")
        return 1
    serials = adb_devices()
    if not serials:
        print("Connect the phone, enable USB debugging, and authorize this computer.")
        return 1
    if len(serials) > 1:
        print("More than one device is connected. Disconnect extras and retry.")
        return 2
    serial = serials[0]
    props = {
        "model": "ro.product.model",
        "manufacturer": "ro.product.manufacturer",
        "device": "ro.product.device",
        "product": "ro.product.name",
        "android_version": "ro.build.version.release",
        "sdk": "ro.build.version.sdk",
        "abi": "ro.product.cpu.abi",
        "soc": "ro.soc.model",
    }
    print(f"Device serial: {serial}")
    for label, prop in props.items():
        result = run_read_only([adb, "-s", serial, "shell", "getprop", prop])
        value = result.stdout.strip() if result.returncode == 0 else ""
        print(f"{label}: {value or 'unknown'}")
    print("Note: Android properties are device-reported and are not proof of bootloader compatibility.")
    return 0


def icode_generate() -> int:
    # Nine digits, each 1-9. This is an identifier only, never a password or key.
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
    parser.add_argument("command", nargs="*", help="Lacika command")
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
    if words == ["icode", "generate"]:
        return icode_generate()
    if words == ["boot", "menu"]:
        return boot_menu()
    print(f"Unknown command: {' '.join(words)}")
    print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
