
def make_case(n, perm, weights, cmds):
    m = len(cmds)
    lines = []
    lines.append(f"{n} {m}")
    lines.append(" ".join(map(str, perm)))
    lines.append(" ".join(map(str, weights)))
    lines.extend(cmds)
    return "\n".join(lines)

cases = []

# 1) Minimum n,m; simple call
cases.append(make_case(
    n=1,
    perm=[1],
    weights=[5],
    cmds=["C 1"]
))

# 2) n=1; includes U 0, unload larger than cart size, big weight
cases.append(make_case(
    n=1,
    perm=[1],
    weights=[10**9],
    cmds=[
        "U 0",
        "C 1",
        "U 2",
    ]
))

# 3) Repeated call no-op; call top; then unload
cases.append(make_case(
    n=3,
    perm=[1, 2, 3],
    weights=[1, 1, 1],
    cmds=[
        "C 1",  # moves 1
        "C 1",  # no-op (1 now in cart)
        "U 1",  # unload 1 back
    ]
))

# 4) Call bottom (moves all); then unload with very large k (greater than cart size)
cases.append(make_case(
    n=4,
    perm=[2, 3, 4, 1],
    weights=[2, 3, 5, 7],
    cmds=[
        "C 1",   # moves all 4
        "U 10",  # unload all 4
    ]
))

# 5) Mixed operations; call from reversed lift; call crate already in cart (no-op)
cases.append(make_case(
    n=5,
    perm=[5, 4, 3, 2, 1],
    weights=[3, 1, 4, 1, 5],
    cmds=[
        "C 3",  # moves 5,4,3
        "U 2",  # unload 2
        "C 5",  # likely no-op (5 still in cart)
        "U 1",  # unload remaining 1
    ]
))

# 6) Explicit reversal check: lift->cart block then cart->lift same block restores order
cases.append(make_case(
    n=4,
    perm=[1, 2, 3, 4],
    weights=[4, 3, 2, 1],
    cmds=[
        "C 3",  # moves 1,2,3 to cart (reverses)
        "U 3",  # moves back (reverses again)
    ]
))

# 7) Duplicate weights; multiple transfers; ends with big call
cases.append(make_case(
    n=6,
    perm=[3, 1, 6, 2, 5, 4],
    weights=[10, 10, 10, 1, 1, 1],
    cmds=[
        "C 2",
        "U 2",
        "C 6",
        "U 3",
        "C 4",
    ]
))

# 8) Many no-ops: call all to cart, then call crates not on lift; include U 0
cases.append(make_case(
    n=5,
    perm=[1, 2, 3, 4, 5],
    weights=[1, 2, 3, 4, 5],
    cmds=[
        "C 5",  # lift becomes empty
        "C 1",  # no-op
        "C 3",  # no-op
        "U 0",  # no-op
        "U 2",  # unload 2
        "C 2",  # no-op (2 still in cart)
    ]
))

# 9) Alternating big/small moves; includes k > size at end
cases.append(make_case(
    n=6,
    perm=[6, 5, 4, 3, 2, 1],
    weights=[1, 1, 1, 1, 1, 1],
    cmds=[
        "C 3",   # big prefix move
        "U 1",   # small unload
        "C 1",   # move all currently on lift
        "U 1",   # small unload
        "C 2",   # no-op (2 in cart)
        "U 10",  # unload all remaining
    ]
))

# 10) Off-by-one sensitive: call a middle crate; later call top
cases.append(make_case(
    n=5,
    perm=[2, 1, 3, 5, 4],
    weights=[5, 4, 3, 2, 1],
    cmds=[
        "C 3",  # should move 3 crates
        "U 2",  # unload 2
        "C 1",  # move 1 (top)
    ]
))

# 11) k=0 and k exactly equals cart size (then k > size)
cases.append(make_case(
    n=3,
    perm=[1, 2, 3],
    weights=[7, 8, 9],
    cmds=[
        "C 2",  # cart size becomes 2
        "U 0",  # no-op
        "U 2",  # unload exactly all from cart
        "U 5",  # cart empty now
    ]
))

# 12) Lift becomes empty; call while lift empty (no-op); partial unload; call on lift; unload all
cases.append(make_case(
    n=4,
    perm=[1, 2, 3, 4],
    weights=[1, 2, 3, 4],
    cmds=[
        "C 4",   # move all -> lift empty
        "C 2",   # no-op (2 in cart)
        "U 2",   # unload 2 to lift
        "C 4",   # move both from lift (4 and above it)
        "U 10",  # unload all back
    ]
))

# 13) Large weights to force 64-bit sums even with small n
cases.append(make_case(
    n=8,
    perm=[8, 7, 6, 5, 4, 3, 2, 1],
    weights=[10**9] * 8,
    cmds=[
        "C 1",  # move all 8 (sum 8e9)
        "U 8",  # move all back (sum 8e9)
    ]
))

# 14) Mixed random-like sequence; includes no-ops and U 0
cases.append(make_case(
    n=7,
    perm=[4, 1, 7, 3, 6, 2, 5],
    weights=[9, 1, 8, 2, 7, 3, 6],
    cmds=[
        "C 3",
        "C 6",
        "U 3",
        "C 1",
        "U 1",
        "U 10",
        "C 5",
        "U 2",
        "C 2",
        "U 0",
    ]
))

# 15) Unload from empty cart; then call; unload more than size; unload from empty again; call bottom
cases.append(make_case(
    n=2,
    perm=[1, 2],
    weights=[100, 200],
    cmds=[
        "U 1",  # empty cart
        "C 1",  # move 1
        "U 5",  # unload 1
        "U 1",  # empty cart again
        "C 2",  # call bottom (moves both)
    ]
))

print("Test Cases:")
for i, tc in enumerate(cases, 1):
    print(f"Input {i}:")
    print(tc)
    if i != len(cases):
        print()
