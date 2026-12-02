"""EDA of Orleans Parish TY2026 LTC certified assessment roll.
Run: python3 -I /home/claude/data/eda/eda.py
Reads /home/claude/data/roll.csv (read-only); writes PNGs + findings.json to /home/claude/data/eda/.
"""
import json, re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter

SRC = "/home/claude/data/roll.csv"
OUT = "/home/claude/data/eda"
df = pd.read_csv(SRC, low_memory=False)
SEP = " | "  # multi-value separator in (s) columns

# ---------------- style (reference palette, light) ----------------
SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
BLUE, ORANGE = "#2a78d6", "#eb6834"
plt.rcParams.update({
    "figure.figsize": (12, 7), "figure.dpi": 100, "savefig.dpi": 100,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "font.size": 12, "axes.titlesize": 16, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.labelsize": 12, "axes.labelcolor": INK2, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRID,
    "text.parse_math": False, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
})
dollars = FuncFormatter(lambda v, _: f"${v/1e6:.0f}M" if v >= 1e6 else (f"${v/1e3:.0f}K" if v >= 1e3 else f"${v:.0f}"))

def subtitle(ax, text):
    ax.text(0, 1.02, text, transform=ax.transAxes, color=INK2, fontsize=11, va="bottom")

def footer(fig, text):
    fig.text(0.01, 0.01, text, color=INK2, fontsize=9, ha="left", va="bottom")

findings = []
profile = {}

# ---------------- 1. profile ----------------
profile["rows"], profile["cols"] = map(int, df.shape)
profile["dup_tax_bill"] = int(df["Tax Bill #"].duplicated().sum())
key = ["Total Market Value", "Total Assessed Value", "Taxable Assessed Value", "Homestead Exemption",
       "Occupancy Type(s)", "Building Use(s)", "Ward(s)", "Municipal District", "Owner Mailing Address 3",
       "Property Address(es)", "Transfer Date(s)", "Purchase Price(s)", "Restoration Tax Exemption Indicator(s)"]
profile["nulls"] = {c: int(df[c].isna().sum()) for c in key}
profile["multi_parcel_records"] = int((df["Parcel Record Count"] > 1).sum())
profile["zero_total_market_value"] = int((df["Total Market Value"] == 0).sum())
profile["zero_total_assessed_value"] = int((df["Total Assessed Value"] == 0).sum())
profile["zero_taxable_assessed_value"] = int((df["Taxable Assessed Value"] == 0).sum())
profile["living_sqft_eq_1"] = int((df["Living Square Feet"] == 1).sum())
profile["bedroom_count_all_zero"] = bool((df["Bedroom Count"] == 0).all())
profile["total_structure_sqft_all_zero"] = bool((df["Total Structure Square Feet"] == 0).all())
profile["other_market_value_all_zero"] = bool((df["Other Market Value"] == 0).all())
profile["non_taxable_assessed_all_zero"] = bool((df["Non-taxable Assessed Value"] == 0).all())
profile["verified_sale_indicator_values"] = df["Verified Sale Indicator(s)"].value_counts().to_dict()
profile["assessment_date_values"] = df["Assessment Date(s)"].value_counts().to_dict()
profile["year_built_1994_count"] = int((df["Year(s) Built"].astype(str) == "1994").sum())
profile["year_built_top"] = df["Year(s) Built"].astype(str).value_counts().head(5).to_dict()
td_all = pd.to_datetime(df["Transfer Date(s)"], format="%m/%d/%Y", errors="coerce")
profile["transfer_date_unparseable_or_multi"] = int(td_all.isna().sum())
profile["transfer_date_future_gt_2026"] = int((td_all.dt.year > 2026).sum())
profile["wards_present"] = sorted(df["Ward(s)"].astype(str).unique().tolist())
profile["ward_by_district"] = {str(k): sorted(v.unique().tolist()) for k, v in df.groupby("Municipal District")["Ward(s)"]}
calc_tax = (df["Total Assessed Value"] - df["Homestead Exemption Amount"] - df["Other Exemption Amount"]
            - df["Veteran Exemption Amount"] - df["First Responder Exemption Amount"])
