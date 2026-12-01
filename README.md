# Lacika iOS Project — Experimental Boot Manager

An experimental, **read-only-first** Windows command-line toolkit and boot-chain research project for the Motorola Moto G60 (XT2135-2 / hanoip).

> **Status: research scaffold — not a working iOS bootloader.** This repository does not currently boot Darwin/XNU, iOS 26, or any Apple operating system. It does not install, flash, unlock, repartition, or modify the phone.

## Naming

The repository name contains “opencore” as the project name chosen by its owner. This project is **not the OpenCore bootloader**, is not affiliated with Apple or the OpenCore developers, and does not contain OpenCore code.

## Current working features

- `lacika help` — list implemented commands.
- `lacika doctor` — check Python, ADB, and Fastboot availability.
- `lacika device detect` — list ADB-connected Android devices.
- `lacika device info` — read basic Android properties from one connected device.
- `lacika bootenv inspect` — collect selected Android boot properties through ADB.
- `lacika bootenv fastboot` — read selected Fastboot variables after you manually enter Fastboot mode.
- `lacika bootenv image <path>` — identify basic Android boot/vendor_boot image header information and SHA-256.
- `lacika icode generate` — generate a nine-digit Lacika-iCode identifier (not a key or security credential).
- `lacika boot menu` — display the proposed menu as a text preview only.

The Windows launcher is `cmd\lacika.bat`. Python 3.10+ is required. Android device inspection requires Android Platform Tools and USB debugging.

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
