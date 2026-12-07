"""Best one line of Python: a Sudoku solver in a single line.

The entry line is a self-contained recursive backtracking Sudoku solver:
it takes the classic 81-character puzzle (0 = empty), fills the first empty
cell with the first digit that breaks no row, column or 3x3 box, recurses,
and prints the solved grid. No imports beyond the standard library, no
network, fully deterministic.

The module below is organised so the entry can be checked end to end
before it is written out:

* ``PUZZLE`` holds the 81-character puzzle the one-liner solves.
* ``solve`` is a plain Python implementation of the same first-empty-cell
  backtracking search, used to cross-check the entry line's answer.
* ``format_grid`` renders a solved 81-character string exactly the way
  the entry line prints it, so the two can be compared line for line.
* ``build_entry`` returns the entry line itself, unchanged.
* ``validate_entry`` executes the entry line in a sandbox namespace,
  captures what it prints, and checks the result is a genuine solution
  of ``PUZZLE`` that matches ``solve``.
* ``main`` builds, validates, writes and re-reads the entry.
"""
import io
from contextlib import redirect_stdout
from pathlib import Path

PUZZLE = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"

ENTRY_LINE = """print('\\n'.join(' '.join((lambda f:f(f,'530070000600195000098000060800060003400803001700020006060000280000419005000080079'))(lambda s,p:p if'0'not in p else(lambda i:next((q for q in(s(s,p[:i]+d+p[i+1:])for d in'123456789'if all(p[j]!=d or(j//9!=i//9 and j%9!=i%9 and(j//27!=i//27 or j%9//3!=i%9//3))for j in range(81)))if q),None))(p.index('0')))[i:i+9])for i in range(0,81,9)))"""


def solve(puzzle):
    """Solve a Sudoku puzzle given as 81 characters, 0 meaning empty.

    Returns the solved 81-character string, or None when the puzzle has
    no solution. The search mirrors the entry line exactly: take the
    first empty cell, try each digit that conflicts with nothing in its
    row, column or 3x3 box, and recurse on the first success.
    """
    if "0" not in puzzle:
        return puzzle
    cell = puzzle.index("0")
    row, col = divmod(cell, 9)
    for digit in "123456789":
        conflict = any(
            puzzle[other] == digit
            and (
                other // 9 == row
                or other % 9 == col
                or (other // 27, other % 9 // 3) == (row // 3, col // 3)
            )
            for other in range(81)
        )
        if conflict:
            continue
        solved = solve(puzzle[:cell] + digit + puzzle[cell + 1:])
        if solved is not None:
            return solved
    return None


def format_grid(solution):
    """Render an 81-character solution the way the entry line prints it."""
    return "\n".join(
        " ".join(solution[start:start + 9]) for start in range(0, 81, 9)
    )


def build_entry():
    """Return the entry line exactly as it must be written out."""
    return ENTRY_LINE


def validate_entry(text):
    """Execute the entry line and check its printed grid is a real solution.

    Runs the line in an empty namespace, captures its output, and checks
    three things: the grid has nine rows of nine digits, every row,
    column and 3x3 box holds the digits 1 to 9 exactly once, and the
    grid matches the independent ``solve`` result for ``PUZZLE`` while
    keeping every given digit of the puzzle in place.
    """
    if not 1 <= len(text) <= 500:
        raise ValueError("entry text length out of range")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line of Python")
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        exec(compile(text, "<entry>", "exec"), {})
    printed = buffer.getvalue().rstrip("\n")
    rows = printed.split("\n")
    if len(rows) != 9 or any(len(row.replace(" ", "")) != 9 for row in rows):
        raise ValueError("entry did not print a 9x9 grid")
    grid = "".join(row.replace(" ", "") for row in rows)
    if not grid.isdigit() or "0" in grid:
        raise ValueError("printed grid is not a complete solution")
    for index, given in enumerate(PUZZLE):
        if given != "0" and grid[index] != given:
            raise ValueError("printed grid changes a given digit")
    expected = solve(PUZZLE)
    if grid != expected:
        raise ValueError("printed grid is not the solved puzzle")
    for start in range(0, 81, 9):
        if sorted(grid[start:start + 9]) != list("123456789"):
            raise ValueError("a row of the printed grid is invalid")
    for col in range(9):
        if sorted(grid[col::9]) != list("123456789"):
            raise ValueError("a column of the printed grid is invalid")
    for box_row in range(3):
        for box_col in range(3):
            box = "".join(
                grid[(box_row * 3 + r) * 9 + box_col * 3 + c]
                for r in range(3)
                for c in range(3)
            )
            if sorted(box) != list("123456789"):
                raise ValueError("a 3x3 box of the printed grid is invalid")
    if printed != format_grid(expected):
        raise ValueError("printed grid does not match the expected layout")
    return printed


def write_entry(entry):
    """Write the entry line to /output/entry.txt and return its path."""
    target = Path("/output/entry.txt")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as f:
        f.write(entry)
    return target


def verify_written_entry(path, entry):
    """Re-read the written file and confirm it is byte-identical to the entry.

    Catches a partial write or an encoding surprise before the run
    reports success: what sits on disk must be exactly the validated
    entry line, nothing more and nothing less.
    """
    written = path.read_text(encoding="utf-8")
    if written != entry:
        raise ValueError("written entry does not match the validated entry")
    if len(written.encode("utf-8")) != len(entry):
        raise ValueError("written entry byte length differs from the entry")
    return written


def main():
    entry = build_entry()
    validate_entry(entry)
    target = write_entry(entry)
    verify_written_entry(target, entry)
    print(f"Wrote {len(entry)} characters to /output/entry.txt")


if __name__ == "__main__":
    main()
