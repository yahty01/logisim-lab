"""Prepare a four-input laboratory reference from the source truth column."""
import argparse
from itertools import product
from pathlib import Path


def reference(values, pins):
    gray = (0, 1, 3, 2)
    minterms = [index for index, bit in enumerate(values) if bit]
    coefficients = values.copy()
    for shift in range(4):
        bit = 1 << shift
        for mask in range(16):
            if mask & bit:
                coefficients[mask] ^= coefficients[mask ^ bit]

    terms = []
    for mask, coefficient in enumerate(coefficients):
        if coefficient:
            terms.append("*".join(name for index, name in enumerate(pins)
                                  if mask & (8 >> index)) or "1")
    for index in range(16):
        result = sum(c for mask, c in enumerate(coefficients)
                     if mask & index == mask) % 2
        if result != values[index]:
            raise ValueError("ANF reconstruction failed")

    rows = [" ".join(pins + ["Y"])]
    for index, bits in enumerate(product(range(2), repeat=4)):
        rows.append(" ".join(map(str, (*bits, values[index]))))
    grid = [[values[(row << 2) | col] for col in gray] for row in gray]
    return rows, minterms, terms, grid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("column", help="16 bits in binary input order 0000..1111")
    parser.add_argument("vector", type=Path, help="new Logisim test vector file")
    parser.add_argument("--pins", nargs=4, default=list("abcd"))
    args = parser.parse_args()
    if len(args.column) != 16 or set(args.column) - set("01"):
        parser.error("expected exactly 16 binary digits")
    if len(set(args.pins + ["Y"])) != 5 or not all(p.isidentifier() for p in args.pins):
        parser.error("use four distinct pin names different from Y")
    rows, minterms, terms, grid = reference(list(map(int, args.column)), args.pins)
    with args.vector.open("x", encoding="utf-8") as stream:
        stream.write("\n".join(rows) + "\n")
    print("Minterms:", minterms)
    print("ANF:", " XOR ".join(terms) or "0")
    print("K-map: rows/columns 00 01 11 10")
    for row in grid:
        print(*row)


if __name__ == "__main__":
    main()