profile["taxable_identity_mismatches"] = int((calc_tax != df["Taxable Assessed Value"]).sum())
profile["occupancy_counts"] = df["Occupancy Type(s)"].value_counts().to_dict()
profile["status_counts"] = df["Assessment Status(es)"].value_counts().to_dict()
profile["max_total_market_value"] = df.nlargest(3, "Total Market Value")[["Property Address(es)", "Owner(s)", "Occupancy Type(s)", "Total Market Value"]].to_dict("records")

# assessed/market ratio check (validation numbers, reported in profile, no chart)
res_all = df[(df["Occupancy Type(s)"] == "RESIDENTIAL") & (df["Building Use(s)"] == "R")]
com_all = df[(df["Occupancy Type(s)"] == "COMMERCIAL") & (df["Building Use(s)"] == "C")]
def within(av, mv, rate): return ((av - mv * rate).abs() <= 1)
rc = {}
rc["res_n"] = len(res_all)
rc["res_total_exact_10pct"] = float(within(res_all["Total Assessed Value"], res_all["Total Market Value"], .10).mean())
nofrz = res_all[res_all["Freeze Code(s)"] == "0"]; frz = res_all[res_all["Freeze Code(s)"] != "0"]
rc["res_nofreeze_n"] = len(nofrz)
rc["res_nofreeze_exact_10pct"] = float(within(nofrz["Total Assessed Value"], nofrz["Total Market Value"], .10).mean())
rc["res_freeze_n"] = len(frz)
rc["res_freeze_exact_10pct"] = float(within(frz["Total Assessed Value"], frz["Total Market Value"], .10).mean())
rc["res_freeze_below_10pct"] = float((frz["Total Assessed Value"] < frz["Total Market Value"] * .10 - 1).mean())
rc["com_n"] = len(com_all)
rc["com_land_exact_10pct"] = float(within(com_all["Land Assessed Value"], com_all["Land Market Value"], .10).mean())
rc["com_impr_exact_15pct"] = float(within(com_all["Improvement Assessed Value"], com_all["Improvement Market Value"], .15).mean())
ci = (com_all["Improvement Assessed Value"] / com_all["Improvement Market Value"].where(com_all["Improvement Market Value"] > 0)).round(3)
rc["com_impr_ratio_top"] = {str(k): int(v) for k, v in ci.value_counts().head(4).items()}
profile["ratio_check"] = rc

# ---------------- shared residential filter ----------------
# Residential = Occupancy Type(s) exactly 'RESIDENTIAL' AND Building Use(s) exactly 'R' (single-valued,
# excludes 226 mixed 'RESIDENTIAL | VACANT LAND' records, vacant land, commercial, exempt).
RES = (df["Occupancy Type(s)"] == "RESIDENTIAL") & (df["Building Use(s)"] == "R")

# ---------------- Chart A: market value distribution ----------------
a = df.loc[RES & (df["Total Market Value"] > 0), "Total Market Value"]
med = float(a.median()); q25, q75 = map(float, a.quantile([.25, .75])); q90 = float(a.quantile(.9))
fig, ax = plt.subplots()
bins = np.logspace(np.log10(10_000), np.log10(5_000_000), 70)
ax.hist(a.clip(10_000, 5_000_000), bins=bins, color=BLUE, edgecolor=SURF, linewidth=1)
ax.set_xscale("log"); ax.xaxis.set_major_formatter(dollars)
ax.set_xticks([10_000, 25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000, 2_500_000, 5_000_000])
ax.axvline(med, color=INK, lw=2, ls="--")
ax.text(med * 1.04, ax.get_ylim()[1] * 0.95, f"Median ${med:,.0f}", va="top", fontsize=12, color=INK)
ax.set_title("Residential market values, Orleans Parish, tax year 2026", pad=28)
subtitle(ax, f"{len(a):,} residential parcels; the middle half fall between ${q25:,.0f} and ${q75:,.0f}. Values below $10K or above $5M are piled into the end bins.")
ax.set_xlabel("Total market value (USD, log scale)"); ax.set_ylabel("Parcels"); ax.grid(axis="x", visible=False)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
footer(fig, "Source: Louisiana Tax Commission certified roll, Orleans Parish TY2026. Residential = Occupancy Type 'RESIDENTIAL' and Building Use 'R'.")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(f"{OUT}/a_residential_market_value.png"); plt.close(fig)
med_by_d = df.loc[RES & (df["Total Market Value"] > 0)].groupby("Municipal District")["Total Market Value"].median()
findings.append(dict(
    chart_file="a_residential_market_value.png",
    title="Residential market values, Orleans Parish, tax year 2026",
    paragraph=(f"Across {len(a):,} residential parcels, the median total market value is ${med:,.0f}; "
               f"the middle half runs from ${q25:,.0f} to ${q75:,.0f}, and 10% exceed ${q90:,.0f}. "
               f"At 10% assessment, the median home carries about ${med*0.10:,.0f} of assessed value before exemptions, so a full $7,500 homestead exemption removes roughly {7500/(med*0.10):.0%} of it. "
               f"Medians differ by municipal district, from ${med_by_d.min():,.0f} (district {int(med_by_d.idxmin())}) to ${med_by_d.max():,.0f} (district {int(med_by_d.idxmax())})."),
    key_numbers={"n_parcels": int(len(a)), "median": med, "p25": q25, "p75": q75, "p90": q90,
                 "mean": float(a.mean()), "n_below_10k": int((a < 10_000).sum()), "n_above_5m": int((a > 5_000_000).sum()),
                 "median_by_municipal_district": {str(k): float(v) for k, v in med_by_d.items()}},
    method=("df[(df['Occupancy Type(s)']=='RESIDENTIAL') & (df['Building Use(s)']=='R') & (df['Total Market Value']>0)]['Total Market Value']; "
            "median/quantile(.25,.75,.9); histogram on 70 log-spaced bins $10K-$5M with values clipped to that range; "
            "median by groupby('Municipal District'). No residential record has Total Market Value==0 (the >0 filter drops nothing); 72 are below $10K."),
))

