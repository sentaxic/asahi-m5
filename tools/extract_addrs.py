#!/usr/bin/env python3
"""
Extract the authoritative T8142 (Apple M5) peripheral address map from a macOS
`ioreg -p IODeviceTree -l` dump.

macOS/XNU builds its IODeviceTree from the iBoot-supplied ADT and records, for
every device, the *translated absolute physical* MMIO base in the
`IODeviceMemory` property (decimal). That is exactly what a Linux device-tree
node's `reg` needs, so we can lift the real M5 addresses directly rather than
re-deriving arm-io `ranges` by hand.

Usage: python3 extract_addrs.py iodevicetree.txt
"""
import re
import sys

NODE_RE = re.compile(r"\+-o\s+(\S+?)\s+<class")
ADDR_RE = re.compile(r'"address"=(\d+),"length"=(\d+)')

def main(path):
    cur = None
    seen = set()
    rows = []
    with open(path) as f:
        for line in f:
            m = NODE_RE.search(line)
            if m:
                cur = m.group(1)
                continue
            if cur and cur not in seen and '"IODeviceMemory"' in line:
                mems = ADDR_RE.findall(line)
                if mems:
                    seen.add(cur)
                    base = int(mems[0][0])
                    size = int(mems[0][1])
                    rows.append((base, cur, size, len(mems)))
    rows.sort()
    print(f"{'phys base':>14}  {'size':>10}  regions  node")
    print("-" * 64)
    for base, name, size, n in rows:
        print(f"0x{base:012x}  0x{size:08x}  {n:>7}  {name}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "iodevicetree.txt")
