# Safety policy

- All current device commands are read-only.
- No fastboot flashing, erase, format, unlock, lock, set_active, or partition modification command is implemented.
- Do not run random boot images or commands copied from unrelated devices.
- Keep a verified stock firmware package and recovery instructions for the exact XT2135-2 variant before any future low-level experiment.
- Never test a bootloader change without a tested recovery path and a clear understanding of the target partition.
- Never assume instructions for POCO X5 Pro / SM7325 apply to Moto G60 / SM7150-AC.
- Treat device-reported properties as clues, not authoritative proof of compatibility.
