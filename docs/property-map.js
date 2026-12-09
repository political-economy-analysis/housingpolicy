// Full-screen public property map. Data: PROPERTY (data/property_layers.js,
// from make_property_map.py) and NEIGHBORHOODS (data/neighborhoods.js).
(function () {
  if (typeof L === "undefined" || typeof PROPERTY === "undefined") return;

  const usd = v => (v == null ? "n/a" : "$" + Math.round(v).toLocaleString());
  const area = sf => (sf == null || !sf ? "n/a" : sf >= 43560 / 4 ? (sf / 43560).toFixed(2) + " acres" : Math.round(sf).toLocaleString() + " sq ft");
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const row = (a, b) => (b == null || b === "" ? "" : `<tr><td>${a}</td><td>${b}</td></tr>`);

  // ---------- Categories ----------
  const PARCEL_CATS = {
    city_land: { label: "City of Providence: land only", color: "#CB9A18", on: true },
    city_bldg: { label: "City of Providence: with buildings", color: "#3655AB", on: true },
    pra: { label: "Redevelopment Agency (PRA)", color: "#8E4FB0", on: true },
    pba: { label: "Public Buildings Authority (schools)", color: "#7493EA", on: true },
    pha: { label: "Providence Housing Authority", color: "#7E9B3E", on: true },
  };
  const PRA_CATS = {
    opportunity: { label: "Vacant: opportunity", color: "#CB9A18", on: true },
    development: { label: "In development", color: "#8E4FB0", on: true },
    occupied: { label: "Occupied or in use", color: "#B8B8C8", on: true },
  };
  const VACANT_CAT = { label: "Vacant buildings", color: "#272727", on: false };

  // ---------- Map, panes, basemap ----------
  const map = L.map("pmap", { zoomSnap: 0.25, minZoom: 11, maxZoom: 19 });
  [["basePane", 150], ["hoodPane", 350], ["parcelPane", 420], ["vacantPane", 440], ["praPane", 460]].forEach(([n, z]) => {
    map.createPane(n).style.zIndex = z;
  });
  // Basemaps: all free, no API key; each carries its required attribution
  const ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/";
  const esriAttr = "Basemap &copy; Esri, HERE, Garmin, &copy; OpenStreetMap contributors, and the GIS user community";
  const cartoAttr = "&copy; OpenStreetMap contributors &copy; CARTO";
  const carto = style => L.tileLayer(`https://{s}.basemaps.cartocdn.com/${style}/{z}/{x}/{y}{r}.png`,
    { attribution: cartoAttr, subdomains: "abcd", maxZoom: 19 });
  // "Clean" basemap drawn from data/basemap.js (make_basemap.py): water shows through as the
  // map background, other towns are muted, Providence is white so it stands out.
  const cleanBase = () => {
    if (typeof BASEMAP === "undefined") return L.layerGroup();
    const towns = L.geoJSON(BASEMAP.towns, {
      pane: "basePane", interactive: false,
      style: f => f.properties.name === "Providence"
        ? { fillColor: "#FFFFFF", fillOpacity: 1, color: "#1E2A39", weight: 2.2 }
        : { fillColor: "#E3E1DB", fillOpacity: 1, color: "#C4C0B8", weight: 0.8 },
    });
    const water = L.geoJSON(BASEMAP.water, {
      pane: "basePane", interactive: false,
      style: { fillColor: "#9EC5E6", fillOpacity: 1, stroke: false },
    });
    const names = BASEMAP.towns.features.filter(f => f.properties.name !== "Providence").map(f =>
      L.tooltip({ permanent: true, direction: "center", className: "town-label", interactive: false })
        .setLatLng([f.properties.lat, f.properties.lon])
        .setContent(esc(f.properties.name.replace(/ Town$/, ""))));
    const waterName = (latlng, text) => L.tooltip({ permanent: true, direction: "center", className: "water-label", interactive: false })
      .setLatLng(latlng).setContent(text);
    return L.layerGroup([towns, water, ...names,
      waterName([41.703, -71.345], "Narragansett Bay"), waterName([41.765, -71.379], "Providence River")]);
  };
  const BASEMAPS = {
    clean: cleanBase,
    gray: () => L.layerGroup([
      L.tileLayer(ESRI + "Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}", { attribution: esriAttr, maxNativeZoom: 16, maxZoom: 19 }),
      L.tileLayer(ESRI + "Canvas/World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}", { maxNativeZoom: 16, maxZoom: 19, opacity: 0.8 }),
    ]),
    positron: () => carto("light_all"),
    voyager: () => carto("rastertiles/voyager"),
    osm: () => L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { attribution: "&copy; OpenStreetMap contributors", maxZoom: 19 }),
    satellite: () => L.layerGroup([
      L.tileLayer(ESRI + "World_Imagery/MapServer/tile/{z}/{y}/{x}", { attribution: "Imagery &copy; Esri, Maxar, Earthstar Geographics, and the GIS user community", maxZoom: 19 }),
      L.tileLayer(ESRI + "Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}", { maxZoom: 19 }),
    ]),
    dark: () => carto("dark_all"),
    none: () => L.layerGroup(),
  };
  let basemap = null;
  function setBasemap(key) {
    if (basemap) map.removeLayer(basemap);
    basemap = (BASEMAPS[key] || BASEMAPS.clean)().addTo(map);
    document.getElementById("pmap").dataset.base = key;
  }
  setBasemap(document.getElementById("basemap").value);

  // ---------- Details card ----------
  const card = document.getElementById("pmCard");
  const cardBody = document.getElementById("pmCardBody");
  let selected = null;
  function clearSelection() {
    if (selected) { selected.reset(); selected = null; }
  }
  function showCard(html, sel) {
    clearSelection();
    selected = sel;
    cardBody.innerHTML = html;
    card.hidden = false;
    card.scrollTop = 0;
  }
  function hideCard() { card.hidden = true; clearSelection(); }
  document.getElementById("pmClose").addEventListener("click", hideCard);
  document.addEventListener("keydown", e => { if (e.key === "Escape") hideCard(); });
  map.on("click", hideCard);

  const kind = (color, text, dot) =>
    `<div class="kind"><span class="sw${dot ? " dot" : ""}" style="background:${color}"></span>${text}</div>`;

  // ---------- Neighborhoods (shading + labels) ----------
  const hoodStats = PROPERTY.hoodStats || {};
  const SHADES = {
    public_vacant_lots: { label: "Public vacant lots (City + PRA)", get: p => (hoodStats[p.neighborhood] || {}).public_vacant_lots || 0, fmt: v => Math.round(v) },
    vacant_buildings: { label: "Vacant buildings", get: p => (hoodStats[p.neighborhood] || {}).vacant_buildings || 0, fmt: v => Math.round(v) },
    pct_not_owner_occupied: { label: "Homes not owner-occupied", get: p => p.pct_not_owner_occupied, fmt: v => v.toFixed(0) + "%" },
    median_value_single_family: { label: "Median single-family value", get: p => p.median_value_single_family, fmt: v => "$" + Math.round(v / 1000) + "k" },
  };
  const BLUES = ["#E4E9F8", "#B8C6EE", "#8199DD", "#4D69BE", "#253F8A"];
  let shadeKey = "none", breaks = [];
  function quintiles(vals) {
    const v = vals.filter(x => x != null).sort((a, b) => a - b);
    return [1, 2, 3, 4].map(i => v[Math.round((i * (v.length - 1)) / 5)]);
  }
  function shadeColor(v) {
    let i = 0;
    while (i < breaks.length && v > breaks[i]) i++;
    return BLUES[i];
  }
  const hoodStyle = f => {
    if (shadeKey === "none") return { pane: "hoodPane", color: "#5f5f7a", weight: 1.6, dashArray: "5 4", fill: true, fillOpacity: 0, interactive: false };
    const v = SHADES[shadeKey].get(f.properties);
    return { pane: "hoodPane", color: "#ffffff", weight: 1.5, dashArray: null, fill: true, fillColor: shadeColor(v), fillOpacity: 0.55, interactive: false };
  };
  const hoods = L.geoJSON(NEIGHBORHOODS, { pane: "hoodPane", style: hoodStyle, interactive: false }).addTo(map);
  // Area-weighted centroid of a polygon's outer ring ([lon, lat] pairs)
  function centroid(ring) {
    let a = 0, cx = 0, cy = 0;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const k = ring[j][0] * ring[i][1] - ring[i][0] * ring[j][1];
      a += k; cx += (ring[j][0] + ring[i][0]) * k; cy += (ring[j][1] + ring[i][1]) * k;
    }
    return a ? [cy / (3 * a), cx / (3 * a)] : [ring[0][1], ring[0][0]];
  }
  const labels = L.layerGroup(NEIGHBORHOODS.features.map(f => {
    const outer = f.geometry.type === "Polygon" ? f.geometry.coordinates[0] : f.geometry.coordinates[0][0];
    return L.tooltip({ permanent: true, direction: "center", className: "hood-label", interactive: false })
      .setLatLng(centroid(outer)).setContent(esc(f.properties.neighborhood));
  })).addTo(map);

  const legendEl = document.getElementById("shadeLegend");
  function drawShadeLegend() {
    if (shadeKey === "none") { legendEl.innerHTML = ""; return; }
    const s = SHADES[shadeKey];
    const vals = NEIGHBORHOODS.features.map(f => s.get(f.properties)).filter(v => v != null);
    const edges = [Math.min(...vals), ...breaks, Math.max(...vals)];
    legendEl.innerHTML = BLUES.map((c, i) => `<div><i style="background:${c}"></i>${s.fmt(edges[i])} – ${s.fmt(edges[i + 1])}</div>`).join("");
  }
  document.getElementById("shade").addEventListener("change", e => {
    shadeKey = e.target.value;
    if (shadeKey !== "none") breaks = quintiles(NEIGHBORHOODS.features.map(f => SHADES[shadeKey].get(f.properties)));
    hoods.setStyle(hoodStyle);
    drawShadeLegend();
  });
  document.getElementById("hoodLabels").addEventListener("change", e => {
    e.target.checked ? labels.addTo(map) : map.removeLayer(labels);
  });
  document.getElementById("basemap").addEventListener("change", e => setBasemap(e.target.value));

  // ---------- Parcels ----------
  const parcelLayers = {};
  const parcelCounts = {};
  Object.keys(PARCEL_CATS).forEach(cat => {
    const c = PARCEL_CATS[cat];
    const feats = PROPERTY.parcels.features.filter(f => f.properties.cat === cat);
    parcelCounts[cat] = { n: feats.length, sf: feats.reduce((a, f) => a + (f.properties.sf || 0), 0) };
    const base = { pane: "parcelPane", color: "#1d1d1f", weight: 0.8, opacity: 0.7, fillColor: c.color, fillOpacity: 0.72 };
    parcelLayers[cat] = L.geoJSON({ type: "FeatureCollection", features: feats }, {
      pane: "parcelPane",
      style: () => base,
      // The few parcels with no outline in the city layer are drawn as dots
      pointToLayer: (f, latlng) => L.circleMarker(latlng, { ...base, radius: 5 }),
      onEachFeature: (f, l) => {
        const p = f.properties;
        l.on("mouseover", () => { if (selected?.layer !== l) l.setStyle({ weight: 2.5, opacity: 1 }); });
        l.on("mouseout", () => { if (selected?.layer !== l) l.setStyle(base); });
        l.on("click", e => {
          L.DomEvent.stopPropagation(e);
          l.setStyle({ weight: 3.5, color: "#1E2A39", opacity: 1 });
          l.bringToFront();
          showCard(`<h3>${esc(p.addr)}</h3>${kind(c.color, c.label)}<table>
              ${row("Owner on record", esc(p.owner))}
              ${row("Neighborhood", esc(p.hood))}
              ${row("Tax class", esc(p.use))}
              ${row("Zoning", esc(p.zoning))}
              ${row("Lot size", p.sf ? area(p.sf) : null)}
              ${row("Assessed land", usd(p.land))}
              ${row("Assessed buildings", usd(p.bldg))}
              ${row("Assessed total", usd(p.total))}
              ${row("Plat-lot", esc(p.pin))}
            </table>${p.landOnly ? '<div class="note">No building value on record: land only. Check zoning, size and current use before treating it as a housing site.</div>' : ""}
            <div class="src">${esc(PROPERTY.sources.parcels)}</div>`,
            { layer: l, reset: () => l.setStyle(base) });
        });
      },
    });
    if (c.on) parcelLayers[cat].addTo(map);
  });

  // ---------- PRA sites ----------
  const praLayers = {};
  Object.keys(PRA_CATS).forEach(st => {
    const c = PRA_CATS[st];
    const base = { pane: "praPane", radius: 8, color: "#1d1d1f", weight: 2.5, fillColor: c.color, fillOpacity: 1 };
    praLayers[st] = L.layerGroup(PROPERTY.pra.filter(s => s.status === st).map(s => {
      const m = L.circleMarker([s.lat, s.lon], base);
      m.on("mouseover", () => { if (selected?.layer !== m) m.setStyle({ radius: 10 }); });
      m.on("mouseout", () => { if (selected?.layer !== m) m.setStyle(base); });
      m.on("click", e => {
        L.DomEvent.stopPropagation(e);
        m.setStyle({ radius: 11, color: "#1E2A39", weight: 4 });
        showCard(`<h3>${esc(s.addr)}</h3>${kind(c.color, "Redevelopment Agency site", true)}<table>
            ${row("Status", esc(s.statusRaw))}
            ${row("Neighborhood", esc(s.hood))}
            ${row("Zoning", esc(s.zoning))}
            ${row("Lot size", s.sf ? area(s.sf) : null)}
            ${row("Plat / lot", esc(s.plat))}
          </table>${s.notes ? `<div class="note">${esc(s.notes)}</div>` : ""}
          ${s.moved ? '<div class="src">The city layer placed this site outside Providence; it is shown at the 2026 tax roll location for the same address.</div>' : ""}
          <div class="src">${esc(PROPERTY.sources.pra)}</div>`,
          { layer: m, reset: () => m.setStyle(base) });
      });
      return m;
    }));
    if (c.on) praLayers[st].addTo(map);
  });

  // ---------- Vacant buildings ----------
  const vBase = { pane: "vacantPane", radius: 4.5, color: "#ffffff", weight: 1.2, fillColor: VACANT_CAT.color, fillOpacity: 0.9 };
  const vacantLayer = L.layerGroup(PROPERTY.vacant.map(v => {
    const m = L.circleMarker([v.lat, v.lon], vBase);
    m.on("click", e => {
      L.DomEvent.stopPropagation(e);
      m.setStyle({ radius: 8, color: "#1E2A39", weight: 3 });
      showCard(`<h3>${esc(v.addr)}</h3>${kind(VACANT_CAT.color, "Vacant building", true)}<table>
          ${row("Neighborhood", esc(v.hood))}
          ${row("Use (assessor)", esc(v.use))}
          ${row("Units", v.units != null ? v.units : null)}
          ${row("Year built", v.year)}
          ${row("Zoning district", esc(v.zone))}
          ${row("Assessed total", v.total != null ? usd(v.total) : null)}
          ${row("Owner", "Not shown")}
        </table><div class="src">${esc(PROPERTY.sources.vacant)}</div>`,
        { layer: m, reset: () => m.setStyle(vBase) });
    });
    return m;
  }));
  if (VACANT_CAT.on) vacantLayer.addTo(map);

  // ---------- Panel checkboxes ----------
  const toggles = [];
  function addToggle(container, { label, color, n, extra, dot, small }, layer, on) {
    const id = "t" + toggles.length;
    const el = document.createElement("label");
    el.className = "pm-check";
    el.htmlFor = id;
    el.innerHTML = `<input type="checkbox" id="${id}"${on ? " checked" : ""}>` +
      `<span class="sw${dot ? " dot" : ""}${small ? " small" : ""}" style="background:${color}"></span>` +
      `<span class="lbl">${label}</span><span class="n">${n}${extra ? " · " + extra : ""}</span>`;
    const input = el.querySelector("input");
    input.addEventListener("change", () => {
      if (input.checked) layer.addTo(map); else { map.removeLayer(layer); hideCard(); }
    });
    container.appendChild(el);
    toggles.push(input);
  }
  const gp = document.getElementById("grpParcels");
  Object.entries(PARCEL_CATS).forEach(([cat, c]) => {
    const k = parcelCounts[cat];
    addToggle(gp, { label: c.label, color: c.color, n: k.n, extra: (k.sf / 43560).toFixed(0) + " ac" }, parcelLayers[cat], c.on);
  });
  const gr = document.getElementById("grpPra");
  Object.entries(PRA_CATS).forEach(([st, c]) => {
    addToggle(gr, { label: c.label, color: c.color, n: PROPERTY.pra.filter(s => s.status === st).length, dot: true }, praLayers[st], c.on);
  });
  addToggle(document.getElementById("grpVacant"),
    { label: VACANT_CAT.label, color: VACANT_CAT.color, n: PROPERTY.vacant.length, dot: true, small: true }, vacantLayer, VACANT_CAT.on);

  function setAll(on) {
    toggles.forEach(t => { if (t.checked !== on) { t.checked = on; t.dispatchEvent(new Event("change")); } });
  }
  document.getElementById("showAll").addEventListener("click", () => setAll(true));
  document.getElementById("hideAll").addEventListener("click", () => setAll(false));

  const S = PROPERTY.sources;
  document.getElementById("sources").innerHTML =
    `Parcels: ${esc(S.parcels)}. PRA sites: ${esc(S.pra)}. Vacant buildings: ${esc(S.vacant)}. All retrieved ${esc(S.retrieved)}. Neighborhood figures from the 2026 tax roll.${typeof BASEMAP !== "undefined" ? ` Clean base map: ${esc(BASEMAP.source)}, built by <code>make_basemap.py</code>.` : ""}`;

  // ---------- Mobile drawer ----------
  const tbtn = document.getElementById("pmToggle");
  tbtn.addEventListener("click", () => {
    const open = document.body.classList.toggle("panel-open");
    tbtn.setAttribute("aria-expanded", open);
    tbtn.textContent = open ? "Map" : "Layers";
  });

  map.fitBounds(hoods.getBounds(), { padding: [10, 10] });
  map.setMaxBounds(hoods.getBounds().pad(0.5).extend([41.68, -71.30]));
})();
