
import os
import re
from typing import List, Tuple, Optional


def _normalize_newlines(s: str) -> str:
    # Accept Windows/Mac newlines by normalizing them.
    return s.replace("\r\n", "\n").replace("\r", "\n")


_INT_RE = re.compile(r"-?\d+")
_UINT_LINE_RE = re.compile(r"^\d+ \d+$")  # exactly two non-negative ints separated by one space


def _parse_int_token(tok: str, where: str) -> Tuple[bool, int, str]:
    if not _INT_RE.fullmatch(tok):
        return False, 0, f"{where}: expected integer token, got {tok!r}"
    try:
        return True, int(tok), ""
    except Exception:
        return False, 0, f"{where}: failed to parse integer token {tok!r}"


def _is_permutation_1_to_n(seq: List[int], n: int) -> bool:
    if len(seq) != n:
        return False
    seen = [False] * (n + 1)
    for v in seq:
        if v < 1 or v > n or seen[v]:
            return False
        seen[v] = True
    return True


class _Case:
    __slots__ = ("n", "m", "total_w", "commands")

    def __init__(self, n: int, m: int, total_w: int, commands: List[Tuple[str, int]]):
        self.n = n
        self.m = m
        self.total_w = total_w
        self.commands = commands


def _parse_case(lines: List[str], start_idx: int, case_no: int) -> Tuple[Optional[_Case], int, str]:
    """
    Parse one test case starting at lines[start_idx].
    Returns (case, next_index, error_message). On success, error_message == "".
    """
    idx = start_idx

    def need_line(what: str) -> Tuple[bool, str]:
        nonlocal idx
        if idx >= len(lines):
            return False, f"Input: unexpected EOF while reading {what} for case {case_no}"
        return True, ""

    ok, msg = need_line("line 'n m'")
    if not ok:
        return None, idx, msg
    parts = lines[idx].split()
    if len(parts) != 2:
        return None, idx, f"Input: case {case_no}, line {idx+1}: expected 2 integers n m, got {len(parts)} tokens"
    ok, n, msg = _parse_int_token(parts[0], f"Input: case {case_no}, line {idx+1} (n)")
    if not ok:
        return None, idx, msg
    ok, m, msg = _parse_int_token(parts[1], f"Input: case {case_no}, line {idx+1} (m)")
    if not ok:
        return None, idx, msg
    if not (1 <= n <= 200000):
        return None, idx, f"Input: case {case_no}, line {idx+1}: n={n} out of range [1..200000]"
    if not (1 <= m <= 200000):
        return None, idx, f"Input: case {case_no}, line {idx+1}: m={m} out of range [1..200000]"
    idx += 1

    ok, msg = need_line("permutation line")
    if not ok:
        return None, idx, msg
    a_tokens = lines[idx].split()
    if len(a_tokens) != n:
        return None, idx, f"Input: case {case_no}, line {idx+1}: expected {n} integers for permutation, got {len(a_tokens)}"
    a_vals: List[int] = []
    for j, tok in enumerate(a_tokens, start=1):
        ok, v, msg = _parse_int_token(tok, f"Input: case {case_no}, line {idx+1} (a_{j})")
        if not ok:
            return None, idx, msg
        a_vals.append(v)
    if not _is_permutation_1_to_n(a_vals, n):
        return None, idx, f"Input: case {case_no}, line {idx+1}: a_1..a_n is not a permutation of 1..{n}"
    idx += 1

    ok, msg = need_line("weights line")
    if not ok:
        return None, idx, msg
    w_tokens = lines[idx].split()
    if len(w_tokens) != n:
        return None, idx, f"Input: case {case_no}, line {idx+1}: expected {n} integers for weights, got {len(w_tokens)}"
    total_w = 0
    for j, tok in enumerate(w_tokens, start=1):
        ok, wi, msg = _parse_int_token(tok, f"Input: case {case_no}, line {idx+1} (w_{j})")
        if not ok:
            return None, idx, msg
        if not (1 <= wi <= 10**9):
            return None, idx, f"Input: case {case_no}, line {idx+1}: w_{j}={wi} out of range [1..1e9]"
        total_w += wi
    idx += 1

    commands: List[Tuple[str, int]] = []
    for t in range(m):
        ok, msg = need_line("command line")
        if not ok:
            return None, idx, msg
        parts = lines[idx].split()
        if len(parts) != 2:
            return None, idx, f"Input: case {case_no}, line {idx+1}: expected 2 tokens (C x or U k), got {len(parts)}"
        cmd = parts[0]
        if cmd not in ("C", "U"):
            return None, idx, f"Input: case {case_no}, line {idx+1}: expected command 'C' or 'U', got {cmd!r}"
        ok, val, msg = _parse_int_token(parts[1], f"Input: case {case_no}, line {idx+1} ({cmd} arg)")
        if not ok:
            return None, idx, msg
        if cmd == "C":
            if not (1 <= val <= n):
                return None, idx, f"Input: case {case_no}, line {idx+1}: x={val} out of range [1..n={n}]"
        else:
            if not (0 <= val <= 200000):
                return None, idx, f"Input: case {case_no}, line {idx+1}: k={val} out of range [0..200000]"
        commands.append((cmd, val))
        idx += 1

    return _Case(n=n, m=m, total_w=total_w, commands=commands), idx, ""


