# Boot Environment field notes — Moto G60 XT2135-2

Use this page to record observations from the exact handset. Do not fill unknowns with assumptions.

| Field | Observation | Evidence/source | Verified? |
|---|---|---|---|
| Exact model | XT2135-2 (target) | User/project target | Not device-audited |
| Android build | Unknown current value | ADB getprop | No |
| Bootloader version | Unknown | Fastboot getvar | No |
| Bootloader unlocked | Unknown | Fastboot getvar / OEM evidence | No |
| Verified Boot state | Unknown | ADB property and bootloader evidence | No |
| Slot count/current slot | Unknown | Fastboot getvar | No |
| boot partition format | Unknown | Matching stock image inspection | No |
| vendor_boot presence/format | Unknown | Matching stock image and partition metadata | No |
| dtbo/vbmeta layout | Unknown | Matching stock firmware metadata | No |
| Stock restore path | Not established | Exact Motorola firmware and procedure | No |

## Collection procedure

1. Install official Android SDK Platform-Tools on the Windows PC.
2. Connect the phone while Android is running, authorize USB debugging, and run `cmd\lacika.bat bootenv inspect`.
3. Save the output locally, but redact the device serial and any personally identifying values before sharing.
4. Only if the user intentionally enters the phone's Fastboot screen using the normal hardware-key procedure, run `cmd\lacika.bat bootenv fastboot`.
5. Obtain stock firmware only for the exact XT2135-2 variant and inspect local image files using `cmd\lacika.bat bootenv image <file>`.
6. Compare findings with authoritative Motorola/device-tree/kernel sources before making any boot-chain design.

**Never run a flash/unlock/erase command as part of this audit.**
