# ASUS X01AD — Android 17 / ACK 6.18 device port

This is a staged device-port workspace for ASUS ZenFone Max M2 (X01AD), Qualcomm SDM632 / MSM8953 with PM8953 + PMI632.

## Verified baseline

The existing workflow successfully synchronized the Android Common Kernel manifest `common-android17-6.18-2026-12` and built a generic ARM64 GKI distribution. That baseline is useful for validating the toolchain only. It is not an X01AD kernel or flashable boot image.

The legacy X01AD kernel source in this repository is Linux 4.9.337. The branch name does not turn that source tree into 6.18; ACK is synchronized independently in CI.

## Stage 0 in this branch

- `dts/sdm632-asus-x01ad.dts`: minimal modern-style board identity including SDM632, PM8953 and PMI632 SoC descriptions. Peripheral nodes are deliberately not enabled yet.
- `config/x01ad-ack.fragment`: conservative platform-driver config fragment.
- CI merges the fragment into GKI config, resolves dependencies, verifies resulting symbols, and compiles the X01AD DTB against the exact synchronized ACK source.

## Hardware reference from legacy X01AD 4.9

- SDM632 platform uses the MSM8953 SoC description.
- PM8953 + PMI632 power management.
- Legacy 720x1520 DSI panel data includes ILI9881H and INX6301 command sets; the actual installed panel must be identified.
- Legacy tree includes several possible touch/fingerprint implementations. Exact controller variants must be identified from the running phone.
- Camera and audio nodes use downstream Qualcomm-specific bindings and drivers.
- Device boot layout is legacy single-slot boot v0 with ramdisk and embedded multi-DTB. Generic GKI boot images are not suitable for direct flashing.

## Remaining port work

1. Confirm exact panel, touch, fingerprint, camera sensors, WLAN/BT chip and firmware names from the running X01AD.
2. Port the board DTS properties to modern upstream bindings, including verified regulator voltages, GPIOs, pinctrl, reserved memory and storage.
3. Bring up display and touch with compatible DRM panel/touch drivers.
4. Resolve Adreno 506: upstream DRM/MSM is not a drop-in KGSL ABI replacement for the existing Android userspace.
5. Port/replace audio, camera, modem/WCNSS and fingerprint kernel integration; old 4.9 vendor modules cannot be loaded unchanged by 6.18.
6. Build a device-specific kernel/DTB and then a legacy-compatible v0 boot image with the correct ramdisk and DTB packaging.
7. Port Android 17 device/vendor configuration, VINTF, init, sepolicy and proprietary HALs.

## Safety

CI artifacts are for static inspection and bring-up development only. No CI artifact from this branch is approved for flashing. Do not write to boot/recovery/vbmeta or erase userdata during this work.