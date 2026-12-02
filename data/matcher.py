"""Address -> parcel matcher for the Orleans Parish 2026 LTC roll.

Method (parcel lookup, no geocoding service needed):
 1. Normalize the user's address the way the roll writes addresses:
    uppercase, drop punctuation/city/state/ZIP, roll's street-suffix codes
    (AVENUE->AV, BOULEVARD->BL, HIGHWAY->HW, PARKWAY->PW ...), "SAINT"->"ST",
    and unit words (APT/UNIT/#/STE) dropped so the unit number trails the street.
 2. Exact match on the normalized string against every address on the roll
    (multi-address records are split on " | ").
 3. If none: drop directionals (N/S/E/W/NORTH/...); the roll usually omits them,
    e.g. N and S Claiborne are both "CLAIBORNE AV".
 4. If none: same house number + closest street name (difflib ratio >= 0.85).
 5. If the input has no unit and the building has unit records, return them all.
Result: status in {exact, exact_no_directional, building_only, fuzzy, multiple, none}
 4b. If input has a unit the roll lacks, return the building record (building_only).
"""
import re, difflib, pandas as pd

SUFFIX = {"STREET":"ST","AVENUE":"AV","AVE":"AV","BOULEVARD":"BL","BLVD":"BL","DRIVE":"DR",
          "ROAD":"RD","PLACE":"PL","COURT":"CT","HIGHWAY":"HW","HWY":"HW","LANE":"LN",
          "PARKWAY":"PW","PKWY":"PW","CIRCLE":"CR","CIR":"CR","WAY":"WY","TERRACE":"TR",
          "TER":"TR","PLAZA":"PZ"}
DIRS = {"N","S","E","W","NORTH","SOUTH","EAST","WEST"}
UNIT_WORDS = {"APT","APARTMENT","UNIT","STE","SUITE","#","NO"}
CITY_TAIL = re.compile(r"\b(NEW ORLEANS|NOLA)\b.*$")

ALIASES = [(r"\bMARTIN LUTHER KING( JR)?\b", "MARTIN L KING"), (r"\bM ?L ?K( JR)?\b", "MARTIN L KING"),
           (r"\bO ?C HALEY\b", "ORETHA C HALEY"), (r"\bGENERAL\b", "GEN")]

def normalize(addr: str, keep_dirs=True) -> str:
    a = addr.upper().strip().replace(".", " ")
    a = re.sub(r"\s+", " ", a)
    for pat, rep in ALIASES: a = re.sub(pat, rep, a)
    a = CITY_TAIL.sub("", a)
    a = re.sub(r"\bLA\b\s*\d{5}(-\d{4})?\s*$", "", a)
    a = re.sub(r"\d{5}(-\d{4})?\s*$", "", a) if re.search(r"\s\d{5}$", a) and len(a.split())>3 else a
    a = a.replace("#", " # ")
    a = re.sub(r"[.,]", " ", a)
    toks = [t for t in a.split() if t]
    out = []
    for i, t in enumerate(toks):
        if t in UNIT_WORDS: continue
        if t == "SAINT": t = "ST"
        if t in SUFFIX: t = SUFFIX[t]
        if not keep_dirs and t in DIRS and 0 < i < len(toks)-1: continue
        out.append(t)
    return " ".join(out)

class Matcher:
    def __init__(self, df):
        rows = []
        for idx, s in df["Property Address(es)"].items():
            for part in str(s).split(" | "):
                rows.append((part.strip(), idx))
        self.addr = pd.DataFrame(rows, columns=["addr", "idx"])
        self.addr["norm"] = self.addr.addr.map(normalize)
        self.addr["nodir"] = self.addr.addr.map(lambda x: normalize(x, keep_dirs=False))
        self.addr["num"] = self.addr.norm.str.extract(r"^(\d+[A-Z]?)\b")[0]
        self.by_norm = self.addr.groupby("norm").idx.apply(list).to_dict()
        self.by_nodir = self.addr.groupby("nodir").idx.apply(list).to_dict()
        self.by_num = self.addr.dropna(subset=["num"]).groupby("num")

    def _prefix_units(self, key, table):
        # building-level input with unit records: '1000 ST CHARLES AV' -> '1000 ST CHARLES AV 201', ...
        hits = [v for k, v in table.items() if k.startswith(key + " ") and re.fullmatch(r"[0-9A-Z]{1,5}", k[len(key)+1:])]
        return sorted({i for v in hits for i in v})

    def match(self, user_addr):
        n = normalize(user_addr)
        if n in self.by_norm:
            ids = sorted(set(self.by_norm[n]))
            return ("exact" if len(ids) == 1 else "multiple", ids)
        nd = normalize(user_addr, keep_dirs=False)
        if nd in self.by_nodir:
            ids = sorted(set(self.by_nodir[nd]))
            return ("exact_no_directional" if len(ids) == 1 else "multiple", ids)
        units = self._prefix_units(nd, self.by_nodir)
        if units:
            return ("multiple" if len(units) > 1 else "exact_no_directional", units)
        bm = re.match(r"^(.*\b(?:ST|AV|DR|BL|RD|PL|CT|HW|LN|PW|CR|WY|TR|PZ))\s+[0-9A-Z]{1,5}$", nd)
        if bm and bm.group(1) in self.by_nodir:
            ids = sorted(set(self.by_nodir[bm.group(1)]))
            return ("building_only" if len(ids) == 1 else "multiple", ids)
        m = re.match(r"^(\d+[A-Z]?)\s+(.*)$", nd)
        if m and m.group(1) in self.by_num.groups:
            cand = self.by_num.get_group(m.group(1))
            streets = cand.nodir.str.replace(r"^\d+[A-Z]?\s+", "", regex=True)
            best = difflib.get_close_matches(m.group(2), streets.unique().tolist(), n=3, cutoff=0.85)
            if best:
                ids = sorted(set(cand[streets == best[0]].idx))
                return ("fuzzy" if len(ids) == 1 else "multiple", ids)
        return ("none", [])
