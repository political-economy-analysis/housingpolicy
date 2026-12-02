**Prof. Zhang—Individual Policy Analysis**

**Last updated: December 2, 2026**

**Alexander McAllister**

# Providence Rental Market

**Project website:** https://political-economy-analysis.github.io/housingpolicy/ presents this proposal (problem and audience, data with figures and an interactive neighborhood map, policy alternatives, and criteria), plus a [full-screen map of publicly owned land](https://political-economy-analysis.github.io/housingpolicy/property-map.html) and a [list of 2026 Rhode Island housing laws](https://political-economy-analysis.github.io/housingpolicy/laws.html). The site's files are in `docs/`. The text below summarizes the website; the site has the figures, sources and page citations.

**Policy question:** What should the Providence City Council do to reduce the share of renter households that spend more than 30% of their income on housing?

## Step 1: The problem and its audience

Rent in Providence takes a growing share of household income. In 2024, 53.4% of Providence renter households (about 22,200) paid 30% or more of their income on rent and utilities, up from 46.0% in 2019, and 30.0% paid half or more (ACS 1-year, table B25070). HousingWorks RI's 2026 Housing Fact Book, using the 2020–2024 5-year estimate, puts it at 48% (19,074 renter households). Either way, about half of Providence renters are cost burdened.

- 59% of Providence households rent.
- The average two-bedroom rents for $2,396 a month including utilities, which takes an income of $95,823 to afford. A household earning the county's median renter income can afford about $1,219, roughly half that rent.
- Buying the median single-family home ($447,500) takes an income of $142,349, more than twice the city's median household income of $68,119, so many households keep renting.
- The City Council's 2025 Housing Crisis Task Force, citing Eviction Lab, reports more than 24,000 evictions since March 2020 (not checked against Eviction Lab's data).

**Audience: the Providence City Council.** The Council controls the local tools in this analysis: zoning and permitting rules, any local rent regulation, and the use of city-owned and vacant property.

## Step 2: The data

- **Main source:** U.S. Census Bureau, American Community Survey 1-year estimates, table B25070, for Providence city and the Providence-Warwick metro area, 2019 and 2021–2024 (`acs_rent_burden_providence.csv`). Figure 2 on the website, made by `make_figure.py`.
- **Providence 2026 Property Tax Roll:** owner-occupancy, building type and assessed value for 44,090 parcels, summarized for the 25 neighborhoods (Figure 3, `make_neighborhood_map.py`) and used to find publicly owned land (`find_public_parcels.py`).
- **HousingWorks RI, 2026 Housing Fact Book:** incomes needed to rent and buy, cost burden, affordable housing stock and permits (`hfb2026_providence.csv`; Figure 1, `make_affordability_figure.py`).
- **RIHousing Annual Rent Survey:** average two-bedroom rent, $2,184 in 2020 (in 2025 dollars) to $2,396 in 2025.
- **Providence Comprehensive Plan** (adopted November 22, 2024), housing chapter, and the **City Council's 2025 Housing Crisis Task Force Report:** used to check each option against existing city policy.
- **RI General Assembly 2026 Public Laws:** the 32 housing laws (16 policies), coded for relevance to rentals.

Background sources from the original proposal:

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
- **Option 2: Rent stabilization.** Pass a local ordinance that limits annual rent increases on existing units. *Fit:* recommended for exploration by the Council's Task Force (a CPI-linked cap, small-landlord exemptions, 90 days' notice), but not in the Comprehensive Plan.
- **Option 3: Convert vacant buildings.** Combine public funds and private investment to renovate the city's old industrial and vacant buildings into affordable housing. *Fit:* strong. The plan calls for Redevelopment Agency land banking and reuse of old buildings; the Task Force recommends a public land bank and a public list of city-owned sites. Funding tools include the Providence Housing Trust, CDBG and HOME grants and housing tax credits.

## Step 4: Criteria

