# Lacika Boot Environment research layer

The CLI provides read-only host inspection and local image tools. It does not reboot the phone, enter Fastboot, dump partitions, unlock the bootloader, or flash anything.

## Device inspection

- device detect lists connected authorized ADB devices.
- device info reads selected Android properties from exactly one authorized device.
- bootenv inspect routes to those same selected read-only properties.
- bootenv fastboot only reads selected getvar values when a device is already in Fastboot. The tool does not enter Fastboot.

No command issues reboot, flash, erase, format, unlock, lock, set_active, or partition modification.

## Android images

bootimg inspect reads a local image, reports SHA-256, and performs a structural header check for Android boot header versions 0–4 and vendor_boot versions 3–4. This does not verify signatures, ramdisk contents, or device compatibility.

bootimg build calls AOSP mkbootimg. It requires explicit kernel, ramdisk, output, header version, OS metadata, and (for legacy header versions 0–2) explicit page size/base/component offsets. Optional DTB and recovery DTBO inputs require explicit offsets. Existing output paths are rejected; output is reopened and hashed, with a Markdown report. Packaging success does not imply bootability. No Moto G60 page size, offsets, header version, or bootloader acceptance is presumed.

## UEFI and EFI

uefi doctor checks local build tools. uefi inspect checks PE/COFF EFI applications. uefi build reports NOT IMPLEMENTED because no verified Moto G60 AARCH64 platform port is available. efi build only copies a user-supplied AARCH64 EFI app into the standard EFI/BOOT/BOOTAA64.EFI location. It does not generate an app or firmware.

OpenDuet is a legacy BIOS/PC route and has no verified fit for this handset. See [UEFI implementation research](../docs/UEFI-RESEARCH.md).

## Boot commands

boot preflight is a static blocker report. boot menu prints text only. boot stock is unavailable and issues no device command. No command boots XNU/Darwin or Android.

## Device evidence boundary

The owner-provided Moto G60 ADB values and their limits are recorded in [BOOT-FLOW.md](../docs/BOOT-FLOW.md). No ADB or Fastboot command was run for this toolkit update.