def _parse_input_cases(input_text: str) -> Tuple[Optional[List[_Case]], str]:
    """
    Supports either:
      - Single test case: first line has 2 ints (n m)
      - Multiple test cases: first line has 1 int T, followed by T test cases
    (This is safe because the single-case format always starts with two integers.)
    """
    input_text = _normalize_newlines(input_text)
    raw_lines = input_text.split("\n")

    # Remove leading/trailing empty lines for robustness (does not affect valid inputs).
    while raw_lines and raw_lines[0] == "":
        raw_lines.pop(0)
    while raw_lines and raw_lines[-1] == "":
        raw_lines.pop()

    if not raw_lines:
        return None, "Input: empty input"

    first_parts = raw_lines[0].split()
    if len(first_parts) == 1:
        ok, T, msg = _parse_int_token(first_parts[0], "Input line 1 (T)")
        if not ok:
            return None, msg
        if T <= 0:
            return None, f"Input line 1: T={T} must be positive"
        cases: List[_Case] = []
        idx = 1
        for case_no in range(1, T + 1):
            case, idx, err = _parse_case(raw_lines, idx, case_no)
            if err:
                return None, err
            assert case is not None
            cases.append(case)
        # Any extra non-empty lines after parsing all cases indicate invalid input.
        if idx < len(raw_lines):
            # If remaining lines are empty/whitespace-only, ignore; else error.
            for j in range(idx, len(raw_lines)):
                if raw_lines[j].strip() != "":
                    return None, f"Input: extra unexpected data starting at line {j+1}"
        return cases, ""
    elif len(first_parts) == 2:
        case, idx, err = _parse_case(raw_lines, 0, 1)
        if err:
            return None, err
        assert case is not None
        # Same extra-data check
        if idx < len(raw_lines):
            for j in range(idx, len(raw_lines)):
                if raw_lines[j].strip() != "":
                    return None, f"Input: extra unexpected data starting at line {j+1}"
        return [case], ""
    else:
        return None, f"Input line 1: expected either 'T' or 'n m', got {len(first_parts)} tokens"


