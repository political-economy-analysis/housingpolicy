**Prof. Zhang—Individual Policy Analysis**

**Last updated: December 9, 2026**

**Alexander McAllister**

# Providence Rental Market

**Policy product (website):** https://political-economy-analysis.github.io/housingpolicy/ presents the full analysis, Steps 1–8 for the Providence City Council, plus a [vacancy tax calculator](https://political-economy-analysis.github.io/housingpolicy/calculator.html) for Option 3, a [full-screen map of publicly owned land](https://political-economy-analysis.github.io/housingpolicy/property-map.html) and a [list of 2026 Rhode Island housing laws](https://political-economy-analysis.github.io/housingpolicy/laws.html). The site's files are in `docs/`. The text below summarizes the website; the site has the figures, sources and page citations.

**Policy question:** What should the Providence City Council do to reduce the share of renter households that spend 30% or more of their income on housing?

**Audience:** the Providence City Council.

## Start here

| You want to… | Go to |
|---|---|
| Read the policy product | The [website](https://political-economy-analysis.github.io/housingpolicy/) (source in `docs/`) |
| See every data source, its link and the date collected | [Data sources and collection dates](#data-sources-and-collection-dates) |
| Find which file or script produced a number in the product | [Where each result comes from](#where-each-result-comes-from) |
| Rebuild the figures, maps and calculator results | [Quick rebuild](#quick-rebuild), then [How to replicate the data collection](#how-to-replicate-the-data-collection) for the downloads |
| See how AI was used | [Step 9: The AI agent](#step-9-the-ai-agent) |

### Repo map

| Path | What it is |
|---|---|
| `docs/` | The website (GitHub Pages): `index.html` (Steps 1–8), `calculator.html`, `property-map.html`, `laws.html`, figures in `docs/figures/`, map data in `docs/data/` |
| `fetch_*.py` | Download data from the Census, BLS, Federal Register and city GIS APIs |
| `make_*.py`, `find_public_parcels.py` | Build statistics, figures and map data from the downloaded files |
| `reproduce_calculator.py` | Prints the vacancy tax calculator's results (Step 5) without a browser |
| `convert_rihousing_export.py` | Cleans the hand-exported RIHousing rent survey |
| `*.csv`, `*.geojson` | Data snapshots used by the scripts (see the sources table for dates) |
| `CODEBOOK_RI_LEGISLATURE.md`, `ri_*` files | 2026 RI public laws: list, full text, housing and rentals coding, the bills page |
| `text-coding/` | Affordability coding of 19 Senate bills (codebook, bill texts, coded spreadsheet) |
| `prompt_history.txt` | Partial log of prompts given to the AI agent |

### Quick rebuild

With the data snapshots in this repo, no downloads, keys or packages are needed. From the repo's root folder:

```bash
python3 make_neighborhood_map.py      # neighborhood stats + docs/data/neighborhoods.js (Figure 5)
python3 find_public_parcels.py        # public_parcels_2026.csv
python3 make_property_map.py          # docs/data/property_layers.js (property map, calculator data)
python3 make_map_preview.py           # docs/img/map-preview.svg
python3 make_figure.py                # Figure 2
python3 make_burden_trend_figure.py   # Figure 3
python3 make_income_rent_figure.py    # Figure 4
python3 make_affordability_figure.py  # Figure 1
python3 reproduce_calculator.py       # Step 5 calculator results
git status                            # should show no changed files
```

On December 9, 2026, running these in a fresh clone reproduced every output file byte for byte, and `reproduce_calculator.py` printed the Step 5 figures (90 households in year 1, 267 in year 10, burden rate 53.4% to 52.7%). `fetch_parcel_shapes.py` is left out because it downloads from the city's GIS.

## Step 1: The problem and its audience

Rent in Providence takes a growing share of household income. In 2024, 53.4% of Providence renter households (about 22,200) paid 30% or more of their income on rent and utilities, up from 46.0% in 2019, and 30.0% paid half or more (ACS 1-year, table B25070). HousingWorks RI's 2026 Housing Fact Book, using the 2020–2024 5-year estimate, puts it at 48% (19,074 renter households). Either way, about half of Providence renters are cost burdened.

- 59% of Providence households rent.
- The average two-bedroom rents for $2,396 a month including utilities, which takes an income of $95,823 to afford. A household earning the county's median renter income can afford about $1,219, roughly half that rent.
- Buying the median single-family home ($447,500) takes an income of $142,349, more than twice the city's median household income of $68,119, so many households keep renting.
- The City Council's 2025 Housing Crisis Task Force, citing Eviction Lab, reports more than 24,000 evictions since March 2020 (not checked against Eviction Lab's data).

**Audience: the Providence City Council.** The Council controls the local tools in this analysis: zoning and permitting rules, any local rent regulation, and the use of city-owned and vacant property.

## Step 2: The data

- **Main source:** U.S. Census Bureau, American Community Survey 1-year estimates, table B25070, for Providence city and the Providence-Warwick metro area, 2010–2025 except 2020 (`acs_rent_burden_providence.csv`). Figure 2 on the website (share burdened, city vs. metro, 2019–2024) is made by `make_figure.py`; Figure 3 (counts of cost-burdened and severely burdened Providence renters, 2010–2025, with margins of error) by `make_burden_trend_figure.py`. The 2025 estimate counts far fewer renter households than 2024 (37,214 vs. 43,560), so its 59.1% share should be read with caution.
- **Renter income vs. rent:** ACS 1-year median renter household income (B25119), household income fifths (B19080), median gross rent (B25064) and rent as a share of renter income (B25071) for Providence city, 2010–2025, in 2025 dollars using the BLS CPI-U (`acs_income_rent_providence.csv`, from `fetch_acs_income.py`). Figure 4, made by `make_income_rent_figure.py`. After inflation, rent rose 1.6% from 2010 to 2019 while median renter income rose 28%; from 2021 to 2025 rent rose 19% while median renter income fell 6% (within its margin of error). These are yearly snapshots of whoever rented, not the same households over time.
- **Providence 2026 Property Tax Roll:** owner-occupancy, building type and assessed value for 44,090 parcels, summarized for the 25 neighborhoods (Figure 5, `make_neighborhood_map.py`) and used to find publicly owned land (`find_public_parcels.py`).
- **HousingWorks RI, 2026 Housing Fact Book:** incomes needed to rent and buy, cost burden, affordable housing stock and permits (`hfb2026_providence.csv`; Figure 1, `make_affordability_figure.py`).
- **RIHousing Annual Rent Survey:** average two-bedroom rent, $2,184 in 2020 (in 2025 dollars) to $2,396 in 2025.
- **Providence Comprehensive Plan** (adopted November 22, 2024), housing chapter, and the **City Council's 2025 Housing Crisis Task Force Report:** used to check each option against existing city policy.
- **RI General Assembly 2026 Public Laws:** the 32 housing laws (16 policies), coded for relevance to rentals.

Background reading from the original proposal. These informed the framing but no number in the analysis depends on them, and the rates below were current when the proposal was written in September 2026:

- Home price costs per month compound with the higher sale price to lead to an 84% increase in monthly homeownership expenses. JCHS State of the Nation’s Housing 2026 [link](https://www.jchs.harvard.edu/state-nations-housing-2026)

- Market yield on a 30 yr us treasury current at 5.3% Fred St louis [link](https://fred.stlouisfed.org/series/dgs30)

- 30 yr fixed rated mortgage at 6.95% Freddie Mac [link](https://www.freddiemac.com/pmms?gad_source=1&gad_campaignid=23396332682&gbraid=0AAAAA-zPkSrIk201EN21nq_kplAH0Ct3E&gclid=Cj0KCQjw8c3VBhCsARIsAA_xJ91xnAz3wDVt7hx9Uq0kDmhGCtbxbnyH2dd_c_w30CSdsCku9ipIihwaAklREALw_wcB)

- Bipartisan housing bill passes see Bipartisan Policy Center [link](https://bipartisanpolicy.org/issue-brief/inside-the-deal-whats-in-the-final-21st-century-road-to-housing-act/)

- Permitting costs key to driving home building costs and delaying projects [link](https://www.nahb.org/advocacy/top-priorities/solving-the-housing-affordability-crisis/housing-affordability-blueprint)

- Census data Providence MSA [link](https://www.census.gov/quickfacts/fact/table/providencecityrhodeisland/PST045225)

- Providence City Local Datasets [link](https://data.providenceri.gov/)

- Federal reserve FRED data for Prov-Warwick MSA [link](https://fred.stlouisfed.org/categories/30880)

- Harvard Joint Center for Housing Studies State of the Nations Housing 2026 [link](https://www.jchs.harvard.edu/state-nations-housing-2026)

- Comparative data from New York compiled by NYU’s Furman Center [link](https://www.furmancenter.org/data-tools-resources/)

## Step 3: Policy alternatives

The state already acted in 2026: it capped parking requirements near transit and revised zoning rules for multifamily housing, but passed no law on rent levels and barred cities from banning short-term rentals on compliant platforms.

- **Option 1: Cut the cost of building.** Work with the state to remove zoning and permitting rules that raise the cost of multifamily housing and slow its construction. *Fit:* strong. The Comprehensive Plan calls for ADUs, "missing middle" housing, faster permitting and transit zoning; the Task Force adds fast-track permitting and lower fees for affordable projects.
- **Option 2: Rent stabilization.** Pass a local ordinance that limits annual rent increases on existing units. *Fit:* recommended for exploration by the Council's Task Force (a CPI-linked cap, small-landlord exemptions, 90 days' notice), but not in the Comprehensive Plan. The Council passed a 4% cap on April 16, 2026; Mayor Smiley vetoed it and the override failed by one vote. Mayor-elect David Morales has pledged to reintroduce it in his first 100 days.
- **Option 3: Vacancy tax and owner partnerships.** Expand the 10% Non-Utilization Tax to habitable homes left empty, as the Council's Task Force recommends (pp. 26–27, citing Vancouver's 3% Empty Homes Tax and Washington, D.C.'s $5 per $100), and use the revenue to work with owners of vacant buildings to turn them into affordable housing: renovation agreements (city grants or loans for rehab in exchange for affordable rents), joint ownership with the Redevelopment Agency, the Housing Trust or nonprofit partners, a tax waiver for owners who convert by a deadline, sale to a public land bank or land trust, and one point of contact at City Hall for permits and repairs. *Fit:* strong. The Comprehensive Plan calls for repair funds paired with rent restrictions (H1.B, H1.C, H1.H), Redevelopment Agency land banking (H1.E) and reuse of old buildings; the Task Force recommends the vacancy tax, a public land bank, social housing and community land trusts. Other funding includes the Providence Housing Trust, CDBG and HOME grants and housing tax credits. The website's [vacancy tax calculator](https://political-economy-analysis.github.io/housingpolicy/calculator.html) estimates the revenue, the homes converted and the effect on rent burden.

## Step 4: Criteria

- **Reduce rent burden.** Minimize the number of renter households paying 30% or more of income on housing.
- **Expand supply.** Maximize the number of high-quality affordable units available.
- **Efficiency.** Minimize the regulatory costs and delays that raise the cost of building.
- **Economies of scale.** Favor approaches whose cost per unit falls as they grow.
- **Equity.** Prioritize benefits for the lowest-income renters and promote inclusive prosperity.
- **Consistency with city plans.** Favor options the Comprehensive Plan already supports; the Task Force report shows which options the Council itself has backed.

## Step 5: Projected outcomes

Each option and a baseline (no new policy) is rated High, Medium or Low on each criterion. High always means the option performs well, so a low cost or a short delay rates High. The website gives the evidence behind every rating.

- **Baseline.** The burden rate stays at or above half of renters: it rose from 43.0% (2021) to 53.4% (2024) under current tools, while rent rose 19% after inflation and the median renter income fell 6% (2021–2025). Permits are near the Housing 2030 target, but their affordability is unknown.
- **Option 1: Cut the cost of building.** More homes and slower rent growth, over several years. New large buildings lower nearby rents 5–7% (Asquith, Mast and Reed 2023); Auckland's 2016 upzoning roughly doubled permits per person within five years and left three-bedroom rents 22–35% lower six years later (Greenaway-McGrevy, working paper). A narrow upzoning in Chicago added no permits in five years (Freemark 2020). Weak on equity unless paired with inclusionary zoning.
- **Option 2: Rent stabilization.** Immediate protection for current tenants, at some cost to supply. In San Francisco, rent control kept covered tenants in place but landlords cut covered rental supply 15% and rents across the city rose about 5% (Diamond, McQuade and Qian 2019); St. Paul's property values fell 6–8% (Ahern and Giacoletti). Providence's ordinance exempts new construction and conversions for 15 years. Not in the Comprehensive Plan.
- **Option 3: Vacancy tax and owner partnerships.** Targeted help for a few hundred households. With the calculator's defaults, 90 households leave cost burden in year 1 and 267 by year 10; the burden rate moves from 53.4% to 52.7%. Vancouver's empty homes fell 36% in the tax's first four years.

## Step 6: Trade-offs

The six criteria count equally. Ratings are compared side by side, not added into a score.

| Option | Reduce burden | Expand supply | Efficiency | Economies of scale | Equity | City plans |
|---|---|---|---|---|---|---|
| Baseline | Low | Medium | Medium | Low | Low | High |
| **1. Cut the cost of building** (primary) | Medium | High | High | High | Low | High |
| 2. Rent stabilization | Medium | Low | Low | High | Medium | Low |
| **3. Vacancy tax and owner partnerships** (supplemental) | Low | Medium | Medium | Low | High | High |

- **Speed against lasting effect.** Rent stabilization acts in year one; new supply takes three to six years but does not depend on enforcement.
- **Protecting tenants against adding homes.** Option 2 slows the supply Option 1 is trying to grow, unless the new-construction exemption is kept.
- **Reach against targeting.** Option 1 reaches the whole market but helps the lowest-income renters last; Option 3 helps exactly the households the Council chooses, but few of them. Each covers the other's weakness.
- **A tax meant to shrink.** Vacancy tax revenue falls as owners fill their buildings, so the partnerships need other funding too.

Option 1 is the only option rated High on supply, efficiency, economies of scale and city plans, and its one Low (equity) is where Option 3 is High, so together they leave no criterion uncovered. Rent stabilization does better only on speed, which is not one of the six criteria.

## Step 7: Recommendation

**Primary: cut the cost of building (Option 1).** Adopt the Task Force's permitting package (fast-track review, lower fees for affordable projects, pre-approved designs, the "Bridge" tax stabilization agreement), allow ADUs and "missing middle" housing citywide with denser building along transit, and pair it with inclusionary zoning so a share of new homes is affordable.

**Supplemental: vacancy tax and owner partnerships (Option 3).** Expand the Non-Utilization Tax to habitable empty homes, spend the revenue on renovation agreements and joint ownership, waive the tax for owners who convert, and set income levels low so the help reaches the renters Option 1 reaches last.

**If rent stabilization returns.** Option 2 rated no better than the baseline on most criteria, so it is not recommended. If the Council passes it under Mayor-elect Morales, keeping the 15-year exemption for new construction and conversions (Sec. 13-78(m)) keeps it from working against Options 1 and 3.

**What this analysis cannot answer:** how much Option 1 would lower Providence rents (the effect sizes come from other cities); how many habitable vacant homes there are (the city's list dates from August 2023); how owners would respond to a vacancy tax (the calculator's 25% take-up and targeting are illustrative); which parcels are rentals ("not owner-occupied" is a stand-in); whether new permits are affordable; whether the 2025 jump to 59.1% is real (small sample); and whether the city can expand the tax without the General Assembly (a legal question). The website's Step 7 explains each.

**Implementation barriers:** time (start with fees and permit review; track the burden rate yearly), neighborhood opposition (pre-approved designs and approval by right, starting on transit corridors), legal authority (ask the City Solicitor whether the Non-Utilization Tax can be expanded by ordinance), enforcement (owner declarations with audits, as in Vancouver), funding (combine the tax with the Housing Trust, CDBG, HOME and tax credits) and conversion cost (start with smaller residential buildings).

## Step 8: Tell the story

The website's Step 8 tells the story to the City Council. Half of Providence's renters (22,192 households in 2024) spend 30% or more of their income on housing, and since 2021 rent has risen 19% after inflation while the median renter's income fell. The cause is a shortage, so the main fix is to make homes cheaper and quicker to build, with a share of them affordable. New supply reaches the lowest-income renters last, so a tax on habitable empty homes pays for turning vacant buildings into affordable homes: about 90 households helped in year 1 and 270 by year 10 at the calculator's defaults. That is small next to 22,000, which is why it is the supplement. If rent stabilization returns, keep its exemption for new construction.

The ask for 2027: introduce fast-track permitting and fee cuts for affordable projects; ask the City Solicitor whether the Non-Utilization Tax can cover habitable empty homes; direct Planning to draft citywide zoning for accessory units and "missing middle" housing with inclusionary requirements; and report the renter burden rate every year.

## Step 9: The AI agent

I used Claude Code as the agent throughout: Claude Sonnet 5.5 from September to October and Claude Opus 5.5 from November on (the model is in each commit's `Co-Authored-By` line).

**Steps given to the agent.** Data collection and the replication steps in this README (Step 2); scraping and first-pass coding of the 2026 RI public laws and the 19 Senate bills, under codebooks I set the categories for; the figures, maps, website and calculator code; and drafts of the outcome ratings, trade-offs and recommendation (Steps 5–7), which I revised. I chose the policy question, the audience, the three options (Option 3 is my idea of pairing the vacancy tax with owner partnerships) and the criteria.

**One example of its limit, what I checked and what I did next.** For Step 6 the agent proposed scoring each option Low = 1 to High = 3 and adding the scores out of 18. A total treats the six criteria as interchangeable and makes a close call look precise, so I told it not to score anything with numbers. Step 6 now compares the High/Medium/Low ratings side by side and explains the trade-offs in words.

**A check of its coding.** I scored the 19 Senate bills in `text-coding/` myself before comparing with the agent's scores (`affordability_coding.xlsx`, columns "Scored Individually" and "Claude score"). We agreed on 14 of 19. On the other 5 (S.5672, S.5673, S.5674, S.5683, S.5689) I coded 1 and the agent coded 0: it applied the codebook's rule against inferring indirect effects more strictly than I did.

**Other limits.** The Providence City Council website and Eviction Lab blocked the agent's automated access, so the Task Force's eviction figure is marked unchecked; RIHousing's Tableau dashboard had to be exported by hand (step 4). The agent also broke the calculator page's layout with a style change, which I caught and had it fix (commit 51fb678), and a review of definitions led to using "30% or more" consistently (commit c49251f).

**What was not checked.** The Housing/Other codes for the 427 public laws and the rentals summaries in `ri_housing_laws_rentals_coding.csv` were assigned by the agent and not hand-checked; the website says so on the bills page. A partial log of my prompts is in `prompt_history.txt`.

## Where each result comes from

| Result in the product | Value | Produced by | From |
|---|---|---|---|
| Renter households paying 30%+ of income, Providence, 2024 | 53.4% (22,192) | `fetch_acs_rent_burden.py` | `acs_rent_burden_providence.csv` |
| Same, 2019 | 46.0% | `fetch_acs_rent_burden.py` | `acs_rent_burden_providence.csv` |
| Paying 50%+, 2024 | 30.0% | `fetch_acs_rent_burden.py` | `acs_rent_burden_providence.csv` |
| Rent +19% and median renter income −6% after inflation, 2021–2025 | | `fetch_acs_income.py` | `acs_income_rent_providence.csv` |
| Figure 1, affordability gap ($2,396 rent; $95,823 income needed; $1,219 affordable) | | `make_affordability_figure.py` | `hfb2026_providence.csv` (Housing Fact Book p. 64, typed in by hand) |
| Figure 2, share burdened, city vs. metro | | `make_figure.py` | `acs_rent_burden_providence.csv` |
| Figure 3, counts burdened 2010–2025 | | `make_burden_trend_figure.py` | `acs_rent_burden_providence.csv` |
| Figure 4, rent vs. renter income | | `make_income_rent_figure.py` | `acs_income_rent_providence.csv` |
| Figure 5, neighborhood map and statistics | | `make_neighborhood_map.py` | `2026_Property_Tax_Roll.csv`, `providence_neighborhoods.geojson` |
| Publicly owned parcels (636) and property map | | `find_public_parcels.py`, `fetch_parcel_shapes.py`, `make_property_map.py` | 2026 tax roll, city GIS layers |
| Vacancy tax calculator results (90 households in year 1, 267 in year 10, 53.4% to 52.7%) | | `docs/calculator.js`; check with `reproduce_calculator.py` | `docs/data/property_layers.js` (722 vacant properties, 1,016 taxable vacant housing units) |
| 16 housing policies (32 laws) from the 2026 session | | see step 11 below | `ri_legislature_public_laws_2026.csv`, `ri_housing_laws_rentals_coding.csv` |
| Literature effect sizes (Asquith et al., Diamond et al., Greenaway-McGrevy, Freemark, Ahern and Giacoletti), Vancouver and D.C. tax rates | | Cited on the website; not computed here | Published studies; Task Force report pp. 26–27 |
| Comprehensive Plan and Task Force references | | Cited by page on the website | PDFs linked in the sources table |

### Calculator default inputs

| Input | Default | Source |
|---|---|---|
| Tax rate | 2% of assessed value per year | Illustrative, between Vancouver's 3% and lower rates; presets for 0.5%, 3% (Vancouver), 5% (D.C.) and 10% (Providence's existing Non-Utilization Tax), Task Force pp. 26–27 |
| Scope | Vacant homes only | Task Force proposes taxing habitable empty homes |
| Collection rate | 100% | Illustrative |
| Owners who rent their empty homes | 25% | Illustrative |
| Household income | $48,760 ($1,219/month affordable × 40) | Housing Fact Book p. 64, median renter |
| Rent | $2,396/month | RIHousing average two-bedroom, 2025 (Fact Book p. 64) |
| Revenue to rent subsidies | 50% | Illustrative |
| Renovation cost per home | $100,000 | Illustrative |
| City share of renovation | 50% | Illustrative |
| Affordability term | 30 years | Illustrative |
| Years projected | 10 | |
| Baseline renters | 43,560 renter households, 1,978 not computed, 22,192 burdened | ACS 2024 B25070 |

## Data sources and collection dates

Most data was collected between September 30 and October 15, 2026; the 2026 tax roll, the city GIS layers and the reports were added December 2, 2026. The files in this repo are snapshots: rerunning the steps below later returns newer data (the FHFA and HUD feeds change daily, and the property tax roll and ACS are updated yearly). To replicate the exact files, use the dates in the table.

| Source | Link | Date collected | File in this repo |
|---|---|---|---|
| FHFA: 100 most recent Federal Register documents (published 2022-06-27 to 2026-09-18) | [Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1), agency `federal-housing-finance-agency` | October 1, 2026 | moved to the `policy-codebook` repo |
| HUD: Federal Register documents published September 1 to October 1, 2026 | [Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1), agency `housing-and-urban-development-department` | October 1, 2026 | not in this repo |
| Providence 2020 Property Tax Roll | [Providence Open Data](https://data.providenceri.gov/Neighborhoods/2020-Property-Tax-Roll/y9h5-fefu) | September 30, 2026 | not in this repo (13.7 MB) |
| Providence 2026 Property Tax Roll (44,090 rows; fiscal year 2026, published October 20, 2026). **Used by all current scripts.** | [Providence Open Data](https://data.providenceri.gov/Finance/2026-Property-Tax-Roll/p9dd-mw2m/about_data) | December 2, 2026 | `2026_Property_Tax_Roll.csv` |
| Providence 2025 Property Tax Roll (44,372 rows; earlier version, kept for reference) | [Providence Open Data](https://data.providenceri.gov/Finance/2025-Property-Tax-Roll/6ub4-iebe/about_data) | October 14, 2026 | `2025_Property_Tax_Roll.csv` |
| Census ACS 1-year: rent burden (B25070), median gross rent (B25064) and renter households (B25003) for Providence city and the Providence-Warwick MSA; 2010-2025 (no 2020 release), with 90% margins of error for the burdened counts | [Census API, ACS 1-year](https://www.census.gov/data/developers/data-sets/acs-1year.html) | October 14, 2026 (2019, 2021-2024); December 9, 2026 (2010-2018, 2025, margins of error; earlier rows unchanged) | `acs_rent_burden_providence.csv` |
| RIHousing Annual Rent Survey: average rent by municipality, 2025 vs. 2020 (39 municipalities) | [RIHousing Rent Survey](https://www.rihousing.com/public-information/rihousing-reports/ri-housing-rent-survey/) | October 14, 2026 | `rihousing_rent_survey_municipal.csv` |
| RI General Assembly: 2026 Public Laws list (427 chapters), coded Housing or Other per `CODEBOOK_RI_LEGISLATURE.md` | [RI Law Revision Office](https://webserver.rilegislature.gov/Lawrevision/plshort/pl2026sub.htm) | October 15, 2026 | `ri_legislature_public_laws_2026.csv` |
| Full text of the 32 RI 2026 public laws coded Housing (16 House/Senate pairs), from each chapter's page | `chapter_url` values in `ri_legislature_public_laws_2026.csv` (e.g. [chapter 242](http://webserver.rilegislature.gov/PublicLaws/law26/law26242.htm)) | October 15, 2026 | `ri_housing_laws_2026.csv` |
| HousingWorks RI at RWU, 2026 Housing Fact Book (July 2026), Providence profile p. 64 and regional page p. 25 | [HousingWorks RI Fact Books](https://www.housingworksri.org/research-policy/publications-reports/fact-books) | December 2, 2026 | `hfb2026_providence.csv` (figures transcribed by hand, with page numbers) |
| City of Providence Comprehensive Plan, chapter 4 Housing (printed pp. 36–45; PDF pages 38–47). Adopted by the City November 22, 2024; approved by the State January 29, 2026. Cited on the website by strategy code (H1–H6) and printed page. | [City of Providence](https://www.providenceri.gov/comp-plan/) | December 2, 2026 | not in this repo (36 MB PDF) |
| Providence City Council, 2025 Housing Crisis Task Force Report (46 pages). Cited on the website by printed page. Its eviction figure (24,000+ since March 2020, citing Eviction Lab) was not checked against Eviction Lab's data, which blocks automated access. The Council seal on the website is cropped from this report's cover. | [City Council Housing Hub](https://council.providenceri.gov/housinghub/) | December 2, 2026 | not in this repo |
| Census ACS 1-year, Providence city, 2010-2025: median household income by tenure (B25119, with margin for renters), household income quintile limits (B19080), median gross rent (B25064, with margin), median gross rent as a share of renter income (B25071); BLS CPI-U, U.S. city average, all items (CUUR0000SA0) | [Census API](https://www.census.gov/data/developers/data-sets/acs-1year.html); [BLS API](https://www.bls.gov/developers/) | December 9, 2026 | `acs_income_rent_providence.csv` |
| U.S. Census Bureau 2024 cartographic boundary county subdivisions (1:500k, RI and MA) and 2024 TIGER/Line area water (Providence, Bristol and Kent counties in RI; Bristol County in MA), for the clean base map | [Census TIGER/Line and cartographic boundary files](https://www2.census.gov/geo/tiger/) | December 6, 2026 | `docs/data/basemap.js` (built by `make_basemap.py`) |
| City of Providence neighborhood boundaries (25 neighborhoods) | [City of Providence GIS layer](https://services6.arcgis.com/wv9mHoqblhTsnqdG/arcgis/rest/services/Providence_Neighborhoods_Basic_Demographics/FeatureServer/0) | December 2, 2026 | `providence_neighborhoods.geojson` |

The Census Rental Housing Finance Survey (RHFS) API was tried and not used: it only publishes national tables (nothing for Providence, Rhode Island or the MSA), and one table alone has about 2.1 million rows.

## How to replicate the data collection

### Requirements

- Python 3.8 or later. Every script except `make_basemap.py` uses only the standard library, so there is nothing to install for them.
- `curl` (preinstalled on macOS and Linux).
- A free [Census API key](https://api.census.gov/data/key_signup.html), only for the ACS step. Census emails an activation link, and the key does not work until you click it. Pass the key as an environment variable so it never goes into the repo.

Run everything from the repo's root folder.

### 1. FHFA and HUD Federal Register documents

No key needed. `fetch_federal_register.py` pages through the [Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1) and writes one CSV row per document. Columns: `publication_date`, `type`, `document_number`, `citation`, `title`, `action`, `abstract`, `docket_ids`, `comments_close_on`, `effective_on`, `html_url`, `pdf_url`.

```bash
# FHFA: the 100 most recent documents
python3 fetch_federal_register.py federal-housing-finance-agency --limit 100 --out fhfa_last100.csv

# HUD: everything published in a date range
python3 fetch_federal_register.py housing-and-urban-development-department \
  --since 2026-09-01 --until 2026-10-01 --out hud_documents.csv
```

Other agencies work the same way. Find the slug at https://www.federalregister.gov/api/v1/agencies.json.

Note: `fhfa_last100.csv` also has three extra columns at the end (`explicit_bill_mention`, `housing_topic_score`, `topic_hits`). They came from a one-off keyword analysis, run while looking for documents related to the bipartisan housing bill. The code for that step was not saved, so those three columns cannot be regenerated from this repo. The first 12 columns can.

### 2. Providence property tax rolls

No key needed. These are Socrata datasets on the city's open data portal. Download any year as a CSV by its dataset ID:

```bash
# 2026 roll (used by the scripts)
curl -L -o 2026_Property_Tax_Roll.csv \
  "https://data.providenceri.gov/api/views/p9dd-mw2m/rows.csv?accessType=DOWNLOAD"

# 2025 roll (kept for reference)
curl -L -o 2025_Property_Tax_Roll.csv \
  "https://data.providenceri.gov/api/views/6ub4-iebe/rows.csv?accessType=DOWNLOAD"

# 2020 roll (not in this repo)
curl -L -o 2020_Property_Tax_Roll.csv \
  "https://data.providenceri.gov/api/views/y9h5-fefu/rows.csv?accessType=DOWNLOAD"
```

The other years' IDs are in the dataset links on the portal (search "Property Tax Roll"). Each file has one row per parcel, including owner names and mailing addresses, which the city publishes as public record.

### 3. ACS rent burden

`fetch_acs_rent_burden.py` queries the ACS 1-year API for Providence city (place 59000 in Rhode Island) and the Providence-Warwick MSA (CBSA 39300), for 2010-2025, and writes `acs_rent_burden_providence.csv`:

```bash
CENSUS_API_KEY=your_key python3 fetch_acs_rent_burden.py
```

How the columns are computed:

- `pct_cost_burdened` is the share of renter households paying 30% or more of income on rent and utilities (B25070 bands 7 to 10).
- `pct_severely_burdened` is the share paying 50% or more (band 10).
- Both exclude households where the rent share could not be computed (band 11), so the denominator is the total (band 1) minus band 11.
- There is no 2020 1-year release, so 2020 is skipped.
- `moe_cost_burdened_30plus` and `moe_severely_burdened_50plus` are 90% margins of error. The 30%+ margin is the Census approximation for a sum: the square root of the sum of the squared margins of bands 7 to 10.
- The metro area was called Providence-New Bedford-Fall River until 2012, so its `geography` name differs in 2010-2012.
- The 2023 MSA figure is 49.9%, the number used in Step 1 above. The 2024 estimate is 52.6%.

To add a year or a place, edit `YEARS` or `GEOS` at the top of the script.

### 3a. Renter income and rent after inflation

```bash
CENSUS_API_KEY=your_key python3 fetch_acs_income.py
python3 make_income_rent_figure.py
```

`fetch_acs_income.py` pulls the income and rent tables above for Providence city, 2010-2025, plus the BLS consumer price index (no key needed for BLS), and writes `acs_income_rent_providence.csv`. Every dollar column has a `_2025usd` twin converted with the annual average CPI-U. BLS published no October 2025 index (federal shutdown), so the 2025 average uses the other 11 months. `make_income_rent_figure.py` writes `docs/figures/income_vs_rent.svg` (Figure 4): median rent and median renter income indexed to 2010 = 100, with the renter income margin of error as a band.

### 4. RIHousing rent survey (manual download, then a script)

RIHousing publishes this data only as an interactive Tableau dashboard, and Tableau blocks scripted downloads, so the export has to be done by hand in a browser:

1. Open the [RIHousing Rent Survey page](https://www.rihousing.com/public-information/rihousing-reports/ri-housing-rent-survey/) and scroll to the dashboard.
2. Choose the view that lists average rent by municipality with the 2025 and 2020 columns.
3. Click Download in the toolbar below the dashboard, then Data or Crosstab, then CSV. Save the file as `Municipal.csv`.
4. Convert it: `python3 convert_rihousing_export.py Municipal.csv rihousing_rent_survey_municipal.csv`

The export is UTF-16 and tab-separated, with values like `$2,396` and `+ $212`. The script turns it into a plain UTF-8 CSV with the columns `municipality`, `avg_rent_2025`, `avg_rent_2020`, `change_2020_2025`. Municipalities with no data in the export are left blank.

Caveat: the dashboard filter settings used for this export (for example the bedroom size) were not recorded, so the file's rent figures are not labeled by unit size. The same page also links a short PDF memo, "2025 Rent Survey Findings", with statewide summary figures.

### 5. Neighborhood statistics and the website map

Download the neighborhood boundaries (no key needed):

```bash
curl -o providence_neighborhoods.geojson \
  "https://services6.arcgis.com/wv9mHoqblhTsnqdG/arcgis/rest/services/Providence_Neighborhoods_Basic_Demographics/FeatureServer/0/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=geojson"
```

Then build the statistics from the 2026 tax roll:

```bash
python3 make_neighborhood_map.py
```

This puts each residential parcel in its neighborhood using the parcel's location. It writes `providence_neighborhood_stats_2026.csv` and `docs/data/neighborhoods.js`, which is the data for the map on the website. The definitions are at the top of the script. "Not owner-occupied" means the parcel does not get the owner-occupied tax rate (levy code `NO01` or `NOO2-5`). It is a proxy for rental property, not a count of rented units. The boundary file is simplified, so parcels up to 150 m outside a boundary are assigned to the nearest neighborhood. The 2026 roll renamed its columns and reworded the class descriptions (for example `SHORT_DESC` became `CLASS DESCRIP`, and owner names are one `OWNER` field), so the scripts match property types on the `CLASS` code, which did not change. The script prints how many parcels it matched, assigned to the nearest neighborhood, or skipped.

The older `providence_assessed_value_by_neighborhood.csv` was made from the 2020 tax roll, and its code was not saved.

### 6. Website figure

```bash
python3 make_figure.py
```

This writes `docs/figures/cost_burden.svg` from `acs_rent_burden_providence.csv`.

```bash
python3 make_burden_trend_figure.py
```

This writes `docs/figures/burden_trend.svg` (Figure 3): the counts of Providence renter households paying 30% or more and 50% or more of income on rent, 2010-2025, with margin-of-error bands. The table under the figure on the website was filled in from the same CSV.

### 7. Website copy of the bills page

`docs/laws.html` is a copy of `ri_rental_housing_bills.html`, with the website's colors and a link back to the proposal, so GitHub Pages can serve it. If you change the original, copy it into `docs/` again.

### 8. Publicly owned parcels (city, PRA, Public Buildings Authority, Housing Authority)

**Step 8a: find them in the tax roll (no download needed):**

```bash
python3 find_public_parcels.py
```

This finds parcels in `2026_Property_Tax_Roll.csv` owned by the City of Providence, the Providence Redevelopment Agency (PRA), the Providence Public Buildings Authority, the Providence Housing Authority and the Water Board. It matches on owner name, and for blank owner names on a mailing address at City Hall. It writes `public_parcels_2026.csv` with each parcel's neighborhood, land and building value. "Land only" means a building value of $0. That includes parks, playgrounds and slivers, so it is not the same as developable land. The script also prints owner names that look public but were not matched. The I-195 Redevelopment District (state), the RI Public Buildings Authority (state) and private companies with "Redevelopment" in their name are left out on purpose.

**Step 8b: download their outlines from the city's GIS:**

```bash
python3 fetch_parcel_shapes.py
```

This writes `public_parcel_shapes.geojson`. The join key is the tax roll's `TAX_MAP` without dashes, which equals `MAP_PAR_ID` in the city's `Parcels_with_CAMA` layer (for example `090-0149-0000` becomes `09001490000`). The tax roll's location points are street-address points, not points inside the parcel, so a spatial join does not work. On December 2, 2026, 624 of 636 parcels had an outline.

**Step 8c: two more city GIS layers.** These are on the City of Providence ArcGIS account, not the open data portal. No key is needed. Both were downloaded December 2, 2026.

```bash
BASE="https://services6.arcgis.com/wv9mHoqblhTsnqdG/arcgis/rest/services"

# PRA properties with status and notes (35 parcels; layer updated Feb 2024)
curl -o pra_properties.geojson "$BASE/PRA_Properties/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson"

# Vacant buildings, mostly privately owned (722 properties; layer updated Aug 2023)
curl -o vacant_properties.geojson "$BASE/Vacant_Properties_Layer/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&resultRecordCount=2000&f=geojson"
```

### 9. Full-screen public property map

```bash
python3 make_property_map.py
```

This combines `public_parcels_2026.csv`, `public_parcel_shapes.geojson`, `pra_properties.geojson` and `vacant_properties.geojson` into `docs/data/property_layers.js`, the data for `docs/property-map.html`. Owners and values come from the 2026 tax roll. Parcels with no outline are drawn as dots. Four Redevelopment Agency sites (168 and 170 Rugby St, 33 and 41 Portland St) are placed outside Providence in the city's layer, so the script moves them to the 2026 tax roll location for the same address. Owner names of the vacant buildings are left out of the website on purpose. The default base map is the clean map from step 9a; the map's Base map menu also offers Esri, CARTO, OpenStreetMap and satellite tiles, none of which need an API key.

### 9a. Clean base map

`docs/data/basemap.js` draws land, water and town outlines around Providence from U.S. Census Bureau files, so the property map's default base map needs no outside tile server. Providence is white, other towns gray, and water blue. The file was built for the team homelessness project on December 6, 2026 and copied here. To rebuild it, download these files from https://www2.census.gov/geo/tiger/ into one folder, keeping them zipped:

- `GENZ2024/shp/cb_2024_44_cousub_500k.zip` and `cb_2024_25_cousub_500k.zip` (Rhode Island and Massachusetts towns)
- `TIGER2024/AREAWATER/tl_2024_44007_areawater.zip`, `tl_2024_44001_areawater.zip`, `tl_2024_44003_areawater.zip` and `tl_2024_25005_areawater.zip` (water areas)

```bash
pip install pyshp shapely
python3 make_basemap.py path/to/census_zips
```

Unlike the other scripts, this one needs those two packages.

### 10. Affordability gap figure (Housing Fact Book)

```bash
python3 make_affordability_figure.py
```

This writes `docs/figures/affordability_gap.svg` from `hfb2026_providence.csv`. The figures in that CSV were typed in by hand from the 2026 Housing Fact Book, and each row gives the page number, so check against the PDF if the report is revised. The report's rents come from the RIHousing rent survey (CoStar data on large, professionally managed buildings) and include utilities. The 2020 rent is in 2025 dollars. Renter income and wages are Providence County figures.

**Full rebuild, in order:** `make_neighborhood_map.py`, `find_public_parcels.py`, `fetch_parcel_shapes.py`, `make_property_map.py`, `make_map_preview.py`, `make_figure.py`, `make_burden_trend_figure.py`, `make_income_rent_figure.py`, `make_affordability_figure.py`, `reproduce_calculator.py`. Install the packages in `requirements.txt` only to rebuild the base map (step 9a).

### 10a. Homepage map preview

```bash
python3 make_map_preview.py
```

This draws `docs/img/map-preview.svg`, the small map on the homepage card that links to the property map, from `docs/data/neighborhoods.js` and `docs/data/property_layers.js`. Run it after steps 5 and 9.

### 10b. Vacancy tax calculator results

The calculator runs in the browser (`docs/calculator.js`), so its numbers are reproduced by opening `docs/calculator.html` and leaving the inputs at their defaults, or without a browser:

```bash
python3 reproduce_calculator.py             # defaults: the Step 5 numbers
python3 reproduce_calculator.py --rate 3    # any input can be changed; see --help
```

`reproduce_calculator.py` is a line-by-line port of the calculator's model and reads the same data file. If you change one, change the other. The default inputs and their sources are in [Calculator default inputs](#calculator-default-inputs).

### 11. RI General Assembly 2026 public laws (AI-assisted coding)

These files were made by the AI agent in a chat session on October 15, 2026 (Claude Sonnet 5.5), not by a saved script, so they cannot be regenerated by running code. The session logs no longer exist. To replicate, repeat the steps, and expect small differences in AI-written codes and summaries.

1. **List** (`ri_legislature_public_laws_2026.csv`, 427 chapters): scraped from the [2026 public laws list](https://webserver.rilegislature.gov/Lawrevision/plshort/pl2026sub.htm), one row per chapter with its bill number, title, enactment date and chapter page link.
2. **Housing/Other code** (`codebook_code`): assigned by the agent from each law's title using `CODEBOOK_RI_LEGISLATURE.md`, before the full texts were downloaded. Result: 32 Housing, 395 Other. The codes were not hand-checked.
3. **Full text** (`ri_housing_laws_2026.csv`): for the 32 Housing chapters, the agent downloaded each `chapter_url` page and kept the act title, sponsors, dates and text.
4. **Rentals coding** (`ri_housing_laws_rentals_coding.csv`): the agent read each full text and wrote `rentals_code`, `text_summary` and `rental_market_relevance`. The `rental_relevance` column was the agent's own label, not defined in a codebook, and its values are not consistent (for example both "None" and "None/indirect"); the website uses only the summaries and the Rentals code. The rentals codebook, `CODEBOOK_RENTALS.md`, is in the [policy-codebook](https://github.com/political-economy-analysis/policy-codebook) repo.
5. **Bills page** (`ri_rental_housing_bills.html`, October 21): an HTML table built from the rentals coding file; `docs/laws.html` is the website copy (step 7). The summaries are labeled as AI-assisted on the page.

### 12. Affordability coding of 19 Senate bills (`text-coding/`)

A class exercise on October 28, 2026. The 19 bills are S.5671–S.5690 introduced September 30, 2026 (S.5677 was not downloaded), saved as HTML from [GovInfo](https://www.govinfo.gov/app/collection/bills) in `text-coding/senate_bills/`. I set the 1/0/−1 scale; the agent wrote the coding rules in `CODEBOOK_AFFORDABILITY.md` and scored each bill ("Claude score" in `affordability_coding.xlsx`). I scored them independently ("Scored Individually"). We agreed on 14 of 19; see [Step 9](#step-9-the-ai-agent).

### 13. Files kept for the record, not used by the current analysis

- `College_Hill_vs_Smith_Hill.pdf` and `providence_assessed_value_by_neighborhood.csv`/`.xlsx` (September 30, 2026): an early exploration. The agent averaged assessed values by neighborhood from the 2020 tax roll (residential = Single Family, 2-5 Family and Residential Condo) and wrote the PDF from two agent summaries of the neighborhoods. The code was not saved. The current neighborhood figures come from `make_neighborhood_map.py` and the 2026 roll.
- `fhfa_last100.csv` extra columns (now in the policy-codebook repo): see step 1.

### After refreshing any file

Update the "Date collected" column in the table above.
