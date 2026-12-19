#!/usr/bin/env python3
"""Create a conservative inventory comparing the legacy X01AD 4.9 tree to ACK."""
from __future__ import annotations
import argparse, re
from pathlib import Path

DEVICE_DTS = Path("arch/arm64/boot/dts/qcom/sdm632-X01AD.dts")
DEVICE_DIR = Path("arch/arm64/boot/dts/qcom/X01AD")
KCONFIG_SYMBOLS = [
    "ARCH_QCOM", "ARCH_MSM8953", "ARCH_SDM632", "PINCTRL_MSM8953",
    "COMMON_CLK_QCOM", "QCOM_SPMI", "MFD_SPMI_PMIC",
    "REGULATOR_QCOM_SPMI", "DRM_MSM", "DRM_MSM_DSI",
    "DRM_MSM_MDP5", "QCOM_Q6V5_MSS", "QCOM_RPMCC",
    "QCOM_SMEM", "QCOM_SMD_RPM", "NTSYNC", "ZRAM", "PSI", "UCLAMP_TASK",
]
def read(path):
    try: return path.read_text(encoding="utf-8", errors="replace")
    except OSError: return ""

def kconfig_inventory(root):
    found = set()
    for path in root.rglob("Kconfig*"):
        if not path.is_file(): continue
        try:
            for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
                m = re.match(r"\s*config\s+([A-Z0-9_]+)\s*$", line)
                if m: found.add(m.group(1))
        except OSError: pass
    return {symbol: symbol in found for symbol in KCONFIG_SYMBOLS}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--legacy-root", type=Path, required=True)
    parser.add_argument("--ack-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    legacy, ack = args.legacy_root.resolve(), args.ack_root.resolve()
    legacy_dts, legacy_dir = legacy / DEVICE_DTS, legacy / DEVICE_DIR
    ack_dts = ack / "arch/arm64/boot/dts/qcom"
    makefile = read(ack / "Makefile")
    version = []
    for key in ("VERSION", "PATCHLEVEL", "SUBLEVEL"):
        m = re.search(rf"^{key}\s*=\s*(\d+)", makefile, re.M)
        version.append(m.group(1) if m else "?")
    ack_version = ".".join(version)
    dts_text = read(legacy_dts)
    includes = re.findall(r'^\s*#include\s+"([^"]+)"', dts_text, re.M)
    legacy_files = sorted(p.relative_to(legacy).as_posix() for p in legacy_dir.rglob("*") if p.is_file())
    symbols, ack_dts_names = kconfig_inventory(ack), {p.name for p in ack_dts.glob("*") if p.is_file()}
    candidate_dts = ["sdm632.dtsi", "msm8953.dtsi", "sdm632-fairphone-fp3.dts", "sdm632-cpu.dtsi", "sdm632-regulator.dtsi"]
    lines = [
        "# X01AD to Android Common Kernel port inventory", "",
        f"- ACK source version detected: **{ack_version}**",
        f"- Legacy board DTS present: **{'yes' if legacy_dts.is_file() else 'no'}**",
        f"- Legacy X01AD DTSI files found: **{len(legacy_files)}**",
        "- Inventory only: a Kconfig declaration does not mean the option is enabled.",
        "- No legacy vendor module is assumed ABI-compatible with ACK.", "",
        "## Existing upstream Qualcomm DTS base", "",
    ]
    for name in candidate_dts: lines.append(f"- {'FOUND' if name in ack_dts_names else 'MISSING'}: {name}")
    lines += ["", "## Legacy board DTS direct includes", ""]
    for item in includes:
        resolved = (legacy_dts.parent / item).resolve()
        lines.append(f"- {'FOUND' if resolved.exists() else 'MISSING'}: {item}")
    lines += ["", "## ACK Kconfig symbol declarations", "", "| Symbol | Declaration in ACK |", "|---|---|"]
    for symbol, present in symbols.items(): lines.append(f"| {symbol} | {'present' if present else 'not found'} |")
    lines += ["", "## Legacy X01AD board files to review", "",
              "These are source references, not drop-in ACK DTS files:", ""]
    for item in legacy_files: lines.append(f"- {item}")
    lines += [
        "", "## Known migration hazards", "",
        "- The legacy top-level DTS includes downstream pmi632.dtsi, msm8953-pinctrl.dtsi, "
        "msm8953-mdss-panels.dtsi, sdm632.dtsi and sdm450-pmi632.dtsi. Reconcile each "
        "with the selected ACK tree and upstream bindings.",
        "- Legacy qcom properties, hw-config, lab-supply, ibb-supply and vendor GPIO "
        "property names are not presumed valid in upstream bindings.",
        "- The board source lists ILI9881H and INX6301 panels. Establish the actual "
        "panel from the running device before selecting one.",
        "- PMI632 LCDB/backlight and power-domain handling require explicit review; "
        "do not replace missing PMIC functionality with guessed fixed regulators.",
        "- Fingerprint, touchscreen, camera, audio, Wi-Fi and Bluetooth require "
        "source/firmware and userspace ABI mapping.",
        "- The old X01AD.config is a downstream 4.9 config fragment containing vendor "
        "symbols. Do not pass it unchanged to ACK/Kleaf.",
        "", "## Gates before device image packaging", "",
        "1. Create a modern X01AD DTS based on ACK SDM632/MSM8953 DTSI and schema-valid nodes.",
        "2. Run dtc and dtbs_check; resolve warnings rather than suppressing them.",
        "3. Build ACK with an explicit X01AD target/config and verify generated config, DTB and modules.",
        "4. Match required vendor modules against ACK KMI or rebuild/port them.",
        "5. Reconstruct the legacy boot-v0 image with the actual ramdisk/DTB layout; "
        "never flash the generic GKI boot.img.", ""
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {args.output}; ACK {ack_version}; legacy files {len(legacy_files)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
