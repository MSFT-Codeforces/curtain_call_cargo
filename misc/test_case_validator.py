
import sys

MAX_NM = 2 * 10**5
MAX_W = 10**9
MAX_K = 2 * 10**5

def fail():
    sys.stdout.write("False")
    raise SystemExit

def check_line_strict(line: str):
    # Strict format: no empty line, no leading/trailing spaces, no consecutive spaces
    if line == "":
        fail()
    if line.strip() != line:
        fail()
    if "  " in line:
        fail()

def split_strict(line: str):
    check_line_strict(line)
    parts = line.split(" ")
    if any(p == "" for p in parts):
        fail()
    return parts

def parse_int_token(tok: str) -> int:
    # Strict non-negative decimal integer (no sign)
    if tok == "" or not tok.isdigit():
        fail()
    try:
        return int(tok)
    except Exception:
        fail()

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        fail()

    i = 0
    while i < len(data):
        # n m
        parts = split_strict(data[i])
        if len(parts) != 2:
            fail()
        n = parse_int_token(parts[0])
        m = parse_int_token(parts[1])
        if not (1 <= n <= MAX_NM and 1 <= m <= MAX_NM):
            fail()
        i += 1

        # permutation a_1..a_n
        if i >= len(data):
            fail()
        parts = split_strict(data[i])
        if len(parts) != n:
            fail()
        seen = [False] * (n + 1)
        for tok in parts:
            v = parse_int_token(tok)
            if not (1 <= v <= n):
                fail()
            if seen[v]:
                fail()
            seen[v] = True
        i += 1

        # weights w_1..w_n
        if i >= len(data):
            fail()
        parts = split_strict(data[i])
        if len(parts) != n:
            fail()
        for tok in parts:
            w = parse_int_token(tok)
            if not (1 <= w <= MAX_W):
                fail()
        i += 1

        # commands
        for _ in range(m):
            if i >= len(data):
                fail()
            parts = split_strict(data[i])
            if len(parts) != 2:
                fail()
            cmd = parts[0]
            if cmd == "C":
                x = parse_int_token(parts[1])
                if not (1 <= x <= n):
                    fail()
            elif cmd == "U":
                k = parse_int_token(parts[1])
                if not (0 <= k <= MAX_K):
                    fail()
            else:
                fail()
            i += 1

    sys.stdout.write("True")

if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        pass
    except Exception:
        sys.stdout.write("False")
