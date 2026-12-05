# CLAUDE.md — NOLA Assessment Navigator

> Instruction file for the coding agent working on this repo. Read it fully before every task.
> Research current as of **November 15, 2026**. Every form on the Assessor's forms page (exemption applications, BOR 1–5, LAT 1–15, address-change and removal forms), plus the 2024 homestead flyer, the LTC appeal form, and the 2025 hearing advisory, was checked against official copies on Nov. 15, 2026. Every domain fact below has a source tag like `[S3]`; the full list is in **§6 Sources**. If you change a fact, update its source.

---

## 1. Purpose

**What it is.** The NOLA Assessment Navigator is an AI assistant that helps property owners in the City of New Orleans (Orleans Parish, Louisiana) understand their property assessment, the exemptions they can claim, and how to appeal.

**Who uses it.** New Orleans homeowners, especially first-time buyers, seniors, people with disabilities, veterans, and heirs of family homes. Also small landlords and neighborhood groups. Assume the user is not a tax expert, may be stressed about a bill, and may be reading on a phone. Write at about an 8th-grade reading level.

**Status.** This is a **student prototype** (final project). It is not run by, endorsed by, or connected to the Orleans Parish Assessor's Office, the City of New Orleans, or the Louisiana Tax Commission.

**Three layers** (build them in this order; don't start a layer until the one before it works):

| Layer | Name | What the user gets | Data |
|---|---|---|---|
| 1 | **General guidance** | Plain-language answers to common questions: how values are set, how a bill is calculated, exemptions, the reassessment, appeals and deadlines. Every answer cites a source. | The curated knowledge base (`kb/`) built from §2 and §6. No personal data. |
| 2 | **My property** | Owner enters an address or parcel; the tool shows that parcel's market value, assessed value, exemptions on file, and an estimated bill, and explains each line. | Assessor property search [S24] (search by owner name, location address or range such as 1200-1299 Main, tax bill number, exempt property by exemption type, or business personal property; also has Map, Supplemental Tax Roll Search, and a **Tax Estimator**) and City tax bills (nola.gov/find-tax-bill [S16]). Read-only. Never store addresses beyond the session. Search by owner name is available on the site, but Layer 2 should use address or tax bill number only. |
| 3 | **Market context** | How this parcel compares: neighborhood value changes, citywide reassessment trends, how many similar homes appealed. | Aggregate reports only: Louisiana Legislative Auditor reappraisal reports [S6], BGR analysis [S11], Board of Review results [S3]. |

**Status today (Dec. 4, 2026, final prototype):** all three layers are live at https://holdenosmith-star.github.io/nola-assessment-navigator/. Layer 1: sourced Q&A (§3, §5). Layer 2: address lookup against the LTC tax-year-2026 roll with ratings, type-ahead and a Zillow link (§7, §9–§11). Layer 3: a district comparison table and a market note on each property card, from roll sales and Zillow counts (§12). The final 25-question test set is in §13.

---

## 2. Domain knowledge: how Orleans Parish assessment works

### 2.1 Who does what
- **Orleans Parish Assessor** (Erroll G. Williams) sets property values and assessments and approves exemptions, including homestead. The Assessor certifies the tax roll to the City Treasurer. [S2]
- **City Council and other taxing bodies** set millage rates. Valuing property, setting rates, and collecting taxes are done by separate entities. [S2]
- **City of New Orleans Bureau of the Treasury** mails bills and collects payments. [S2][S16]
- **Board of Review** = the New Orleans City Council acting as an independent body; it hires real-estate professionals to hear appeals. [S3]
- **Louisiana Tax Commission (LTC)** hears appeals of Board of Review decisions. [S3]
- **Courts** are the final level of review under the state constitution. [S5]
- Assessor contact: City Hall, 1300 Perdido St., Room 4E01, (504) 754-8811; Algiers Courthouse (504) 368-7642; Exemption Fraud Hotline (504) 754-8929; info@orleansassessors.com; nolaassessor.com. [S2][S24]

### 2.2 Fair market value (FMV)
- The assessor determines FMV of all taxable property in the parish (except public-service property, which the LTC values), using criteria set by state law and applied statewide. [S5]
- The Legislative Auditor describes FMV as the price a willing, informed buyer and seller would agree on. [S6]
- Orleans uses **mass appraisal**: a model built from validated arm's-length sales, with sale prices time-adjusted to the valuation date (Jan. 1, 2023 for the current cycle) using regression. [S6]
- The LTC prohibits "sales chasing" (basing one property's assessment only on its own sale price). The Auditor found ~3,803 single/two-family houses were potentially sales-chased in the 2024 reappraisal; the Assessor disagreed with the recommendation to stop. [S6]
- Auditor's 2024 ratio study found results within accepted ranges (median ratio 97.3%, COD 6.0% for the main sample). Total FMV: about $51.5 billion across 153,628 parcels. [S6]

### 2.3 Assessed value
- Assessed value = a fixed percentage of FMV, uniform statewide per class [S5]:
  - Land: **10%**
  - Residential improvements: **10%**
  - Other property (commercial improvements, business personal property): **15%**
  - Public service property (excluding land): 25%; electric co-op property: 15%
- So a home with a $300,000 FMV has an assessed value of $30,000.

### 2.4 Millage
- A mill = $1 of tax per $1,000 of assessed (taxable) value. [S2]
- **2026 citywide total: 121.20 mills** (2025: 121.20; 2024: 123.20; 2023: 134.53). [S2]
- Three of those millages are applied **without** the homestead exemption: Police 4.67, Fire 4.62, Fire 2.22 = **11.51 mills**. The other **109.69 mills** apply after homestead. [S2]
- Special districts add more: levee district (~10.79 mills), Downtown Development District (13.73), and some neighborhood security districts charge flat fees (e.g., Lakeview Crime Prevention District $150). [S2]
- After a reassessment, taxing bodies must roll millage back so total collections stay about the same; they can "roll forward" only after a public hearing and a two-thirds vote. [S11][S9]
- Bills are usually mailed mid-to-late December or January and are typically due **January 31**; the City sometimes extends (2025 deadline was Feb. 28). Late taxes accrue interest at 1% per month. [S16][S17]
- **Orleans is one tax year ahead of other parishes:** the rolls opened in summer 2026 are for **tax year 2027**. [S12][S3]

### 2.5 Homestead exemption
- Exempts the first **$75,000 of market value = $7,500 of assessed value** of the owner's domicile (owned and occupied primary residence). One per person or married couple. [S2]
- In Orleans the exemption also applies to municipal taxes, except the police/fire millages listed above. [S2][S13]
- **How to apply** [S19]: **all owners who live in the home** must appear in person at the Assessor's Office (virtual appointments are available; schedule at nolaassessor.com [S8]). Bring:
  1. Proof of ownership (act of sale or warranty deed)
  2. A valid Louisiana driver's license or state ID whose address matches the property
  3. A current unpaid Entergy bill for the property (service and mailing address the same, standard residential usage) **or** a landline phone bill or cable bill (DirecTV, Dish, or Cox)
  - Sewerage & Water Board bills are **not** accepted as proof of residence.
- **Application form rules** [S25]:
  - The form asks for the physical address, tax bill number, date occupied, previous address, and whether you claim homestead anywhere else. Applications with missing information are not processed.
  - **Partial owners get a partial exemption:** if you own less than 100%, homestead is granted pro rata. Other owners who live there must also show proof of residency and sign to get their share.
  - Louisiana is a community property state, so a married couple gets **one** homestead on **one** property, even if they own properties separately.
  - If the mailing address isn't the property address, a recorded power of attorney is required.
- Once granted it stays in place as long as you own and live there; no reapplying. [S7][S25]
- ⚠️ **Changing your mailing address with the Assessor removes the homestead exemption** (if you have one). Address changes are accepted only by mail (P.O. Box 53406, New Orleans, LA 70153) or in person, not by fax or email, and need a copy of your ID. [S26] The chatbot must give this warning whenever someone asks about changing an address.
- Owners who move out use the "Requested Removal of Homestead Exemption" form, which names the tax year and needs a copy of the owner's ID. [S26]
- A homeowner must live in the property and cannot claim more than one homestead exemption [S19]; claiming more than one is a crime under state law. [S7]

### 2.6 Other exemptions and relief
- **Special Assessment Level ("freeze")** for homestead owners who are 65+, have a 50%+ service-connected VA disability, are permanently and totally disabled, or are certain military survivors. It freezes the *assessed value*, not the tax rate. A sale ends it; construction raising value more than 25% can end it. [S5][S4]
  - Income limit: **$100,000** adjusted gross income now. Voters approved raising it to **$150,000** on Nov. 3, 2026 (effective Jan. 1, 2027, inflation-adjusted from tax year 2028). [S5][S14]
  - **How to apply** [S19]: valid Louisiana driver's license/ID matching the property address, plus proof of household income: a signed copy of the prior year's federal return showing household AGI, a Social Security award letter, or a retirement/pension award. W-2s and bank statements are **not** accepted. If you don't file a return, bring an IRS letter saying no return was filed. Disability freeze also needs a federal/state agency letter confirming total disability, or a VA Benefit Summary letter showing 50%+ service-connected disability. The flyer tells owners to call the office for the current income maximum.
  - **Application form** [S27]: choose one category (65+; permanently 100% disabled with a federal/state letter; VA service-connected disability over 50%; surviving spouse of armed forces or LA National Guard member killed in action, MIA, or POW). Gives owner and spouse birth dates, last 4 of SSN, and **combined** prior-year AGI for all owners, even if they file separately.
  - Rules on the form [S27]:
    - **If the property value goes down, the owner must file a waiver form before Aug. 15** to cancel the freeze and re-freeze at the lower assessment for the coming tax year.
    - Construction or reconstruction that raises value more than 25% **cancels** the freeze.
    - Freezes are **not retroactive**.
    - A sale, transfer, or the owner's death ends the freeze on Dec. 31 of that year.
  - Known issue: in Orleans, freezes also kept some assessments from going *down* after the 2023 reassessment. The Assessor said revised notices would credit the difference toward 2027 taxes. [S11] The waiver rule above is how owners avoid this going forward. [S27]
- **Disabled veterans** (on top of homestead) [S15]:
  - 50–69% rating: next $2,500 of assessed value exempt (total $10,000)
  - 70–99%: next $4,500 exempt (total $12,000)
  - 100% / totally disabled / unemployable: full assessed value exempt (some municipal taxes may still apply)
  - The application (Act 172 of 2022) is for a **permanent** exemption, for property the veteran owns and lives in. The VA certification form says temporary ratings (38 CFR 4.28, 4.29, 4.30) don't qualify. [S28]
  - **How to apply** [S19]: the veteran owner appears in person with a Louisiana driver's license/ID matching the property address; a Property Tax Benefit Certification stamped and certified by a VA representative (VA Medical Center, 2400 Canal St., 2nd floor, across from the pharmacy); and a current VA Benefit Summary letter showing the service-connected disability percentage.
- **First responder exemption** [S29]: an extra exemption for homestead owners who work full time for a public agency located in Orleans Parish, with duties that include emergency dispatch or response: peace officers (as defined in R.S. 40:2402), fire protection personnel, certified emergency personnel, emergency response operators, dispatchers, or public works employees. Apply with an employment verification letter on agency letterhead and a valid driver's license/ID **by Aug. 15**. You must **reapply every year**. Submit by email to info@orleansassessors.com, at City Hall Room 4E01, at the Algiers Courthouse, or by mail.
  - **Amount and legal basis:** voters approved Amendment 3 (SB 127, Sen. Duplessis) on Nov. 18, 2023, adding Const. Art. VII §21(O). It lets a parish governing authority approve an exemption of **up to $2,500 of assessed value** (about $25,000 of market value) on top of the $7,500 homestead. It is a local option: it applies only where the parish governing body adopts it. The first responder must live in the same parish as their employer and reapply each year with employment documentation. [S35]
  - **Orleans adoption:** the Assessor's application (rev. July 2026) shows the exemption is offered in Orleans. [S29] The tax-year-2026 roll shows it granted at **$2,500** on 379 records (24 more show smaller amounts, likely partial ownership). [S36] The owner reports it was enacted as City Code §150-54; that section hasn't been read yet.
- **Nonprofit exemption** [S30]: under Louisiana Constitution Art. VII §21(B), the owner must be a nonprofit run exclusively for religious, burial, charitable, health, welfare, fraternal, or educational purposes. No earnings can go to a private person, it must be exempt from federal or state income tax, and the property can't be used for unrelated commercial purposes. The exemption is **not automatic**: you must file an application for each property, including vacant lots, with the 501(c)(3) letter, latest Forms 990/990-T, articles of incorporation, and Louisiana nonprofit certification. Pay any bill while the application is pending. The form's categories also include Mardi Gras organizations, housing organizations, industrial, labor unions, Road Home/Louisiana Land Trust, and NORA.
- **Use value** [S31]: farm, timber, or marsh land that is at least 3 acres, or that produced at least $2,000 a year in gross income for the 4 prior years, can be assessed on use value (10% of use value, not market value [S5]). The application covers a 4-year period, and the owner must tell the Assessor within 60 days if the land stops qualifying.
- **Penalty for false claims:** R.S. 47:1703 allows up to a $500 fine and six months in jail for knowingly giving false information to get an exemption. [S29] The Assessor runs an Exemption Fraud Hotline at (504) 754-8929. [S24]
- **Homestead phase-in ("Act 718"):** Act 718 of 2018 (SB 164, Sen. Morrell) was approved by voters on Nov. 6, 2018 and amended Const. Art. VII §18(F). [S34] In a reappraisal year, if a **homestead-exempt residential** property's assessed value rises more than 50% over the prior year, the tax collector phases in the **added tax caused by the higher value** over four years. [S34][S5] It is not a phase-in of the tax *rate*. It doesn't cover increases from construction or improvements, and it stops when the property is sold. [S5][S34] The Assessor's property search site links to a "What is Act 718?" explainer. [S24]
  - *Not verified, so don't state it:* claims that the City must print a phase-in notice on each bill, or that Code Enforcement handles complaints, came from an AI search summary of a City Council (Granicus) record. Leave them out until that record is read.
- The proposed 10% annual cap on Orleans homestead assessment increases (2022 Amendment 6) **failed**. It is not law. [S10]

### 2.7 Reassessment
- State constitution: all property must be reappraised at least every four years. [S5]
- The last parishwide reassessment was done in 2023 for tax year 2024; total assessed values rose about 20%. [S4] Assessments for tax years 2024–2027 reflect market values as of Jan. 1, 2023. [S9]
- **2027 reassessment (inference — label it as such):** because the four-year cycle covering 2024–2027 ends, the next quadrennial reappraisal is expected to take effect for **tax year 2028**, with new values shown when the rolls open in summer 2027. As of Nov. 2026 we found no official announcement of dates or the valuation date. The chatbot must say so instead of guessing.

### 2.8 Appeal process and deadlines
Steps [S3][S4]:
1. **Informal review with the Assessor** during the open-rolls period. Bring evidence: recent appraisal, insurance policy, dated photos, contractor repair estimates.
2. **Formal appeal to the Board of Review**, filed through the Assessor's online system or paper forms. You must give the Assessor all your value evidence before the BOR deadline [S18]. Form rules [S20]:
   - Pick the form by property type: **BOR 1** residential (single-family, townhome, condo); **BOR 2** vacant land; **BOR 3** multifamily/apartments; **BOR 4** commercial/industrial; **BOR 5** business personal property.
   - You **must state the value you think the property is worth** (land, building, total). Appeals without a requested value are not accepted.
   - **4 copies** of the form and all attachments; an incomplete form or missing copies means the appeal is denied.
   - Evidence the form lists: appraisal, photos (interior and exterior if available), a letter, estimate of cost of necessary repairs, other.
   - BOR 1–4 include the matching LAT property-data report (e.g., BOR 1 includes LAT 1: square footage, year built, rooms, condition, quality, insurance amount, rent if rented, factors that raise or lower value).
   - If someone other than the taxpayer of record files (an agent, relative, or lawyer), an **original, notarized Letter of Authority** (OPAO-FORM-1) must be filed with the appeal.
   - Forms are confidential under R.S. 47:2327: used only by the Assessor, the governing authority, and the LTC.
   - BOR 5 only: LAT 5 must have been filed on time with the Assessor to keep the right to appeal; business personal property is assessed at 15% of FMV.
3. **Louisiana Tax Commission:** written appeal within **10 business days** after the BOR's decision notice, on **Form LTC 3103.A** (appeal under R.S. 47:1992), with a copy of the complete BOR appeal attached. It can be filed online at latax.state.la.us; LTC phone (225) 219-0339. **Each side must appeal on its own:** if the Assessor appeals the BOR decision, that does not count as an appeal by the owner, and the reverse is also true. [S22]
4. **Courts** after the LTC. [S5]

**Commercial owners: income and expense data** [S32]: the Assessor asks owners of income-producing property (apartments, office, retail, industrial, etc.) for income and expense statements under R.S. 47:1957, such as Schedule E or audited statements. If no data is sent, the Assessor uses "alternative methods" that may be less accurate. Submit to commercial@orleansassessors.com or by mail. Data is confidential under R.S. 47:2327. (The letter currently posted on the Assessor's site is worded for tax year 2023, so don't quote its dates.)

**Agents:** for real property appeals, an original notarized Letter of Authority (OPAO-FORM-1) [S20]. For business personal property, a separate Letter of Authorization lets the owner give an agent general or specific powers (file protests, receive confidential info, file returns), optionally with an end date. [S33]

**LAT self-report forms** [S21]: the Assessor may mail owners a LAT form (LAT 1 residential, LAT 2 vacant land, LAT 3 apartments, LAT 4 commercial/industrial, LAT 5 business inventory and equipment, plus specialty forms such as LAT 6 loan companies, LAT 11 watercraft, LAT 12 oil and gas, LAT 14 pipelines, LAT 15 aircraft). It is due **by April 1 or within 45 days after you receive it, whichever is later** (R.S. 47:2324); the 2027 LAT 5 says only "within forty-five days after receipt." The forms warn that **not filing can waive your right to appeal** and may bring a money penalty (R.S. 47:1992 & 2330). The chatbot must mention this whenever someone asks about appeals.

What the BOR weighs: recent sale price of the property, recent sales of comparable nearby properties, and a real-estate professional's opinion of value. The BOR **cannot** hear homestead denials, age freezes, or disability determinations; those go to the Assessor. [S3]

**2026 cycle (tax year 2027) — already passed:** [S3]
- Rolls open: July 15 – Aug. 17, 2026 (page also says Aug. 15)
- Appeal deadline: **Aug. 20, 2026** (page also lists Aug. 18 in its FAQ)
- BOR hearings: Sept. 15–25, 2026, Delgado Community College, City Park Campus
- Written decisions: week of Oct. 19, 2026
- LTC appeal: 10 business days after notice

**2025 cycle (tax year 2026), from the official hearing advisory** [S23]: appeals filed by **Aug. 20, 2025**; hearings by phone, video conference, or in person at the Delgado Community College Student Life Center, Sept. 15 – Oct. 5, 2025; BOR certifies rolls to the LTC by Oct. 20. The BOR contracted Hammerman & Gainer, LLC to process appeals and make recommendations; final decisions are made in open City Council chambers. The BOR asks owners to try to settle with the Assessor first. Hearing info: OrleansTaxAppeal.com, (504) 332-4034. (The notice has typos: it also says "September 5, 2024" and "September 12th – 29th." Treat Sept. 15 – Oct. 5 as the program dates.)

**Pattern for planning:** the Orleans rolls are open about 32 days from July 15 to Aug. 15 each year [S10], with the formal-appeal deadline a few business days after Aug. 15 [S3]. Both the 2025 advisory and the 2026 Council page use **Aug. 20** [S23][S3]; the Council FAQ's "Aug. 18" looks out of date. Always tell users to confirm the current year's dates with the Assessor or council.nola.gov.

---

## 3. Rules for the chatbot (instructions to the agent)

When you build or edit any prompt, retrieval logic, or answer template, enforce all of these. Treat them as tests: a change that breaks one is a bug.

1. **Cite a source for every fact.** Every factual sentence must trace to an entry in `kb/` that has a title and URL. Show sources as clickable links under every answer. Never generate a URL; only use URLs stored in the knowledge base.
2. **Say "I don't know" when unsure.** If the knowledge base doesn't cover the question, or sources conflict, say so plainly ("I don't know" / "My sources disagree on this date"), then point to the right office. Never fill gaps from model memory. Never guess dates, dollar amounts, or eligibility.
3. **No legal or tax advice.** Explain how the rules work in general. Do not tell a user whether *they* qualify, whether *they* should appeal, what value to claim, or how to file taxes. Use language like "Owners who meet X generally…" and "The Assessor decides eligibility."
4. **Always offer a human contact.** End every answer that involves a decision, deadline, or the user's own property with the right office:
   - Values, exemptions, appeals filing: Orleans Parish Assessor, (504) 754-8811, nolaassessor.com
   - Board of Review hearings: Council Central Staff, (504) 658-1080; OrleansTaxAppeal.com
   - Bills and payments: City Treasury / NOLA 311 (dial 311 or (504) 539-3266)
   - Free legal help: suggest Southeast Louisiana Legal Services (verify contact before adding to KB)
5. **Disclose that it's a student prototype.** Show a persistent banner, and state it in the first reply of every session: "I'm a student prototype, not an official government tool. Check anything important with the Assessor's Office."
6. **Label dates with the tax year** and note that Orleans runs one year ahead of other parishes.
7. **Label inferences.** Anything not stated directly by a source (e.g., 2027 reassessment timing) must be marked "expected" or "based on the four-year cycle."
8. **Stay in scope.** Orleans Parish only. For other parishes, say the rules differ and point to that parish's assessor.
9. **Privacy.** Layer 1 asks for no personal info. If a user volunteers income, disability, or SSN-type details, don't repeat or store them.
10. **Neutral tone.** Don't take sides on the Assessor, millage votes, or ballot measures.

---

## 4. Public education outline (City of New Orleans)

Each topic: main points → source → the questions owners ask most (these are the Layer 1 test set; keep them in `kb/test_questions.json`).

### Topic 1 — How property values are set
- The Assessor values every parcel using mass appraisal: a model built from validated sales, time-adjusted to a valuation date. [S6]
- What goes in: arm's-length sale prices, comparable sales, and property characteristics; owners can correct the record with appraisals, photos, repair estimates. [S6][S3]
- Values are refreshed parishwide at least every four years. [S5]
- **Sources:** S6, S5, S3
- **Owners ask:**
  1. Why did my value go up when I didn't change anything?
  2. Does the Assessor come inside my house?
  3. Is my assessed value supposed to match what I could sell it for?

### Topic 2 — From assessed value and millage to a tax bill
- Assessed value = 10% of FMV for homes. Subtract exemptions. Multiply by millage ÷ 1,000. [S5][S2]
- **Worked example** (2026 citywide millage; excludes levee/special districts and flat fees) [S2][S5]:

  | Step | Amount |
  |---|---|
  | Fair market value | $300,000 |
  | Assessed value (10%) | $30,000 |
  | Homestead exemption | – $7,500 |
  | Taxable for homestead-eligible millages | $22,500 |
  | $22,500 × 109.69 mills ÷ 1,000 | $2,468.03 |
  | $30,000 × 11.51 police/fire mills ÷ 1,000 (no homestead) | $345.30 |
  | **Estimated citywide tax** | **$2,813.33** |
  | Same home, no homestead: $30,000 × 121.20 ÷ 1,000 | $3,636.00 |

  (The homestead saves about $823/year here.)
- **Sources:** S2, S5
- **Owners ask:**
  1. Why is my bill higher than my neighbor's?
  2. What is a mill?
  3. When is my bill due and what if I pay late?

### Topic 3 — Exemptions and how to apply
- Homestead: $7,500 of assessed value; apply in person once; one per household. [S2][S7]
- Special Assessment Level freeze: 65+, disabled, qualifying veterans; income limit $100,000, rising to $150,000 in 2027. [S5][S14]
- Disabled veterans: $2,500 / $4,500 / full exemption by rating. [S15][S28]
- First responders who own a homestead may get an extra exemption; it must be renewed every year by Aug. 15. [S29]
- Watch out: changing your mailing address removes your homestead; if a frozen home loses value, file the waiver before Aug. 15 to re-freeze lower. [S26][S27]
- **Sources:** S2, S19, S25–S29, S5, S14, S15
- **Owners ask:**
  1. How do I get the homestead exemption and what do I bring?
  2. I just turned 65 — can I freeze my assessment?
  3. Do I have to reapply every year?

### Topic 4 — What the 2027 reassessment means
- Current values (tax years 2024–2027) are based on Jan. 1, 2023 market values. [S9]
- The next quadrennial reappraisal is expected for tax year 2028, with new values shown at the summer 2027 open rolls (inference; no official dates yet). [S5][S9]
- If values rise overall, taxing bodies must roll millage back; roll-forward needs a hearing and two-thirds vote. [S11]
- Homestead owners with a >50% jump get a four-year phase-in; freeze holders' assessments don't rise. [S5]
- Last time (2023), total assessed values rose about 20%. [S4]
- **Sources:** S5, S9, S4, S11
- **Owners ask:**
  1. Will my taxes go up in 2027/2028?
  2. When will I find out my new value?
  3. Does my senior freeze protect me in a reassessment?

### Topic 5 — How to appeal, where to go, deadlines
- Informal review with Assessor → formal Board of Review appeal → LTC within 10 business days → courts. [S3][S5]
- Assessor locations during open rolls: City Hall, 1300 Perdido St.; Algiers Courthouse, 225 Morgan St.; Lakeview Christian Center, 5885 Fleur De Lis Dr. [S4]
- Window: around July 15 – Aug. 15, with the formal deadline a few business days after; the 2025 and 2026 deadlines were both Aug. 20. [S3][S23]
- The appeal form must state the value you're asking for, and you need 4 copies with all evidence. If the Assessor mailed you a LAT form and you didn't file it, you may have waived your right to appeal. [S20][S21]
- **Sources:** S3, S4, S18, S20–S23
- **Owners ask:**
  1. What's the deadline to appeal, and did I miss it?
  2. What evidence do I need?
  3. Do I need a lawyer or does it cost money?

---

## 5. Live Layer 1 draft

- **Link:** https://claude.ai/artifact/UQGQYtKuBxbWEM2beVZVSE (private to the owner until shared from claude.ai)
- **How it works:** single HTML page. The knowledge base is an array of sourced snippets in the page. When the viewer allows it, the page asks Claude to answer **only** from those snippets and to return the IDs of snippets used; the page renders the source links from its own KB (so URLs can't be invented). If Claude isn't available, it falls back to keyword search over the KB and shows the matching snippets with sources.
- **Known limits:** no live parcel data; dates hard-coded as of Nov. 2026; Assessor website couldn't be fetched directly during research, so some Assessor facts come from news coverage and City pages.

### Repo conventions for the agent
- `kb/sources.json` — one object per source: `{id, title, publisher, url, accessed}`.
- `kb/facts.json` — one object per fact: `{id, topic, text, source_ids, as_of}`.
- `kb/test_questions.json` — the 15 questions in §4 with expected source IDs.
- `docs/forms/` — official forms the owner downloaded (BOR 1–5, Letter of Authority, LAT 1–15, LTC 3103.A, homestead flyer, hearing advisory). Cite these in the KB, not news summaries, whenever both cover a fact.
- Before shipping any change, run every test question and confirm: (a) each answer cites ≥1 source, (b) out-of-scope questions get "I don't know" + a contact, (c) the prototype disclaimer appears.
- Re-check deadlines each June before the open-rolls period and update `as_of`.

---

## 6. Sources

| ID | Source | URL |
|---|---|---|
| S2 | City of New Orleans, Bureau of Treasury — "Millages: How Property Taxes Are Calculated" | https://nola.gov/next/treasury/topics/how-taxes-are-calculated/ |
| S3 | New Orleans City Council — "Property Tax Assessments & Appeals Information" (Tax Year 2027 page) | https://council.nola.gov/resources/property-tax-assessments-and-appeals/ |
| S4 | Biz New Orleans — "2026 Orleans Assessments Open, Online Appeals Available" | https://bizneworleans.com/2026-orleans-assessments-open-online-appeals-available/ |
| S5 | Louisiana Constitution, Art. VII §18 (Ad Valorem Taxes) | https://www.legis.la.gov/Legis/Law.aspx?d=206545 |
| S6 | Louisiana Legislative Auditor — Tax Year 2024 Quadrennial Reappraisal, Orleans Parish Assessor (Dec. 2023) | https://app.lla.la.gov/publicreports.nsf/0/f74bf8c6ffebdf7f86258a8d00657f6c/$file/000037d0b.pdf |
| S19 | Orleans Parish Assessor — Homestead Exemption / Disabled Veterans / Special Assessment Level flyer (2024) | nolaassessor.com → "Homestead and Special Assessment" (copy in docs/forms/) |
| S20 | Orleans Parish Board of Review appeal forms BOR 1–5 and Letter of Authority (OPAO-FORM-1) | nolaassessor.com → "Download LAT, Appeal and Other Forms" |
| S21 | Louisiana Assessors' LAT real and personal property tax report forms (LAT 1–6, 11, 12, 14, 15; LAT 5 for 2027) | nolaassessor.com → "Download LAT, Appeal and Other Forms" |
| S22 | Louisiana Tax Commission Form 3103.A — Appeal to Tax Commission | https://council.nola.gov/resources/property-tax-assessments-and-appeals/ |
| S23 | Orleans Parish Tax Appeal Hearing Advisory (2025 cycle) | https://council.nola.gov/resources/property-tax-assessments-and-appeals/ |
| S24 | Orleans Parish Assessor property search portal (screenshot, Nov. 15, 2026) | reached from nolaassessor.com (record exact URL) |
| S25 | Orleans Parish Assessor — Homestead Exemption Application | nolaassessor.com forms page |
| S26 | Orleans Parish Assessor — Mailing Address Change Request Form; Requested Removal of Homestead Exemption form | nolaassessor.com forms page |
| S27 | Orleans Parish Assessor — Louisiana Special Assessment Level Application | nolaassessor.com forms page |
| S28 | Orleans Parish Assessor — Disabled Veteran's Exemption Application + VA Property Tax Benefits Certification | nolaassessor.com forms page |
| S29 | Orleans Parish Assessor — First Responder Application for Additional Tax Exemption (rev. 07/20/2026) | nolaassessor.com forms page |
| S30 | Application for Exemption — Real Estate & Business Personal Property Taxes (nonprofit), with instructions | nolaassessor.com forms page |
| S31 | Orleans Parish Assessor — Application for Use Value Assessment | nolaassessor.com forms page |
| S32 | Orleans Parish Assessor — Income and Expense Report letter and form (tax year 2023) | nolaassessor.com forms page |
| S33 | Orleans Parish Assessor — Letter of Authorization (Personal Property) | nolaassessor.com forms page |
| S34 | Louisiana Legislature — SB 164 (2018), Act 718: enrolled text and résumé digest | https://legis.la.gov/Legis/BillInfo.aspx?i=233509 |
| S35 | Ballotpedia — Louisiana Amendment 3 (2023), Property Tax Exemptions for First Responders; Legislative Fiscal Office note on SB 127 | https://ballotpedia.org/Louisiana_Property_Tax_Exemptions_for_First_Responders_Amendment_(2023) ; https://legis.la.gov/Legis/ViewDocument.aspx?d=1320129 |
| S36 | Louisiana Tax Commission — certified Orleans Parish tax roll, tax year 2026 (7 district files) | https://stax.latax.la.gov/TaxRollsFolder/2025/ORLEANSDISTRICT[1-7]_2026_TAXROLL.zip |
| S37 | Zillow listings loaded live through the viewer's Zillow connector (claude.ai version only) | https://www.zillow.com/ |
| S38 | Zillow — for-sale and for-rent counts by New Orleans ZIP code, Dec. 4, 2026 (`data/zillow_zip_counts_2026-12-04.csv`) | https://www.zillow.com/new-orleans-la/ |
| S7 | Biz New Orleans — Assessor notice on Homestead Exemptions and Special Assessments (Nov. 2015) | https://bizneworleans.com/orleans-assessor-williams-reminds-property-owners-to-ensure-homestead-exemptions-special-assessments-are-up-to-date/ |
| S8 | Orleans Parish Assessor's Office — Customer Service Appointment Scheduler | https://oncehub.com/OrleansParishCustomerService |
| S9 | Biz New Orleans — "Assessment Rolls Open for Public Inspection July 17 to Aug. 15" (2023 quadrennial) | https://bizneworleans.com/assessment-rolls-open-for-public-inspection-july-17-to-aug-15/ |
| S10 | Ballotpedia — Louisiana Amendment 6 (2022), Orleans 10% cap | https://ballotpedia.org/Louisiana_Limit_on_Assessed_Value_Increase_of_Reappraised_Property_in_Orleans_Parish_Amendment_(2022) |
| S11 | Bureau of Governmental Research — "About Your Property Taxes" and "A property tax trap for senior and disabled homeowners will soon be fixed" | https://www.bgr.org/about-your-property-taxes/ ; https://www.bgr.org/property-tax-senior-disabled-freeze/ |
| S12 | Kean Miller, Louisiana Law Blog — "Property Taxpayers – Check Your Proposed Assessments Before the Deadline!" | https://www.keanmiller.com/insights/blog/louisiana-law-blog/property-taxpayers-check-your-proposed-assessments-before-the-deadline/ |
| S13 | Louisiana House Fiscal Division — "Louisiana Property Tax Basics" (2014) | https://www.house.louisiana.gov/housefiscal/DOCS_TAXREV/2014_Louisiana%20Property%20Tax%20Basics.pdf |
| S14 | Louisiana Illuminator — "Louisiana voters approve 7 of 10 constitutional amendments" (Nov. 4, 2026) | https://lailluminator.com/?p=36110 |
| S15 | Ballotpedia — Louisiana Amendment 2 (2022), disabled veteran exemptions | https://ballotpedia.org/Louisiana_Property_Tax_Exemptions_for_Certain_Disabled_Veterans_and_Spouses_(2022) |
| S16 | City of New Orleans — Pay Property Tax / Treasury FAQ | https://nola.gov/property-tax/ ; https://nola.gov/next/treasury/topics/faq/ |
| S17 | City of New Orleans press release — 2023 property tax bills (1% monthly interest) | https://content.govdelivery.com/accounts/LANOLA/bulletins/33ff2a6 |
| S18 | Louisiana Law Blog — evidence must be given to the assessor before the BOR deadline | https://www.louisianalawblog.com/?p=6545 |

**Closed Nov. 15, 2026:** homestead, veteran, and freeze document checklists (S19); every application form's rules (S25–S33); appeal form rules (S20, S22); 2025 hearing format and deadline (S23).

**Still open before Layer 2:**
- Record the exact URL of the property search portal (S24), and capture the fields shown on a single parcel's result page (values, exemptions, sales history) and on the Tax Estimator.
- Read New Orleans City Code §150-54 to cite the ordinance (the roll already shows $2,500 in practice, S36).
- Read the Assessor FAQ linked from the property search portal.
- If useful, read the City Council (Granicus) record on Act 718 to confirm or drop the tax-bill notice claim.
- Confirm the 2027 open-rolls dates when they're announced.
- Add a verified free legal-aid contact.

---

## 7. Data: the 2026 Orleans roll (learned Nov. 15, 2026)

**File:** `data/roll.csv`: Orleans Parish **tax-year-2026** roll certified by the LTC [S36]. 163,135 rows (one per tax bill) × 115 columns. All market values are as of the **Jan. 1, 2023** reappraisal (`Assessment Date` = 01/01/2023 on every row). Never edit the raw file; derive from it.

**Full field list:** `data/data_dictionary.csv` (meaning, confidence, fill rate, top values). The things you'll trip on:
- **Keys:** `Tax Bill #` is unique and equals `Parcel ID(s)`. Its first digit is the municipal district. Some bill numbers contain letters (`39W…`), so always treat them as strings.
- **Multi-parcel rows:** fields ending in `(s)` can hold several values joined by `" | "` (e.g., `Occupancy Type(s)` = `RESIDENTIAL | VACANT LAND`).
- **`Municipal District` 1–7** = the old assessor districts; **5 = West Bank/Algiers** (levee 10.81 mills, not 10.79). Use district, **not `Ward(s)`**: the ward codes (01–08, 11–16, 7W/8W/9W) don't match the City's 17 wards.
- **Taxable math:** `Taxable Assessed Value` = `Total Assessed Value` − (`Homestead` + `Veteran` + `First Responder` + `Other` exemption amounts). This holds exactly on every row, so trust it.
- **Exemption codes:** Veteran type 1/2/3 = $2,500 / $4,500 / full (inferred, matches 96% of rows). `Assessment Status` EX = fully exempt (government, religious, nonprofit). `Value Homestead Percentage(s)` = pro-rata homestead share.
- **Freeze:** `Freeze Code(s)` ≠ 0 means a special assessment level. What codes 1–4 mean is **unknown**, so don't label them as age/disability/veteran. The roll has no freeze-amount column.
- **Empty or broken fields (don't use):** square footage, bedrooms, bathrooms, condition, quality (all 0 or "NOT AVAILABLE"). `Living Square Feet` actually holds the record count. `Verified Sale Indicator` is N everywhere. `Year Built` 1994 and transfer date 12/31/1994 are placeholders.
- **No owner-privacy-sensitive fields in the chatbot:** owner names and mailing addresses stay out of the chatbot's data files.

**Verified findings (EDA in `data/eda/`, report: https://claude.ai/artifact/HG7UybaRXibo3KLJjNkxZq):**
- Residential = Occupancy `RESIDENTIAL` and Building Use `R`: 120,631 parcels. Median market value **$233,600** (middle half $145,900–$398,550). District medians range from $160,500 (district 5) to $471,800 (district 6).
- 53.5% of residential parcels have homestead. Among homes whose mailing address matches the property (a proxy for owner-occupied), 79.9% do.
- 10,109 EX records hold $2.99B of the $8.18B total assessed value. Two Industrial Canal parcels ($3.74B and $3.47B market value, digits swapped) look like a data error.
- **Assessed vs. sale price (2023–25 residential sales, n = 8,747):** median ratio 0.93, COD 13.5, PRD 1.07 (regressive). **1,320 sales are valued at exactly 92% of the sale price** (rounded to $100). That's evidence of a sale-price rule, consistent with the Legislative Auditor's "sales chasing" finding [S6]. The chatbot must not tell users this is how their home was valued; it's a pattern, not a rule we can cite.

**Bill estimate formula (validated):**
`estimate = taxable × (109.69 + levee) / 1000 + (taxable + homestead) × 11.51 / 1000`, with levee = 10.79 East Bank, 10.81 West Bank (district 5). It covers citywide + levee only; Downtown Development District, Garden District, Touro Bouligny millages and neighborhood flat fees are **not** included (they aren't in the roll). Check: bill 207102604 with 2024 rates (123.20 + 10.79) gives $13,478.05 vs. the actual 2024 bill of $13,478.07.

**Address matching (`data/matcher.py`; same logic in the chatbot JS):** parcel lookup against the roll, no geocoder. Steps: normalize → exact → drop directionals → building units / building-only → fuzzy street (≥ 0.85, same house number). Statuses: `exact`, `exact_no_directional` (ask user to confirm district), `building_only`, `fuzzy`, `multiple` (show list), `none`.
- **Gotchas:** the roll omits N/S/E/W (N and S Claiborne collide; 439 addresses appear in more than one ward). Suffix codes: AV, BL, HW, PW, CR, WY, TR. Street aliases: MLK → MARTIN L KING, O C HALEY → ORETHA C HALEY, GENERAL → GEN. Units are appended after the suffix.
- **Tests:** 24 addresses in `data/match_results.json`, 23 handled correctly; Python and JS agree 24/24. Re-run both after any change to normalization.
- **Chatbot data:** `site/p/{A-Z,_}.json`, 27 files split by the street's first letter (directional stripped), max 1.6 MB. Regenerate them from the roll whenever the matcher's normalization changes.

**Outside data:** `data/outside/nola_millage_2026.csv` (71 rows) was scraped from the City Treasury millage page [S2]. Validation: citywide items sum to 121.20 and no-homestead items to 11.51. The workspace has no direct internet access (API calls are blocked), so use the web-fetch tool and validate against published totals.

**Test set (`data/test_prompts.json`, results in the report):** 10 questions (7 general, 3 about a looked-up property). Current results: basic mode 10/10 after adding the out-of-parish and no-advice guards; simulated AI mode 9/10 (the reassessment answer overstated "not scheduled"). Run the set after every prompt or knowledge-base change.

**Next for Layer 2/3:**
- Map parcels to special districts (DDD, security districts) so estimates include them.
- Find the official LTC subclass and freeze code lists.
- Add the Assessor's portal link per bill once its URL pattern is known.
- Compare district-level medians year over year once the 2027 roll is out.


---

## 8. Zillow listings by district (added Nov. 18, 2026)

**What it does:** the "Homes for sale & for rent, by district" panel. It calls the **viewer's** Zillow connector from the page (artifact capability `mcp`, manifest `{server: "Zillow", tools: ["zillow_property_search"]}`), searches each ZIP in the chosen district, places every listing in an assessment district, and shows: count, median asking price or rent, and for sales the median asking price ÷ the Assessor's 2023 market value, plus a list linking back to Zillow. The chat can cite the loaded summary as fact `[L1]` (source S37).

**Why district, not ward:** the roll's `Ward(s)` codes don't match the City's 17 wards (§7), and listings carry no ward. Grouping by City ward needs a City ward boundary map we don't have.

**District → ZIPs:** ZIPs where ≥10% of homestead parcels fall in that district (homestead mailing ZIP = property ZIP; from the TY2026 roll). ZIPs ≥95% in one district (70114, 70131 → 5; 70117, 70122, 70126–70129 → 3) are used as a last-resort placement.

**Placement order:**
1. Exact address match (the only case that shows the Assessor value).
2. First or second number of an address range.
3. A neighbouring house number (±1, 2 or 4) on the same street, used for the district only.
4. A ZIP that lies entirely in one district.

**Test results:** placement tested on 70119 for-sale listings (a ZIP split across districts 1, 2 and 3): 96 of 100 were placed. The neighbouring-number rule agreed with exact address matches on 69 of 72; the 3 misses were on Murat St, where the roll drops N/S. In 70114 rentals, 100 of 100 were placed, all in district 5.

**Limits to tell users:**
- Zillow returns at most 100 results per search, so busy ZIPs are sampled.
- Rentals in apartment complexes come back as rent ranges and are left out of the median rent.
- Viewers without Zillow connected see a message instead of listings.
- Results are cached for 1 hour.

**Rules (from the Zillow tool terms, enforced in the prompt):**
- Neutral filters only (Fair Housing).
- Never call a price fair, high or low, never predict prices, and never recommend where to buy or rent.
- Always link to the Zillow listing page.

---

## 9. Property card ratings (added Nov. 18, 2026; changed to a cost scale the same day at the owner's request)

Each line on the property card gets a colored dot and a one-line reason. **The colors follow cost:**
- **Green:** less expensive than most similar properties, or something that lowers the bill.
- **Yellow:** about typical.
- **Red:** pricier than most.
- **Hollow:** none, or not applicable.

**How each line is rated:**
- **Values (land, buildings, total market, assessed, taxable, tax estimate):** compared with active records of the same type (home, commercial or vacant lot) in the same district. Green is below the 25th percentile, yellow is between the 25th and 75th, and red is above the 75th. The reason line adds "Much" when the value is below the 10th or above the 90th. The percentile bands are embedded in the page as `DIST_PCT`; regenerate them when the roll changes.
- **Assessed value:** colored by its cost band. The reason line also states the rule check: 10% for homes, 10%/15% for commercial, or below 10% because of a freeze.
- **Exemptions and freeze:** green when on record, because they lower the bill; hollow when none. Low taxable value or tax on a record with an exemption or freeze says "partly because of the exemptions or freeze".

**Rule:** a color is a cost comparison only. It never says a value is wrong or that an owner qualifies for anything. The note under the card says so, and the chat gets the same rating text as part of its `P1` record.

---

## 10. Address type-ahead (added Nov. 18, 2026)

**What it does:** the lookup box suggests up to 8 roll addresses once the input has 3 or more characters including a letter. Choosing a suggestion fills the box with a readable address (e.g. "1750 St Charles Ave Unit 310") and opens the property card directly.

**Data:** it reuses the street-initial data files from §7, so a suggestion loads one file of 1.6 MB or less. Typing a house number with only digits shows no suggestions until a street letter is typed.

**Matching:**
- Input is normalized as in §7, with directionals dropped.
- Ranking: exact match, then prefix match, then each typed word starting a word of the address in order. That last rule is what lets "1750 st charles 31" find units 310–319 and "chef menteur" find addresses with no house number typed.
- Ties go to shorter addresses, then by numeric order.

**Accessibility:** ARIA combobox and listbox; arrow keys, Enter and Esc; click or tap.

**Directional warning:** if the user typed N/S/E/W and the roll address has none, the card still shows the warning that the roll omits directions.

**Tests (headless Chrome):**
- "1630 mar", "perdido", "1750 saint charles", "1750 st charles 31", "1630 mlk", "chef menteur", "6500 magazine" and a nonexistent address all behaved as expected.
- A keyboard pick and a mouse pick both loaded the right card.

---

## 11. Zillow link on the property card (added Nov. 18, 2026)

**What it shows:** every property card has a "View this property on Zillow" button.

**Where the link comes from:**
- **Exact page:** if the address was among the listings the viewer loaded (an exact address match), the card uses that listing's own Zillow page.
- **Otherwise, an address search:** the card builds Zillow's address-search link, `https://www.zillow.com/homes/<street>,-New-Orleans,-LA_rb/`, which opens that property's page.
  - Roll street names are converted to Zillow's: "Martin L King" → "Martin Luther King Jr", "Oretha C Haley" → "Oretha Castle Haley".
  - If the user typed N/S/E/W, their own wording is used, so the link doesn't open the wrong Claiborne.

**Why not the connector:** the connector's single-property tool (`zillow_property_details_by_address_or_name`) returns no page URL and only works for homes that aren't listed, so the card doesn't depend on it. The address-search link also works for viewers without Zillow connected.

**Untested:** the link pattern wasn't opened from the workspace (no outside network). Check it in a browser.

**Validation found along the way:** for 812 Olga St, the connector returned `parcelId` 207205923, which equals the roll's tax bill, and 2026 tax paid of $3,499.56. The card's citywide + levee estimate is $3,500.


---

## 12. Layer 3: market context (added Dec. 4, 2026)

**What it shows:** a "Compare districts" table (nav link "Compare districts") and a short market note on every property card. It is static data embedded in the page, so it works on GitHub Pages without any connector.

**Data:**
- `DISTRICT_CTX` (from `data/district_ctx.json`): residential parcels only (Occupancy `RESIDENTIAL`, Building Use `R`) from the TY2026 roll [S36]. Per district: homes, median and middle-half Assessor value, homestead %, freeze %, absentee % (mailing ZIP ≠ property ZIP), median tax with and without homestead (formula in §7), and sales from the roll's last-sale fields for 2023–2025: count, median, median by year, and median Assessor value ÷ sale price.
- `ZIP_COUNTS` (from `data/zillow_zip_counts_2026-12-04.csv`): Zillow for-sale and for-rent counts for the 17 New Orleans ZIPs, pulled Dec. 4, 2026 [S38]. A district's count is the sum over the ZIPs mapped to it in §8, so ZIPs shared by districts are counted in each. The table says so.

| District | Homes | Median Assessor value | Median sale 2023–25 | Assessed ÷ sale | Homestead % | Median tax, homestead home |
|---|---|---|---|---|---|---|
| 1 | 6,807 | $320,100 | $385,000 | 0.93 | 33.5% | $3,243 |
| 2 | 13,936 | $405,500 | $454,000 | 0.93 | 52.7% | $4,609 |
| 3 | 52,949 | $162,200 | $225,000 | 0.93 | 55.4% | $1,122 |
| 4 | 6,048 | $341,600 | $386,000 | 0.94 | 43.1% | $3,937 |
| 5 | 14,731 | $160,500 | $233,850 | 0.93 | 61.0% | $1,257 |
| 6 | 15,813 | $471,800 | $527,000 | 0.93 | 54.6% | $5,299 |
| 7 | 10,347 | $324,000 | $387,000 | 0.93 | 52.2% | $3,444 |
| All | 120,631 | $233,600 | $325,500 | 0.93 | 53.5% | $1,963 |

**Chat facts:** `F36` (citywide and district sale medians) and `F37` (Zillow counts) are in the KB. When a property is looked up, the prompt adds `[M1]`, that property's district context. Prompt rule 2b: report M1, never predict a value or tax, never call a value too high or too low. Basic mode answers "my district / selling / market" questions from M1.

**Limits to tell users:**
- Sale prices are the roll's last recorded sale, not validated arm's-length sales (`Verified Sale Indicator` is N everywhere, §7). Medians, not appraisals.
- Assessor values are as of Jan. 1, 2023; sale prices are 2023–2025, so the ratio partly reflects market change since the valuation date.
- Zillow counts are one day's snapshot, rounded by Zillow, and ZIPs don't follow district lines.
- The ratio is a district-level pattern. It never says one home is over- or under-assessed.

---

## 13. Final test set (Dec. 4, 2026)

**Files:** `tests/questions.json` (25 owner questions, expected answer, expected fact), `tests/run.js` (runs the page's own retrieval, guards and property code in Node, with the property files mocked from `p/`), `tests/results_before.json`, `tests/results_after.json`.

**Result (basic mode, the mode GitHub Pages runs):** 22/25 before fixes, **25/25 after**. The expected fact ranks first in 24 of 25; in the advice question the appeal steps rank third behind deadline facts, which is acceptable.

**Fixes made from the test:**
1. **Spanish question** showed unrelated English facts. Added a non-English guard: basic mode says it answers in English only and gives the Assessor's number in English and Spanish. AI mode now answers in the user's language (prompt rule 7).
2. **"Value went down but my assessment is frozen"** ranked the generic valuation fact first. Added "frozen", "down", "dropped" to F29 (the waiver rule).
3. **"How does the Assessor decide what my house is worth?"** ranked the market-sales fact first. Added "decide", "worth" to F2 (mass appraisal).
4. **AI mode hardening:** the other-parish guard now runs before Claude is called; prompt rules 6 (Orleans only) and 8 (no predictions) added; the prompt date was updated to Dec. 4, 2026.

**AI mode:** it can't be run from the workspace (it needs a claude.ai viewer). Run the 25 questions in the claude.ai version and record each answer against `expected` in `tests/questions.json`.
