"""Read GOBNILP's files: the learned network from its console log, and the local scores from
a `.bnsl` score file.

Input:  a log saved with `gobnilp -f file.bnsl -s tools/gobnilp/gobnilp.set | tee <log>`,
        e.g. `results/baseline/2026-09-07-structures/gobnilp-std-run.log`.
Output: a dict {child: [parents]} for every variable.

Why the log and not `bi.mat`: this GOBNILP version ignores the `adjacencymatrix` setting in
`gobnilp.set`, so `bi.mat` is never written (decision log entry 6). After solving, GOBNILP
prints the solution, one line per family (a node and its parents):

    a1:-{a19,a27}                                       1 	(obj:-1410.601461)
    d11:-{}                                             1 	(obj:-1816.216798)

`a1:-{a19,a27}` means "a1 has parents a19 and a27" (`:-` is read "given"), `1` means this
family is chosen, and `obj` is its local BIC score. Further down the log repeats each arc on
its own line (`a1:-a19   1  (obj:0)`); those have no braces and are ignored.

`read_bnsl_scores` reads the score file GOBNILP was given (made by scoring2a plus
`scripts/add_bnsl_header.sh`), so that any family's scoring2a BIC can be looked up (BIC comparison).
"""

import re

# ^(\w+)      the child's name at the start of the line
# :-\{(...)\} the parents inside braces (may be empty)
# \s+1\s+\(obj:  "1" (family selected) followed by "(obj:" -- this skips the arc-only lines
FAMILY_LINE = re.compile(r"^(\w+):-\{([^}]*)\}\s+1\s+\(obj:")


def parse_parent_sets(log_text: str, varnames: list[str]) -> dict[str, list[str]]:
    """Return {child: [parents in the order GOBNILP prints them]} for every variable.

    Args:
        log_text: the whole GOBNILP console log.
        varnames: all variable names; every one must appear exactly in the log.

    Returns:
        A dict with one entry per name in `varnames`, in the order of `varnames`.

    Raises:
        ValueError: if the log has a family for an unknown variable, or misses one.

    Example:
        >>> parse_parent_sets("a3:-{a4}   1 \\t(obj:-1142.5)\\na4:-{}  1 (obj:-9)", ["a3", "a4"])
        {'a3': ['a4'], 'a4': []}
    """
    found: dict[str, list[str]] = {}
    for line in log_text.splitlines():
        match = FAMILY_LINE.match(line.strip())
        if match:
            child, parents_str = match.groups()
            found[child] = [p.strip() for p in parents_str.split(",") if p.strip()]

    unknown = sorted(set(found) - set(varnames))
    if unknown:
        raise ValueError(f"GOBNILP log has families for unknown variables: {unknown}")
    missing = [v for v in varnames if v not in found]
    if missing:
        raise ValueError(f"GOBNILP log has no family line for: {missing}")
    return {v: found[v] for v in varnames}


def read_bnsl_scores(bnsl_text: str, varnames: list[str]) -> dict[tuple[str, frozenset], float]:
    """Read every (child, parent set) -> local BIC from a `.bnsl` score file.

    File layout (scoring2a's `.scores` format plus our two header lines):

        a1 a2 ... d14          <- variable names (added by add_bnsl_header.sh)
        SCORES START           <- added by add_bnsl_header.sh
        44                     <- number of variables
        0 177                  <- variable index 0 (a1) has 177 candidate parent sets
        -1410.601461 2 18 26   <- score, number of parents, parent indices (0-based: a19, a27)
        ...

    Scores are printed with 6 decimals, so they agree with exact values to about 5e-7.
    Parent sets that scoring2a pruned are simply not in the file.

    Args:
        bnsl_text: the whole file.
        varnames: all variable names; must equal the names line of the file.

    Returns:
        {(child name, frozenset of parent names): score}. A frozenset is a set that can be
        used as a dictionary key; {a19, a27} and {a27, a19} are the same key.

    Raises:
        ValueError: if the names line differs from `varnames`.

    Example:
        >>> s = read_bnsl_scores(config.BNSL_FILE.read_text(), names)   # doctest: +SKIP
        >>> s[("a3", frozenset({"a4"}))]
        -1142.508309
    """
    lines = iter(bnsl_text.split("\n"))
    if next(lines).split() != varnames:
        raise ValueError("the names line of the .bnsl file differs from the expected names")
    tokens = " ".join(lines).split()  # everything after the names line, as one token stream
    pos = tokens.index("START") + 1  # skip "SCORES START"
    n_vars = int(tokens[pos])
    pos += 1
    scores: dict[tuple[str, frozenset], float] = {}
    for _ in range(n_vars):
        child, n_sets = varnames[int(tokens[pos])], int(tokens[pos + 1])
        pos += 2
        for _ in range(n_sets):
            score, k = float(tokens[pos]), int(tokens[pos + 1])
            parents = frozenset(varnames[int(i)] for i in tokens[pos + 2 : pos + 2 + k])
            scores[(child, parents)] = score
            pos += 2 + k
    return scores


def parse_objective(log_text: str) -> float:
    """Return the objective value GOBNILP reports: the total BIC of the network it found.

    GOBNILP (via SCIP) prints a line `objective value:   -64837.738627`. With gap 0 % this is
    the BIC of the optimal network = the sum of the `obj:` values of the chosen families.

    Raises:
        ValueError: if the log has no such line.

    Example:
        >>> parse_objective("objective value:                        -64837.738627")
        -64837.738627
    """
    match = re.search(r"^objective value:\s+(\S+)", log_text, flags=re.MULTILINE)
    if not match:
        raise ValueError("no 'objective value:' line in the GOBNILP log")
    return float(match.group(1))
