"""Export benchmark reports to JSON, CSV, Markdown, and interactive Tailwind HTML."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from ragbench.models import BenchmarkReport


def export_json(report: BenchmarkReport, output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")
    return path


def export_csv(report: BenchmarkReport, output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [r.summary_dict() for r in report.results]
    if not rows:
        return path
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path


def export_markdown(report: BenchmarkReport, output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# RAGBench Evaluation Report (`{report.run_id}`)",
        "",
        f"- **Corpus:** `{report.corpus_dir}` ({report.num_documents} documents)",
        f"- **Queries:** `{report.eval_file}` ({report.num_queries} evaluation queries)",
        f"- **Configurations Evaluated:** {len(report.results)}",
        "",
        "| Rank | Config | Chunker | Size | Retriever | Embedder | Recall@K | MRR | NDCG@K | KW Cov | p95 (ms) | $/1k Q | Pareto |",
        "|---:|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|:---:|",
    ]
    for rank, res in enumerate(report.results, start=1):
        s = res.summary_dict()
        star = "★" if s["pareto_optimal"] else ""
        lines.append(
            f"| {rank} | `{s['name']}` | {s['chunker']} | {s['chunk_size']} | {s['retriever']} | "
            f"{s['embedder']} | {s['recall_at_k']:.3f} | {s['mrr']:.3f} | {s['ndcg_at_k']:.3f} | "
            f"{s['keyword_coverage']:.3f} | {s['p95_latency_ms']:.2f} | ${s['cost_per_1k_queries_usd']:.5f} | {star} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def render_dashboard_html(report_dict: dict[str, Any], live_api: bool = False) -> str:
    """
    Generate a self-contained, responsive Tailwind CSS + Chart.js dashboard.
    Works both as a standalone exported HTML file AND as the live web dashboard UI.
    """
    payload = json.dumps(report_dict)
    live_flag = "true" if live_api else "false"
    return f"""<!DOCTYPE html>
