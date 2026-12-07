"""Build a clean 5-minute blitz dataset from Chess.com PGN exports.

- Merges the PGN files given on the command line and removes duplicate games.
- Keeps only Live Chess games with TimeControl "300" (5+0 blitz).
- Drops bot games, correspondence games and abandoned games.
- Writes one row per game from the user's perspective.
- Opponent usernames are replaced with anonymous IDs (opp_001 ...).
"""
import csv
import re
import sys

USER = "chunkguy"  # default; override with --user
HEADER_RE = re.compile(r'^\[(\w+) "(.*)"\]$')


def parse_pgn(path):
    """Yield (headers_dict, movetext_string) for each game in a PGN file."""
    headers, moves, in_moves = {}, [], False
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            m = HEADER_RE.match(line)
            if m:
                if in_moves:  # a new game begins
                    yield headers, " ".join(moves)
                    headers, moves, in_moves = {}, [], False
                headers[m.group(1)] = m.group(2)
            elif line == "":
                if headers:
                    in_moves = True
            else:
                moves.append(line)
                in_moves = True
    if headers:
        yield headers, " ".join(moves)


def time_to_seconds(t):
    """'9:53:37 GMT+0000' -> seconds since midnight (handles 1-digit hours)."""
    h, m, sec = (int(x) for x in t.split(" ")[0].split(":"))
    return h * 3600 + m * 60 + sec


def expected_score(my_elo, opp_elo):
    """Elo expected score for the player with my_elo against opp_elo."""
    return 1 / (1 + 10 ** ((opp_elo - my_elo) / 400))


def count_plies(movetext):
    """Count half-moves, ignoring move numbers and the result token."""
    tokens = re.sub(r"\{[^}]*\}", "", movetext).split()
    plies = 0
    for tok in tokens:
        if tok in {"1-0", "0-1", "1/2-1/2", "*"}:
            continue
        if re.match(r"^\d+\.", tok):
            tok = re.sub(r"^\d+\.+", "", tok)
            if not tok:
                continue
        if tok:
            plies += 1
    return plies


def opening_key(movetext, n=4):
    """First n half-moves in SAN, e.g. 'e4 e5 d3 Nc6' (move numbers stripped)."""
    tokens = re.sub(r"\{[^}]*\}", "", movetext).split()
    plies = []
    for tok in tokens:
        if tok in {"1-0", "0-1", "1/2-1/2", "*"}:
            break
        tok = re.sub(r"^\d+\.+", "", tok)
        if tok:
            plies.append(tok)
        if len(plies) == n:
            break
    return " ".join(plies)


def main(paths, out_csv):
    seen, rows = set(), []
    for path in paths:
        for h, moves in parse_pgn(path):
            if h.get("Event") != "Live Chess":
                continue
            if h.get("TimeControl") != "300":
                continue
            term = h.get("Termination", "")
            if "abandoned" in term:
                continue
            key = (h.get("Date"), h.get("EndTime"), h.get("White"), h.get("Black"))
            if key in seen:
                continue
            seen.add(key)
            rows.append((h, moves))

    opp_ids = {}
    out = []
    for h, moves in rows:
        white, black = h["White"], h["Black"]
        if white == USER:
            my_color, opp = "white", black
            my_elo, opp_elo = int(h["WhiteElo"]), int(h["BlackElo"])
            result = h["Result"]
            score = {"1-0": 1.0, "0-1": 0.0}.get(result, 0.5)
        else:
            my_color, opp = "black", white
            my_elo, opp_elo = int(h["BlackElo"]), int(h["WhiteElo"])
            result = h["Result"]
            score = {"0-1": 1.0, "1-0": 0.0}.get(result, 0.5)
        if opp not in opp_ids:
            opp_ids[opp] = f"opp_{len(opp_ids) + 1:03d}"
        expected = expected_score(my_elo, opp_elo)
        out.append({
            "date": h["Date"].replace(".", "-"),
            "end_time_utc": h.get("EndTime", ""),
            "my_color": my_color,
            "opponent_id": opp_ids[opp],
            "my_elo": my_elo,
            "opp_elo": opp_elo,
            "elo_diff": opp_elo - my_elo,
            "expected_score": round(expected, 4),
            "score": score,
            "termination": h.get("Termination", "")
                .replace(opp, opp_ids[opp]).replace(USER, "me"),
            "plies": count_plies(moves),
            "opening_first4": opening_key(moves),
        })

    out.sort(key=lambda r: (r["date"], time_to_seconds(r["end_time_utc"])))
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        writer.writeheader()
        writer.writerows(out)
    print(f"games kept: {len(out)}")
    print(f"unique opponents: {len(opp_ids)}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Build a clean 5-minute blitz dataset from Chess.com PGN exports.")
    parser.add_argument("output_csv", help="path of the CSV file to write")
    parser.add_argument("pgn_files", nargs="+", help="one or more PGN export files")
    parser.add_argument("--user", default="chunkguy", help="your Chess.com username (default: chunkguy)")
    args = parser.parse_args()
    USER = args.user  # module-level value used by main()
    main(args.pgn_files, args.output_csv)