# ---------------- Chart B: homestead take-up ----------------
def addr_key(s):
    """Leading house number + first street-name token, e.g. '2318 EADS ST' -> '2318 EADS'."""
    if not isinstance(s, str): return None
    m = re.match(r"\s*(\d+)\s+([A-Z0-9]+)", s.upper())
    return f"{m.group(1)} {m.group(2)}" if m else None
r = df.loc[RES].copy()
pk = r["Property Address(es)"].map(addr_key)
mk1 = r["Owner Mailing Address 1"].map(addr_key); mk2 = r["Owner Mailing Address 2"].map(addr_key)
in_nola = r["Owner Mailing Address 3"].fillna("").str.upper().str.contains("NEW ORLEANS")
r["owner_occ_like"] = pk.notna() & ((pk == mk1) | (pk == mk2)) & in_nola
r["hs"] = r["Homestead Exemption"] == "Yes"
g = r.groupby("Municipal District").agg(all_n=("hs", "size"), all_hs=("hs", "mean"))
g2 = r[r.owner_occ_like].groupby("Municipal District").agg(oo_n=("hs", "size"), oo_hs=("hs", "mean"))
g = g.join(g2)
tot_all = float(r.hs.mean()); tot_oo = float(r.loc[r.owner_occ_like, "hs"].mean())
n_oo = int(r.owner_occ_like.sum()); oo_no_hs = int((r.owner_occ_like & ~r.hs).sum())
hs_not_oo = int((~r.owner_occ_like & r.hs).sum())
fig, ax = plt.subplots()
x = np.arange(len(g)); w = 0.38
b1 = ax.bar(x - w/2 - 0.01, g.all_hs, w, color=BLUE, label="All residential parcels")
b2 = ax.bar(x + w/2 + 0.01, g.oo_hs, w, color=ORANGE, label="Owner mailing address = property address")
for bars in (b1, b2):
    for bb in bars:
        ax.text(bb.get_x() + bb.get_width()/2, bb.get_height() + 0.012, f"{bb.get_height():.0%}", ha="center", fontsize=10, color=INK2)
