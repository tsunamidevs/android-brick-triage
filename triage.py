#!/usr/bin/env python3
"""android-brick-triage: identify what state a non-booting Android phone is in,
from an on-screen error message, a USB ID (lsusb / Device Manager), or
`fastboot getvar all` output, and say what is safe to try next.

Usage:
  triage.py "SW REV CHECK FAIL DEVICE: 3 BINARY: 2"
  triage.py --usb            # scan lsusb (Linux) for known recovery-mode IDs
  fastboot getvar all 2>&1 | triage.py --getvar -
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def load():
    with open(os.path.join(HERE, "states.json"), encoding="utf-8") as f:
        return json.load(f)

def show(s):
    print(f"\n== {s['name']} ==")
    print(f"What it is : {s['meaning']}")
    print(f"Data risk  : {s['data_risk']}")
    print("Safe next steps:")
    for x in s["safe"]:
        print(f"  - {x}")
    if s.get("avoid"):
        print("Avoid:")
        for x in s["avoid"]:
            print(f"  - {x}")
    if s.get("guide"):
        print(f"Full guide : {s['guide']}")

def match_text(text, states):
    t = text.lower()
    return [s for s in states if any(re.search(p, t) for p in s.get("patterns", []))]

def match_usb(ids, states):
    ids = {i.lower() for i in ids}
    return [s for s in states if ids & {u.lower() for u in s.get("usb_ids", [])}]

def lsusb_ids():
    try:
        out = subprocess.run(["lsusb"], capture_output=True, text=True).stdout
    except FileNotFoundError:
        sys.exit("lsusb not found. On Windows, read VID/PID from Device Manager and pass e.g. 05c6:9008.")
    return re.findall(r"ID ([0-9a-fA-F]{4}:[0-9a-fA-F]{4})", out)

def getvar_summary(text):
    keys = ["product", "current-slot", "unlocked", "slot-unbootable:a", "slot-unbootable:b",
            "slot-successful:a", "slot-successful:b", "slot-retry-count:a", "slot-retry-count:b"]
    found = {}
    for line in text.splitlines():
        m = re.match(r"^\(bootloader\)\s+([\w:-]+):\s*(.*)$", line.strip()) or re.match(r"^([\w:-]+):\s*(.*)$", line.strip())
        if m and m.group(1) in keys:
            found[m.group(1)] = m.group(2)
    return found

def main(argv):
    states = load()
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    if argv[0] == "--usb":
        ids = argv[1:] or lsusb_ids()
        hits = match_usb(ids, states)
        if not hits:
            print("No known recovery/flash-mode USB ID found. IDs seen:", ", ".join(ids) or "none")
        for s in hits: show(s)
        return 0
    if argv[0] == "--getvar":
        text = sys.stdin.read() if len(argv) < 2 or argv[1] == "-" else open(argv[1]).read()
        g = getvar_summary(text)
        for k, v in g.items(): print(f"{k:22} {v}")
        slot = g.get("current-slot")
        if slot and g.get(f"slot-unbootable:{slot}") == "yes":
            print("\nThe current slot is marked unbootable.")
            for s in states:
                if s["id"] == "fastboot-slot-unbootable": show(s)
        if g.get("unlocked") == "no":
            print("\nBootloader is LOCKED: do not run `fastboot flashing unlock`; unlocking erases user data.")
        return 0
    if re.fullmatch(r"[0-9a-fA-F]{4}:[0-9a-fA-F]{4}", argv[0]):
        hits = match_usb(argv, states)
    else:
        hits = match_text(" ".join(argv), states)
    if not hits:
        print("No match. Type the exact words on the screen, or see https://bootwell.ca/fix/ for the full list.")
        return 1
    for s in hits: show(s)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
