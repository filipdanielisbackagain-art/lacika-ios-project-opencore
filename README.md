# Lacika iOS Project — Experimental Boot Manager

An experimental, **read-only-first** Windows command-line toolkit and boot-chain research project for the Motorola Moto G60 (XT2135-2 / hanoip).

> **Status: research scaffold — not a working iOS bootloader.** This repository does not currently boot Darwin/XNU, iOS 26, or any Apple operating system. It does not install, flash, unlock, repartition, or modify the phone.

## Naming

The repository name contains “opencore” as the project name chosen by its owner. This project is **not the OpenCore bootloader**, is not affiliated with Apple or the OpenCore developers, and does not contain OpenCore code.

## Current working features

- lacika help, version, and doctor — command help, version, and host tool checks.
- lacika device detect and device info — read-only queries for an already-connected authorized ADB device.
- lacika bootenv inspect and bootenv fastboot — selected read-only Android properties / Fastboot getvar values; neither reboots the phone.
- lacika bootimg inspect IMAGE — structural inspection and SHA-256 for Android boot header versions 0–4 and vendor_boot v3/v4.
- lacika bootimg build — packages explicit local inputs through AOSP mkbootimg, reopens and hashes the result, and writes a report. Packaging does not establish bootability.
- lacika uefi doctor and uefi inspect — host dependency checks and local PE/COFF inspection. uefi build is explicitly unavailable because no verified Moto G60 platform port exists.
- lacika efi build — places a supplied AARCH64 EFI app in the standard removable-media directory; it does not compile firmware.
- lacika efi inspect — inspect PE/COFF EFI files.
- lacika boot preflight — report blockers without contacting a device; boot menu is a terminal preview; boot stock is not implemented and never reboots.
- lacika icode generate — generate a nine-digit identifier (not a key or security credential).

The Windows launcher is cmd\\lacika.bat. Python 3.10+ is required. See [Windows CMD usage](docs/WINDOWS-CMD-GUIDE.md) and [UEFI research](docs/UEFI-RESEARCH.md). Device inspection requires Platform-Tools and a device already in the relevant mode.

## Proposed future boot menu

- **Boot iOS 26** — research target only; unavailable and not implemented.
- **Reboot into Original Stock Motorola** — intended safety/continuity entry; not implemented as a boot-menu action yet.

The stock Motorola boot path must remain recoverable throughout development. No flashing or partition-writing commands will be added until the boot chain, partition map, recovery strategy, and device-specific implementation have been independently verified.

## Device target

- Motorola Moto G60, model XT2135-2
- Qualcomm Snapdragon 732G (SM7150-AC)
- ARM64 / Adreno 618
- Community device codename: hanoip

The owner has supplied initial read-only ADB observations, recorded below and in the device profile. They do not independently verify the exact SKU, partition map, boot path, or XNU compatibility.

## User-provided Moto G60 ADB observations

**Evidence boundary:** the following values were supplied by the owner as results collected directly from the phone using read-only ADB queries. The project did not re-run the queries; the capture timestamp, raw transcript, build fingerprint, and exact ADB model property were not supplied.

| Observation | Reported value | Interpretation / limitation |
|---|---|---|
| Device codename | `hanoip` | Also reported by `ro.product.vendor.device` |
| Hardware / boot hardware | `qcom` | Device-reported |
| Board platform | `sm6150` | Device-reported platform string |
| SoC model / manufacturer | `SM7150` / `QTI` | Device-reported; property names were not supplied |
| Bootloader version | `MBM-3.0-hanoip_retail-9522caba9cf-231027` | Android-reported value |
| Boot device | `1d84000.ufshc` | Identifier only; no partition map or storage part identified |
| Verified Boot state | `green` | Device-reported state only |
| `ro.boot.flash.locked` | `1` | Android reports a locked bootloader; no Fastboot confirmation supplied |
| Android version / SDK | `12` / `31` | Corrected SDK property result |
| `ro.boot.slot_suffix` | No visible value | Current slot and slot scheme remain unknown |

The `sm6150` board-platform string, `SM7150` SoC-model string, and the existing project claim `SM7150-AC` are kept separate. Their relationship is unresolved; no explanation is inferred. An SDK attempt with an extra `_b` returned no result and is excluded; corrected `ro.build.version.sdk` returned `31`. An attempted `/proc/cpuinfo` command failed with `/system/bin/sh: syntax error: unexpected (` and is not hardware evidence.

These observations do not establish that the phone can boot XNU/Darwin/iOS, that a boot menu exists, or that any experimental driver works on physical hardware.

## Repository layout

- `cmd/` — Windows launcher.
- `cli/` — Python implementation of safe host-side commands.
- `device/motorola/moto-g60/` — target profile and known limitations.
- `bootloader/` — boot-chain research and explicitly non-functional menu specification.
- `lacika-icode/` — identifier format.
- `docs/` — architecture, safety, and development notes.
- `tests/` — host-side tests.

## Safety rules

1. Never flash an image or write a partition based on an unverified assumption.
2. Never overwrite the stock bootloader, GPT, boot, vendor_boot, recovery, or super partitions as an experiment.
3. Keep all device inspection read-only by default.
4. Clearly label mockups, plans, prototypes, and tested functionality.
5. Do not redistribute Apple proprietary firmware, binaries, or system images.
6. A bootloader-unlocked Android phone is not automatically compatible with iOS.

## Development status

See [docs/BOOT-FLOW.md](docs/BOOT-FLOW.md), [docs/SAFETY.md](docs/SAFETY.md), and [device profile](device/motorola/moto-g60/device.json).

This is an independent research project. It is not endorsed by Motorola or Apple.
