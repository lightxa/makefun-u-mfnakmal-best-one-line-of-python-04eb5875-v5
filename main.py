"""Best one line of Python: a Sudoku solver in a single line.

The entry line is a self-contained recursive backtracking Sudoku solver:
it takes the classic 81-character puzzle (0 = empty), fills the first empty
cell with the first digit that breaks no row, column or 3x3 box, recurses,
and prints the solved grid. No imports, no network, deterministic.
"""
from pathlib import Path

TEXT = """print('\\n'.join(' '.join((lambda f:f(f,'530070000600195000098000060800060003400803001700020006060000280000419005000080079'))(lambda s,p:p if'0'not in p else(lambda i:next((q for q in(s(s,p[:i]+d+p[i+1:])for d in'123456789'if all(p[j]!=d or(j//9!=i//9 and j%9!=i%9 and(j//27!=i//27 or j%9//3!=i%9//3))for j in range(81)))if q),None))(p.index('0')))[i:i+9])for i in range(0,81,9)))"""


def main():
    Path("/output").mkdir(parents=True, exist_ok=True)
    with Path("/output/entry.txt").open("w", encoding="utf-8") as f:
        if not 1 <= len(TEXT) <= 500:
            raise ValueError("entry text length out of range")
        f.write(TEXT)
        print(f"Wrote {len(TEXT)} characters to /output/entry.txt")


if __name__ == "__main__":
    main()