- **Reduce rent burden.** Minimize the number of renter households paying 30% or more of income on housing.
- **Expand supply.** Maximize the number of high-quality affordable units available.
- **Efficiency.** Minimize the regulatory costs and delays that raise the cost of building.
- **Economies of scale.** Favor approaches whose cost per unit falls as they grow.
- **Equity.** Prioritize benefits for the lowest-income renters and promote inclusive prosperity.
- **Consistency with city plans.** Favor options the Comprehensive Plan already supports; the Task Force report shows which options the Council itself has backed.

## Steps 5–8 (final project)

Project the outcomes, confront the trade-offs, decide, and tell the story. To be completed for the final project.

## Data sources and collection dates

Most data was collected between September 30 and October 15, 2026; the 2026 tax roll, the city GIS layers and the reports were added December 2, 2026. The files in this repo are snapshots: rerunning the steps below later returns newer data (the FHFA and HUD feeds change daily, and the property tax roll and ACS are updated yearly). To replicate the exact files, use the dates in the table.

| Source | Link | Date collected | File in this repo |
|---|---|---|---|
| FHFA: 100 most recent Federal Register documents (published 2022-06-27 to 2026-09-18) | [Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1), agency `federal-housing-finance-agency` | October 1, 2026 | moved to the `policy-codebook` repo |
| HUD: Federal Register documents published September 1 to October 1, 2026 | [Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1), agency `housing-and-urban-development-department` | October 1, 2026 | not in this repo |
| Providence 2020 Property Tax Roll | [Providence Open Data](https://data.providenceri.gov/Neighborhoods/2020-Property-Tax-Roll/y9h5-fefu) | September 30, 2026 | not in this repo (13.7 MB) |
| Providence 2026 Property Tax Roll (44,090 rows; fiscal year 2026, published October 20, 2026). **Used by all current scripts.** | [Providence Open Data](https://data.providenceri.gov/Finance/2026-Property-Tax-Roll/p9dd-mw2m/about_data) | December 2, 2026 | `2026_Property_Tax_Roll.csv` |
| Providence 2025 Property Tax Roll (44,372 rows; earlier version, kept for reference) | [Providence Open Data](https://data.providenceri.gov/Finance/2025-Property-Tax-Roll/6ub4-iebe/about_data) | October 14, 2026 | `2025_Property_Tax_Roll.csv` |
| Census ACS 1-year: rent burden (B25070), median gross rent (B25064) and renter households (B25003) for Providence city and the Providence-Warwick MSA; 2019 and 2021-2024 | [Census API, ACS 1-year](https://www.census.gov/data/developers/data-sets/acs-1year.html) | October 14, 2026 | `acs_rent_burden_providence.csv` |
| RIHousing Annual Rent Survey: average rent by municipality, 2025 vs. 2020 (39 municipalities) | [RIHousing Rent Survey](https://www.rihousing.com/public-information/rihousing-reports/ri-housing-rent-survey/) | October 14, 2026 | `rihousing_rent_survey_municipal.csv` |
| RI General Assembly: 2026 Public Laws list (427 chapters), coded Housing or Other per `CODEBOOK_RI_LEGISLATURE.md` | [RI Law Revision Office](https://webserver.rilegislature.gov/Lawrevision/plshort/pl2026sub.htm) | October 15, 2026 | `ri_legislature_public_laws_2026.csv` |
| Full text of the 32 RI 2026 public laws coded Housing (16 House/Senate pairs), from each chapter's page | `chapter_url` values in `ri_legislature_public_laws_2026.csv` (e.g. [chapter 242](http://webserver.rilegislature.gov/PublicLaws/law26/law26242.htm)) | October 15, 2026 | `ri_housing_laws_2026.csv` |
| HousingWorks RI at RWU, 2026 Housing Fact Book (July 2026), Providence profile p. 64 and regional page p. 25 | [HousingWorks RI Fact Books](https://www.housingworksri.org/research-policy/publications-reports/fact-books) | December 2, 2026 | `hfb2026_providence.csv` (figures transcribed by hand, with page numbers) |
| City of Providence Comprehensive Plan, chapter 4 Housing (printed pp. 36–45; PDF pages 38–47). Adopted by the City November 22, 2024; approved by the State January 29, 2026. Cited on the website by strategy code (H1–H6) and printed page. | [City of Providence](https://www.providenceri.gov/comp-plan/) | December 2, 2026 | not in this repo (36 MB PDF) |
| Providence City Council, 2025 Housing Crisis Task Force Report (46 pages). Cited on the website by printed page. Its eviction figure (24,000+ since March 2020, citing Eviction Lab) was not checked against Eviction Lab's data, which blocks automated access. The Council seal on the website is cropped from this report's cover. | [City Council Housing Hub](https://council.providenceri.gov/housinghub/) | December 2, 2026 | not in this repo |
| City of Providence neighborhood boundaries (25 neighborhoods) | [City of Providence GIS layer](https://services6.arcgis.com/wv9mHoqblhTsnqdG/arcgis/rest/services/Providence_Neighborhoods_Basic_Demographics/FeatureServer/0) | December 2, 2026 | `providence_neighborhoods.geojson` |

The Census Rental Housing Finance Survey (RHFS) API was tried and not used: it only publishes national tables (nothing for Providence, Rhode Island or the MSA), and one table alone has about 2.1 million rows.

## How to replicate the data collection

### Requirements

- Python 3.8 or later. Every script uses only the standard library, so there is nothing to install.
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

`fetch_acs_rent_burden.py` queries the ACS 1-year API for Providence city (place 59000 in Rhode Island) and the Providence-Warwick MSA (CBSA 39300), for 2019 and 2021-2024, and writes `acs_rent_burden_providence.csv`:

```bash
CENSUS_API_KEY=your_key python3 fetch_acs_rent_burden.py
```

How the columns are computed:

- `pct_cost_burdened` is the share of renter households paying 30% or more of income on rent and utilities (B25070 bands 7 to 10).
- `pct_severely_burdened` is the share paying 50% or more (band 10).
- Both exclude households where the rent share could not be computed (band 11), so the denominator is the total (band 1) minus band 11.
- There is no 2020 1-year release, so 2020 is skipped.
- The 2023 MSA figure is 49.9%, the number used in Step 1 above. The 2024 estimate is 52.6%.

To add a year or a place, edit `YEARS` or `GEOS` at the top of the script.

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

This combines `public_parcels_2026.csv`, `public_parcel_shapes.geojson`, `pra_properties.geojson` and `vacant_properties.geojson` into `docs/data/property_layers.js`, the data for `docs/property-map.html`. Owners and values come from the 2026 tax roll. Parcels with no outline are drawn as dots. Four Redevelopment Agency sites (168 and 170 Rugby St, 33 and 41 Portland St) are placed outside Providence in the city's layer, so the script moves them to the 2026 tax roll location for the same address. Owner names of the vacant buildings are left out of the website on purpose. The basemap is Esri's Light Gray Canvas, which needs no API key.

### 10. Affordability gap figure (Housing Fact Book)

```bash
python3 make_affordability_figure.py
```

This writes `docs/figures/affordability_gap.svg` from `hfb2026_providence.csv`. The figures in that CSV were typed in by hand from the 2026 Housing Fact Book, and each row gives the page number, so check against the PDF if the report is revised. The report's rents come from the RIHousing rent survey (CoStar data on large, professionally managed buildings) and include utilities. The 2020 rent is in 2025 dollars. Renter income and wages are Providence County figures.

**Full rebuild, in order:** `make_neighborhood_map.py`, `find_public_parcels.py`, `fetch_parcel_shapes.py`, `make_property_map.py`, `make_figure.py`, `make_affordability_figure.py`.

### After refreshing any file

Update the "Date collected" column in the table above.
