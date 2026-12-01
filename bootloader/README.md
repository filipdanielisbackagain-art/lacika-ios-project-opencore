# Bootloader research area

This directory documents research only. No Moto G60 UEFI firmware or bootloader binary is included. The host CLI has a static preflight and menu preview; neither changes device state.

The UEFI research found no verified AARCH64 Moto G60 board package or boot handoff. See [UEFI research](../docs/UEFI-RESEARCH.md). The user-provided lock observation and unresolved boot-chain facts are not proof that custom firmware can boot.

The stock boot command is deliberately unavailable and never reboots. No flashing or partition-writing tool is included.
