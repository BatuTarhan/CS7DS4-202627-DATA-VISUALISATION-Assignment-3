import json
import csv
import os
import urllib.request
from itertools import product

# download the tables
URL = "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{}/JSON-STAT/2.0/en"
for table in ["PEA18", "PEA03", "PEA24", "PEA23"]:
    path = "data/raw_" + table.lower() + ".json"
    if not os.path.exists(path):
        urllib.request.urlretrieve(URL.format(table), path)

YEARS = list(range(1987, 2027))
SEXES = ["Both", "Male", "Female"]
FLOWS = ["in", "out", "net"]
REGIONS = ["All", "EU14", "EU15-27", "UK", "USA", "Canada", "Australia", "Other"]
AGES = ["All", "0-14", "15-24", "25-44", "45-64", "65+"]
CITIZENSHIPS = ["All", "EU14", "EU15-27", "UK", "Irish", "Rest of world"]


def load_values(table):
    with open("data/raw_" + table + ".json") as f:
        return json.load(f)["value"]


def empty_block(categories):
    return {sex: {c: {flow: [None] * 40 for flow in FLOWS} for c in categories} for sex in SEXES}

# PEA18: year, sex, flow, country
country = empty_block(REGIONS)
for (y, sex, flow, region), v in zip(product(range(40), SEXES, FLOWS, REGIONS), load_values("pea18")):
    country[sex][region][flow][y] = v

# PEA03: year, age group, sex, flow
age = empty_block(AGES)
for (y, group, sex, flow), v in zip(product(range(40), AGES, SEXES, FLOWS), load_values("pea03")):
    age[sex][group][flow][y] = v

# PEA24 (immigrants, from 1996) and PEA23 (emigrants, from 2006): year, sex, citizenship
citizenship = empty_block(CITIZENSHIPS)
for table, flow, first in [("pea24", "in", 1996), ("pea23", "out", 2006)]:
    for (y, sex, group), v in zip(product(range(first - 1987, 40), SEXES, CITIZENSHIPS), load_values(table)):
        citizenship[sex][group][flow][y] = v

# manually recalc net value
for block in [country, age, citizenship]:
    for sex in SEXES:
        for d in block[sex].values():
            d["net"] = [None if i is None or o is None else round(i - o, 1) for i, o in zip(d["in"], d["out"])]

# add up check
for sex, flow, y in product(SEXES, ["in", "out"], range(40)):
    parts = [country[sex][r][flow][y] for r in REGIONS[1:]]
    total = country[sex]["All"][flow][y]
    if None not in parts and total is not None and abs(sum(parts) - total) > 0.35:
        print("Doesn't add up:", sex, flow, YEARS[y])

blocks = {"country": country, "age": age, "citizenship": citizenship}

with open("data/migration.json", "w") as f:
    json.dump({"country": country, "age": age, "cit": citizenship}, f)

with open("data/migration.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["breakdown", "category", "sex", "flow", "year", "thousands"])
    for name, block in blocks.items():
        for sex in SEXES:
            for c, d in block[sex].items():
                for flow in FLOWS:
                    for y in range(40):
                        writer.writerow([name, c, sex, flow, YEARS[y], d[flow][y]])

names = {"All": "All countries", "UK": "United Kingdom", "EU14": "EU14 (pre-2004 EU)",
         "EU15-27": "EU15-27 (joined 2004+)", "Other": "Rest of world", "USA": "United States"}
labels = {
    "country": ("Country", names),
    "age": ("Age group", {"All": "All ages", "65+": "65 and over"}),
    "citizenship": ("Citizenship", {"All": "All citizenships"}),
}

def blank(v):
    return "" if v is None else v

with open("data/migration_tableau.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Breakdown", "Category", "Sex", "Year", "Immigrants", "Emigrants", "Emigrants (below line)", "Net migration"])
    for name, block in blocks.items():
        label, rename = labels[name]
        for sex in SEXES:
            for c, d in block[sex].items():
                for y in range(40):
                    i, o = d["in"][y], d["out"][y]
                    if i is None and o is None:
                        continue
                    writer.writerow([label, rename.get(c, c), "Both sexes" if sex == "Both" else sex, YEARS[y],
                                     blank(i), blank(o), blank(None if o is None else -o), blank(d["net"][y])])

print("Done")