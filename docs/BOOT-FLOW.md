# Boot-flow research plan

## Current state

Only the Windows host CLI scaffold exists. It can inspect ADB properties and print a conceptual boot-menu preview. The owner supplied an initial read-only Moto G60 ADB audit, recorded below; the project did not re-run it. The CLI cannot change the phone's boot state.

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

## Research stages

1. Inventory the exact Moto G60 bootloader state, firmware build, partition layout, A/B or slot behavior, and recovery path using read-only methods.
2. Collect authoritative device tree, kernel, boot image header, and vendor boot information for the exact XT2135-2 variant.
3. Map the verified stock boot chain and document how to return to stock before designing any alternative loader.
4. Research whether a UEFI implementation can be built for this exact SoC/board and how it would be launched safely.
5. Separately investigate ARM64 XNU platform support and required drivers. Android/Linux drivers are not automatically usable by XNU.
6. Test host-side components and emulation before considering hardware experiments.

## Not a promise

A successful Android bootloader unlock does not mean that iOS 26 can boot. Apple firmware, proprietary components, platform drivers, signing/security requirements, and hardware integration remain major unresolved barriers.
