"use strict";
const lab = document.querySelector("#lab"),
  key = lab.dataset.project;
const { taxi, trials, bench, queues, views } = evidence;
const cohorts = ["month", "week"],
  datasets = ["covertype", "adult", "california-housing"];
const metrics = ["balanced_accuracy", "accuracy", "roc_auc"];
const faults = ["drift", "mixed"];
const settings = {
  atlas: [
    "How much context fits?",
    ["Holdout", cohorts],
    ["Seconds available", 0, 120, 30],
  ],
  missed: [
    "What is a missed tip worth?",
    ["Holdout", cohorts],
    ["Cost per miss vs false alarm", 0, 10, 3],
  ],
  dispatch: [
    "Schedule three month jobs and one week job",
    ["Shared deadline (s)", 1, 400, 130],
    ["Runtime reserve (%)", 0, 50, 20],
  ],
  arena: ["Which trial wins on your metric?", ["Objective", metrics]],
  gate: [
    "Decide what merits a retest",
    ["Objective", metrics],
    ["Minimum gain (percentage points)", 0, 8, 6, 0.1],
    ["Time limit (s)", 1, 16, 8],
  ],
  serve: [
    "Plan calls for 1,000 accounts",
    ["Churn prevalence (%)", 1, 80, 26],
    ["Calls available", 0, 1000, 400],
  ],
  compass: [
    "Compare thinking modes",
    ["Dataset", datasets],
    ["Time limit (s)", 0, 1300, 450],
  ],
  uncertainty: [
    "Could the same gain come from different mistakes?",
    ["Dataset", datasets.slice(0, 2)],
    ["Share of possible reversals (%)", 0, 100, 0],
  ],
  guard: [
    "Stress test the lead",
    ["Dataset", datasets],
    ["Labels corrected", 0, 12, 2],
  ],
  agent: [
    "Trace a question through the agent",
    [
      "Question",
      [
        "How many customers use fiber?",
        "Which customers might churn?",
        "Count past churn and predict future churn",
      ],
    ],
  ],
  parts: ["Choose spares under a fixed budget", ["Budget units", 0, 35, 8]],
  orchard: [
    "Plan the next inspection round",
    ["Inspection slots", 0, 10, 4],
    ["Priority", ["Zone coverage", "Highest risk"]],
  ],
  nested: [
    "What changes when the rows are linked?",
    ["Metric", ["Average precision", "ROC AUC"]],
  ],
  triage: [
    "Which queue fits the build farm?",
    ["Alert capacity", 280, 400, 380],
    ["Miss cost vs false alarm", 0, 10, 3],
  ],
  schema: [
    "Choose the best permitted view",
    [
      "Permitted inputs",
      [
        "Events only",
        "Child structure",
        "Parent text",
        "Child structure + parent text",
        "Child structure + child text",
        "All fields",
      ],
    ],
    ["Metric", ["Average precision", "ROC AUC"]],
  ],
  tabby: [
    "Scrub through the first warnings",
    ["Scenario", faults],
    ["Simulation tick (0.1 s)", 0, 128, 60],
  ],
  inspection: [
    "Allocate parcel checks",
    ["Scenario", faults],
    ["Lanes", 0, 35, 12],
    ["Signal delay (ticks)", 0, 48, 0],
  ],
  crew: [
    "Dispatch the next free cart",
    ["Scenario", faults],
    ["Repair carts", 1, 10, 4],
    ["Service time (ticks)", 0, 40, 10],
  ],
};
const fmt = (x, n = 3) => Number(x).toFixed(n);
const num = (x) => x.toLocaleString("en-US");
const [title, ...controls] = settings[key];
lab.innerHTML =
  "<small>INTERACTIVE REPLAY</small><h2>" +
  title +
  "</h2><form>" +
  controls
    .map(
      ([label, a, b, v, step = 1]) =>
        "<label>" +
        label +
        (Array.isArray(a)
          ? "<select>" +
            a.map((x) => "<option>" + x + "</option>").join("") +
            "</select>"
          : '<output></output><input type="range" min="' +
            a +
            '" max="' +
            b +
            '" step="' +
            step +
            '" value="' +
            v +
            '">') +
        "</label>",
    )
    .join("") +
  '</form><div aria-live="polite"></div><button type="button">Reset</button> <a href="https://github.com/himanshu748/tabpfn-workshop/blob/main/LABS.md">Methods and inputs</a>';
