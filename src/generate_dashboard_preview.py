"""
Generate an offline, interactive HTML dashboard preview (powerbi/dashboard_preview.html)
from data/processed/cleaned_loan_data.csv. Mirrors the exact Power BI layout:
- 5 KPI Cards
- 4 Interactive Slicers (Grade, Purpose, Status, Income Group)
- 5 Charts + 2 Interactive Drill-Downs (Grade -> Purpose -> Home Ownership;
  Income Group -> Loan Amount Band -> Status)
"""

import json
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "processed" / "cleaned_loan_data.csv"
OUT_HTML = BASE_DIR / "powerbi" / "dashboard_preview.html"


def build_cube(df: pd.DataFrame) -> list[dict]:
    """Aggregate cleaned loan data by slicer & drill-down dimensions for fast client-side slicing."""
    dims = [
        "loan_grade",
        "loan_intent",
        "loan_status_label",
        "income_group",
        "loan_amount_band",
        "person_home_ownership",
    ]
    grouped = (
        df.groupby(dims, as_index=False)
        .agg(
            apps=("loan_id", "count"),
            defaults=("loan_status", "sum"),
            amount=("loan_amnt", "sum"),
            rate_sum=("loan_int_rate", "sum"),
        )
    )
    return grouped.to_dict(orient="records")


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Loan Default Analysis Dashboard (Preview)</title>
  <style>
    :root {
      --bg: #f8fafc;
      --card: #ffffff;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #64748b;
      --blue: #2e86ab;
      --navy: #1b4f72;
      --red: #d9534f;
      --green: #117a65;
    }
    * { box-sizing: border-box; font-family: "Segoe UI", system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); padding: 18px 24px; }
    header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; margin-bottom: 14px; gap: 12px; }
    header h1 { margin: 0; font-size: 20px; color: var(--navy); }
    header p { margin: 2px 0 0; font-size: 12px; color: var(--muted); }
    .reset-btn { background: var(--navy); color: #fff; border: none; border-radius: 6px; padding: 8px 14px; font-size: 12px; cursor: pointer; font-weight: 600; }
    .reset-btn:hover { opacity: 0.92; }
    .slicers { display: grid; grid-template-columns: repeat(4, minmax(160px, 1fr)); gap: 12px; margin-bottom: 14px; }
    .slicer-box { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; }
    .slicer-box label { display: block; font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; margin-bottom: 6px; }
    .slicer-box select { width: 100%; padding: 6px 8px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 13px; background: #fff; }
    .kpis { display: grid; grid-template-columns: repeat(5, minmax(140px, 1fr)); gap: 12px; margin-bottom: 16px; }
    .kpi { background: var(--card); border: 1px solid var(--border); border-left: 4px solid var(--blue); border-radius: 8px; padding: 12px 14px; }
    .kpi.alert { border-left-color: var(--red); }
    .kpi .label { font-size: 11px; color: var(--muted); font-weight: 600; text-transform: uppercase; }
    .kpi .val { font-size: 22px; font-weight: 700; margin-top: 4px; color: var(--text); }
    .grid { display: grid; grid-template-columns: repeat(2, minmax(320px, 1fr)); gap: 14px; }
    .panel { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; }
    .panel.wide { grid-column: span 2; }
    .panel-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; gap: 8px; }
    .panel-head h2 { margin: 0; font-size: 14px; color: var(--navy); }
    .drill-controls { display: flex; gap: 6px; align-items: center; font-size: 11px; color: var(--muted); }
    .drill-btn { background: #e2e8f0; border: none; border-radius: 4px; padding: 4px 8px; font-size: 11px; cursor: pointer; font-weight: 600; color: var(--text); }
    .drill-btn:disabled { opacity: 0.45; cursor: default; }
    .bar-row { display: grid; grid-template-columns: 155px 1fr 125px; align-items: center; gap: 10px; margin: 7px 0; font-size: 12px; }
    .bar-row.clickable { cursor: pointer; }
    .bar-row.clickable:hover .bar-label { color: var(--blue); text-decoration: underline; }
    .bar-label { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-weight: 600; }
    .bar-track { background: #f1f5f9; border-radius: 4px; height: 18px; overflow: hidden; display: flex; }
    .bar-fill { height: 100%; background: var(--blue); transition: width 0.2s; }
    .bar-fill.red { background: var(--red); }
    .bar-stat { text-align: right; font-variant-numeric: tabular-nums; color: #334155; font-size: 11.5px; }
    .split-wrap { display: flex; align-items: center; gap: 22px; padding: 8px 0; }
    .donut { width: 130px; height: 130px; border-radius: 50%; position: relative; flex-shrink: 0; }
    .donut-hole { position: absolute; inset: 26px; background: #fff; border-radius: 50%; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; }
    .legend-item { display: flex; align-items: center; gap: 8px; margin: 6px 0; font-size: 12.5px; }
    .swatch { width: 12px; height: 12px; border-radius: 3px; }
    @media (max-width: 960px) {
      .slicers, .kpis, .grid { grid-template-columns: 1fr 1fr; }
      .panel.wide { grid-column: span 2; }
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Loan Default Analysis &amp; Credit Risk Dashboard (Interactive Blueprint)</h1>
      <p>Backed by cleaned dataset (32,411 records). Click Grade or Income bars to drill down; use slicers to cross-filter.</p>
    </div>
    <button class="reset-btn" onclick="resetAll()">Reset All Filters</button>
  </header>

  <section class="slicers">
    <div class="slicer-box"><label for="sGrade">Loan Grade</label><select id="sGrade"></select></div>
    <div class="slicer-box"><label for="sPurpose">Loan Purpose</label><select id="sPurpose"></select></div>
    <div class="slicer-box"><label for="sStatus">Loan Status</label><select id="sStatus"></select></div>
    <div class="slicer-box"><label for="sIncome">Income Group</label><select id="sIncome"></select></div>
  </section>

  <section class="kpis">
    <div class="kpi"><div class="label">Total Loan Applications</div><div class="val" id="kApps">-</div></div>
    <div class="kpi"><div class="label">Total Loan Amount</div><div class="val" id="kAmt">-</div></div>
    <div class="kpi alert"><div class="label">Defaulted Loans</div><div class="val" id="kDef">-</div></div>
    <div class="kpi alert"><div class="label">Default Rate</div><div class="val" id="kRate">-</div></div>
    <div class="kpi"><div class="label">Average Loan Amount</div><div class="val" id="kAvg">-</div></div>
  </section>

  <section class="grid">
    <div class="panel">
      <div class="panel-head"><h2>1. Loan Applications by Status (Default vs Non-Default)</h2></div>
      <div class="split-wrap">
        <div class="donut" id="donutChart"><div class="donut-hole" id="donutCenter">-</div></div>
        <div id="statusLegend"></div>
      </div>
    </div>

    <div class="panel">
      <div class="panel-head">
        <h2 id="gradeTitle">2. Loan Defaults by Grade (Drill-Down #1)</h2>
        <div class="drill-controls">
          <span id="gradeCrumb">All Grades</span>
          <button class="drill-btn" id="gradeUpBtn" onclick="gradeDrillUp()" disabled>Drill Up</button>
        </div>
      </div>
      <div id="gradeBars"></div>
    </div>

    <div class="panel">
      <div class="panel-head"><h2>3. Default Rate by Loan Purpose</h2></div>
      <div id="purposeBars"></div>
    </div>

    <div class="panel">
      <div class="panel-head">
        <h2 id="incTitle">4. Income &amp; Loan Size Distribution (Drill-Down #2)</h2>
        <div class="drill-controls">
          <span id="incCrumb">Income Groups</span>
          <button class="drill-btn" id="incUpBtn" onclick="incDrillUp()" disabled>Drill Up</button>
        </div>
      </div>
      <div id="incBars"></div>
    </div>

    <div class="panel wide">
      <div class="panel-head"><h2>5. Default vs Non-Default Comparison by Loan Amount Band</h2></div>
      <div id="bandComparison"></div>
    </div>
  </section>

  <script>
    const CUBE = __CUBE_JSON__;

    const INCOME_ORDER = ["Low (<35K)", "Lower-Middle (35K-55K)", "Upper-Middle (55K-85K)", "High (85K+)"];
    const BAND_ORDER = ["Small (<5K)", "Medium (5K-10K)", "Large (10K-20K)", "Very Large (20K+)"];

    let gradeDrill = { level: 0, grade: null, purpose: null };
    let incDrill = { level: 0, income: null, band: null };

    function populateSelect(id, values) {
      const sel = document.getElementById(id);
      sel.innerHTML = '<option value="ALL">All</option>' + values.map(v => `<option value="${v}">${v}</option>`).join('');
      sel.onchange = render;
    }

    function init() {
      populateSelect("sGrade", [...new Set(CUBE.map(r => r.loan_grade))].sort());
      populateSelect("sPurpose", [...new Set(CUBE.map(r => r.loan_intent))].sort());
      populateSelect("sStatus", ["Non-Default", "Default"]);
      populateSelect("sIncome", INCOME_ORDER);
      render();
    }

    function resetAll() {
      ["sGrade", "sPurpose", "sStatus", "sIncome"].forEach(id => document.getElementById(id).value = "ALL");
      gradeDrill = { level: 0, grade: null, purpose: null };
      incDrill = { level: 0, income: null, band: null };
      render();
    }

    function getFiltered() {
      const g = document.getElementById("sGrade").value;
      const p = document.getElementById("sPurpose").value;
      const s = document.getElementById("sStatus").value;
      const inc = document.getElementById("sIncome").value;
      return CUBE.filter(r =>
        (g === "ALL" || r.loan_grade === g) &&
        (p === "ALL" || r.loan_intent === p) &&
        (s === "ALL" || r.loan_status_label === s) &&
        (inc === "ALL" || r.income_group === inc)
      );
    }

    function aggregateBy(rows, key, orderArr = null) {
      const map = new Map();
      rows.forEach(r => {
        const k = r[key];
        if (!map.has(k)) map.set(k, { key: k, apps: 0, defaults: 0, amount: 0 });
        const acc = map.get(k);
        acc.apps += r.apps;
        acc.defaults += r.defaults;
        acc.amount += r.amount;
      });
      let arr = [...map.values()].map(d => ({ ...d, rate: d.apps ? (d.defaults / d.apps) * 100 : 0 }));
      if (orderArr) {
        arr.sort((a, b) => orderArr.indexOf(a.key) - orderArr.indexOf(b.key));
      }
      return arr;
    }

    function gradeDrillUp() {
      if (gradeDrill.level === 2) { gradeDrill.level = 1; gradeDrill.purpose = null; }
      else if (gradeDrill.level === 1) { gradeDrill.level = 0; gradeDrill.grade = null; }
      render();
    }

    function incDrillUp() {
      if (incDrill.level === 2) { incDrill.level = 1; incDrill.band = null; }
      else if (incDrill.level === 1) { incDrill.level = 0; incDrill.income = null; }
      render();
    }

    function render() {
      const rows = getFiltered();
      const totalApps = rows.reduce((s, r) => s + r.apps, 0);
      const totalAmt = rows.reduce((s, r) => s + r.amount, 0);
      const totalDef = rows.reduce((s, r) => s + r.defaults, 0);
      const nonDef = totalApps - totalDef;
      const defRate = totalApps ? (totalDef / totalApps) * 100 : 0;
      const avgAmt = totalApps ? totalAmt / totalApps : 0;

      document.getElementById("kApps").textContent = totalApps.toLocaleString();
      document.getElementById("kAmt").textContent = "$" + totalAmt.toLocaleString();
      document.getElementById("kDef").textContent = totalDef.toLocaleString();
      document.getElementById("kRate").textContent = defRate.toFixed(2) + "%";
      document.getElementById("kAvg").textContent = "$" + avgAmt.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });

      // 1. Donut Chart
      const defPct = totalApps ? (totalDef / totalApps) * 100 : 0;
      document.getElementById("donutChart").style.background =
        `conic-gradient(#d9534f 0% ${defPct}%, #2e86ab ${defPct}% 100%)`;
      document.getElementById("donutCenter").innerHTML = `<span>${defPct.toFixed(1)}%</span><span style="font-size:10px;color:#64748b">Default</span>`;
      document.getElementById("statusLegend").innerHTML = `
        <div class="legend-item"><span class="swatch" style="background:#2e86ab"></span><strong>Non-Default:</strong> ${nonDef.toLocaleString()} (${(100 - defPct).toFixed(2)}%)</div>
        <div class="legend-item"><span class="swatch" style="background:#d9534f"></span><strong>Default:</strong> ${totalDef.toLocaleString()} (${defPct.toFixed(2)}%)</div>
      `;

      // 2. Grade Drill-Down
      let gRows = rows;
      let gKey = "loan_grade";
      let gCrumb = "Grade (click a bar to drill)";
      if (gradeDrill.level === 1 && gradeDrill.grade) {
        gRows = rows.filter(r => r.loan_grade === gradeDrill.grade);
        gKey = "loan_intent";
        gCrumb = `Grade ${gradeDrill.grade} -> Purpose`;
      } else if (gradeDrill.level === 2 && gradeDrill.grade && gradeDrill.purpose) {
        gRows = rows.filter(r => r.loan_grade === gradeDrill.grade && r.loan_intent === gradeDrill.purpose);
        gKey = "person_home_ownership";
        gCrumb = `Grade ${gradeDrill.grade} -> ${gradeDrill.purpose} -> Housing`;
      }
      document.getElementById("gradeCrumb").textContent = gCrumb;
      document.getElementById("gradeUpBtn").disabled = gradeDrill.level === 0;
      const gData = aggregateBy(gRows, gKey).sort((a, b) => gKey === "loan_grade" ? a.key.localeCompare(b.key) : b.rate - a.rate);
      const gContainer = document.getElementById("gradeBars");
      gContainer.innerHTML = gData.map(d => `
        <div class="bar-row ${gradeDrill.level < 2 ? 'clickable' : ''}" data-key="${d.key}">
          <div class="bar-label">${gKey === 'loan_grade' ? 'Grade ' + d.key : d.key}</div>
          <div class="bar-track"><div class="bar-fill red" style="width:${Math.min(d.rate, 100).toFixed(1)}%"></div></div>
          <div class="bar-stat">${d.rate.toFixed(1)}% (${d.defaults.toLocaleString()}/${d.apps.toLocaleString()})</div>
        </div>
      `).join("") || "<p style='color:#64748b;font-size:12px'>No matching records.</p>";
      if (gradeDrill.level < 2) {
        gContainer.querySelectorAll(".bar-row").forEach(el => {
          el.onclick = () => {
            if (gradeDrill.level === 0) { gradeDrill = { level: 1, grade: el.dataset.key, purpose: null }; }
            else if (gradeDrill.level === 1) { gradeDrill = { ...gradeDrill, level: 2, purpose: el.dataset.key }; }
            render();
          };
        });
      }

      // 3. Purpose Bars
      const pData = aggregateBy(rows, "loan_intent").sort((a, b) => b.rate - a.rate);
      document.getElementById("purposeBars").innerHTML = pData.map(d => `
        <div class="bar-row">
          <div class="bar-label">${d.key}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${Math.min(d.rate * 2.5, 100).toFixed(1)}%"></div></div>
          <div class="bar-stat">${d.rate.toFixed(1)}% (${d.defaults.toLocaleString()})</div>
        </div>
      `).join("");

      // 4. Income Drill-Down
      let iRows = rows;
      let iKey = "income_group";
      let iOrder = INCOME_ORDER;
      let iCrumb = "Income Group (click to drill)";
      if (incDrill.level === 1 && incDrill.income) {
        iRows = rows.filter(r => r.income_group === incDrill.income);
        iKey = "loan_amount_band";
        iOrder = BAND_ORDER;
        iCrumb = `${incDrill.income} -> Loan Band`;
      } else if (incDrill.level === 2 && incDrill.income && incDrill.band) {
        iRows = rows.filter(r => r.income_group === incDrill.income && r.loan_amount_band === incDrill.band);
        iKey = "loan_status_label";
        iOrder = ["Non-Default", "Default"];
        iCrumb = `${incDrill.income} -> ${incDrill.band} -> Status`;
      }
      document.getElementById("incCrumb").textContent = iCrumb;
      document.getElementById("incUpBtn").disabled = incDrill.level === 0;
      const iData = aggregateBy(iRows, iKey, iOrder);
      const maxApps = Math.max(...iData.map(d => d.apps), 1);
      const iContainer = document.getElementById("incBars");
      iContainer.innerHTML = iData.map(d => `
        <div class="bar-row ${incDrill.level < 2 ? 'clickable' : ''}" data-key="${d.key}">
          <div class="bar-label">${d.key}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${(d.apps / maxApps * 100).toFixed(1)}%"></div></div>
          <div class="bar-stat">${d.apps.toLocaleString()} (${d.rate.toFixed(1)}% def)</div>
        </div>
      `).join("") || "<p style='color:#64748b;font-size:12px'>No matching records.</p>";
      if (incDrill.level < 2) {
        iContainer.querySelectorAll(".bar-row").forEach(el => {
          el.onclick = () => {
            if (incDrill.level === 0) { incDrill = { level: 1, income: el.dataset.key, band: null }; }
            else if (incDrill.level === 1) { incDrill = { ...incDrill, level: 2, band: el.dataset.key }; }
            render();
          };
        });
      }

      // 5. Loan Amount Band Comparison (Default vs Non-Default)
      const bData = aggregateBy(rows, "loan_amount_band", BAND_ORDER);
      const maxBand = Math.max(...bData.map(d => d.apps), 1);
      document.getElementById("bandComparison").innerHTML = bData.map(d => {
        const nd = d.apps - d.defaults;
        const ndW = (nd / maxBand * 100).toFixed(1);
        const defW = (d.defaults / maxBand * 100).toFixed(1);
        return `
          <div class="bar-row">
            <div class="bar-label">${d.key}</div>
            <div class="bar-track">
              <div class="bar-fill" style="width:${ndW}%" title="Non-Default: ${nd.toLocaleString()}"></div>
              <div class="bar-fill red" style="width:${defW}%" title="Default: ${d.defaults.toLocaleString()}"></div>
            </div>
            <div class="bar-stat">${d.apps.toLocaleString()} total (${d.rate.toFixed(1)}% def)</div>
          </div>
        `;
      }).join("");
    }

    init();
  </script>
</body>
</html>
"""


def main() -> None:
    df = pd.read_csv(CSV_PATH)
    cube = build_cube(df)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    html = HTML_TEMPLATE.replace("__CUBE_JSON__", json.dumps(cube))
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated interactive dashboard preview: {OUT_HTML} ({len(cube)} aggregated cube rows)")


if __name__ == "__main__":
    main()
