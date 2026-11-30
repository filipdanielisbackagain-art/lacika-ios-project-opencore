# Lacika Boot Environment research layer

**Status: read-only host-side prototype.** It does not reboot the phone, enter Fastboot, dump partitions, unlock the bootloader, or flash anything.

## Commands

```bat
cmd\lacika.bat bootenv inspect
cmd\lacika.bat bootenv fastboot
cmd\lacika.bat bootenv image C:\path\to\boot.img
```

### `bootenv inspect`

Reads selected Android properties through ADB:
- model, manufacturer, product and device identifiers
- Android release, SDK and build fingerprint
- bootloader string and reported slot suffix
- verified-boot state, flash-lock state and vbmeta device state
- reported SoC model and CPU ABI

These are values exposed by the running Android system. They are useful inventory clues, not independent proof of the bootloader's actual security state.

### `bootenv fastboot`

Only works when the user has manually placed the phone in its Fastboot bootloader screen. It reads a small allowlist of `fastboot getvar` values: product, userspace-fastboot indicator, current slot, slot count, lock/security state, bootloader version and selected partition-slot capability flags.

The program does **not** issue `reboot`, `flash`, `erase`, `format`, `unlock`, `lock`, `set_active`, or any other state-changing Fastboot command. Some bootloaders do not expose all requested variables.

### `bootenv image <path>`

Reads a local image file without modifying it. It reports file size and SHA-256, recognizes Android boot image magic (`ANDROID!`) and vendor_boot magic (`VNDRBOOT`), and displays a limited set of header fields. It is an initial structural inspector, not a complete mkbootimg/unpackbootimg replacement and not a signature verifier.

## Android image-format notes

Android boot header versions 0–2 use the legacy-style layout; versions 3–4 use the newer layout. Android 12 devices may use boot header version 3 or 4, but that does not prove this Moto G60 uses either. The actual XT2135-2 firmware images must be inspected. Vendor boot is a separate image format with its own header and ramdisk/DTB layout.

References:
- [AOSP: Boot image header](https://source.android.com/docs/core/architecture/bootloader/boot-image-header)
- [AOSP: Generic boot partition](https://source.android.com/docs/core/architecture/partitions/generic-boot)
- [AOSP: Vendor boot partitions](https://source.android.com/docs/core/architecture/partitions/vendor-boot-partitions)

## What we still need to establish for XT2135-2

- exact bootloader version and lock state
- whether the device uses A/B slots and which slot is active
- exact partition names and sizes, sourced from authoritative device-specific data
- boot, vendor_boot, dtbo, vbmeta and recovery image formats from the matching stock firmware
- verified stock restore package and recovery procedure

Do not infer partition layout from another Motorola or Qualcomm device. Do not treat a boot image from a different model as suitable for this handset.
