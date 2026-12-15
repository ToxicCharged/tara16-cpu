#!/usr/bin/env python3
"""
Convert a TARA16 emulator memory dump (CSV) into the RAM image used by our Logisim circuit.

Usage:
    python3 csv_to_hex.py memory_dump_first20primes.csv              -> memory_dump_first20primes_RAM.hex
    python3 csv_to_hex.py dump.csv -o prime20_RAM.hex                -> prime20_RAM.hex
    python3 csv_to_hex.py dump.csv --size 65536                      -> pad the image to 65536 bytes

Input : CSV with columns  address,hex,decimal  (one byte per row, e.g.  0x0004,19,25)
Output: Logisim "v2.0 raw" file, one 8-bit entry per byte address, lowest address first,
        8 entries per line. Addresses missing from the CSV are filled with 00.
        Byte order is exactly the order of the addresses (high byte of each instruction first),
        which is how our single 8-bit RAM is organised.
"""
import argparse, csv, os, sys

def main():
    ap = argparse.ArgumentParser(description="TARA16 memory dump CSV -> Logisim v2.0 raw RAM file")
    ap.add_argument("csv", help="memory dump exported from the TARA16 emulator")
    ap.add_argument("-o", "--output", help="output file (default: <csv name>_RAM.hex)")
    ap.add_argument("--size", type=lambda s: int(s, 0), help="pad the image to this many bytes (default: up to the last address in the CSV)")
    args = ap.parse_args()

    mem = {}
    with open(args.csv, newline="") as f:
        for n, row in enumerate(csv.DictReader(f), start=2):
            try:
                addr, val = int(row["address"], 0), int(row["hex"], 16)
            except (KeyError, ValueError, TypeError):
                sys.exit(f"error: line {n} is not in 'address,hex,decimal' form: {row}")
            if not 0 <= val <= 0xFF:
                sys.exit(f"error: line {n}: value {val:#x} does not fit in one byte")
            if addr in mem and mem[addr] != val:
                sys.exit(f"error: line {n}: address {addr:#06x} appears twice with different values")
            mem[addr] = val
    if not mem:
        sys.exit("error: the CSV contains no data rows")

    size = args.size or max(mem) + 1
    size += size % 2                      # keep a whole number of 16-bit words
    if max(mem) >= size:
        sys.exit(f"error: the CSV reaches address {max(mem):#06x}, beyond --size {size}")
    out = args.output or os.path.splitext(os.path.basename(args.csv))[0] + "_RAM.hex"

    image = [mem.get(a, 0) for a in range(size)]
    with open(out, "w") as f:
        f.write("v2.0 raw\n")
        for i in range(0, size, 8):
            f.write(" ".join(f"{b:02x}" for b in image[i:i + 8]) + "\n")

    print(f"wrote {out}: {size} bytes ({size // 2} words), {len(mem)} bytes taken from the CSV, "
          f"addresses {min(mem):#06x} to {max(mem):#06x}, {size - len(mem)} filled with 00")

if __name__ == "__main__":
    main()
