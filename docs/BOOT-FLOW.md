# Boot-flow research plan

## Current state

Only the Windows host CLI scaffold exists. It can inspect ADB properties and print a conceptual boot-menu preview. It cannot change the phone's boot state.

## Research stages

1. Inventory the exact Moto G60 bootloader state, firmware build, partition layout, A/B or slot behavior, and recovery path using read-only methods.
2. Collect authoritative device tree, kernel, boot image header, and vendor boot information for the exact XT2135-2 variant.
3. Map the verified stock boot chain and document how to return to stock before designing any alternative loader.
4. Research whether a UEFI implementation can be built for this exact SoC/board and how it would be launched safely.
5. Separately investigate ARM64 XNU platform support and required drivers. Android/Linux drivers are not automatically usable by XNU.
6. Test host-side components and emulation before considering hardware experiments.

## Not a promise

A successful Android bootloader unlock does not mean that iOS 26 can boot. Apple firmware, proprietary components, platform drivers, signing/security requirements, and hardware integration remain major unresolved barriers.
