# Windows CMD usage guide

Requirements: Windows 10/11, Python 3.10+, optional Android SDK Platform-Tools for read-only inspection, and AOSP mkbootimg on PATH for local image packaging. Run commands from the repository directory using cmd\lacika.bat. This tool does not require administrator privileges.

Commands:
- lacika help, version, doctor
- lacika device detect, device info
- lacika bootenv inspect, bootenv fastboot
- lacika bootimg inspect IMAGE
- lacika bootimg build --kernel FILE --ramdisk FILE --output FILE --header-version N --os-version VERSION --os-patch-level YYYY-MM
- lacika uefi doctor, uefi build, uefi inspect [PATH]
- lacika efi build --app AARCH64_EFI_APP --output DIR; efi inspect [DIR]
- lacika boot preflight [--image IMAGE], boot menu, boot stock

For example:
cmd\lacika.bat bootimg build --kernel C:\work\Image.gz --ramdisk C:\work\ramdisk.cpio.gz --output build\boot-test.img --header-version 3 --os-version 16.0.0 --os-patch-level 2026-01

The values above only illustrate syntax; they are not verified for XT2135-2. Header versions 0-2 require explicit page size, base, and component offsets. Optional DTB and recovery DTBO inputs require offsets. Existing output paths are rejected. The result is checked, hashed, reopened, and reported under reports. Packaging success does not prove that the image is bootable.

UEFI status: no verified Moto G60 board port is present. uefi build reports NOT IMPLEMENTED. efi build only copies a user-provided AARCH64 PE/COFF EFI app to EFI/BOOT/BOOTAA64.EFI; it does not compile one.

Device and Fastboot inspection are read-only and act only on a device already in the corresponding mode. boot stock never reboots. No flashing, unlock, erase, format, or partition-write commands exist. Store generated files under build or dist; do not commit proprietary firmware or personal data.
