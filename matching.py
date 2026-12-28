from collections import defaultdict
import unicodedata
import pandas as pd


def normalize(value):
    text = unicodedata.normalize("NFKC", value).casefold()
    return "".join(c for c in text if not c.isspace() and c not in "-._")


def distance(a, b):
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(previous[j] + 1, row[-1] + 1, previous[j-1] + (x != y)))
        previous = row
    return previous[-1]


def compare(left, right, threshold=85):
    # Group before pairing so duplicate IDs cannot create many-to-many matches.
    groups = defaultdict(lambda: [[], []])
    for side, values in enumerate((left, right)):
        for number, value in enumerate(values, 1):
            groups[normalize(value)][side].append((number, value))
    pending = [[], []]
    rows = []

    def add(a, b, status, score=None):
        rows.append([a[0], a[1], b[0], b[1], status, score])

    blank = (None, "")
    for key, (a, b) in groups.items():
        if not key or max(len(a), len(b)) > 1:
            reason = "Duplicate key" if key else "Missing key"
            for item in a:
                add(item, blank, reason)
            for item in b:
                add(blank, item, reason)
        elif a and b:
            add(a[0], b[0], "Exact" if a[0][1] == b[0][1] else "Normalized", 100)
        else:
            pending[0 if a else 1].append((key, (a or b)[0]))

    if threshold and len(pending[0]) * len(pending[1]) > 25000:
        raise ValueError("Too many unmatched pairs. Disable suggestions or compare smaller batches.")
    for x, a in pending[0]:
        best, candidate = 0, blank
        if threshold and len(x) <= 50:
            for y, b in pending[1]:
                length = max(len(x), len(y))
                if length > 50:
                    continue
                if 100 * min(len(x), len(y)) < threshold * length:
                    continue
                # Multiply first so an exact 33/50 stays at the 66% cutoff.
                score = 100 * (length - distance(x, y)) / length
                if score > best:
                    best, candidate = score, b
        if threshold and best >= threshold:
            add(a, candidate, "Review suggestion", round(best, 2))
        else:
            add(a, blank, "Left only")
    # Suggestions are not accepted pairs. Keep every unresolved right row.
    for _, b in pending[1]:
        add(blank, b, "Right only")
    return pd.DataFrame(rows, columns=["Left row", "Left key", "Right row", "Right key", "Status", "Similarity %"])


def apply_reviews(report, decisions):
    result = report.copy()
    suggestions = report[report.Status == "Review suggestion"]
    claimed = set()
    for idx, row in suggestions.iterrows():
        decision = decisions.get(idx)
        if decision == "Accepted":
            if row["Right row"] in claimed:
                raise ValueError("This B row is already matched. Undo its earlier match first.")
            claimed.add(row["Right row"])
        if decision in ("Accepted", "Rejected"):
            result.at[idx, "Status"] = decision
    resolved = (result.Status == "Right only") & result["Right row"].isin(claimed)
    return result[~resolved].copy()
