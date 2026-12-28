#!/usr/bin/env python3
"""Lightweight Linux PC health probe for The Under-Canopy (CPU %, RAM, CPU/GPU/NVMe temps)."""
import glob
import json
import os
import shutil
import subprocess
import time


def read_cpu_times():
    with open("/proc/stat", "r") as f:
        parts = [int(x) for x in f.readline().split()[1:]]
    idle = parts[3] + (parts[4] if len(parts) > 4 else 0)
    total = sum(parts)
    return idle, total


def sample_cpu_pct():
    i1, t1 = read_cpu_times()
    time.sleep(0.18)
    i2, t2 = read_cpu_times()
    dt = max(1, t2 - t1)
    di = max(0, i2 - i1)
    return int(round(100.0 * (dt - di) / dt))


def read_mem():
    info = {}
    with open("/proc/meminfo", "r") as f:
        for line in f:
            k, v = line.split(":", 1)
            info[k] = int(v.strip().split()[0])
    total_kb = max(1, info.get("MemTotal", 1))
    avail_kb = info.get("MemAvailable", info.get("MemFree", 0))
    used_kb = max(0, total_kb - avail_kb)
    return round(used_kb / 1048576.0, 1), round(total_kb / 1048576.0, 1), int(round(100.0 * used_kb / total_kb))


def read_temps():
    cpu_t = None
    gpu_t = None
    nvme_t = None
    fallback_t = None

    for hw in sorted(glob.glob("/sys/class/hwmon/hwmon*")):
        name_p = os.path.join(hw, "name")
        if not os.path.exists(name_p):
            continue
        try:
            with open(name_p, "r") as f:
                name = f.read().strip().lower()
        except OSError:
            continue
        for tpath in sorted(glob.glob(os.path.join(hw, "temp*_input"))):
            try:
                with open(tpath, "r") as f:
                    val = int(f.read().strip()) / 1000.0
            except (OSError, ValueError):
                continue
            if val <= 5.0 or val > 130.0:
                continue
            lbl_p = tpath.replace("_input", "_label")
            lbl = ""
            if os.path.exists(lbl_p):
                try:
                    with open(lbl_p, "r") as f:
                        lbl = f.read().strip().lower()
                except OSError:
                    lbl = ""

            if name in ("coretemp", "k10temp", "zenpower", "cpu_thermal"):
                if "package" in lbl or "tctl" in lbl or "tdie" in lbl or cpu_t is None:
                    cpu_t = round(val)
            elif name == "thinkpad" and ("cpu" in lbl or cpu_t is None):
                if cpu_t is None:
                    cpu_t = round(val)
            elif name in ("amdgpu", "nouveau", "radeon"):
                if "edge" in lbl or "junction" in lbl or gpu_t is None:
                    gpu_t = round(val)
            elif name == "nvme" and nvme_t is None:
                nvme_t = round(val)
            elif name == "acpitz" and fallback_t is None:
                fallback_t = round(val)

    if gpu_t is None and shutil.which("nvidia-smi"):
        try:
            out = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                timeout=1.5, text=True
            ).strip()
            if out:
                gpu_t = int(round(float(out.splitlines()[0])))
        except Exception:
            pass

    if cpu_t is None:
        cpu_t = fallback_t
    return cpu_t if cpu_t is not None else -1, gpu_t if gpu_t is not None else -1, nvme_t if nvme_t is not None else -1


def main():
    cpu_pct = sample_cpu_pct()
    ram_used, ram_total, ram_pct = read_mem()
    cpu_t, gpu_t, nvme_t = read_temps()
    print(json.dumps({
        "cpu": cpu_pct,
        "ramUsedGb": ram_used,
        "ramTotalGb": ram_total,
        "ramPct": ram_pct,
        "cpuTemp": cpu_t,
        "gpuTemp": gpu_t,
        "nvmeTemp": nvme_t,
    }))


if __name__ == "__main__":
    main()
