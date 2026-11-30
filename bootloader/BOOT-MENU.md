# Proposed boot menu

Conceptual layout only:

```text
LACIKA EXPERIMENTAL BOOT MANAGER

> Boot iOS 26
  Reboot into Original Stock Motorola

Research status:
- Boot iOS 26: unavailable; no compatible XNU/Apple system boot path has been demonstrated for this device.
- Original Stock Motorola: intended recovery/continuity option; not wired into a boot manager.

This is not a screenshot or executable boot menu. The current CLI command
`lacika boot menu` prints a terminal preview only.
```

A future implementation must preserve a tested stock boot path and require explicit confirmation before any boot configuration change. No partition writes are permitted in this prototype.