ax.set_xticks(x, [f"District {d}\n({n:,} parcels)" for d, n in zip(g.index, g.all_n)])
ax.yaxis.set_major_formatter(PercentFormatter(1)); ax.set_ylim(0, 1.05); ax.grid(axis="x", visible=False)
ax.set_ylabel("Share with homestead exemption"); ax.set_xlabel("Orleans municipal (assessment) district")
ax.set_title("Homestead exemption take-up by municipal district", pad=28)
subtitle(ax, f"Citywide: {tot_all:.0%} of residential parcels have a homestead; {tot_oo:.0%} of those that look owner-occupied do ({oo_no_hs:,} look owner-occupied but have none).")
ax.legend(loc="upper right", frameon=False, ncols=2, bbox_to_anchor=(1, 1.0))
footer(fig, "Owner-occupied proxy: house number + first street word of property address matches owner mailing line 1 or 2, and mailing city is New Orleans. A heuristic, not an occupancy record.")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(f"{OUT}/b_homestead_takeup.png"); plt.close(fig)
findings.append(dict(
    chart_file="b_homestead_takeup.png",
    title="Homestead exemption take-up by municipal district",
    paragraph=(f"{tot_all:.1%} of the {len(r):,} residential parcels carry a homestead exemption. Among the {n_oo:,} parcels whose owner mailing address matches the property address (a proxy for owner-occupancy), "
               f"take-up is {tot_oo:.1%}, leaving {oo_no_hs:,} owner-occupied-looking homes with no homestead, the group most likely to be missing a benefit worth up to $7,500 of assessed value. "
               f"Take-up among the owner-occupied-looking group ranges from {g.oo_hs.min():.0%} (district {int(g.oo_hs.idxmin())}) to {g.oo_hs.max():.0%} (district {int(g.oo_hs.idxmax())}). "
               f"Another {hs_not_oo:,} homesteaded parcels fail the address match (PO boxes, c/o addresses, spelling differences), so the proxy is conservative."),
    key_numbers={"n_residential": int(len(r)), "share_hs_all_residential": tot_all, "n_owner_occ_like": n_oo,
                 "share_hs_owner_occ_like": tot_oo, "owner_occ_like_without_hs": oo_no_hs, "hs_but_not_owner_occ_like": hs_not_oo,
                 "by_district": {str(k): {"all_n": int(v.all_n), "all_hs": float(v.all_hs), "oo_n": int(v.oo_n), "oo_hs": float(v.oo_hs)} for k, v in g.iterrows()}},
    method=("Residential filter as chart A (no market value filter). Homestead = df['Homestead Exemption']=='Yes' (equivalent to Homestead Exemption Amount>0; checked 1:1). "
            "addr_key = regex r'\\s*(\\d+)\\s+([A-Z0-9]+)' on upper-cased address -> 'number firstword'. owner_occ_like = addr_key(Property Address(es)) not null and equals addr_key(Owner Mailing Address 1) or addr_key(Owner Mailing Address 2), "
            "and Owner Mailing Address 3 contains 'NEW ORLEANS'. Grouped by 'Municipal District'. Ward(s) not used because ward codes look non-standard (see data quality)."),
))

