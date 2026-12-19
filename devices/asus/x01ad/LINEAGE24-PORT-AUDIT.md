# LineageOS 24.0 / Android 17 — X01AD port audit

## Confirmed target branches

- LineageOS manifest has an active `lineage-24.0` branch. This is the Android 17 target branch.
- Android 17's supported ACK kernel branch is `android17-6.18`.
- Google published the December 2026 ACK release tag `android17-6.18-2026-12_r3` (upstream commit `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`).
- The kernel manifest branch used by the baseline workflow is `common-android17-6.18-2026-12`.

## Existing X01AD Android device-tree reference

The accessible community device tree `Wrdn28/android_device_asus_X01AD`, branch `lineage-20`, is a useful reference, but it is not an Android 17 device tree. Its BoardConfig currently describes:

- `TARGET_KERNEL_VERSION := 4.9`
- `TARGET_KERNEL_CONFIG := GreenLight_defconfig`
- `TARGET_KERNEL_SOURCE := kernel/asus/X01AD`
- `BOARD_KERNEL_IMAGE_NAME := Image.gz-dtb`
- `BOARD_KERNEL_PAGESIZE := 2048`
- `BOARD_BOOTIMAGE_PARTITION_SIZE := 67108864` (64 MiB)
- `TARGET_USES_ION := true`
- Legacy Qualcomm HIDL services and proprietary vendor HAL packages.

Its `lineage.dependencies` points to a separate `android_kernel_asus_X01AD` checkout. These settings must not be copied blindly to Android 17 / ACK 6.18. In particular, ION assumptions, old kernel build variables, legacy HIDL service declarations, and the 4.9 vendor module ABI need an Android 17 compatibility review.

Reference:
- https://github.com/Wrdn28/android_device_asus_X01AD/tree/lineage-20
- https://github.com/Wrdn28/android_device_asus_X01AD/blob/lineage-20/BoardConfig.mk
- https://github.com/Wrdn28/android_device_asus_X01AD/blob/lineage-20/lineage.dependencies

## Owner-provided X01AD evidence

The owner-provided boot image is from a LineageOS 23.2 / Android 16 build and contains a legacy Android boot header v0, a 64 MiB boot partition image, an embedded multi-DTB collection, and the X01AD SDM632/PMI632 board data. The live device partition layout is legacy single-slot and has no separate `vendor_boot` or `init_boot` partition in the reported by-name list.

This is strong evidence that the final packaging must preserve the device's actual legacy boot chain. It does not imply that a generic GKI boot image can be flashed or that a new kernel is compatible with the existing vendor modules.

## Required work before an X01AD Android 17 build

1. Obtain and inspect the exact LineageOS 23.2 device tree and vendor blobs that produced the owner's running Android 16 build. The older LineageOS 20 tree is only a fallback reference.
2. Inventory all vendor kernel modules from the running image and map each to an upstream replacement, an ACK-compatible rebuilt module, or an explicitly unsupported feature.
3. Reconcile the live DTB/DTBO selection, memory map, reserved-memory regions, regulators, panel, touch controller, and PMIC against upstream bindings.
4. Create an X01AD Kleaf target (not just the generic GKI target), with an X01AD defconfig fragment and device DTB.
5. Update LineageOS 24.0 BoardConfig, product makefiles, VINTF manifest/matrix, init, sepolicy, and vendor integration.
6. Build ROM images and run static checks. Hardware boot testing is a later stage and is not part of this CI baseline.

## Scope of current PR

The workflow in this PR only syncs Google's ACK manifest and builds the generic arm64 GKI distribution. It is intended to validate the toolchain/build pipeline and inventory Kconfig options. It does not produce an X01AD-specific kernel or Android ROM.
