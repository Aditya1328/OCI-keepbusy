#!/usr/bin/env python3
"""Nightly CPU load so Oracle does not mark this Always Free VM as idle.
1:35 - 5:25 AM IST (the trading bot's quiet window), about 40% of the VM, no pausing.
Off during the bot's trading hours (5:30 AM - 1:30 AM)."""
import time
from datetime import datetime
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
WINDOW = ((1, 35), (5, 25))   # IST; may also cross midnight, e.g. ((22, 0), (5, 0))
LOAD = 0.80                   # share of each second spent busy, on one of the 2 CPUs


def inside(hm, span):
    start, end = span
    return start <= hm < end if start <= end else (hm >= start or hm < end)


def main():
    while True:
        now = datetime.now(IST)
        if not inside((now.hour, now.minute), WINDOW):
            time.sleep(30)
            continue
        end = time.monotonic() + LOAD
        while time.monotonic() < end:
            pass
        time.sleep(1 - LOAD)


if __name__ == "__main__":
    main()