"""Short CPU bursts so Oracle does not mark this Always Free VM as idle.
Only between 05:30 and 17:30 IST (never during trading hours), 10 min of every 30, ~40% CPU.
Pauses when the hypervisor steals CPU time."""
import time
from datetime import datetime
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
START, END = (5, 30), (17, 30)   # load window, IST
BURST_MIN, EVERY_MIN = 10, 30    # 10 minutes of load every 30 minutes
LOAD = 0.40                      # share of each second spent busy during a burst
STEAL_LIMIT, PAUSE = 0.10, 600   # pause 10 min if more than 10% of CPU time is stolen

def in_burst(now):
    hm = (now.hour, now.minute)
    return START <= hm < END and now.minute % EVERY_MIN < BURST_MIN

def cpu_times():
    with open("/proc/stat") as f:
        v = [int(x) for x in f.readline().split()[1:]]
    return sum(v[:8]), (v[7] if len(v) > 7 else 0)

def main():
    total0, steal0 = cpu_times()
    checked = time.monotonic()
    while True:
        if not in_burst(datetime.now(IST)):
            time.sleep(30)
            total0, steal0, checked = *cpu_times(), time.monotonic()
            continue
        end = time.monotonic() + LOAD
        while time.monotonic() < end:
            pass
        time.sleep(1 - LOAD)
        if time.monotonic() - checked >= 60:
            total1, steal1 = cpu_times()
            share = (steal1 - steal0) / max(total1 - total0, 1)
            if share > STEAL_LIMIT:
                print(f"steal {share:.0%}: pausing {PAUSE // 60} min", flush=True)
                time.sleep(PAUSE)
                total1, steal1 = cpu_times()
            total0, steal0, checked = total1, steal1, time.monotonic()

if __name__ == "__main__":
    main()