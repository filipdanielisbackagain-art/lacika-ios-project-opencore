# UEFI implementation research

OpenDuet is a legacy DUET path inside Acidanthera OpenCorePkg. Its upstream Legacy README describes a bootstrap loaded through a BIOS MBR before starting its UEFI environment and OpenCore. That x86 PC/BIOS path does not provide an AARCH64 Qualcomm handset firmware implementation for Moto G60. OpenCorePkg is BSD-3-Clause licensed; embedded components can have separate terms. No OpenDuet source is copied into this repository.
Sources: https://github.com/acidanthera/OpenCorePkg/blob/master/Legacy/README.md
License: https://github.com/acidanthera/OpenCorePkg/blob/master/LICENSE.txt

TianoCore EDK II is a general UEFI framework with AARCH64 build support. Its build process requires a platform description and toolchain. The repository identifies BSD-2-Clause-Patent as the primary license with additional third-party license notices. A framework target is not a device port.
Sources: https://github.com/tianocore/edk2
Build guide: https://www.tianocore.org/tianocore-wiki.github.io/build-tooling/build-workflows/build_instructions.html

No verified Moto G60 AARCH64 EDK II platform package, board description, Qualcomm boot handoff, device tree, signing flow, or hardware boot test is included here. Owner-provided Android observations report ro.boot.flash.locked=1; this is Android-reported only.
- uefi doctor checks host tools.
- uefi inspect inspects existing local PE/COFF EFI files.
- uefi build is unavailable and generates nothing.
- efi build arranges a user-provided AARCH64 EFI application; it does not build firmware.