# ---------------- Chart C: exemptions breakdown ----------------
EX = df["Assessment Status(es)"] == "EX"
frz_mask = df["Freeze Code(s)"] != "0"
# Freeze benefit is not a column: estimate as (10% x market) - assessed for frozen RESIDENTIAL parcels, floored at 0.
frz_res = df[RES & frz_mask]
frz_gap = (frz_res["Total Market Value"] * 0.10 - frz_res["Total Assessed Value"]).clip(lower=0)
rows = [
    ("Homestead", int((df["Homestead Exemption Amount"] > 0).sum()), float(df["Homestead Exemption Amount"].sum())),
    ("Veteran", int((df["Veteran Exemption Amount"] > 0).sum()), float(df["Veteran Exemption Amount"].sum())),
    ("First responder", int((df["First Responder Exemption Amount"] > 0).sum()), float(df["First Responder Exemption Amount"].sum())),
    ("Assessment freeze*", int(frz_mask.sum()), float(frz_gap.sum())),
    ("Fully exempt (EX status)", int(EX.sum()), float(df.loc[EX, "Other Exemption Amount"].sum())),
]
cdf = pd.DataFrame(rows, columns=["kind", "parcels", "av"])
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 7), sharey=True, gridspec_kw={"wspace": 0.08})
y = np.arange(len(cdf))[::-1]
ax1.barh(y, cdf.parcels, color=BLUE, height=0.6)
ax2.barh(y, cdf.av, color=BLUE, height=0.6)
ax1.set_yticks(y, cdf.kind)
for yy, v in zip(y, cdf.parcels): ax1.text(v + cdf.parcels.max()*0.01, yy, f"{v:,}", va="center", fontsize=11)
for yy, v in zip(y, cdf.av): ax2.text(v + cdf.av.max()*0.01, yy, f"${v/1e6:,.1f}M", va="center", fontsize=11)
ax1.set_xlim(0, cdf.parcels.max()*1.18); ax2.set_xlim(0, cdf.av.max()*1.22)
ax1.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v/1e3:.0f}K"))
ax2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e9:.1f}B"))
ax1.set_xlabel("Parcels receiving it"); ax2.set_xlabel("Assessed value removed from the tax base (USD)")
for axx in (ax1, ax2): axx.grid(axis="y", visible=False); axx.tick_params(axis="y", length=0)
fig.suptitle("Who gets exemptions, and how much assessed value they remove", x=0.01, ha="left", fontsize=16, fontweight="bold")
fig.text(0.01, 0.905, f"All {len(df):,} roll records, tax year 2026. Total assessed value ${df['Total Assessed Value'].sum()/1e9:.2f}B; taxable ${df['Taxable Assessed Value'].sum()/1e9:.2f}B.", color=INK2, fontsize=11)
footer(fig, "*Freeze is not an exemption column: estimated as 10% of market value minus assessed value for frozen residential parcels (Freeze Code != 0).\nEX = government, religious, nonprofit and similar owners; the whole assessed value is exempt. Source: LTC certified roll, Orleans Parish TY2026.")
fig.subplots_adjust(left=0.17, right=0.97, top=0.86, bottom=0.14); fig.savefig(f"{OUT}/c_exemptions_breakdown.png"); plt.close(fig)
other_codes = df[EX].groupby("Value Other Exemption Code(s)").agg(parcels=("Other Exemption Amount", "size"), av=("Other Exemption Amount", "sum"))
other_top_owner = df[EX].groupby("Value Other Exemption Code(s)")["Owner(s)"].agg(lambda s: s.value_counts().head(3).index.tolist())
hs = df[df["Homestead Exemption Amount"] > 0]
canal = df["Tax Bill #"].isin(["39W955001", "39W955196"])  # two Industrial Canal EX parcels, $3.74B / $3.47B market (suspicious near-duplicate values)
ex_av_ex_canal = float(df.loc[EX & ~canal, "Other Exemption Amount"].sum())
ex_share_ex_canal = ex_av_ex_canal / float(df.loc[~canal, "Total Assessed Value"].sum())
findings.append(dict(
    chart_file="c_exemptions_breakdown.png",
    title="Who gets exemptions, and how much assessed value they remove",
    paragraph=(f"{rows[0][1]:,} parcels receive a homestead exemption, removing ${rows[0][2]/1e6:,.1f}M of assessed value; {int((hs['Homestead Exemption Amount']==7500).sum()):,} get the full $7,500 and the rest get a partial amount (shared ownership percentage or assessed value under $7,500). "
               f"Veteran ({rows[1][1]:,} parcels, ${rows[1][2]/1e6:,.1f}M) and first-responder ({rows[2][1]:,} parcels, ${rows[2][2]/1e6:,.2f}M) exemptions are small citywide. "
               f"{rows[3][1]:,} parcels have an assessment freeze, which keeps an estimated ${rows[3][2]/1e6:,.1f}M of assessed value off residential bills. "
               f"The largest item is the {rows[4][1]:,} fully exempt (EX) parcels, ${rows[4][2]/1e9:,.2f}B of assessed value, {rows[4][2]/df['Total Assessed Value'].sum():.0%} of the parish's total assessed value; "
               f"two Industrial Canal parcels alone account for ${df.loc[canal,'Total Assessed Value'].sum()/1e6:,.0f}M of that, and without them EX is ${ex_av_ex_canal/1e9:,.2f}B ({ex_share_ex_canal:.0%})."),
    key_numbers={**{f"{k}_parcels": p for k, p, _ in rows}, **{f"{k}_assessed_value_removed": v for k, _, v in rows},
                 "homestead_full_7500": int((hs["Homestead Exemption Amount"] == 7500).sum()),
                 "homestead_partial": int((hs["Homestead Exemption Amount"] < 7500).sum()),
                 "veteran_by_type_code": {str(k): {"parcels": int(v.size), "av": float(v.sum())} for k, v in df[df["Veteran Exemption Amount"] > 0].groupby("Veteran Exemption Type Code(s)")["Veteran Exemption Amount"]},
                 "freeze_code_counts": df["Freeze Code(s)"].value_counts().to_dict(),
                 "freeze_with_homestead_share": float((df.loc[frz_mask, "Homestead Exemption"] == "Yes").mean()),
                 "ex_by_other_exemption_code": {str(k): {"parcels": int(v.parcels), "av": float(v.av), "top_owners": other_top_owner[k]} for k, v in other_codes.iterrows()},
                 "total_assessed_value": float(df["Total Assessed Value"].sum()),
                 "ex_share_of_total_av": rows[4][2] / float(df["Total Assessed Value"].sum()),
                 "industrial_canal_2_parcels_av": float(df.loc[canal, "Total Assessed Value"].sum()),
                 "ex_av_excluding_canal": ex_av_ex_canal, "ex_share_excluding_canal": ex_share_ex_canal, "total_taxable_assessed_value": float(df["Taxable Assessed Value"].sum())},
    method=("Homestead/Veteran/First responder: count of rows with the '... Exemption Amount' column > 0 and its sum, all records. "
            "EX: df['Assessment Status(es)']=='EX'; Other Exemption Amount sum (Other Exemption Amount is >0 only on EX rows and equals their Total Assessed Value). "
            "Freeze parcels: df['Freeze Code(s)']!='0' (all records; includes multi-value '0 | 1'). Freeze value = sum over RES & freeze of clip(Total Market Value*0.10 - Total Assessed Value, lower=0): an ESTIMATE, the roll has no freeze-amount column. "
            "Freeze codes 1-4 and Value Other Exemption Codes 1/2/4/5/6 are not documented in the file; code meanings are inferred from top owners only (4 = City/HANO/government, 5 = churches, 1 and 6 = industrial development board / PILOT-style)."),
))

