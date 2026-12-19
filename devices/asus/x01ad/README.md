# ASUS X01AD — Android Common Kernel 6.18 port

This directory contains the first **device-specific bring-up layer** for the ASUS ZenFone Max M2 (X01AD), Snapdragon 632 / SDM632.

## Important status

The successful `common-android17-6.18-2026-12` build previously produced by the workflow is a generic ARM64 GKI distribution. It is not an X01AD kernel and its generic `boot.img` must not be flashed to this phone.

The legacy source currently checked into this repository is Linux 4.9.337. The branch name `android17-6.18-x01ad` does not change the kernel source version in the repository. The ACK source is separately synchronized in GitHub Actions.

## Known hardware facts from the X01AD 4.9 tree

- SoC: SDM632, using the MSM8953 platform base.
- PMIC: PM8953 + PMI632.
- Display: 720 × 1520 MIPI-DSI; legacy tree contains ILI9881H and INX6301 panel command sets.
- Touch: legacy tree contains Ilitek, Novatek and FocalTech support paths; the exact panel/touch variant must be identified from the running device.
- Fingerprint: legacy tree contains CDFinger and FocalTech fingerprint nodes.
- Legacy board DTS: `arch/arm64/boot/dts/qcom/sdm632-X01AD.dts` and `arch/arm64/boot/dts/qcom/X01AD/`.
- Legacy boot layout: v0 boot image with ramdisk and appended/multi-DTB layout; no A/B slots or vendor_boot/init_boot were observed.

## Stage 0 implemented here

`dts/sdm632-asus-x01ad.dts` is a new mainline-style board DTS using the modern SDM632, PM8953 and PMI632 SoC include files. It only turns on conservative platform plumbing (UART, eMMC and USB) and defines the PM8953 rails needed by eMMC. It intentionally does not enable display, GPU, camera, audio, Wi-Fi, touch or fingerprint yet.

`config/x01ad-ack.fragment` enables the upstream SoC drivers which have matching MSM8953/SDM632 support. The device-tree workflow compiles the new DTB against the synchronized Android 17 / 6.18 common kernel tree.

## Blocking work before a usable Android boot

1. Confirm the exact display panel and create/port a modern MIPI-DSI panel driver for its initialization sequence. The old Qualcomm `qcom,mdss-dsi-*` properties are not understood by mainline DRM panel drivers.
2. Resolve Android GPU userspace. Mainline DRM/MSM Adreno 506 support is not a drop-in replacement for the legacy Android KGSL userspace ABI. GPU firmware blobs and a compatible gralloc/HWC/Mesa stack are required.
3. Identify the actual touch controller and port/replace its driver. The X01AD 4.9 Ilitek/Novatek drivers are vendor implementations and are not assumed compatible with 6.18.
4. Port or replace Qualcomm camera, audio, modem/WCNSS and fingerprint integration. Old 4.9 vendor modules cannot be loaded by 6.18 unchanged.
5. Extract/verify the exact X01AD firmware files and board-specific regulator, battery and thermal values.
6. Build a legacy-compatible v0 boot image with a real ramdisk and the correct X01AD DTB arrangement; validate boot/recovery/vbmeta behaviour before any device write.

## Safety

Artifacts produced by the Stage 0 workflow are for build and static inspection only. They are **not a flashable ROM or boot image**. Do not flash them to the phone. Keep a restorable copy of the current ROM, boot, recovery, vbmeta and firmware partitions before any future device testing.
