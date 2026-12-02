"use strict";
const $ = (id) => document.getElementById(id);
const num = (v, digits = 1) => (v == null ? "—" : Number(v).toFixed(digits));
const date = (v) =>
  new Date(v.slice(0, 10) + "T12:00:00Z").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
const esc = (v) =>
  String(v).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
let tab = "overview",
  issued = "",
  model = "selected",
  requestNumber = 0;
let meta, comparison, evaluation;
async function api(path, body) {
  const res = await fetch(
    path,
    body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {},
  );
  const data = await res.json();
  if (!res.ok)
    throw Error(
      typeof data.detail === "string" ? data.detail : "Invalid request",
    );
  return data;
}
function panel(title, body, info = "") {
  return (
    '<section class="panel"><h2>' +
    title +
    "</h2>" +
    (info ? '<p class="note">' + info + "</p>" : "") +
    body +
    "</section>"
  );
}
function card(label, value, detail) {
  return (
    '<div class="card"><div class="label">' +
    label +
    '</div><div class="value">' +
    value +
    "</div><small>" +
    detail +
    "</small></div>"
  );
}
function table(head, rows) {
  return (
    '<div class="table-scroll"><table><thead><tr>' +
    head.map((x) => "<th>" + esc(x) + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (row) =>
          "<tr>" + row.map((x) => "<td>" + esc(x) + "</td>").join("") + "</tr>",
      )
      .join("") +
    "</tbody></table></div>"
  );
}
function bars(entries) {
  const max = Math.max(1, ...entries.map((p) => Math.abs(p[1])));
  return (
    '<div class="bars">' +
    entries
      .map(
        ([k, v]) =>
          '<div class="bar"><span>' +
          esc(k) +
          '</span><i style="width:' +
          (Math.abs(v) / max) * 100 +
          '%"></i><span>' +
          num(v) +
          "</span></div>",
      )
      .join("") +
    "</div>"
  );
}
function chart(rows, key, fc = null, second = null) {
  const W = 1100,
    H = 214,
    L = 45,
    R = 1045,
    T = 16,
    B = 177,
    n = rows.length;
  const all = rows
    .flatMap((r) => [r[key], second ? r[second] : null])
    .filter(Number.isFinite);
  if (fc) all.push(fc.value, fc.upper || 0);
  const max = Math.max(20, Math.ceil(Math.max(...all) / 20) * 20);
  const day = (value) => Date.parse(value.slice(0, 10)) / 86400000;
  const days = rows.map((row) => day(row.Date));
  const last = fc ? day(fc.target) : days[n - 1];
  const x = (i) => L + ((R - L) * (days[i] - days[0])) / Math.max(1, last - days[0]),
    y = (v) => B - ((B - T) * v) / max;
  const path = (k) => {
    let pen = false;
    return rows
      .map((r, i) => {
        if (r[k] == null) {
          pen = false;
          return "";
        }
        const cmd = pen && days[i] === days[i - 1] + 1 ? "L" : "M";
        pen = true;
        return cmd + x(i) + "," + y(r[k]);
      })
      .join(" ");
  };
  let out =
    '<svg class="plot" role="img" aria-label="' +
    esc(key) +
    ' time series" viewBox="0 0 ' +
    W +
    " " +
    H +
    '">';
  for (let j = 0; j <= 4; j++) {
    let v = (max * j) / 4;
    out +=
      '<path stroke="#dde7df" d="M' +
      L +
      " " +
      y(v) +
      "H" +
      R +
      '"/><text x="2" y="' +
      (y(v) + 4) +
      '" font-size="12" fill="#597069">' +
      num(v, 0) +
      "</text>";
  }
  out +=
    '<path d="' +
    path(key) +
    '" stroke="#187366" stroke-width="2.6" fill="none"/>';
  if (second)
    out +=
      '<path d="' +
      path(second) +
      '" stroke="#b36736" stroke-width="1.6" stroke-dasharray="5 3" fill="none"/>';
  if (fc) {
    const cut = x(n - 1);
    out +=
      '<rect x="' +
      cut +
      '" y="' +
      T +
      '" width="' +
      (R - cut + 7) +
      '" height="' +
      (B - T) +
      '" fill="#edcc8a" opacity=".25"/><path stroke="#a95c25" stroke-width="2" stroke-dasharray="4 3" d="M' +
      cut +
      " " +
      y(rows[n - 1][key]) +
      " L" +
      R +
      " " +
      y(fc.value) +
      '"/><circle cx="' +
      R +
      '" cy="' +
      y(fc.value) +
      '" r="4" fill="#a95c25"/>';
    if (fc.lower != null)
      out +=
        '<path stroke="#b36736" stroke-width="2" d="M' +
        R +
        " " +
        y(fc.lower) +
        "V" +
        y(fc.upper) +
        " M" +
        (R - 5) +
        " " +
        y(fc.upper) +
        "h10 M" +
        (R - 5) +
        " " +
        y(fc.lower) +
        'h10"/>';
  }
  for (const i of [...new Set([0, Math.floor(n / 2), n - 1])])
    out +=
      '<text x="' +
      x(i) +
      '" y="202" text-anchor="' +
      (i === 0 ? "start" : i === n - 1 ? "end" : "middle") +
      '" fill="#597069" font-size="12">' +
      esc(rows[i].Date.slice(0, 10)) +
      "</text>";
  return out + "</svg>";
}
function controls(last) {
  const options = [
    "selected",
    ...["Persistence", "Weekly", "Rolling"].filter((n) => n !== meta.winner),
  ];
  return (
    '<div class="controls"><label>Issue date<input id="issued" type="date" min="' +
    meta.test[0] +
    '" max="' +
    last +
    '" value="' +
    (issued || last) +
    '"></label><label>Forecast model<select id="model">' +
    options
      .map(
        (n) =>
          '<option value="' +
          n +
          '" ' +
          (model === n ? "selected" : "") +
          ">" +
          esc(n === "selected" ? meta.winner + " · selected" : n) +
          "</option>",
      )
      .join("") +
    "</select></label></div>"
  );
}
async function render() {
  const token = ++requestNumber,
    city = $("city").value;
  $("status").textContent = "Loading…";
  try {
    const rows = await api(
      "/history/" + encodeURIComponent(city) + "?days=2500",
    );
    const last = rows.filter((r) => r.AQI != null).at(-1).Date;
    let html = "";
    if (tab === "overview") {
      let f;
      try {
        f = await api("/forecast", { city, model, issued: issued || last });
      } catch (e) {
        if (token !== requestNumber) return;
        html = panel(
          "Forecast unavailable",
          '<p class="error">' + esc(e.message) + "</p>" + controls(last),
        );
      }
      if (f) {
        const hist = rows.filter((r) => r.Date <= f.issued).slice(-42),
          obs = hist.at(-1);
        html =
          '<div class="cards">' +
          card(
            "Observed AQI",
            num(obs.AQI, 0),
            date(obs.Date) + " · " + esc(obs.AQI_Bucket || "Unclassified"),
          ) +
          card(
            "Next-day forecast",
            num(f.value, 0),
            date(f.target) + " · " + f.category,
          ) +
          card(
            "90% prediction interval",
            f.lower == null ? "—" : num(f.lower, 0) + "–" + num(f.upper, 0),
            f.lower == null
              ? "Available for the selected model"
              : "AQI points · pooled calibration",
          ) +
          "</div>";
        html +=
          '<section class="panel"><div class="panel-head"><div><h2>' +
          city +
          ' · AQI history</h2><p class="note">Six weeks through issuance and one forecast day</p></div><div class="legend"><span><b>━</b> Observed</span><span><i>┄</i> Forecast</span></div></div>' +
          chart(hist, "AQI", f) +
          controls(last) +
          "</section>";
        html +=
          '<div class="grid">' +
          panel(
            "How this forecast was made",
            "<p>" +
              (["Persistence", "Weekly", "Rolling"].includes(f.model)
                ? {
                    Persistence: "Tomorrow takes the observed issue-day AQI.",
                    Weekly:
                      "Tomorrow repeats the value seven days before the target.",
                    Rolling: "Tomorrow takes the trailing seven-day average.",
                  }[f.model]
                : "Forecast from the fitted historical features.") +
              "</p>" +
              bars(Object.entries(f.explanation)) +
              "<small>Change in AQI points when each feature is replaced by its training median (original minus substituted forecast).</small>",
          ) +
          panel(
            "Global feature influence",
            bars(Object.entries(meta.importance).slice(0, 4)) +
              "<small>Increase in calibration MAE after shuffling a feature. The selected model uses " +
              esc(meta.winner) +
              ".</small>",
          ) +
          "</div>";
      }
    } else if (tab === "performance") {
      const g = evaluation.groups.overall,
        p = evaluation.groups.peak,
        these = evaluation.predictions
          .filter((r) => r.City === city)
          .map((r) => ({ ...r, Date: r.target_date }));
      html =
        '<div class="cards">' +
        card(
          "Final test MAE",
          num(g.mae, 2),
          "AQI points · " + g.n + " city-days",
        ) +
        card(
          "Interval coverage",
          num(g.coverage * 100) + "%",
          "Nominal target 90%",
        ) +
        card(
          "Peak coverage",
          num(p.coverage * 100) + "%",
          "Observed AQI above 200",
        ) +
        "</div>";
      html += panel(
        "Validation comparison",
        table(
          ["Candidate", "MAE", "RMSE", "R²", "Skill vs persistence"],
          Object.entries(comparison)
            .sort((a, b) => a[1].mae - b[1].mae)
            .map(([k, v]) => [
              k,
              num(v.mae, 2),
              num(v.rmse, 2),
              num(v.r2, 3),
              num(v.skill * 100) + "%",
            ]),
        ),
        "Three expanding windows · identical forecast targets",
      );
      html += panel(
        city + " · final test",
        chart(these, "y", null, "predicted"),
        "Observed (teal) and predicted (dashed amber) AQI",
      );
      const bins = [-50, -25, -10, 0, 10, 25, 50, Infinity];
      html += panel(
        "Residual distribution",
        bars(
          bins.map((b, i) => [
            (i ? bins[i - 1] : "−∞") + " to " + (b === Infinity ? "∞" : b),
            these.filter(
              (r) =>
                r.residual < b && r.residual >= (i ? bins[i - 1] : -Infinity),
            ).length,
          ]),
        ),
        "Forecast minus observed AQI · city-day counts",
      );
    } else if (tab === "analytics") {
      const groups = {};
      for (const r of rows) {
        if (r.AQI != null) {
          let m = r.Date.slice(5, 7);
          (groups[m] ??= []).push(r.AQI);
        }
      }
      html += panel(
        city + " · PM2.5",
        chart(rows.slice(-100), "PM2.5"),
        "Last 100 city-days · archive concentration values",
      );
      html +=
        '<div class="grid">' +
        panel(
          "Monthly mean AQI",
          bars(
            Object.entries(groups)
              .sort()
              .map(([k, v]) => [k, v.reduce((a, b) => a + b, 0) / v.length]),
          ),
          "All available years · missing observations omitted",
        ) +
        panel(
          "City comparison",
          bars(
            Object.entries(evaluation.groups)
              .filter(([k]) => k.startsWith("city/"))
              .map(([k, v]) => [k.slice(5), v.mae]),
          ),
          "Final-test MAE in AQI points",
        ) +
        "</div>";
      const corr = ["PM2.5", "PM10", "NO2", "CO", "SO2", "O3"].map((k) => {
        let pairs = rows.filter((r) => r.AQI != null && r[k] != null);
        let a = pairs.reduce((s, r) => s + r.AQI, 0) / pairs.length,
          b = pairs.reduce((s, r) => s + r[k], 0) / pairs.length;
        let cov = 0,
          vx = 0,
          vy = 0;
        for (const r of pairs) {
          cov += (r.AQI - a) * (r[k] - b);
          vx += (r.AQI - a) ** 2;
          vy += (r[k] - b) ** 2;
        }
        return [k, num(cov / Math.sqrt(vx * vy), 2), pairs.length];
      });
      html += panel(
        "Same-day pollutant correlations",
        table(["Pollutant", "Pearson r with AQI", "Paired days"], corr),
        "Available pairs across this city's archive",
      );
    } else {
      const q = await api("/quality/" + city);
      html =
        '<div class="cards">' +
        card(
          "Valid AQI days",
          q.valid_aqi,
          "Of " + q.rows + " archived city-days",
        ) +
        card("Missing dates", q.missing_dates, "Within city coverage") +
        card("Last observation", q.last, "Daily archive") +
        "</div>" +
        panel(
          "Field completeness",
          table(
            ["Field", "Unavailable rows", "Share"],
            Object.entries(q.missing)
              .filter(([k]) => !["City", "Date"].includes(k))
              .map(([k, v]) => [k, v, num((100 * v) / q.rows) + "%"]),
          ),
          q.first + " through " + q.last,
        ) +
        panel(
          "Recent feature shifts",
          table(
            ["Feature", "Observed days", "Outside training range"],
            Object.entries(q.recent_feature_shift)
              .filter(([k]) => !k.startsWith("city_"))
              .sort(
                (a, b) =>
                  b[1].share_outside_training_1_99 -
                  a[1].share_outside_training_1_99,
              )
              .slice(0, 5)
              .map(([k, v]) => [
                k,
                v.n,
                num(100 * v.share_outside_training_1_99) + "%",
              ]),
          ),
          "Last 30 eligible issue days against pooled training percentiles 1–99. A change in inputs alone cannot establish forecast degradation.",
        ) +
        panel(
          "Source and limitations",
          "<p>Rohan Rao assembled the Indian city-day archive from CPCB data. Monitoring coverage varies across cities. Missing or invalid AQI is excluded from scoring. Publication times and city-specific pollutant units are unavailable.</p>",
        );
    }
    if (token !== requestNumber) return;
    $("view").innerHTML = html;
    $("status").textContent = "";
    if ($("issued"))
      $("issued").onchange = (e) => {
        issued = e.target.value;
        render();
      };
    if ($("model"))
      $("model").onchange = (e) => {
        model = e.target.value;
        render();
      };
  } catch (e) {
    if (token === requestNumber) {
      $("status").textContent = e.message;
      $("view").innerHTML = "";
    }
  }
}
async function init() {
  try {
    const [cities, m, c, e] = await Promise.all(
      ["/locations", "/metadata", "/comparison", "/evaluation"].map((p) =>
        api(p),
      ),
    );
    meta = m;
    comparison = c;
    evaluation = e;
    $("city").innerHTML = cities
      .map((k) => "<option>" + esc(k) + "</option>")
      .join("");
    $("city").onchange = () => {
      issued = "";
      render();
    };
    document.querySelector("nav").onclick = (e) => {
      if (!e.target.dataset.tab) return;
      tab = e.target.dataset.tab;
      document
        .querySelectorAll("nav button")
        .forEach((b) => b.removeAttribute("aria-current"));
      e.target.setAttribute("aria-current", "page");
      render();
    };
    render();
  } catch (e) {
    $("status").textContent = e.message;
  }
}
init();