# ---------------- Chart E: sale price vs. market value ----------------
td = pd.to_datetime(df["Transfer Date(s)"], format="%m/%d/%Y", errors="coerce")
pp = pd.to_numeric(df["Purchase Price(s)"], errors="coerce")
S = (RES & (df["Parcel Record Count"] == 1) & df["Instrument Type(s)"].isin(["SALE", "SALW"])
     & td.dt.year.between(2023, 2025) & (pp >= 25_000) & (df["Total Market Value"] > 0))
s = df.loc[S].copy(); s["price"] = pp[S]; s["ratio"] = s["Total Market Value"] / s["price"]
# trim gross outliers (IAAO-style) for summary stats: keep 0.3 <= ratio <= 3
st = s[(s.ratio >= 0.3) & (s.ratio <= 3)]
med_r = float(st.ratio.median())
cod = float((st.ratio - med_r).abs().mean() / med_r * 100)
prd = float(st.ratio.mean() / (st["Total Market Value"].sum() / st.price.sum()))
w10 = float(((st.ratio >= 0.9) & (st.ratio <= 1.1)).mean())
below = float((st.ratio < 0.9).mean()); above = float((st.ratio > 1.1).mean())
rr3 = st.ratio.round(3)
n092 = int((rr3 == 0.92).sum())
clusters = {f"{k:.3f}": int(v) for k, v in rr3.value_counts().head(6).items()}
by_year = st.groupby(td[S].dt.year)["ratio"].agg(["size", "median"])
fig, ax = plt.subplots()
ax.axvspan(0.9, 1.1, color="#cde2fb", zorder=0)
ax.hist(st.ratio.clip(0.3, 2.0), bins=np.arange(0.3, 2.0001, 0.025), color=BLUE, edgecolor=SURF, linewidth=1, zorder=2)
ax.axvline(med_r, color=INK, lw=2, ls="--", zorder=3)
top = ax.get_ylim()[1]
ax.text(med_r + 0.02, top*0.95, f"Median {med_r:.2f}", va="top", fontsize=12)
ax.text(1.12, top*0.70, f"Shaded band: within ±10%\nof sale price ({w10:.0%} of sales)", ha="left", va="top", fontsize=11, color=INK2)
ax.annotate(f"{n092:,} sales ({n092/len(st):.0%}) at exactly 0.92", xy=(0.92, top*0.90), xytext=(0.45, top*0.80),
            fontsize=11, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=1))
