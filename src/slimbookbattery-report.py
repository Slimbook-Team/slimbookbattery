#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import argparse
import os
import subprocess
import time


def _run_cmd(cmd):
    """Run a command and return its output, or an error message on failure."""
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        return result.stdout
    return f"[Command failed: {' '.join(cmd)}]\n"


def gen_report(filepath, xdg_current_desktop, user_home):
    with open(filepath, "w+") as f:
        f.write(
            "#SLIMBOOK BATTERY REPORT "
            + time.strftime("DATE: %d/%m/%y TIME: %H:%M:%S")
            + "#\n"
        )
        f.write("#######################################################\n\n")
        f.write("#BRAND AND MODEL\n")
        f.write(
            "Brand: " + _run_cmd(["dmidecode", "-s", "system-product-name"]) + "\n"
        )
        f.write(
            "Model: "
            + _run_cmd(["dmidecode", "-s", "baseboard-manufacturer"])
            + "\n\n"
        )
        f.write("#BIOS INFORMATION\n")
        f.write(_run_cmd(["dmidecode", "-t", "bios"]) + "\n\n")
        f.write("#PCI BUSES AND DEVICES CONNECTED TO THESE\n")
        f.write(_run_cmd(["lspci"]) + "\n\n")
        f.write("#CPU STADISTICS\n")
        f.write(_run_cmd(["tlp-stat", "-p"]) + "\n")
        f.write(_run_cmd(["dmidecode", "-t", "processor"]) + "\n\n")
        f.write("#GPU STADISTICS\n")
        f.write(_run_cmd(["tlp-stat", "-g"]) + "\n\n")
        f.write("#MEMORY RAM STADISTICS\n")
        f.write(_run_cmd(["free", "--human"]) + "\n")
        f.write(_run_cmd(["dmidecode", "-t", "memory"]) + "\n\n")
        f.write("#DISK DEVICES STADISTICS\n")
        f.write(_run_cmd(["tlp-stat", "-d"]) + "\n\n")
        f.write("#USB DEVICES CONNECTED\n")
        f.write(_run_cmd(["lsusb"]) + "\n\n")
        f.write("#DIRECTORIES INSIDE /sys/class/power_supply/\n")
        f.write(_run_cmd(["ls", "/sys/class/power_supply/"]) + "\n")
        f.write("#BAT/ADP FILES\n")
        f.write(_run_cmd(["ls", "/sys/class/power_supply/"]) + "\n\n")

        # Battery statistics - find BAT device
        bat_path = ""
        power_supply_dir = "/sys/class/power_supply"
        if os.path.isdir(power_supply_dir):
            for entry in os.listdir(power_supply_dir):
                if entry.startswith("BAT"):
                    bat_path = os.path.join(power_supply_dir, entry)
                    break

        f.write("#BATTERY STADISTICS\n")
        if bat_path:
            result = subprocess.run(
                ["upower", "-i", bat_path], capture_output=True, text=True
            )
            f.write(result.stdout + "\n")
        else:
            f.write("[No battery found]\n\n")

        f.write("#DIRECTORIES INSIDE /sys/class/backlight/\n")
        f.write(_run_cmd(["ls", "/sys/class/backlight/"]) + "\n\n")

        # Read backlight files
        backlight_dir = "/sys/class/backlight"
        if os.path.isdir(backlight_dir):
            for name in os.listdir(backlight_dir):
                bl_path = os.path.join(backlight_dir, name)
                if os.path.isdir(bl_path):
                    for fname in os.listdir(bl_path):
                        fpath = os.path.join(bl_path, fname)
                        if os.path.isfile(fpath):
                            try:
                                with open(fpath) as bf:
                                    f.write(f"{fname}: {bf.read().strip()}\n")
                            except Exception:
                                f.write(f"{fname}: [unreadable]\n")
            f.write("\n")

        f.write("#BRIGHTNESS FILES\n")
        f.write(_run_cmd(["ls", "/sys/class/backlight/"]) + "\n\n")
        f.write("#CURRENT DESKTOP IN USE\n")
        f.write(xdg_current_desktop + "\n\n")
        f.write("#SYSTEM WARNINGS/ERROR/CRITIC MESSAGES\n")
        f.write(_run_cmd(["dmesg", "--level=warn"]) + "\n\n")
        f.write(_run_cmd(["dmesg", "--level=err"]) + "\n\n")
        f.write(_run_cmd(["dmesg", "--level=crit"]) + "\n\n")
        f.write("#SERVICE TLP STATUS\n")
        f.write(_run_cmd(["systemctl", "status", "tlp.service"]) + "\n\n")
        f.write("#IMPORTANT TLP STADISTICS\n")
        f.write(_run_cmd(["tlp-stat", "-c", "-s"]) + "\n\n")
        f.write("#SLIMBOOK BATTERY CONFIGURATION FILE\n")
        conf_path = os.path.join(
            user_home, ".config/slimbookbattery/slimbookbattery.conf"
        )
        try:
            with open(conf_path) as cf:
                f.write(cf.read() + "\n\n")
        except Exception:
            f.write(f"[Could not read {conf_path}]\n\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SlimbookBattery report")
    "filepath, xdg_current_desktop, user_home"
    parser.add_argument(
        "filepath", type=str, nargs=1, help="File path where save the report"
    )
    parser.add_argument(
        "xdg_desktop", type=str, nargs="?", help="XDG_CURRENT_DESKTOP environment"
    )
    parser.add_argument("user_home", type=str, nargs="?", help="User home path")

    options = parser.parse_args()
    xdg_desktop = options.xdg_desktop
    if not xdg_desktop:
        xdg_desktop = os.environ.get("XDG_CURRENT_DESKTOP")
    user_path = options.user_home
    if not user_path:
        user_path = os.path.expanduser("~")
    else:
        if not os.path.isdir(user_path):
            user_path = os.path.expanduser(f"~{user_path}")
        if not os.path.isdir(user_path):
            parser.exit(1, "Home path not found")

    gen_report(options.filepath[0], xdg_desktop, user_path)