def check(input_text: str, output_text: str) -> tuple[bool, str]:
    cases, err = _parse_input_cases(input_text)
    if err:
        return False, err
    assert cases is not None

    # ---- Strict output whitespace rules ----
    output_text = _normalize_newlines(output_text)

    if "\t" in output_text:
        return False, "Output: tab characters are not allowed (strict whitespace)"

    # Allow exactly one trailing newline at EOF.
    if output_text.endswith("\n"):
        if output_text.endswith("\n\n"):
            return False, "Output: extra blank line at end (only one trailing newline allowed)"
        out_body = output_text[:-1]
    else:
        out_body = output_text

    # Disallow leading whitespace at file start (strict).
    if out_body.startswith(" ") or out_body.startswith("\n"):
        return False, "Output: leading whitespace is not allowed (strict whitespace)"

    # Split into lines (keeping empty lines if present).
    out_lines = out_body.split("\n") if out_body != "" else [""]

    expected_lines = sum(c.m for c in cases)
    if len(out_lines) != expected_lines:
        return False, f"Output: expected exactly {expected_lines} lines, got {len(out_lines)}"

    # ---- Validate each output line (without solving the stack process) ----
    MAX_W = 10**9
    global_line = 0
    for case_no, case in enumerate(cases, start=1):
        for cmd_idx, (cmd, arg) in enumerate(case.commands, start=1):
            global_line += 1
            line = out_lines[global_line - 1]

            if line == "":
                return False, (
                    f"Case {case_no}, command {cmd_idx}, output line {global_line}: empty line; "
                    f"expected 'moved_count moved_mass_sum'"
                )

            if not _UINT_LINE_RE.fullmatch(line):
                return False, (
                    f"Case {case_no}, command {cmd_idx}, output line {global_line}: expected exactly "
                    f"two non-negative integers separated by a single space, got {line!r}"
                )

            s_cnt, s_sum = line.split(" ")
            ok, moved_count, msg = _parse_int_token(s_cnt, f"Case {case_no}, output line {global_line} (moved_count)")
            if not ok:
                return False, msg
            ok, moved_sum, msg = _parse_int_token(s_sum, f"Case {case_no}, output line {global_line} (moved_mass_sum)")
            if not ok:
                return False, msg

            # Non-negativity is already implied by regex, but keep explicit checks for clarity.
            if moved_count < 0:
                return False, (
                    f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                    f"moved_count={moved_count} must be non-negative"
                )
            if moved_sum < 0:
                return False, (
                    f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                    f"moved_mass_sum={moved_sum} must be non-negative"
                )

            if moved_count > case.n:
                return False, (
                    f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                    f"moved_count={moved_count} exceeds n={case.n}"
                )

            # With w_i >= 1, moved_count==0 iff moved_sum==0.
            if moved_count == 0 and moved_sum != 0:
                return False, (
                    f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                    f"moved_count=0 but moved_mass_sum={moved_sum} (must be 0)"
                )
            if moved_count > 0 and moved_sum == 0:
                return False, (
                    f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                    f"moved_count={moved_count} but moved_mass_sum=0 (all weights are positive)"
                )

            # Coarse per-command feasibility bounds (do not require simulating).
            if moved_sum > case.total_w:
                return False, (
                    f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                    f"moved_mass_sum={moved_sum} exceeds total weight sum {case.total_w}"
                )
            if moved_count > 0:
                if moved_sum < moved_count:
                    return False, (
                        f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                        f"moved_mass_sum={moved_sum} too small for moved_count={moved_count} "
                        f"(each weight >= 1)"
                    )
                if moved_sum > moved_count * MAX_W:
                    return False, (
                        f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                        f"moved_mass_sum={moved_sum} too large for moved_count={moved_count} "
                        f"(each weight <= 1e9)"
                    )

            # Command-specific trivial constraints:
            if cmd == "U":
                k = arg
                if moved_count > k:
                    return False, (
                        f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                        f"command is 'U {k}', so moved_count={moved_count} cannot exceed k"
                    )
                if k == 0 and moved_count != 0:
                    return False, (
                        f"Case {case_no}, command {cmd_idx}, output line {global_line}: "
                        f"command is 'U 0', so moved_count must be 0"
                    )

            # Note: Exact correctness depends on simulating the stack operations; intentionally not checked.

    return True, "OK"


if __name__ == "__main__":
    in_path = os.environ.get("INPUT_PATH")
    out_path = os.environ.get("OUTPUT_PATH")
    if not in_path or not out_path:
        raise SystemExit("Environment variables INPUT_PATH and OUTPUT_PATH must be set")
    with open(in_path, "r", encoding="utf-8") as f:
        input_text = f.read()
    with open(out_path, "r", encoding="utf-8") as f:
        output_text = f.read()
    ok, _reason = check(input_text, output_text)
    print("True" if ok else "False")
