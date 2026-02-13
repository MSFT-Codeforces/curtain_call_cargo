
import sys
import itertools
import random

def join_ints(it):
    return " ".join(map(str, it))

def repeat_str(val, n):
    s = str(val)
    return " ".join(itertools.repeat(s, n))

def emit_case(idx, n, m, a_line, w_line, commands_iter, add_blank_line_after=True):
    out = sys.stdout
    out.write(f"Input {idx}:\n")
    out.write(f"{n} {m}\n")
    out.write(a_line + "\n")
    out.write(w_line + "\n")
    cnt = 0
    for cmd in commands_iter:
        out.write(cmd + "\n")
        cnt += 1
    assert cnt == m, (idx, cnt, m)
    if add_blank_line_after:
        out.write("\n")

def list_cmds(cmds):
    for c in cmds:
        yield c

# ---------- Build 15 edge test cases ----------
cases = []

# Case 1: Minimum n,m; single call
n = 1; m = 1
a_line = "1"
w_line = "7"
cmds = ["C 1"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 2: n=1 with unload k=0, unload from empty, big k
n = 1; m = 4
a_line = "1"
w_line = "1000000000"
cmds = ["U 0", "U 1", "C 1", "U 200000"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 3: n=2, empty lift after calling bottom, repeated no-op call, partial unload
n = 2; m = 5
a_line = "1 2"
w_line = "1000000000 1000000000"
cmds = ["C 2", "C 1", "U 1", "C 2", "U 2"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 4: Reversed initial order; call top then bottom; unload all with k>size; U0
n = 5; m = 6
a_line = "5 4 3 2 1"
w_line = "1 2 3 4 5"
cmds = ["C 5", "U 1", "C 1", "U 10", "C 3", "U 0"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 5: Explicit reversal check: move all to cart, move all back, then call prefix
n = 4; m = 4
a_line = "1 2 3 4"
w_line = "10 20 30 40"
cmds = ["C 4", "U 4", "C 3", "U 2"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 6: Many no-op calls after moving a prefix to cart; then bring back some and call again
n = 6; m = 8
a_line = "1 2 3 4 5 6"
w_line = "5 4 3 2 1 6"
cmds = ["C 3", "C 1", "C 2", "C 3", "U 2", "C 2", "C 1", "U 5"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 7: Many unloads from empty cart; include C and repeated unload overshoot
n = 3; m = 6
a_line = "2 1 3"
w_line = "1 1 1"
cmds = ["U 1", "U 0", "C 1", "U 2", "U 2", "C 3"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 8: All equal weights; test sums and state with calls/unloads
n = 7; m = 7
a_line = "3 1 4 2 7 6 5"
w_line = repeat_str(42, n)
cmds = ["C 2", "C 2", "U 3", "C 7", "U 1", "C 1", "U 10"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 9: Off-by-one: call second-from-top, then attempt call top (now in cart) and unload
n = 5; m = 6
a_line = "1 2 3 4 5"
w_line = "1 10 100 1000 10000"
cmds = ["C 2", "C 1", "U 1", "C 3", "U 0", "U 200000"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 10: k far larger than cart size after a call; mixed order
n = 8; m = 5
a_line = "8 1 6 2 7 3 5 4"
w_line = "8 7 6 5 4 3 2 1"
cmds = ["C 7", "U 200000", "C 8", "U 3", "C 1"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 11: Moderate adversarial pattern (simulate to pick bottom-of-lift repeatedly)
def build_case11():
    n = 20
    a = list(range(1, n + 1))  # top->bottom
    w = [((i * 37) % 1000) + 1 for i in range(1, n + 1)]  # within [1,1000]

    # simulate stacks with end as top
    lift = list(reversed(a))  # pop() is top
    cart = []
    cmds = []
    cycles = 10
    for _ in range(cycles):
        # call bottom of current lift (deepest): lift[0]
        x = lift[0]
        cmds.append(f"C {x}")
        # execute call in simulation (move from top down to x)
        while True:
            c = lift.pop()
            cart.append(c)
            if c == x:
                break

        k = n - 1
        cmds.append(f"U {k}")
        for _t in range(min(k, len(cart))):
            lift.append(cart.pop())

        # now cart has at most 1; call that crate (no-op if cart nonempty)
        if cart:
            cmds.append(f"C {cart[-1]}")
        else:
            cmds.append("C 1")

    m = len(cmds)  # 30
    return (n, m, join_ints(a), join_ints(w), list_cmds(cmds))

cases.append(build_case11())

# Case 12: Max n with huge weights; two commands cause massive moved mass (tests 64-bit)
n = 200000; m = 2
a_line = join_ints(range(1, n + 1))
w_line = repeat_str(1000000000, n)
cmds = ["C 200000", "U 200000"]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 13: Max n and max m; many no-op calls on a cart crate
n = 200000; m = 200000
a_line = join_ints(range(1, n + 1))
w_line = repeat_str(1, n)

def cmds_case13(local_m=m):
    yield "C 100000"
    for _ in range(local_m - 1):
        yield "C 1"

cases.append((n, m, a_line, w_line, cmds_case13()))

# Case 14: Crate returns to lift and is called again (membership toggling)
n = 6; m = 9
a_line = "1 2 3 4 5 6"
w_line = "1 2 3 4 5 6"
cmds = [
    "C 4",
    "U 2",
    "C 3",
    "U 1",
    "C 3",
    "C 1",
    "U 10",
    "C 6",
    "U 0"
]
cases.append((n, m, a_line, w_line, list_cmds(cmds)))

# Case 15: Mixed random moderate; includes U0 and large k
rnd = random.Random(12345)
n = 15; m = 20
a = list(range(1, n + 1))
rnd.shuffle(a)
w = [rnd.randint(1, 10**9) for _ in range(n)]
cmds = []
cmds.append("U 0")
cmds.append(f"C {a[-1]}")  # bottom crate in the initial lift order (top->bottom)
cmds.append("U 200000")
for _ in range(m - len(cmds)):
    if rnd.random() < 0.55:
        cmds.append(f"C {rnd.randint(1, n)}")
    else:
        cmds.append(f"U {rnd.choice([0, 1, 2, 3, 5, 10, 200000])}")
cases.append((n, m, join_ints(a), join_ints(w), list_cmds(cmds)))

# ---------- Emit all ----------
sys.stdout.write("Test Cases: \n")
for i, (n, m, a_line, w_line, cmd_it) in enumerate(cases, start=1):
    emit_case(i, n, m, a_line, w_line, cmd_it, add_blank_line_after=(i != len(cases)))
