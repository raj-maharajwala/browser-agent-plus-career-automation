#!/usr/bin/env python3
"""Memory guard for apply runs (macOS, 8 GB machine).

  mem_watch.py check   one line now; exit 1 if the automation browser is over the limit
  mem_watch.py watch   log a line every 30 s to .runs/mem.log; close the automation
                       browser session when it is over the limit

Uses `top` MEM, which includes compressed and swapped memory (`ps` RSS does not).
Only the Playwright session named below is ever closed; no process is killed.
"""
import pathlib, re, subprocess, sys, time

SESSION = "job-applications"
BROWSER_LIMIT_MB = 3000
SWAP_WARN_MB = 4000
LOG = pathlib.Path(__file__).resolve().parent.parent / ".runs" / "mem.log"


def run(cmd, timeout=60):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout


def to_mb(value):
    m = re.match(r"([\d.]+)([BKMG])", value)
    if not m:
        return 0.0
    return float(m.group(1)) * {"B": 1 / 1048576, "K": 1 / 1024, "M": 1, "G": 1024}[m.group(2)]


def sample():
    procs = {}
    for line in run(["ps", "-axo", "pid=,ppid=,command="]).splitlines():
        parts = line.split(None, 2)
        if len(parts) == 3:
            procs[int(parts[0])] = (int(parts[1]), parts[2])

    def tree(match):
        found = {p for p, (_, c) in procs.items() if match(c)}
        while True:
            more = {p for p, (pp, _) in procs.items() if pp in found} - found
            if not more:
                return found
            found |= more

    browser = tree(lambda c: "playwright-profile" in c and "Google Chrome" in c)
    claude = tree(lambda c: "/Claude.app/" in c or "/claude.app/" in c) - browser
    mem = {}
    for line in run(["top", "-l", "1", "-stats", "pid,mem"]).splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].rstrip("*").isdigit():
            mem[int(parts[0].rstrip("*"))] = to_mb(parts[1])
    swap = re.search(r"used = ([\d.]+)M", run(["sysctl", "vm.swapusage"]))
    return (sum(mem.get(p, 0) for p in browser),
            sum(mem.get(p, 0) for p in claude),
            float(swap.group(1)) if swap else 0.0)


def report():
    browser, claude, swap = sample()
    over = browser > BROWSER_LIMIT_MB
    note = " OVER-LIMIT" if over else ""
    if swap > SWAP_WARN_MB:
        note += " HIGH-SWAP"
    return f"browser={browser:.0f}MB claude={claude:.0f}MB swap={swap:.0f}MB{note}", over


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    if mode == "check":
        line, over = report()
        print(line)
        sys.exit(1 if over else 0)
    if mode != "watch":
        sys.exit("usage: mem_watch.py check|watch")
    LOG.parent.mkdir(exist_ok=True)
    while True:
        try:
            line, over = report()
            if over:
                line += " -> closing browser session"
            with LOG.open("a") as f:
                f.write(time.strftime("%F %T ") + line + "\n")
            if over:
                run(["playwright-cli", f"-s={SESSION}", "close"])
        except (subprocess.TimeoutExpired, OSError) as e:
            with LOG.open("a") as f:
                f.write(time.strftime("%F %T ") + f"sample failed: {type(e).__name__}\n")
        time.sleep(30)


if __name__ == "__main__":
    main()
