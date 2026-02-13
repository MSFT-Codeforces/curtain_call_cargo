
import sys, random

class BufferedOut:
    def __init__(self, flush_bytes=1 << 20):
        self.buf = []
        self.sz = 0
        self.flush_bytes = flush_bytes

    def write(self, s: str):
        self.buf.append(s)
        self.sz += len(s)
        if self.sz >= self.flush_bytes:
            self.flush()

    def flush(self):
        if self.buf:
            sys.stdout.write("".join(self.buf))
            self.buf.clear()
            self.sz = 0

def join_ints(arr):
    return " ".join(map(str, arr)) + "\n"

def emit_case(out: BufferedOut, idx: int, n: int, m: int, a, w, emit_cmds_fn):
    out.write(f"Input {idx}:\n")
    out.write(f"{n} {m}\n")
    out.write(join_ints(a))
    out.write(join_ints(w))
    emit_cmds_fn(out)
    out.write("\n")

def main():
    out = BufferedOut()
    out.write("Test Cases: \n")

    # -------------------------
    # Case 1: Max n,m; repeated full transfers; all weights = 1e9 (overflow stress)
    n1 = 200000
    m1 = 200000
    a1 = list(range(1, n1 + 1))             # top=1, bottom=n
    w1 = [10**9] * n1

    def cmds1(out_):
        for _ in range(m1 // 2):
            out_.write(f"C {n1}\n")
            out_.write(f"U {n1}\n")

    emit_case(out, 1, n1, m1, a1, w1, cmds1)
    del a1, w1

    # -------------------------
    # Case 2: Many U 0 no-ops; then many single-crate calls; reversed permutation
    n2 = 200000
    m2 = 200000
    a2 = list(range(n2, 0, -1))             # top=n, bottom=1
    w2 = [1] * n2

    def cmds2(out_):
        for _ in range(100000):
            out_.write("U 0\n")
        for i in range(100000):
            out_.write(f"C {n2 - i}\n")

    emit_case(out, 2, n2, m2, a2, w2, cmds2)
    del a2, w2

    # -------------------------
    # Case 3: Big call to move all -> many no-op calls -> long alternation U1 / C(bottom)
    n3 = 200000
    m3 = 200000
    rng3 = random.Random(3)
    a3 = list(range(1, n3 + 1))
    rng3.shuffle(a3)
    bottom3 = a3[-1]
    w3 = [10**9 if (i % 2 == 0) else 1 for i in range(1, n3 + 1)]

    def cmds3(out_):
        out_.write(f"C {bottom3}\n")  # moves all to cart, lift becomes empty
        for _ in range(50000):
            out_.write(f"C {rng3.randint(1, n3)}\n")  # no-ops
        for _ in range(74999):
            out_.write("U 1\n")
            out_.write(f"C {bottom3}\n")
        out_.write("U 200000\n")

    emit_case(out, 3, n3, m3, a3, w3, cmds3)
    del a3, w3, rng3

    # -------------------------
    # Case 4: Huge k exceeding cart size (cart often size 1): (C top, U 200000) repeated
    n4 = 200000
    m4 = 200000
    a4 = list(range(1, n4 + 1))
    rng4 = random.Random(4)
    w4 = [rng4.randint(1, 10**9) for _ in range(n4)]

    def cmds4(out_):
        for _ in range(m4 // 2):
            out_.write("C 1\n")
            out_.write("U 200000\n")

    emit_case(out, 4, n4, m4, a4, w4, cmds4)
    del a4, w4, rng4

    # -------------------------
    # Case 5: Reversal/partial unload cycle returning to start
    n5 = 200000
    m5 = 200000
    a5 = list(range(1, n5 + 1))
    w5 = [(i % 1000) + 1 for i in range(n5)]

    def cmds5(out_):
        half = n5 // 2
        for _ in range(m5 // 4):
            out_.write(f"C {n5}\n")
            out_.write(f"U {half}\n")
            out_.write(f"C {n5}\n")
            out_.write(f"U {n5}\n")

    emit_case(out, 5, n5, m5, a5, w5, cmds5)
    del a5, w5

    # -------------------------
    # Case 6: Move all once; then only no-op calls (lift empty forever)
    n6 = 200000
    m6 = 200000
    rng6 = random.Random(6)
    a6 = list(range(1, n6 + 1))
    rng6.shuffle(a6)
    bottom6 = a6[-1]
    w6 = [1] * n6

    def cmds6(out_):
        out_.write(f"C {bottom6}\n")
        for _ in range(m6 - 1):
            out_.write(f"C {rng6.randint(1, n6)}\n")

    emit_case(out, 6, n6, m6, a6, w6, cmds6)
    del a6, w6, rng6

    # -------------------------
    # Case 7: Many small unloads to empty cart, then one extra unload (no-op)
    n7 = 199998
    m7 = 200000
    rng7 = random.Random(7)
    a7 = list(range(1, n7 + 1))
    rng7.shuffle(a7)
    bottom7 = a7[-1]
    w7 = [rng7.randint(1, 10**9) for _ in range(n7)]

    def cmds7(out_):
        out_.write(f"C {bottom7}\n")
        for _ in range(n7):
            out_.write("U 1\n")
        out_.write("U 1\n")

    emit_case(out, 7, n7, m7, a7, w7, cmds7)
    del a7, w7, rng7

    # -------------------------
    # Case 8: Fully random stress: random mix of C and U with random x/k including 0 and 2e5
    n8 = 200000
    m8 = 200000
    rng8 = random.Random(8)
    a8 = list(range(1, n8 + 1))
    rng8.shuffle(a8)
    w8 = [rng8.randint(1, 10**9) for _ in range(n8)]

    def cmds8(out_):
        for _ in range(m8):
            if rng8.random() < 0.55:
                out_.write(f"C {rng8.randint(1, n8)}\n")
            else:
                r = rng8.random()
                if r < 0.10:
                    k = 0
                elif r < 0.20:
                    k = 200000
                else:
                    k = rng8.randint(0, 200000)
                out_.write(f"U {k}\n")

    emit_case(out, 8, n8, m8, a8, w8, cmds8)
    del a8, w8, rng8

    # -------------------------
    # Case 9: Skewed weights: first 100 crates are heavy; repeated restore cycles
    n9 = 200000
    m9 = 200000
    a9 = list(range(1, n9 + 1))  # identity, so heavy IDs 1..100 are at the top
    w9 = [10**9 if i <= 100 else 1 for i in range(1, n9 + 1)]

    def cmds9(out_):
        for t in range(m9 // 2):
            x = 100 if (t % 2 == 0) else 1
            out_.write(f"C {x}\n")
            out_.write("U 200000\n")

    emit_case(out, 9, n9, m9, a9, w9, cmds9)
    del a9, w9

    # -------------------------
    # Case 10: Vary deep x (near bottom) to stress locating logic; restores each time
    n10 = 200000
    m10 = 200000
    a10 = list(range(1, n10 + 1))
    rng10 = random.Random(10)
    w10 = [rng10.randint(1, 10**9) for _ in range(n10)]

    def cmds10(out_):
        for t in range(m10 // 2):
            x = n10 - (t % 1000)   # 200000 down to 199001
            out_.write(f"C {x}\n")
            out_.write("U 200000\n")

    emit_case(out, 10, n10, m10, a10, w10, cmds10)
    del a10, w10, rng10

    out.flush()

if __name__ == "__main__":
    main()