ax.set_xlim(0.28, 2.05)
ax.set_xlabel("Assessor market value ÷ sale price (1.0 = assessed at exactly the sale price)")
ax.set_ylabel("Sales"); ax.grid(axis="x", visible=False)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}"))
ax.set_title("Do assessments track sale prices? Residential sales 2023–2025", pad=28)
subtitle(ax, f"{len(st):,} arm's-length-looking sales. {below:.0%} assessed more than 10% below price, {above:.0%} more than 10% above. COD {cod:.1f}, PRD {prd:.2f}.")
footer(fig, "Sales: Instrument Type SALE/SALW, single parcel, price >= $25K, ratio 0.3-3.0. The roll's Verified Sale Indicator is 'N' for every record, so these are unverified. Ratios > 2.0 piled into the last bin.")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(f"{OUT}/e_sales_ratio.png"); plt.close(fig)
findings.append(dict(
    chart_file="e_sales_ratio.png",
    title="Do assessments track sale prices? Residential sales 2023-2025",
    paragraph=(f"For {len(st):,} residential sales recorded 2023-2025, the assessor's market value is a median {med_r:.2f} times the sale price, so a typical home is valued about {abs(1-med_r):.0%} {'below' if med_r<1 else 'above'} what it sold for. "
               f"{w10:.0%} of sales land within ±10% of the price, {below:.0%} are valued more than 10% below and {above:.0%} more than 10% above. "
               f"The coefficient of dispersion is {cod:.1f} (IAAO guidance for residential is 5-15) and the price-related differential is {prd:.2f} (guidance 0.98-1.03; above 1.03 means lower-priced homes are valued relatively higher than expensive ones). "
               f"A spike of {n092:,} sales ({n092/len(st):.0%}) sits at a ratio of exactly 0.920 (with smaller clusters at 0.95 and 0.90), which suggests some values were set as a fixed percentage of the recorded sale price; if so, this ratio study overstates how well assessments track the market. "
               f"Median ratio by sale year: " + ", ".join(f"{int(y)}: {m:.2f} (n={int(n):,})" for y, (n, m) in by_year.iterrows()) + "."),
    key_numbers={"n_candidate_sales_before_trim": int(len(s)), "n_sales_used": int(len(st)), "median_ratio": med_r, "cod": cod, "prd": prd,
                 "share_within_10pct": w10, "n_ratio_exactly_0_920": n092, "top_ratio_values_rounded_3dp": clusters, "share_below_0_9": below, "share_above_1_1": above,
                 "median_ratio_by_year": {str(int(k)): float(v) for k, v in by_year["median"].items()},
                 "n_by_year": {str(int(k)): int(v) for k, v in by_year["size"].items()}},
    method=("RES filter as chart A, & Parcel Record Count==1 & Instrument Type(s) in {'SALE','SALW'} & year(pd.to_datetime(Transfer Date(s), format='%m/%d/%Y')) in 2023-2025 "
            "& pd.to_numeric(Purchase Price(s)) >= 25000 & Total Market Value > 0. ratio = Total Market Value / price; trimmed to 0.3<=ratio<=3. "
            "Spike: count of ratio.round(3)==0.92 among trimmed sales. COD = mean(|ratio - median|)/median*100; PRD = mean(ratio) / (sum(TMV)/sum(price)). "
            "Caveats: Verified Sale Indicator(s) is 'N' on all rows so sales are unverified; only the most recent transfer is on the roll; "
            "the valuation date of the market values is not stated (Assessment Date(s) is 01/01/2023 on every row); SALW meaning (assumed sale with warranty) is inferred."),
))

# ---------------- absentee numbers (no chart; supporting) ----------------
st_code = df["Owner Mailing Address 3"].fillna("").str.upper().str.extract(r"\b([A-Z]{2})\s+\d{5}")[0]
city_nola = df["Owner Mailing Address 3"].fillna("").str.upper().str.contains("NEW ORLEANS")
rr = RES
profile["absentee_residential"] = {
    "n": int(rr.sum()),
    "mailing_outside_new_orleans_share": float((~city_nola[rr]).mean()),
    "mailing_outside_louisiana_share": float((st_code[rr].notna() & (st_code[rr] != "LA")).mean()),
    "mailing_state_unparsed": int(st_code[rr].isna().sum()),
    "method": "RES filter; outside New Orleans = Owner Mailing Address 3 does not contain 'NEW ORLEANS'; outside LA = 2-letter code before 5-digit ZIP present and != 'LA' (unparsed rows counted as in-state).",
}

json.dump(findings, open(f"{OUT}/findings.json", "w"), indent=2, default=str)
json.dump(profile, open(f"{OUT}/profile.json", "w"), indent=2, default=str)
print(json.dumps(profile, indent=1, default=str)[:6000])
for f in findings: print("\n##", f["title"], "\n", f["paragraph"])
