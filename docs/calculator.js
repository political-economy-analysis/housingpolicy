// Vacancy tax calculator for the Providence rental market (Option 3: convert vacant buildings).
// Question: how much can a tax on vacant property cut the number of cost-burdened renter households?
// Needs PROPERTY (data/property_layers.js). Used by calculator.html.
//
// Three channels:
//   1. The tax raises revenue from vacant property (share of assessed value, times the share collected).
//   2. Some owners respond by renting their empty homes at market rent. These homes add supply but
//      stop paying the tax. Their effect on rents is not counted in the burden figures.
//   3. The revenue is split between rent subsidies (closing the gap between rent and 30% of income)
//      and partnerships with owners (renovation agreements, joint ownership): the city pays its share
//      of the rehab cost, the owner the rest, and the home rents at 30% of the target income.
(function () {
  if (typeof PROPERTY === "undefined") return;
  const $ = id => document.getElementById(id);
  const usd = v => "$" + Math.round(v).toLocaleString();
  const int = v => Math.round(v).toLocaleString();
  const pct = (v, d = 1) => (v * 100).toFixed(d) + "%";
  const num = id => Math.max(0, Number($(id).value) || 0);
  const line = (a, b, cls) => `<div${cls ? ` class="${cls}"` : ""}><span>${a}</span><b>${b}</b></div>`;

  // Renter households in Providence, ACS 2024 1-year, table B25070 (acs_rent_burden_providence.csv).
  // The denominator leaves out the 1,978 households whose rent share could not be computed.
  const ACS = { renters: 43560, computed: 43560 - 1978, burdened: 22192 };

  // ---- Which vacant properties can be taxed ----
  // Applied in this order, each property counted under the first rule it meets.
  const RES_USES = new Set(["Single Family", "2-5 Family", "Residential Condo", "Apartments", "Combination"]);
  const EXEMPT_USES = new Set(["Vote of City", "School", "Church", "Charitable", "Municipal"]);
  const isRes = v => RES_USES.has(v.use);
  const dropped = { noValue: [], exempt: [], tsa: [], dup: [] };
  const seen = new Set();
  const TAXABLE = [];
  PROPERTY.vacant.forEach(v => {
    if (!v.total) return dropped.noValue.push(v);
    if (EXEMPT_USES.has(v.use)) return dropped.exempt.push(v);
    // Tax stabilization agreements: taxes already set by contract with the city
    if (v.use === "TSA") return dropped.tsa.push(v);
    const k = v.addr + "|" + v.total;
    if (seen.has(k)) return dropped.dup.push(v);
    seen.add(k);
    TAXABLE.push(v);
  });
  const RES = TAXABLE.filter(isRes);
  const LOTS = TAXABLE.filter(v => !(v.units > 0));
  const sum = (list, f) => list.reduce((a, v) => a + (f(v) || 0), 0);
  const RES_VALUE = sum(RES, v => v.total);
  const RES_UNITS = sum(RES, v => v.units);

  // ---- Presets ----
  // Monthly payment a household can make at 30% of income (HousingWorks RI 2026 Fact Book, p. 64)
  const INCOMES = { minwage: 731 * 40, renter: 1219 * 40, private: 1751 * 40 };
  const RENTS = { avg2br: 2396, acsMedian: 1429 };

  $("hhType").addEventListener("change", () => {
    const k = $("hhType").value;
    if (INCOMES[k]) $("income").value = INCOMES[k];
    draw();
  });
  $("income").addEventListener("input", () => { $("hhType").value = "custom"; });
  $("rentType").addEventListener("change", () => {
    const k = $("rentType").value;
    if (RENTS[k]) $("rent").value = RENTS[k];
    draw();
  });
  $("rent").addEventListener("input", () => { $("rentType").value = "custom"; });
  document.querySelectorAll("[data-rate]").forEach(b => b.addEventListener("click", () => {
    $("vtRate").value = b.dataset.rate;
    draw();
  }));

  function inputs() {
    return {
      rate: num("vtRate") / 100,
      scope: $("vtScope").value,
      collect: Math.min(100, num("vtCollect")) / 100,
      take: Math.min(100, num("ownTake")) / 100,
      income: num("income"),
      rent: num("rent"),
      subShare: Math.min(100, num("subShare")) / 100,
      rehab: num("rehab"),
      cityShare: Math.min(100, Math.max(1, num("cityShare"))) / 100,
      covenant: Math.max(1, num("covenant")),
      years: Math.min(30, Math.max(1, Math.round(num("years")) || 1)),
    };
  }

  function compute() {
    const p = inputs();
    const list = p.scope === "res" ? RES : TAXABLE;
    const otherValue = p.scope === "res" ? 0 : sum(list, v => v.total) - RES_VALUE;
    const valuePerHome = RES_UNITS ? RES_VALUE / RES_UNITS : 0;
    const grossRevenue = (otherValue + RES_VALUE) * p.rate * p.collect;

    // Channel 2: owners who rent their empty homes at market rent leave the tax base
    const returned = Math.round(RES_UNITS * p.take);

    // Channel 3: rent subsidies and renovation, year by year
    const affordable = (p.income * 0.3) / 12;     // monthly rent at 30% of income
    const gap = Math.max(0, p.rent - affordable); // monthly subsidy to reach 30%
    const burdened = gap > 0;
    let vacant = RES_UNITS - returned, bank = 0;
    const renovated = [], rows = [];
    for (let t = 1; t <= p.years; t++) {
      const value = otherValue + vacant * valuePerHome;
      const revenue = value * p.rate * p.collect;
      const subFunds = revenue * p.subShare;
      bank += revenue - subFunds;
      const subsidized = burdened ? Math.floor(subFunds / (gap * 12)) : 0;
      // The city pays its share of each renovation; leftover money carries to the next year
      const cityCost = p.rehab * p.cityShare;
      const newReno = cityCost > 0 ? Math.min(vacant, Math.floor(bank / cityCost)) : 0;
      bank -= newReno * cityCost;
      // Renovation takes a year; units stay affordable for the covenant term
      let active = 0;
      for (let s = Math.max(0, t - 1 - p.covenant); s < t - 1; s++) active += renovated[s];
      renovated.push(newReno);
      vacant -= newReno; // renovated homes stop paying the tax from next year
      const affordableHomes = burdened ? active : 0;
      const lifted = Math.min(ACS.burdened, subsidized + affordableHomes);
      rows.push({ t, revenue, subsidized, newReno, active, lifted,
        burdenRate: (ACS.burdened - lifted) / ACS.computed });
    }
    return { p, list, otherValue, grossRevenue, returned, affordable, gap, burdened, rows,
      valuePerHome, vacantLeft: vacant };
  }

  function draw() {
    const r = compute(), p = r.p, y1 = r.rows[0], yN = r.rows[r.rows.length - 1];
    const listValue = sum(r.list, v => v.total);

    $("vtOut").innerHTML =
      line("Properties taxed", int(r.list.length)) +
      line("Total assessed value", usd(listValue)) +
      line("Vacant homes in the tax base", int(RES_UNITS)) +
      line("Average tax per property", usd(r.list.length ? r.grossRevenue / r.list.length : 0)) +
      line("Revenue per year, before owners respond", usd(r.grossRevenue), "big");

    $("ownOut").innerHTML =
      line("Homes returned to the market", int(r.returned)) +
      line("As a share of Providence's renter households", pct(r.returned / ACS.renters, 2)) +
      line("Tax those owners no longer pay", usd(r.grossRevenue - y1.revenue)) +
      line("Revenue in year 1, after owners respond", usd(y1.revenue), "big");

    const subPerYear = r.gap * 12;
    const renoPerYear = (p.rehab * p.cityShare) / p.covenant;
    $("useOut").innerHTML =
      line("Rent the household can afford (30% of income)", usd(r.affordable) + "/mo") +
      line("Subsidy needed per household", r.burdened ? usd(r.gap) + "/mo" : "none") +
      line("Households subsidized, year 1", int(y1.subsidized)) +
      line("City cost per partnership home", usd(p.rehab * p.cityShare)) +
      line("Homes converted through partnerships, year 1", int(y1.newReno)) +
      line("Cost per household per year: subsidy", r.burdened ? usd(subPerYear) : "n/a") +
      line("City cost per household per year: partnership", usd(renoPerYear)) +
      line(`Affordable homes in use by year ${p.years}`, int(yN.active), "big");

    const head = $("resHeadline");
    if (!r.burdened) {
      head.className = "bal-headline short";
      head.innerHTML = `At ${usd(p.rent)} a month, a household earning ${usd(p.income)} a year pays no more than 30% of its income, so it is not cost burdened and the program has no one to lift. Raise the rent or lower the income.`;
    } else {
      head.className = "bal-headline";
      head.innerHTML = `In year 1 the tax raises <b>${usd(y1.revenue)}</b> and lifts about <b>${int(y1.lifted)}</b> of Providence's ${int(ACS.burdened)} cost-burdened renter households out of cost burden. ` +
        (p.years > 1 ? `By year ${p.years}, about <b>${int(yN.lifted)}</b> a year, as homes converted through partnerships come into use. ` : "") +
        `The citywide burden rate would move from <b>${pct(ACS.burdened / ACS.computed)}</b> to <b>${pct(yN.burdenRate)}</b>.`;
    }

    $("resOut").innerHTML = line("Households lifted out of cost burden, year 1", int(y1.lifted)) +
      line(`Households lifted out of cost burden, year ${p.years}`, int(yN.lifted)) +
      line("Market-rate homes returned (not counted above)", int(r.returned)) +
      line(`Burden rate, year ${p.years} (now ${pct(ACS.burdened / ACS.computed)})`, pct(yN.burdenRate), "big");

    $("yearTable").innerHTML =
      `<thead><tr><th scope="col">Year</th><th scope="col">Tax revenue</th><th scope="col">Households subsidized</th><th scope="col">Homes converted</th><th scope="col">Converted homes in use</th><th scope="col">Households lifted</th><th scope="col">Burden rate</th></tr></thead><tbody>` +
      r.rows.map(x => `<tr><td>${x.t}</td><td>${usd(x.revenue)}</td><td>${int(x.subsidized)}</td><td>${int(x.newReno)}</td><td>${int(x.active)}</td><td>${int(x.lifted)}</td><td>${pct(x.burdenRate)}</td></tr>`).join("") +
      `</tbody>`;
  }

  // ---- What was left out, computed from the data ----
  const val = list => usd(sum(list, v => v.total));
  const units = list => int(sum(list, v => v.units));
  const provPlace = dropped.exempt.filter(v => v.use === "Vote of City");
  $("dataNotes").innerHTML = `
    <li><strong>${int(PROPERTY.vacant.length)}</strong> properties are on the city's vacant-property list. <strong>${int(TAXABLE.length)}</strong> can be taxed after the steps below; <strong>${int(RES.length)}</strong> of them are homes (${int(RES_UNITS)} housing units, ${val(RES)} assessed).</li>
    <li><strong>No assessed value:</strong> ${int(dropped.noValue.length)} entries do not match a parcel on the 2026 tax roll, so there is no value to tax.</li>
    <li><strong>Tax-exempt or set by Council vote:</strong> ${int(dropped.exempt.length)} entries owned by schools, churches, charities or the city, or taxed under a Council-approved agreement (${val(dropped.exempt)}). This includes the Providence Place mall, listed ${provPlace.length} times at ${usd(provPlace[0] ? provPlace[0].total : 0)} each under a special tax agreement.</li>
    <li><strong>Tax stabilization agreements:</strong> ${int(dropped.tsa.length)} properties (${units(dropped.tsa)} units, ${val(dropped.tsa)}) whose taxes are set by contract with the city. A new tax would conflict with those agreements, so they are left out.</li>
    <li><strong>Repeated entries:</strong> ${int(dropped.dup.length)} entries with the same address and value as another were counted once.</li>
    <li><strong>Vacant lots:</strong> ${int(LOTS.length)} taxable properties are vacant land, with no housing units on the roll (${val(LOTS)}). The Council's Task Force proposes a tax on <em>habitable</em> empty homes, so lots, like commercial and industrial buildings, are taxed only under "All taxable vacant property".</li>`;

  ["vtRate", "vtScope", "vtCollect", "ownTake", "income", "rent", "subShare", "rehab", "cityShare", "covenant", "years"].forEach(id => {
    $(id).addEventListener("input", draw);
    $(id).addEventListener("change", draw);
  });
  // A rate passed from the homepage preview card, e.g. calculator.html?rate=3
  const startRate = parseFloat(new URLSearchParams(location.search).get("rate"));
  if (startRate >= 0 && startRate <= 100) $("vtRate").value = startRate;
  draw();
})();