const panel = lab.querySelector("div");
function show(lead, headers, rows, note) {
  panel.innerHTML =
    "<strong>" +
    lead +
    '</strong><div class="scroll"><table><thead><tr>' +
    headers.map((x) => "<th>" + x + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (r) => "<tr>" + r.map((x) => "<td>" + x + "</td>").join("") + "</tr>",
      )
      .join("") +
    "</tbody></table></div><p>" +
    note +
    "</p>";
}
function taxiReport(group, x) {
  const all = taxi[group],
    runs = all.filter((r) => r.model === "tabpfn4");
  if (key === "atlas") {
    const best = runs
      .filter((r) => r.seconds <= x)
      .sort((a, b) => b.auc - a.auc)[0];
    return show(
      best
        ? num(best.rows) + " rows · " + fmt(best.auc, 4) + " AUC"
        : "No recorded run fits",
      ["Context", "ROC AUC", "Seconds"],
      runs.map((r) => [num(r.rows), fmt(r.auc, 4), fmt(r.seconds, 2)]),
      "Best observed TabPFN-4 AUC within budget on 20,000 later trips. " +
        runs[0].cpu +
        " vCPUs and " +
        runs[0].gb +
        " GB RAM. Timings include service variability.",
    );
  }
  const n = Math.round(20000 * all[0].accuracy),
    p = 20000 - n;
  const rows = all
    .map((r) => {
      const right = Math.round(20000 * r.accuracy),
        tp = Math.round(
          (2 * r.balanced_accuracy - right / n) / (1 / p - 1 / n),
        );
      const fn = p - tp,
        fp = n - right + tp;
      return [r.model + " · " + num(r.rows), fn, fp, fn * x + fp];
    })
    .sort((a, b) => a[3] - b[3]);
  show(
    rows[0][0] + " minimizes loss",
    ["Model · rows", "Miss", "False alarm", "Loss"],
    rows,
    "Counts reconstructed from accuracy and balanced accuracy. Each false alarm costs one unit. The holdout has " +
      num(p) +
      " positive trips.",
  );
}
function schedule(limit, reserve) {
  let states = [{ end: 0, score: 0, plan: [] }];
  for (const job of ["month", "month", "month", "week"]) {
    states = states.flatMap((s) =>
      taxi[job]
        .filter((r) => r.model === "tabpfn4")
        .map((r) => {
          const end = s.end + Math.ceil(r.seconds * (1 + reserve / 100));
          return {
            end,
            score: s.score + Math.round(20000 * r.accuracy),
            plan: [...s.plan, [job, num(r.rows), end]],
          };
        })
        .filter((s) => s.end <= limit),
    );
  }
  const best = states.sort((a, b) => b.score - a.score || a.end - b.end)[0];
  show(
    best
      ? num(best.score) + " projected correct / 80,000"
      : "No feasible schedule",
    ["Job", "Rows", "Finish (s)"],
    best?.plan || [],
    "Serial execution with rounded-up runtimes. Repeating the same benchmark simulates workload, so these jobs are not independent tests.",
  );
}
function churn(a, b, c) {
  const valid = trials.filter((r) => r.status === "ok");
  if (key === "serve") {
    const rows = valid
      .map((r) => {
        const [, recall, fpr] = r.rates;
        return [r.name, 10 * (a * recall + (100 - a) * fpr), 10 * a * recall];
      })
      .sort((x, y) => y[2] - x[2] || x[1] - y[1] || y[0].localeCompare(x[0]));
    show(
      rows.find((r) => r[1] <= b)?.[0] || "Abstain · no trial fits",
      ["Trial", "Calls", "Churners reached"],
      rows.map(([n, x, y]) => [n, fmt(x, 1), fmt(y, 1)]),
      "Expected counts assume stable recall and false-positive rates as prevalence changes. Reaching a customer does not establish retention.",
    );
  } else {
    const base = valid[0],
      gate = key === "gate";
    const rows = valid
      .filter((r) => !gate || r !== base)
      .sort((x, y) => y[a] - x[a])
      .map((r) => {
        const lift = r[a] - base[a],
          why = [];
        if (lift < b / 100) why.push("gain");
        if (r.seconds > c) why.push("time");
        if (r.roc_auc < base.roc_auc - 0.001) why.push("AUC");
        return [
          r.name,
          fmt(r[a], 5),
          fmt(r.seconds, 1),
          gate ? why.join(" + ") || "Retest" : fmt(lift * 100, 2),
        ];
      });
    show(
      gate
        ? rows.filter((r) => r[3] === "Retest").length +
            " candidates for retest"
        : rows[0][0],
      ["Trial", "Score", "Sec", gate ? "Decision / blocker" : "Δ pp"],
      rows,
      "Same 600 validation rows. One 12-estimator request exceeded the service limit and is excluded. " +
        (gate
          ? "AUC may fall by at most 0.001."
          : "The planner used an OpenAI-compatible port of the workflow. Trial selection needs a fresh holdout."),
    );
  }
}
function thinking(dataset, x) {
  const [off, ...alts] = bench.filter((r) => r.dataset === dataset),
    n = +off.test_rows;
  if (key === "compass") {
    const rows = [off, ...alts],
      best = rows
        .filter((r) => +r.total_seconds <= x)
        .sort((a, b) =>
          off.accuracy ? b.accuracy - a.accuracy : a.rmse - b.rmse,
        )[0];
    return show(
      best ? "Best observed mode · " + best.mode : "No mode fits",
      ["Mode", off.accuracy ? "Accuracy" : "RMSE ↓", "Seconds", "Cost units"],
      rows.map((r) => [
        r.mode,
        fmt(r.accuracy || r.rmse, 7),
        fmt(r.total_seconds, 1),
        num(+r.cost_for_comparison),
      ]),
      "Single split and seed. Costs use the benchmark comparison column, including the documented housing micro adjustment. Small differences may be noise.",
    );
  }
  if (key === "guard") {
    const rows = alts.map((r) => {
      const gain = off.accuracy
        ? Math.round(n * (r.accuracy - off.accuracy))
        : n * (off.rmse ** 2 - r.rmse ** 2);
      const floor = gain - x * (off.accuracy ? 2 : 2 * 5.01 ** 2);
      return [
        r.mode,
        fmt(gain, 3),
        fmt(floor, 3),
        floor > 0 ? "Pass" : "Review",
      ];
    });
    return show(
      rows.filter((r) => r[3] === "Pass").length +
        " modes retain a guaranteed lead",
      ["Mode", "Gain", "Floor", "Decision"],
      rows,
      off.accuracy
        ? "Each corrected label can erase at most two correct-answer differences."
        : "Squared-error reduction assumes both labels and predictions lie in [0, 5.01]. Review means the bound is inconclusive.",
    );
  }
  const a = Math.round(off.accuracy * n),
    b = Math.round(alts[0].accuracy * n);
  const loss = Math.round(((n - b) * x) / 100),
    win = b - a + loss,
    d = loss + win;
  // Accumulate in log space for the large Adult discordance count.
  let log = -d * Math.LN2,
    sum = 0;
  for (let i = 0; i <= loss; i++) {
    sum += Math.exp(log);
    log += Math.log((d - i) / (i + 1));
  }
  show(
    "Two-sided exact p = " + fmt(Math.min(1, 2 * sum), 6),
    ["Medium only", "Off only", "Both correct", "Both wrong"],
    [[win, loss, a - loss, n - b - loss]],
    "A possible pairing of the same margins. The actual overlap is unknown. Move the slider to vary how often thinking reverses a correct answer.",
  );
}
function cases(budget, priority) {
  const data = evidence[key],
    rows = data.cases.slice().sort((a, b) => b.risk - a.risk);
  let chosen, headline;
  if (key === "parts") {
    let best = -1;
    for (let mask = 0; mask < 2 ** rows.length; mask++) {
      const subset = rows.filter((r, i) => mask & (1 << i));
      const cost = subset.reduce((s, r) => s + Number(r.cost), 0);
      const value = subset.reduce((s, r) => s + r.risk * r.downtime, 0);
      if (cost <= budget && value > best) {
        best = value;
        chosen = subset;
        headline =
          fmt(value, 2) + " expected hours covered · " + cost + " spent";
      }
    }
  } else {
    const first = rows.filter(
      (r, i) => rows.findIndex((t) => t.zone === r.zone) === i,
    );
    chosen = (
      priority === "Zone coverage"
        ? [...first, ...rows.filter((r) => !first.includes(r))]
        : rows
    ).slice(0, budget);
    headline =
      new Set(chosen.map((r) => r.zone)).size +
      " zones · " +
      fmt(
        chosen.reduce((s, r) => s + r.risk, 0),
        2,
      ) +
      " expected spoiled lots found";
  }
  show(
    headline,
    ["Case", "Risk", key === "parts" ? "Cost / hours" : "Zone", "Plan"],
    rows.map((r) => [
      r.id,
      fmt(r.risk * 100, 2) + "%",
      r.zone || r.cost + " / " + r.downtime,
      chosen.includes(r) ? "Selected" : "—",
    ]),
    "Synthetic example. Local TabPFN v1, five-fold validation on 200 labelled rows. ROC AUC " +
      fmt(data.auc) +
      ", Brier score " +
      fmt(data.brier) +
      " vs " +
      fmt(data.baseline) +
      ' for the training prevalence. Lower Brier is better. The ten open rows have no known outcomes. <a href="scores.json">Inspect predictions</a>',
  );
}
function relational(a, b) {
  if (key === "triage") {
    const rows = Object.entries(queues)
      .map(([name, [tp, fp, fn]]) => [name, tp + fp, fp, fn, fp + b * fn])
      .sort((x, y) => x[4] - y[4]);
    return show(
      rows.find((r) => r[1] <= a)?.[0] || "No queue fits",
      ["Model", "Alerts", "False", "Miss", "Loss"],
      rows,
      "Each false alarm costs one unit. Counts are the unique integer solutions consistent with rounded accuracy and F1 on 2,223 repositories.",
    );
  }
  const allow = [
    [],
    ["children"],
    ["parent_text"],
    ["children", "parent_text"],
    ["children", "child_text"],
    ["children", "child_text", "parent_text"],
  ][key === "nested" ? 5 : controls[0][1].indexOf(a)];
  const m = (b || a) === "Average precision" ? 1 : 2;
  const rows = Object.entries(views)
    .filter(([name, [flags]]) => flags.every((f) => allow.includes(f)))
    .sort((x, y) => y[1][m] - x[1][m]);
  show(
    rows[0][0] + " · " + fmt(rows[0][1][m], 4),
    ["View", "AP", "ROC AUC", "Extra inputs"],
    rows.map(([name, [flags, ap, auc]]) => [
      name,
      fmt(ap, 4),
      fmt(auc, 4),
      flags.join(", ") || "None",
    ]),
    "One GH Archive anchor at 05:00 UTC. Of 2,223 active repositories, 551 pushed in the next 30 minutes. The view filter is a simulation of input permissions.",
  );
}
function alarms(scenario, x, y) {
  const data = evidence[scenario];
  const events = (source) =>
    data[source]
      .flatMap((row, i) =>
        row.map((t, j) => [t, i, j]).filter((r) => r[0] !== null),
      )
      .sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]);
  const truth = events("truth"),
    sources = ["TabPFN", "rule"];
  if (key === "tabby") {
    const rows = sources.map((source) => {
      const alerts = events(source).filter(([t]) => t <= x);
      const hits = alerts.filter(
        ([, i, j]) => data.truth[i][j] !== null && data.truth[i][j] <= x,
      ).length;
      return [
        source,
        hits,
        alerts.length - hits,
        truth.filter(([t]) => t <= x).length - hits,
      ];
    });
    return show(
      fmt(x / 10, 1) + " simulated seconds",
      ["Detector", "Flagged faults", "Early or false", "Unflagged faults"],
      rows,
      "Cumulative first warnings by joint. An early warning counts as a flagged fault once that fault starts. The video uses a different rule requiring two consecutive warnings.",
    );
  }
  if (key === "inspection") {
    const first = (row) => Math.min(...row.filter((t) => t !== null));
    const rows = sources.map((source) => {
      const last = data.truth.map(() => -1),
        starts = data.truth.map(first),
        signals = data[source].map(first);
      let hits = 0,
        total = 0,
        risk = 0;
      for (let t = 16; t <= 128; t += 16) {
        const chosen = signals
          .map((v, i) => i)
          .filter((i) => signals[i] + y <= t)
          .sort((i, j) => last[i] - last[j] || signals[i] - signals[j] || i - j)
          .slice(0, x);
        total += chosen.length;
        risk += starts.filter((v) => v <= t).length;
        for (const i of chosen) {
          last[i] = t;
          if (starts[i] <= t) hits++;
        }
      }
      return [source, hits, total - hits, risk - hits];
    });
    return show(
      "Eight inspection rounds",
      ["Detector", "Risk caught", "Unneeded", "Missed"],
      rows,
      "Each arm can generate one parcel every 16 ticks. A signal stays active and the least recently inspected arm goes first.",
    );
  }
  const rows = sources.map((source) => {
    const carts = Array.from({ length: x }, () => [0, 0]),
      done = new Map();
    let travel = 0,
      extra = 0;
    for (const [t, i, j] of events(source)) {
      const [arrival, distance, k] = carts
        .map(([free, pos], k) => [
          Math.max(t, free) + Math.abs(i - pos),
          Math.abs(i - pos),
          k,
        ])
        .sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2])[0];
      travel += distance;
      carts[k] = [arrival + y, i];
      done.set(i * 6 + j, arrival + y);
      if (data.truth[i][j] === null) extra++;
    }
    const finish = truth.map(([, i, j]) => done.get(i * 6 + j) ?? Infinity);
    return [
      source,
      fmt(
        finish.reduce(
          (s, v, i) => s + Math.max(0, Math.min(v, 128) - truth[i][0]),
          0,
        ) / 10,
        1,
      ),
      finish.filter((v) => v <= 128).length,
      travel,
      extra,
    ];
  });
  show(
    truth.length + " simulated joint faults",
    ["Detector", "Fault sec", "Done", "Travel", "False jobs"],
    rows,
    "One tick per station. Fault time sums delays capped at tick 128. The dispatch simulation assumes a completed early service covers the later fault.",
  );
}
function render() {
  const [a, b, c] = Array.from(lab.querySelectorAll("input,select"), (el) => {
    if (el.tagName === "SELECT") return el.value;
    el.previousElementSibling.value = el.value;
    return Number(el.value);
  });
  if (taxi[a]) return taxiReport(a, b);
  if (key === "dispatch") return schedule(a, b);
  if (["arena", "gate", "serve"].includes(key)) return churn(a, b, c);
  if (datasets.includes(a)) return thinking(a, b);
  if (key === "agent") {
    const i = controls[0][1].indexOf(a);
    return show(
      ["Look up a fact", "Predict an outcome", "Separate the two questions"][i],
      ["Route", "Evidence"],
      [
        [["DuckDB", "3,096 fiber customers"]],
        [["TabPFN-4", "Churn validation accuracy 0.796 and ROC AUC 0.840"]],
        [
          [
            "Suggested workflow",
            "Run a historical count, then score unseen customers separately",
          ],
        ],
      ][i],
      "Guided walkthrough of the IBM Telco demo. The first two results are recorded. The third illustrates a suggested workflow. Run the repository for live CSV routing.",
    );
  }
  if (["parts", "orchard"].includes(key)) return cases(a, b);
  if (["nested", "schema", "triage"].includes(key)) return relational(a, b);
  return alarms(a, b, c);
}
lab.addEventListener("input", render);
lab.querySelector("button").onclick = () => {
  lab.querySelector("form").reset();
  render();
};
render();
