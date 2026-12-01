# Boot Environment field notes — Moto G60 XT2135-2

Use this page to record observations from the exact handset. Do not fill unknowns with assumptions.

| Field | Observation | Evidence/source | Verified? |
|---|---|---|---|
| Exact model | XT2135-2 (target) | User/project target | Not device-audited |
| Android build | Android 12 / SDK 31 | Owner-provided ADB results; not independently re-run | Reported, not independently verified |
| Bootloader version | `MBM-3.0-hanoip_retail-9522caba9cf-231027` | Owner-provided ADB result | Reported by Android; Fastboot not checked |
| Bootloader lock | `ro.boot.flash.locked=1` (Android reports locked) | Owner-provided ADB result | Not corroborated with Fastboot |
| Verified Boot state | `green` reported by Android | Owner-provided ADB result | Device-reported only |
| Slot count/current slot | Unknown; `ro.boot.slot_suffix` had no visible value | Owner-provided ADB result; no Fastboot values | No |
| boot partition format | Unknown | Matching stock image inspection | No |
| vendor_boot presence/format | Unknown | Matching stock image and partition metadata | No |
| dtbo/vbmeta layout | Unknown | Matching stock firmware metadata | No |
| Stock restore path | Not established | Exact Motorola firmware and procedure | No |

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

## Collection procedure

1. Install official Android SDK Platform-Tools on the Windows PC.
2. Connect the phone while Android is running, authorize USB debugging, and run `cmd\lacika.bat bootenv inspect`.
3. Save the output locally, but redact the device serial and any personally identifying values before sharing.
4. Only if the user intentionally enters the phone's Fastboot screen using the normal hardware-key procedure, run `cmd\lacika.bat bootenv fastboot`.
5. Obtain stock firmware only for the exact XT2135-2 variant and inspect local image files using `cmd\lacika.bat bootenv image <file>`.
6. Compare findings with authoritative Motorola/device-tree/kernel sources before making any boot-chain design.

**Never run a flash/unlock/erase command as part of this audit.**
