#!/usr/bin/env python3
"""
01_fetch.py - Download every raw input and log where it came from.

Plain-language summary: this script downloads CDC's reported case counts
(from CDC's AtlasPlus data tool) and the Census Bureau's population counts,
saves them unchanged in data/raw/, and writes one line per file to
data/raw/PROVENANCE.txt (file name, size, fingerprint, source link, date).
You do not need to open this file; run it with `python code/01_fetch.py`.

Technical notes
---------------
AtlasPlus (https://gis.cdc.gov/grasp/nchhstpatlas/tables.html) is backed by a
JSON API used by its own Tables page:
  GET  https://gis.cdc.gov/api/AtlasPlus/getInitData/00   (variable dictionary)
  POST https://gis.cdc.gov/api/AtlasPlus/qtOutputData     {"VariableIDs": "id,id,..."}
The POST returns the cross-product of the supplied indicator, year, geography,
race, sex, age-group and transmission-category IDs. Each returned row is
  [indicator, year, geography, suppression, race, sex, age, transmission,
   rate, cases, population, ...]
The ID dictionary is saved as atlasplus_initdata.json so every ID is traceable.
How the endpoint was found: by recording the network requests the public
Tables page makes in a browser (documented in docs/DATA_NOTES.md).
"""
import json
import pathlib
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
PROV = RAW / "PROVENANCE.txt"
PROV_TOOL = ROOT / "tools" / "provenance.py"

API = "https://gis.cdc.gov/api/AtlasPlus"
UA = {"User-Agent": "us-sti-surveillance-panel/1.0 (research; maruflawal07@gmail.com)"}

# AtlasPlus IDs (from getInitData/00; see docs/CODEBOOK.md)
INDICATORS = {206: "chlamydia", 208: "ps_syphilis", 213: "early_non_ps_syphilis",
              290: "unknown_duration_late_syphilis", 214: "congenital_syphilis"}
YEARS = {y: 522 + (y - 2000) for y in range(2000, 2025)}   # 522 = 2000 ... 546 = 2024
SEX = {601: "both", 602: "male", 603: "female"}
AGE = {651: "all_ages", 654: "0-14", 657: "15-19", 660: "20-24", 661: "25-29",
       663: "30-34", 664: "35-39", 666: "40-44", 668: "45-54", 669: "55-64",
       672: "65+", 673: "unknown"}
RACE_ALL, TRANS_ALL = 551, 801
US_ID = 5000

CENSUS = {
    "census_2000_2010_intercensal_agesex.csv":
        "https://www2.census.gov/programs-surveys/popest/datasets/2000-2010/intercensal/state/st-est00int-agesex.csv",
    "census_2010_2020_intercensal_alldata6.csv":
        "https://www2.census.gov/programs-surveys/popest/datasets/2010-2020/intercensal/state/asrh/sc-est2020int-alldata6.csv",
    "census_2020_2025_v2025_alldata6.csv":
        "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/state/asrh/sc-est2025-alldata6.csv",
}


def log(path, url, note=""):
    cmd = [sys.executable, str(PROV_TOOL), str(path), url, "--log", str(PROV)]
    if note:
        cmd += ["--note", note]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def post(ids, tries=4):
    body = json.dumps({"VariableIDs": ",".join(map(str, ids))}).encode()
    for k in range(tries):
        try:
            req = urllib.request.Request(f"{API}/qtOutputData", data=body, method="POST",
                                         headers={**UA, "Content-Type": "application/json; charset=utf-8"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except Exception as e:  # transient network errors
            if k == tries - 1:
                raise
            time.sleep(5 * (k + 1))


def main():
    # 1. Variable dictionary
    init = RAW / "atlasplus_initdata.json"
    if not init.exists():
        init.write_bytes(get(f"{API}/getInitData/00"))
        log(init, f"{API}/getInitData/00", "AtlasPlus ID dictionary (indicators, years, geographies, strata)")
    d = json.loads(init.read_text())
    states = [v["id"] for v in d["varvals"] if v["vtid"] == 3 and v.get("geoLevel") == 1002]
    print(f"AtlasPlus state-level geographies: {len(states)}")

    # 2. Case counts: one request per indicator x year (all states + US, all sex x age strata)
    out_dir = RAW / "atlasplus"
    out_dir.mkdir(exist_ok=True)
    for ind, iname in INDICATORS.items():
        sexes = [601] if ind == 214 else list(SEX)        # congenital syphilis: totals only
        ages = [651] if ind == 214 else list(AGE)
        for yr, yid in YEARS.items():
            f = out_dir / f"atlasplus_{iname}_{yr}.json"
            if f.exists():
                continue
            ids = [ind, yid, US_ID, *states, RACE_ALL, *sexes, *ages, TRANS_ALL]
            f.write_bytes(post(ids))
            log(f, f"{API}/qtOutputData", f"POST VariableIDs indicator={ind} year={yr} geos=US+{len(states)} states sex={sexes} age={ages}")
            print("fetched", f.name)
            time.sleep(0.5)

    # 3. Census resident population by state, sex, single year of age
    for fname, url in CENSUS.items():
        f = RAW / fname
        if not f.exists():
            f.write_bytes(get(url))
            log(f, url, "Census Bureau Population Estimates Program, state by sex by single year of age")
            print("fetched", fname)
    print("done; provenance at", PROV)


if __name__ == "__main__":
    main()
