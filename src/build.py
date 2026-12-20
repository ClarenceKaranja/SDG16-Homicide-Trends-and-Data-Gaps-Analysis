"""Turn the raw World Bank files into the results tables and the dashboard data.

Run from anywhere:  python src/build.py
"""
import json

import pandas as pd

import worldbank as wb

MEASURES = {"all": "VC.IHR.PSRC.P5", "women": "VC.IHR.PSRC.FE.P5", "men": "VC.IHR.PSRC.MA.P5"}
RECENT = 2020              # a figure for this year or later counts as recent
SMALLEST = 1_000_000       # people; one or two deaths move the rate too much below this


def latest(rates, people):
    """The last year with a homicide rate for each country, or nothing."""
    table = rates.reindex(people.index)
    out = people.copy()
    out["last_year"] = table.apply(lambda row: row.last_valid_index(), axis=1)
    out["rate"] = [table.loc[c, y] if pd.notna(y) else None for c, y in out["last_year"].items()]
    return out


def coverage(table):
    """How many countries in each region have a recent figure."""
    out = table.groupby("region").agg(countries=("name", "size"), recent=("last_year", lambda y: int((y >= RECENT).sum())),
                                      never=("last_year", lambda y: int(y.isna().sum())))
    out["percent"] = (100 * out["recent"] / out["countries"]).round(1)
    return out


def ten_years(rates, people, population):
    """Change between a country's latest year (2020 or later) and exactly ten years before."""
    rows = []
    for code, name in people["name"].items():
        line = rates.loc[code].dropna() if code in rates.index else pd.Series(dtype=float)
        if population.get(code, 0) < SMALLEST:
            continue
        end = next((y for y in reversed(line.index) if y >= RECENT and y - 10 in line.index), None)
        if end:
            rows.append((code, name, end - 10, end, line[end - 10], line[end], line[end] - line[end - 10]))
    return pd.DataFrame(rows, columns=["code", "country", "from_year", "to_year", "before", "after", "change"])


def main():
    """Build everything."""
    data = {key: wb.load(code) for key, code in MEASURES.items()}
    people = wb.countries(MEASURES["all"])
    population = wb.load("SP.POP.TOTL")[2024]
    last = latest(data["all"], people)
    regions = coverage(last)
    moves = ten_years(data["all"], people, population)
    year = int(data["all"].loc["SSF"].last_valid_index())
    sexes = pd.DataFrame({key: table.loc[list(wb.REGIONS), year] for key, table in data.items()}).round(1)
    africa = regions.loc["SSF"]
    ranked = sexes.drop("WLD")["all"].sort_values(ascending=False)
    head = {
        "recent_from": RECENT, "region_year": year,
        "africa_countries": int(africa["countries"]), "africa_recent": int(africa["recent"]), "africa_missing": int(africa["countries"] - africa["recent"]), "africa_never": int(africa["never"]),
        "africa_rate": float(sexes.loc["SSF", "all"]), "africa_rank": int(list(ranked.index).index("SSF") + 1),
        "world_rate": float(sexes.loc["WLD", "all"]), "latin_rate": float(sexes.loc["LCN", "all"]),
        "world_men": float(sexes.loc["WLD", "men"]), "world_women": float(sexes.loc["WLD", "women"]),
        "africa_men": float(sexes.loc["SSF", "men"]), "africa_women": float(sexes.loc["SSF", "women"]),
        "countries": len(last), "recent": int((last["last_year"] >= RECENT).sum()),
        "kenya_year": int(last.loc["KEN", "last_year"]), "kenya_rate": round(float(last.loc["KEN", "rate"]), 1),
        "compared": len(moves), "fell": int((moves["change"].round(1) < 0).sum()), "rose": int((moves["change"].round(1) > 0).sum()),
    }

    series = wb.long_table(data, [*people.index, *wb.REGIONS], 2)
    wb.write_table("measures", series)
    wb.write_table("latest", last.round(2).rename_axis("code").reset_index())
    wb.write_table("coverage", regions.rename_axis("code").reset_index())
    wb.write_table("ten_year_change", moves.round(2))
    wb.write_table("men_and_women", sexes.rename_axis("code").reset_index())
    wb.write_json(wb.ROOT / "results" / "headline.json", head)
    nested = wb.nest(series)
    wb.write_dashboard({
        "goal": 16, "head": head, "smallest": SMALLEST,
        "regions": {c: {"name": n, "s": nested[c]} for c, n in wb.REGIONS.items()},
        "countries": {c: {"name": r["name"], "region": r["region"], "last": None if pd.isna(r["last_year"]) else int(r["last_year"]),
                          "s": nested.get(c, {})} for c, r in last.iterrows()},
        "coverage": {c: [int(r["countries"]), int(r["recent"]), int(r["never"])] for c, r in regions.iterrows()},
        "moves": {r["code"]: [int(r["from_year"]), int(r["to_year"]), round(r["before"], 1), round(r["after"], 1)] for _, r in moves.iterrows()},
        "sexes": {c: [r["men"], r["women"]] for c, r in sexes.iterrows()},
    })
    print(json.dumps(head, indent=2))
    print(regions, sexes, sep="\n")
    return last, moves


if __name__ == "__main__":
    main()
