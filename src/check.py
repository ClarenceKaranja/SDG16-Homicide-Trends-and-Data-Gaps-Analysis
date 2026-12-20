"""Check the published figures against the raw files, without using build.py.

Run:  python src/check.py
"""
import sys

from checklib import expect, finish, headline, opening, read, text

CODES = {"all": "VC.IHR.PSRC.P5", "women": "VC.IHR.PSRC.FE.P5", "men": "VC.IHR.PSRC.MA.P5"}


def main():
    """Run every check."""
    head, data = opening()
    raw = {key: read(code) for key, code in CODES.items()}
    people, rates, places = read("SP.POP.TOTL"), raw["all"], data["countries"]
    expect(not set(places) & {"WLD", "SSF", "EUU", "HIC", "AFE"}, "no regional totals are counted as countries")

    wrong = points = 0
    for code, place in [*places.items(), *data["regions"].items()]:
        for key, source in raw.items():
            shown = place["s"].get(key, [])
            points += len(shown)
            wrong += len(shown) != len(source.get(code, {})) or any(abs(source[code][int(y)] - v) > 0.0051 for y, v in shown)
    expect(not wrong and points > 5000, f"all {points} dashboard points match the raw files")

    last = {c: max(rates[c]) if rates.get(c) else None for c in places}
    expect(all(places[c]["last"] == y for c, y in last.items()), "latest year matches for every country")
    for region, shown in data["coverage"].items():
        mine = [last[c] for c in places if places[c]["region"] == region]
        expect(shown == [len(mine), sum(bool(y) and y >= 2020 for y in mine), sum(y is None for y in mine)], f"coverage for {data['regions'][region]['name']}: {shown}")
    earliest = min(min(rates[c]) for c in places if rates.get(c))
    expect(earliest == 1990, "the series starts in 1990, as the page says")

    moves = {}
    for code in places:
        line = rates.get(code, {})
        ends = [y for y in line if y >= 2020 and y - 10 in line]
        if ends and people[code].get(2024, 0) >= data["smallest"]:
            moves[code] = (max(ends) - 10, max(ends), line[max(ends) - 10], line[max(ends)])
    same = set(moves) == set(data["moves"]) and all(abs(a - b) < 0.051 for c in moves for a, b in zip(moves[c], data["moves"][c]))
    expect(same, f"ten-year changes match for {len(moves)} countries")

    africa = [last[c] for c in places if places[c]["region"] == "SSF"]
    recent = sum(bool(y) and y >= 2020 for y in africa)
    year = max(rates["SSF"])
    order = sorted((r for r in data["regions"] if r != "WLD"), key=lambda r: -rates[r][year])
    change = [round(m[3] - m[2], 1) for m in moves.values()]
    headline(head, {
        "recent_from": 2020, "region_year": year, "africa_countries": len(africa), "africa_recent": recent, "africa_missing": len(africa) - recent,
        "africa_never": africa.count(None), "africa_rate": rates["SSF"][year], "africa_rank": order.index("SSF") + 1,
        "world_rate": rates["WLD"][year], "latin_rate": rates["LCN"][year], "world_men": raw["men"]["WLD"][year], "world_women": raw["women"]["WLD"][year],
        "africa_men": raw["men"]["SSF"][year], "africa_women": raw["women"]["SSF"][year],
        "countries": len(places), "recent": sum(bool(y) and y >= 2020 for y in last.values()), "kenya_year": last["KEN"], "kenya_rate": rates["KEN"][last["KEN"]],
        "compared": len(moves), "fell": sum(c < 0 for c in change), "rose": sum(c > 0 for c in change),
    }, {})
    expect(head["africa_rank"] == 2, "Sub-Saharan Africa has the second highest regional rate")

    claim = (f"Sub-Saharan Africa has the second highest homicide rate of any region, yet {head['africa_missing']} of its "
             f"{head['africa_countries']} countries have no figure for 2020 or later.")
    for path in ("dashboard/index.html", "README.md"):
        expect(claim in text(path), f"{path} states the computed finding")
        expect(f"Of {head['compared']} countries that can be compared, the rate fell in {head['fell']} and rose in {head['rose']}." in text(path), f"{path} states the computed changes")
        expect(f"{head['world_men']} of every 100,000 men were killed and {head['world_women']} of every 100,000 women" in text(path), f"{path} states the computed rates by sex")
    return finish()


if __name__ == "__main__":
    sys.exit(main())