<html lang="en" class="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>RAGBench — Evaluation & Chunking Harness</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <script>
    tailwind.config = {{
      darkMode: 'class',
      theme: {{
        extend: {{
          colors: {{
            surface: '#0f172a',
            card: '#1e293b',
            accent: '#38bdf8'
          }}
        }}
      }}
    }};
  </script>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen antialiased">
  <header class="border-b border-slate-800 bg-slate-900/80 backdrop-blur sticky top-0 z-20">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex flex-wrap items-center justify-between gap-4">
      <div class="flex items-center gap-3">
        <div class="w-9 h-9 rounded-lg bg-sky-500/20 border border-sky-400/40 flex items-center justify-center text-sky-400 font-bold text-lg">R</div>
        <div>
          <h1 class="text-lg font-semibold tracking-tight text-white">RAGBench <span class="text-xs font-normal px-2 py-0.5 ml-1 rounded-full bg-sky-500/15 text-sky-300 border border-sky-500/30">Eval Harness</span></h1>
          <p id="run-meta" class="text-xs text-slate-400"></p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <button onclick="downloadCSV()" class="px-3 py-1.5 text-xs font-medium rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 transition">Export CSV</button>
        <button onclick="downloadJSON()" class="px-3 py-1.5 text-xs font-medium rounded-lg bg-sky-600 hover:bg-sky-500 text-white transition">Export JSON</button>
      </div>
    </div>
  </header>

  <main class="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6">
    <!-- KPI Strip -->
    <section id="kpi-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4"></section>

    <!-- Filters -->
    <section class="bg-slate-900 border border-slate-800 rounded-xl p-4 flex flex-wrap items-center gap-4">
      <div class="text-xs font-semibold uppercase tracking-wider text-slate-400">Filter Matrix</div>
      <select id="filter-chunker" onchange="applyFilters()" class="bg-slate-800 border border-slate-700 rounded-lg px-3 py-1.5 text-sm text-slate-200">
        <option value="all">All Chunkers</option>
      </select>
      <select id="filter-retriever" onchange="applyFilters()" class="bg-slate-800 border border-slate-700 rounded-lg px-3 py-1.5 text-sm text-slate-200">
        <option value="all">All Retrievers</option>
      </select>
      <select id="filter-embedder" onchange="applyFilters()" class="bg-slate-800 border border-slate-700 rounded-lg px-3 py-1.5 text-sm text-slate-200">
        <option value="all">All Embedders</option>
      </select>
      <label class="inline-flex items-center gap-2 text-sm text-slate-300 ml-auto cursor-pointer">
        <input id="filter-pareto" type="checkbox" onchange="applyFilters()" class="rounded border-slate-600 bg-slate-800 text-sky-500" />
        <span>Pareto Optimal Only ★</span>
      </label>
    </section>

    <!-- Charts -->
    <section class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div class="bg-slate-900 border border-slate-800 rounded-xl p-5">
        <div class="flex items-center justify-between mb-3">
          <div>
            <h2 class="text-sm font-semibold text-white">Recall@K vs. p95 Latency (Pareto Frontier)</h2>
            <p class="text-xs text-slate-400">Top-left is optimal: higher recall with lower tail latency</p>
          </div>
        </div>
        <div class="h-72"><canvas id="paretoChart"></canvas></div>
      </div>

      <div class="bg-slate-900 border border-slate-800 rounded-xl p-5">
        <div class="flex items-center justify-between mb-3">
          <div>
            <h2 class="text-sm font-semibold text-white">Top Configurations: NDCG@K &amp; Keyword Coverage</h2>
            <p class="text-xs text-slate-400">Ranking quality paired with factual answer coverage</p>
          </div>
        </div>
        <div class="h-72"><canvas id="barChart"></canvas></div>
      </div>
    </section>

    <!-- Leaderboard Table -->
    <section class="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
      <div class="px-5 py-4 border-b border-slate-800 flex items-center justify-between">
        <div>
          <h2 class="text-sm font-semibold text-white">Experiment Matrix Leaderboard</h2>
          <p class="text-xs text-slate-400">Click any row to inspect per-query retrieval traces &amp; misses</p>
        </div>
        <span id="row-count" class="text-xs text-slate-400"></span>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse text-sm">
          <thead>
            <tr class="bg-slate-950/60 text-slate-400 text-xs uppercase tracking-wider border-b border-slate-800">
              <th class="py-3 px-4">Config</th>
              <th class="py-3 px-3">Chunker</th>
              <th class="py-3 px-3 text-right">Size</th>
              <th class="py-3 px-3">Retriever</th>
              <th class="py-3 px-3">Embedder</th>
              <th class="py-3 px-3 text-right">Recall@K</th>
              <th class="py-3 px-3 text-right">MRR</th>
              <th class="py-3 px-3 text-right">NDCG@K</th>
              <th class="py-3 px-3 text-right">KW Cov</th>
              <th class="py-3 px-3 text-right">p95 (ms)</th>
              <th class="py-3 px-3 text-right">$/1k Q</th>
            </tr>
          </thead>
          <tbody id="leaderboard-body" class="divide-y divide-slate-800/70"></tbody>
        </table>
      </div>
    </section>

    <!-- Per-Query Trace Inspector -->
    <section class="bg-slate-900 border border-slate-800 rounded-xl p-5">
      <div class="flex flex-wrap items-center justify-between gap-2 mb-4">
        <div>
          <h2 class="text-sm font-semibold text-white">Query-Level Retrieval Inspector</h2>
          <p id="selected-exp-label" class="text-xs text-sky-400 mt-0.5"></p>
        </div>
        <select id="trace-filter" onchange="renderTraces()" class="bg-slate-800 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-200">
          <option value="all">All Queries</option>
          <option value="misses">Imperfect Recall (&lt; 1.0)</option>
          <option value="perfect">Perfect Recall (1.0)</option>
        </select>
      </div>
      <div id="traces-container" class="space-y-3"></div>
    </section>
  </main>

  <script>
    const LIVE_API = {live_flag};
    const REPORT = {payload};
    let filtered = [...REPORT.results];
    let selectedExp = filtered[0] || null;
    let paretoChart = null;
    let barChart = null;

    function init() {{
      document.getElementById('run-meta').textContent =
        `${{REPORT.run_id}} • ${{REPORT.num_documents}} docs • ${{REPORT.num_queries}} queries • ${{REPORT.results.length}} configs`;

      populateSelect('filter-chunker', [...new Set(REPORT.results.map(r => r.chunker))]);
      populateSelect('filter-retriever', [...new Set(REPORT.results.map(r => r.retriever))]);
      populateSelect('filter-embedder', [...new Set(REPORT.results.map(r => r.embedder))]);
      applyFilters();
    }}

    function populateSelect(id, values) {{
      const el = document.getElementById(id);
      values.sort().forEach(v => {{
        const opt = document.createElement('option');
        opt.value = v;
        opt.textContent = v;
        el.appendChild(opt);
      }});
    }}

    function applyFilters() {{
      const ch = document.getElementById('filter-chunker').value;
      const ret = document.getElementById('filter-retriever').value;
      const emb = document.getElementById('filter-embedder').value;
      const paretoOnly = document.getElementById('filter-pareto').checked;

      filtered = REPORT.results.filter(r =>
        (ch === 'all' || r.chunker === ch) &&
        (ret === 'all' || r.retriever === ret) &&
        (emb === 'all' || r.embedder === emb) &&
        (!paretoOnly || r.pareto_optimal)
      );
      if (!filtered.includes(selectedExp)) {{
        selectedExp = filtered[0] || null;
      }}
      renderKPIs();
      renderCharts();
      renderTable();
      renderTraces();
    }}

    function renderKPIs() {{
      const grid = document.getElementById('kpi-grid');
      if (!filtered.length) {{
        grid.innerHTML = '<div class="col-span-4 text-slate-400 text-sm">No experiments match current filters.</div>';
        return;
      }}
      const bestRecall = filtered.reduce((a, b) => b.recall_at_k > a.recall_at_k ? b : a);
      const bestNdcg = filtered.reduce((a, b) => b.ndcg_at_k > a.ndcg_at_k ? b : a);
      const fastest = filtered.reduce((a, b) => b.p95_latency_ms < a.p95_latency_ms ? b : a);
      const cheapest = filtered.reduce((a, b) => b.cost_per_1k_queries_usd < a.cost_per_1k_queries_usd ? b : a);

      const cards = [
        {{ label: 'Best Recall@K', value: (bestRecall.recall_at_k * 100).toFixed(1) + '%', sub: bestRecall.name, color: 'text-emerald-400' }},
        {{ label: 'Top NDCG@K', value: bestNdcg.ndcg_at_k.toFixed(3), sub: bestNdcg.name, color: 'text-sky-400' }},
        {{ label: 'Lowest p95 Latency', value: fastest.p95_latency_ms.toFixed(2) + ' ms', sub: fastest.name, color: 'text-amber-400' }},
        {{ label: 'Lowest Cost / 1k Q', value: '$' + cheapest.cost_per_1k_queries_usd.toFixed(5), sub: cheapest.name, color: 'text-violet-400' }},
      ];
      grid.innerHTML = cards.map(c => `
        <div class="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div class="text-xs text-slate-400 uppercase tracking-wider">${{c.label}}</div>
          <div class="text-2xl font-bold mt-1 ${{c.color}}">${{c.value}}</div>
          <div class="text-xs text-slate-500 mt-1 truncate" title="${{c.sub}}">${{c.sub}}</div>
        </div>
      `).join('');
    }}

    function renderCharts() {{
      const retrieverColors = {{
        dense: '#38bdf8',
        bm25: '#f59e0b',
        hybrid_rrf: '#34d399',
        mmr: '#a78bfa'
      }};

      if (paretoChart) paretoChart.destroy();
      const grouped = {{}};
      filtered.forEach(r => {{
        (grouped[r.retriever] = grouped[r.retriever] || []).push({{
          x: r.p95_latency_ms,
          y: +(r.recall_at_k * 100).toFixed(2),
          label: r.name,
          pareto: r.pareto_optimal
        }});
      }});
      paretoChart = new Chart(document.getElementById('paretoChart'), {{
        type: 'scatter',
        data: {{
          datasets: Object.entries(grouped).map(([ret, pts]) => ({{
            label: ret,
            data: pts,
            backgroundColor: retrieverColors[ret] || '#94a3b8',
            pointRadius: pts.map(p => p.pareto ? 7 : 4.5),
            pointBorderColor: pts.map(p => p.pareto ? '#ffffff' : 'transparent'),
            pointBorderWidth: 2
          }}))
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{
            legend: {{ labels: {{ color: '#cbd5e1', font: {{ size: 11 }} }} }},
            tooltip: {{
              callbacks: {{
                label: ctx => `${{ctx.raw.label}}: Recall ${{ctx.raw.y}}%, p95 ${{ctx.raw.x}} ms${{ctx.raw.pareto ? ' ★' : ''}}`
              }}
            }}
          }},
          scales: {{
            x: {{ title: {{ display: true, text: 'p95 Latency (ms)', color: '#94a3b8' }}, grid: {{ color: '#1e293b' }}, ticks: {{ color: '#94a3b8' }} }},
            y: {{ title: {{ display: true, text: 'Recall@K (%)', color: '#94a3b8' }}, min: 0, max: 105, grid: {{ color: '#1e293b' }}, ticks: {{ color: '#94a3b8' }} }}
          }}
        }}
      }});

      if (barChart) barChart.destroy();
      const topN = filtered.slice(0, 8);
      barChart = new Chart(document.getElementById('barChart'), {{
        type: 'bar',
        data: {{
          labels: topN.map(r => r.name.length > 22 ? r.name.slice(0, 22) + '…' : r.name),
          datasets: [
            {{ label: 'NDCG@K', data: topN.map(r => r.ndcg_at_k), backgroundColor: '#38bdf8', borderRadius: 4 }},
            {{ label: 'Keyword Coverage', data: topN.map(r => r.keyword_coverage), backgroundColor: '#34d399', borderRadius: 4 }}
          ]
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{ legend: {{ labels: {{ color: '#cbd5e1', font: {{ size: 11 }} }} }} }},
          scales: {{
            x: {{ grid: {{ display: false }}, ticks: {{ color: '#94a3b8', font: {{ size: 10 }} }} }},
            y: {{ min: 0, max: 1.05, grid: {{ color: '#1e293b' }}, ticks: {{ color: '#94a3b8' }} }}
          }}
        }}
      }});
    }}

    function renderTable() {{
      const tbody = document.getElementById('leaderboard-body');
      document.getElementById('row-count').textContent = `${{filtered.length}} configurations shown`;
      tbody.innerHTML = filtered.map((r, idx) => {{
        const active = selectedExp && selectedExp.name === r.name;
        return `
          <tr onclick="selectExp(${{idx}})" class="cursor-pointer transition ${{active ? 'bg-sky-500/10' : 'hover:bg-slate-800/60'}}">
            <td class="py-2.5 px-4 font-mono text-xs text-slate-200">
              ${{r.pareto_optimal ? '<span class="text-amber-400 mr-1" title="Pareto Optimal">★</span>' : ''}}${{r.name}}
            </td>
            <td class="py-2.5 px-3 text-xs text-slate-300">${{r.chunker}}</td>
            <td class="py-2.5 px-3 text-xs text-right text-slate-300">${{r.chunk_size}}</td>
            <td class="py-2.5 px-3"><span class="px-2 py-0.5 rounded text-xs bg-slate-800 border border-slate-700 text-sky-300">${{r.retriever}}</span></td>
            <td class="py-2.5 px-3 text-xs text-slate-400">${{r.embedder}}</td>
            <td class="py-2.5 px-3 text-xs text-right font-semibold ${{r.recall_at_k >= 0.85 ? 'text-emerald-400' : 'text-slate-200'}}">${{(r.recall_at_k * 100).toFixed(1)}}%</td>
            <td class="py-2.5 px-3 text-xs text-right text-slate-300">${{r.mrr.toFixed(3)}}</td>
            <td class="py-2.5 px-3 text-xs text-right text-sky-300 font-medium">${{r.ndcg_at_k.toFixed(3)}}</td>
            <td class="py-2.5 px-3 text-xs text-right text-slate-300">${{(r.keyword_coverage * 100).toFixed(0)}}%</td>
            <td class="py-2.5 px-3 text-xs text-right text-slate-300">${{r.p95_latency_ms.toFixed(2)}}</td>
            <td class="py-2.5 px-3 text-xs text-right text-slate-400">$${{r.cost_per_1k_queries_usd.toFixed(5)}}</td>
          </tr>
        `;
      }}).join('');
    }}

    function selectExp(idx) {{
      selectedExp = filtered[idx];
      renderTable();
      renderTraces();
    }}

    function renderTraces() {{
      const box = document.getElementById('traces-container');
      const label = document.getElementById('selected-exp-label');
      if (!selectedExp) {{
        label.textContent = '';
        box.innerHTML = '<p class="text-sm text-slate-400">Select an experiment row above.</p>';
        return;
      }}
      label.textContent = `Inspecting: ${{selectedExp.name}} (${{selectedExp.num_chunks}} chunks, avg ${{selectedExp.avg_chunk_tokens}} tokens)`;
      const mode = document.getElementById('trace-filter').value;
      const traces = (selectedExp.traces || []).filter(t =>
        mode === 'all' ||
        (mode === 'misses' && t.recall_at_k < 1.0) ||
        (mode === 'perfect' && t.recall_at_k >= 1.0)
      );

      if (!traces.length) {{
        box.innerHTML = '<p class="text-sm text-slate-400">No queries match this trace filter.</p>';
        return;
      }}
      box.innerHTML = traces.map(t => `
        <div class="rounded-lg border border-slate-800 bg-slate-950/60 p-3.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="text-sm font-medium text-slate-100"><span class="text-slate-500 font-mono mr-2">${{t.query_id}}</span>${{t.query}}</div>
            <div class="flex items-center gap-2 text-xs">
              <span class="px-2 py-0.5 rounded bg-slate-800 text-slate-300">${{t.category}}</span>
              <span class="px-2 py-0.5 rounded ${{t.recall_at_k >= 1 ? 'bg-emerald-500/20 text-emerald-300' : 'bg-rose-500/20 text-rose-300'}}">Recall ${{(t.recall_at_k * 100).toFixed(0)}}%</span>
              <span class="text-slate-400">MRR ${{t.mrr.toFixed(2)}}</span>
              <span class="text-slate-400">${{t.latency_ms.toFixed(2)}} ms</span>
            </div>
          </div>
          <div class="mt-2 text-xs text-slate-400">Expected docs: <span class="font-mono text-slate-300">${{t.relevant_doc_ids.join(', ')}}</span></div>
          <div class="mt-2 grid grid-cols-1 md:grid-cols-2 gap-2">
            ${{t.retrieved.slice(0, 4).map((c, i) => {{
              const hit = t.relevant_doc_ids.includes(c.doc_id);
              return `
                <div class="p-2 rounded border ${{hit ? 'border-emerald-500/30 bg-emerald-500/5' : 'border-slate-800 bg-slate-900/50'}} text-xs">
                  <div class="flex justify-between font-mono text-[11px] ${{hit ? 'text-emerald-300' : 'text-slate-400'}}">
                    <span>#${{i + 1}} ${{c.chunk_id}}</span>
                    <span>score: ${{c.score}}</span>
                  </div>
                  <p class="text-slate-400 mt-1 line-clamp-2">${{c.text_preview}}...</p>
                </div>
              `;
            }}).join('')}}
          </div>
        </div>
      `).join('');
    }}

    function downloadJSON() {{
      const blob = new Blob([JSON.stringify(REPORT, null, 2)], {{ type: 'application/json' }});
      triggerDownload(blob, `${{REPORT.run_id}}_report.json`);
    }}

    function downloadCSV() {{
      const cols = ['name','chunker','chunk_size','chunk_overlap','retriever','embedder','recall_at_k','mrr','ndcg_at_k','keyword_coverage','p50_latency_ms','p95_latency_ms','cost_per_1k_queries_usd','pareto_optimal'];
      const lines = [cols.join(',')].concat(filtered.map(r => cols.map(c => JSON.stringify(r[c] ?? '')).join(',')));
      const blob = new Blob([lines.join('\n')], {{ type: 'text/csv' }});
      triggerDownload(blob, `${{REPORT.run_id}}_summary.csv`);
    }}

    function triggerDownload(blob, filename) {{
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(url);
    }}

    init();
  </script>
</body>
</html>
"""


def export_html(report: BenchmarkReport, output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_dashboard_html(report.to_dict(), live_api=False), encoding="utf-8")
    return path


def export_all(report: BenchmarkReport, out_dir: str | Path) -> dict[str, Path]:
    base = Path(out_dir)
    base.mkdir(parents=True, exist_ok=True)
    return {
        "json": export_json(report, base / "latest_report.json"),
        "csv": export_csv(report, base / "summary.csv"),
        "md": export_markdown(report, base / "report.md"),
        "html": export_html(report, base / "report.html"),
    }
