"""Fast exact 9x9 Sudoku batch solver.

Candidate bitmasks (bit d-1 set means digit d is still possible) are
propagated to a fixpoint: naked singles eliminate their digit from all
peers, and a scan of every row, column and box assigns hidden singles.
Only when propagation stalls does the search guess, on the empty cell
with the fewest candidates, copying the 81-mask state per branch.
"""

import os

ROWS = tuple(tuple(range(r * 9, r * 9 + 9)) for r in range(9))
COLS = tuple(tuple(range(c, 81, 9)) for c in range(9))
BOXES = tuple(
    tuple((br + dr) * 9 + bc + dc for dr in range(3) for dc in range(3))
    for br in (0, 3, 6)
    for bc in (0, 3, 6)
)
UNITS = ROWS + COLS + BOXES
PEERS = []
UNIT_MASK = []  # per cell, the bits of its row, column and box in UNITS
for _i in range(81):
    _r, _c = divmod(_i, 9)
    _b = (_r // 3) * 3 + _c // 3
    PEERS.append(tuple(
        [j for j in ROWS[_r] if j != _i]
        + [j for j in COLS[_c] if j // 9 != _r]
        + [j for j in BOXES[_b] if j // 9 != _r and j % 9 != _c]
    ))
    UNIT_MASK.append((1 << _r) | (1 << (9 + _c)) | (1 << (18 + _b)))
PEERS = tuple(PEERS)
UNIT_MASK = tuple(UNIT_MASK)
ALL_UNITS = (1 << 27) - 1
BIT_OF_BYTE = [0] * 256
for _d in range(1, 10):
    BIT_OF_BYTE[48 + _d] = 1 << (_d - 1)
BYTE_OF_BIT = [0] * 512
for _d in range(1, 10):
    BYTE_OF_BIT[1 << (_d - 1)] = 48 + _d


def propagate(cand, queue, dirty):
    """Eliminate singles from peers and assign hidden singles.

    Returns False on a contradiction, True at the propagation fixpoint.
    ``queue`` holds cells whose single candidate is not yet eliminated
    from their peers.  ``dirty`` is a 27-bit mask of the units whose
    candidate sets changed since the last hidden-single scan, so only
    those units are rescanned; every elimination marks the changed
    cell's units, and every hidden assignment marks its own.
    """
    peers_of = PEERS
    units = UNITS
    unit_mask = UNIT_MASK
    while True:
        while queue:
            cell = queue.pop()
            bit = cand[cell]
            for peer in peers_of[cell]:
                mask = cand[peer]
                if mask & bit:
                    mask ^= bit
                    if not mask:
                        return False
                    cand[peer] = mask
                    dirty |= unit_mask[peer]
                    if not mask & (mask - 1):
                        queue.append(peer)
        # Hidden singles: a digit that fits in exactly one cell of a
        # unit must go there.  ``once``/``twice`` summarise, per unit,
        # the digits seen in one cell and in two or more cells.
        found = []
        scan = dirty
        dirty = 0
        while scan:
            unit_bit = scan & -scan
            scan ^= unit_bit
            unit = units[unit_bit.bit_length() - 1]
            once = 0
            twice = 0
            assigned = 0
            for i in unit:
                mask = cand[i]
                twice |= once & mask
                once |= mask
                if not mask & (mask - 1):
                    assigned |= mask
            hidden = once & ~twice & ~assigned
            while hidden:
                bit = hidden & -hidden
                hidden ^= bit
                for i in unit:
                    if cand[i] & bit:
                        for j, other in found:
                            if j == i and other != bit:
                                return False
                        found.append((i, bit))
                        break
        if not found:
            return True
        for i, bit in found:
            if cand[i] != bit:
                cand[i] = bit
                queue.append(i)
                dirty |= unit_mask[i]


def search(cand):
    """Solve a propagated candidate state, or return None."""
    best = -1
    best_mask = 0
    best_count = 10
    for i, mask in enumerate(cand):
        count = mask.bit_count()
        if 1 < count < best_count:
            best = i
            best_mask = mask
            best_count = count
            if count == 2:
                break
    if best < 0:
        return cand
    while best_mask:
        bit = best_mask & -best_mask
        best_mask ^= bit
        child = cand.copy()
        child[best] = bit
        if propagate(child, [best], UNIT_MASK[best]):
            solved = search(child)
            if solved is not None:
                return solved
    return None


def solve(puzzle):
    cand = [0x1FF] * 81
    queue = []
    bit_of = BIT_OF_BYTE
    for i, byte in enumerate(puzzle):
        if byte != 46:  # '.'
            cand[i] = bit_of[byte]
            queue.append(i)
    propagate(cand, queue, ALL_UNITS)
    solved = search(cand)
    return bytes(map(BYTE_OF_BIT.__getitem__, solved))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    if not os.path.isdir(in_dir):
        # Local sample check: puzzles on stdin, answers on stdout.
        data = open(0, "rb").read().split()
        puzzles = data[1:]
        cache = {}
        out = []
        for puzzle in puzzles:
            answer = cache.get(puzzle)
            if answer is None:
                answer = solve(puzzle)
                cache[puzzle] = answer
            out.append(answer)
        os.write(1, b"\n".join(out) + b"\n")
        return
    name = next(n for n in os.listdir(in_dir) if n.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read().split()
    puzzles = data[1:1 + int(data[0])]
    cache = {}
    out = []
    for puzzle in puzzles:
        answer = cache.get(puzzle)
        if answer is None:
            answer = solve(puzzle)
            cache[puzzle] = answer
        out.append(answer)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as handle:
        handle.write(b"\n".join(out) + b"\n")


if __name__ == "__main__":
    main()
