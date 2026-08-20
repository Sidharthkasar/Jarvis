"""
tools/system.py

Reports system information (CPU, memory, disk, battery) using psutil.
Each function returns a short, human-readable string — JARVIS should
sound like a status report, not a raw metrics dump.
"""

from __future__ import annotations

import psutil

from utils.logger import get_logger

logger = get_logger(__name__)


def get_system_information() -> tuple[bool, str]:
    """Return a combined snapshot of CPU, memory, and disk usage."""
    try:
        cpu = psutil.cpu_percent(interval=0.5)
        memory = psutil.virtual_memory().percent
        disk = psutil.disk_usage("/").percent
    except Exception as exc:
        logger.error("Failed to read system information: %s", exc)
        return False, "I couldn't read system information."

    message = f"CPU Usage: {cpu}%\nMemory Usage: {memory}%\nDisk Usage: {disk}%"
    return True, message


def get_battery_status() -> tuple[bool, str]:
    try:
        battery = psutil.sensors_battery()
    except Exception as exc:
        logger.error("Failed to read battery status: %s", exc)
        return False, "I couldn't read battery status."

    if battery is None:
        return False, "No battery detected on this system."

    plugged = "plugged in" if battery.power_plugged else "on battery"
    return True, f"Battery: {battery.percent}% ({plugged})"


def get_cpu_usage() -> tuple[bool, str]:
    try:
        cpu = psutil.cpu_percent(interval=0.5)
    except Exception as exc:
        logger.error("Failed to read CPU usage: %s", exc)
        return False, "I couldn't read CPU usage."
    return True, f"CPU Usage: {cpu}%"


def get_memory_usage() -> tuple[bool, str]:
    try:
        memory = psutil.virtual_memory().percent
    except Exception as exc:
        logger.error("Failed to read memory usage: %s", exc)
        return False, "I couldn't read memory usage."
    return True, f"Memory Usage: {memory}%"


def get_disk_usage() -> tuple[bool, str]:
    try:
        disk = psutil.disk_usage("/").percent
    except Exception as exc:
        logger.error("Failed to read disk usage: %s", exc)
        return False, "I couldn't read disk usage."
    return True, f"Disk Usage: {disk}%"
