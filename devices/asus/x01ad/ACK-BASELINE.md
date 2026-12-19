# ASUS X01AD — Android 17 / ACK 6.18

This branch is a **porting workspace**, not a bootable kernel release.

## Target
- Device: ASUS ZenFone Max M2 (X01AD / ASUS_X01A_1)
- SoC: Qualcomm Snapdragon 632 (SDM632; downstream DT uses `qcom,sdm450`)
- RAM/storage reported by device owner: 4 GiB / 64 GiB
- ROM target: LineageOS 24 (Android 17)
- Kernel base: Android Common Kernel `android17-6.18`
- Initial reproducible baseline: manifest branch `common-android17-6.18-2026-12`

## Why this is a separate baseline
The existing X01AD downstream kernel is Linux 4.9.337. It is a hardware reference only; its vendor modules and downstream drivers are not binary-compatible with ACK 6.18. The workflow below checks out Google's ACK source independently and builds the generic arm64 GKI distribution. It does **not** yet build an X01AD-specific kernel or prove that the phone can boot it.

## Current phases
1. Reproduce a clean ACK 6.18 arm64 GKI build.
2. Inventory X01AD vendor drivers, DT nodes, firmware and HAL dependencies against ACK 6.18.
3. Port the board DTS using upstream bindings and add an X01AD Kleaf kernel target.
4. Add only Kconfig options that exist in the selected ACK tree; verify the final generated config.
5. Build the LineageOS 24 device tree/vendor integration and Android images.
6. Hardware validation is a later, separate stage. No flashing is part of CI.

## Performance feature policy
Candidate options include ZRAM with LZ4/ZSTD, multi-compressor support where available, PSI, NTSYNC, CPUFreq, Devfreq and scheduler utilization clamping. The workflow reports the Kconfig symbols found in ACK; it does not pretend that a symbol is enabled merely because it exists. ZRAM defaults and compressor choice must be benchmarked on this 4 GiB device. NTSYNC is primarily useful to Wine/Windows compatibility layers, not a general Android FPS boost.

## Device facts requiring confirmation
- Exact panel variant (ILI9881H vs INX6301)
- Live regulator/GPIO/IRQ assignments and reserved-memory map
- Exact Wi-Fi/BT, camera and audio chip/revision and firmware dependencies
- Existing vendor module list and Android 17 VINTF/HAL compatibility

Do not flash artifacts from the generic GKI baseline. They are not X01AD boot images.
