import json
import random
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

# Naikkan batas rekursi Python agar n=5000 tidak langsung RecursionError
sys.setrecursionlimit(20000)

MOD = 1_000_000_007


# ==========================================
# 1. LINEAR SEARCH (Iteratif & Rekursif)
# ==========================================
def linear_search_iterative(arr, target):
    for i, val in enumerate(arr):
        if val == target:
            return i
    return -1


def linear_search_recursive(arr, target, idx=0):
    if idx >= len(arr):
        return -1
    if arr[idx] == target:
        return idx
    return linear_search_recursive(arr, target, idx + 1)


# ==========================================
# 2. BINARY SEARCH (Iteratif & Rekursif)
# ==========================================
def binary_search_iterative(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1


def binary_search_recursive(arr, target, left, right):
    if left > right:
        return -1
    mid = (left + right) // 2
    if arr[mid] == target:
        return mid
    elif arr[mid] < target:
        return binary_search_recursive(arr, target, mid + 1, right)
    else:
        return binary_search_recursive(arr, target, left, mid - 1)


# ==========================================
# 3. HITUNG PANGKAT a^n (Iteratif & Rekursif)
# ==========================================
def power_iterative(base, exp):
    res = 1
    b = base % MOD
    e = exp
    while e > 0:
        if e % 2 == 1:
            res = (res * b) % MOD
        b = (b * b) % MOD
        e //= 2
    return res


def power_recursive(base, exp):
    if exp == 0:
        return 1
    half = power_recursive(base, exp // 2) % MOD
    res = (half * half) % MOD
    if exp % 2 == 1:
        res = (res * (base % MOD)) % MOD
    return res


def parse_sizes(raw_sizes):
    sizes = []
    for part in str(raw_sizes).split(","):
        part = part.strip()
        if part.isdigit():
            n = int(part)
            if 0 < n <= 100000:
                sizes.append(n)
    return sorted(sizes) if sizes else [10, 100, 500, 1000, 2500, 5000]


def run_benchmark(payload):
    algo = payload.get("algo", "linear")
    mode = payload.get("mode", "both")
    scenario = payload.get("scenario", "worst")
    sizes = parse_sizes(payload.get("sizes", "10,100,500,1000,2500,5000"))
    reps = int(payload.get("reps", 300))
    reps = max(10, min(reps, 10000))

    run_iter = mode in ("both", "iter")
    run_rec = mode in ("both", "rec")

    if algo == "binary":
        algo_name = "Binary Search"
        complexity = (
            "Iteratif: O(log n) waktu, O(1) ruang | "
            "Rekursif: O(log n) waktu, O(log n) call stack"
        )
    elif algo == "power":
        algo_name = "Hitung Pangkat (a^n)"
        complexity = (
            "Iteratif: O(log n) waktu, O(1) ruang | "
            "Rekursif: O(log n) waktu, O(log n) call stack"
        )
    else:
        algo = "linear"
        algo_name = "Linear Search"
        complexity = (
            "Iteratif: O(n) waktu, O(1) ruang | "
            "Rekursif: O(n) waktu, O(n) call stack"
        )

    results = []
    for n in sizes:
        iter_us = None
        rec_us = None
        diff_us = None
        status = "OK"

        if algo == "power":
            if scenario == "best":
                exp = 1
            elif scenario == "avg":
                exp = random.randint(1, n)
            else:
                exp = n

            if run_iter:
                for _ in range(10):
                    power_iterative(3, exp)
                t0 = time.perf_counter_ns()
                for _ in range(reps):
                    power_iterative(3, exp)
                iter_us = ((time.perf_counter_ns() - t0) / reps) / 1000.0

            if run_rec:
                try:
                    for _ in range(5):
                        power_recursive(3, exp)
                    t0 = time.perf_counter_ns()
                    for _ in range(reps):
                        power_recursive(3, exp)
                    rec_us = ((time.perf_counter_ns() - t0) / reps) / 1000.0
                except RecursionError:
                    status = "RecursionError (Stack Penuh)"
        else:
            data = list(range(1, n + 1))
            if scenario == "best":
                target = data[0] if algo == "linear" else data[(n - 1) // 2]
            elif scenario == "avg":
                target = random.choice(data)
            else:
                target = -1

            if run_iter:
                fn_iter = (
                    linear_search_iterative
                    if algo == "linear"
                    else binary_search_iterative
                )
                for _ in range(10):
                    fn_iter(data, target)
                t0 = time.perf_counter_ns()
                for _ in range(reps):
                    fn_iter(data, target)
                iter_us = ((time.perf_counter_ns() - t0) / reps) / 1000.0

            if run_rec:
                if algo == "linear" and n > 5000:
                    status = "Skipped (n > 5000)"
                else:
                    try:
                        if algo == "linear":
                            for _ in range(3):
                                linear_search_recursive(data, target, 0)
                            t0 = time.perf_counter_ns()
                            for _ in range(reps):
                                linear_search_recursive(data, target, 0)
                        else:
                            for _ in range(3):
                                binary_search_recursive(data, target, 0, len(data) - 1)
                            t0 = time.perf_counter_ns()
                            for _ in range(reps):
                                binary_search_recursive(data, target, 0, len(data) - 1)
                        rec_us = ((time.perf_counter_ns() - t0) / reps) / 1000.0
                    except RecursionError:
                        status = "RecursionError (Stack Penuh)"

        if iter_us is not None and rec_us is not None:
            diff_us = rec_us - iter_us

        results.append(
            {
                "n": n,
                "iterUs": iter_us,
                "recUs": rec_us,
                "diffUs": diff_us,
                "status": status,
            }
        )

    return {
        "algoName": algo_name,
        "complexity": complexity,
        "results": results,
    }


HTML_PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Tugas Besar AKA - Python Web Benchmark</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 24px; }
    .wrap { max-width: 1100px; margin: 0 auto; }
    h1 { margin: 0 0 6px; font-size: 1.5rem; }
    .sub { color: #94a3b8; margin: 0 0 20px; font-size: 0.92rem; }
    .grid { display: grid; grid-template-columns: 320px 1fr; gap: 20px; }
    @media (max-width: 850px) { .grid { grid-template-columns: 1fr; } }
    .card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 18px; }
    label { display: block; font-size: 0.85rem; font-weight: 600; margin: 12px 0 6px; color: #cbd5e1; }
    label:first-child { margin-top: 0; }
    select, input { width: 100%; box-sizing: border-box; padding: 10px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: #f8fafc; }
    button { width: 100%; margin-top: 14px; padding: 11px; border: 0; border-radius: 8px; font-weight: 700; cursor: pointer; background: #3b82f6; color: white; }
    button:hover { background: #2563eb; }
    button.sec { background: #475569; margin-top: 8px; }
    .meta { margin-top: 14px; padding: 10px 12px; background: #0f172a; border-radius: 8px; font-size: 0.82rem; color: #93c5fd; }
    .chart-box { height: 320px; position: relative; margin-bottom: 18px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
    th, td { padding: 9px 10px; border-bottom: 1px solid #334155; text-align: right; }
    th:first-child, td:first-child { text-align: left; }
    th { background: #0f172a; color: #94a3b8; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Tugas Besar AKA — Web Benchmark (Python)</h1>
    <p class="sub">Perbandingan Running Time Iteratif vs Rekursif &bull; Tanpa Install Library Tambahan</p>
    <div class="grid">
      <div class="card">
        <label for="algo">Studi Kasus Algoritma</label>
        <select id="algo">
          <option value="linear">Linear Search</option>
          <option value="binary">Binary Search</option>
          <option value="power">Hitung Pangkat (a^n)</option>
        </select>

        <label for="mode">Metode Eksekusi</label>
        <select id="mode">
          <option value="both">Iteratif vs Rekursif</option>
          <option value="iter">Iteratif Saja</option>
          <option value="rec">Rekursif Saja</option>
        </select>

        <label for="scenario">Skenario Pengujian</label>
        <select id="scenario">
          <option value="worst">Worst Case</option>
          <option value="best">Best Case</option>
          <option value="avg">Average Case</option>
        </select>

        <label for="sizes">Input Size (n, pisah koma)</label>
        <input id="sizes" value="10, 100, 500, 1000, 2500, 5000" />

        <label for="reps">Repetisi per n</label>
        <input id="reps" type="number" value="200" min="10" max="10000" />

        <button id="runBtn" onclick="runTest()">Jalankan Benchmark</button>
        <button class="sec" onclick="downloadCSV()">Export CSV</button>

        <div class="meta" id="complexityBox">Memuat info kompleksitas...</div>
      </div>

      <div class="card">
        <div class="chart-box"><canvas id="chart"></canvas></div>
        <table>
          <thead>
            <tr>
              <th>Input (n)</th>
              <th>Iteratif (us)</th>
              <th>Rekursif (us)</th>
              <th>Selisih (us)</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody id="tbody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <script>
    let chart;
    let lastData = [];

    function fmtNum(v) {
      return (typeof v === 'number' && Number.isFinite(v)) ? v.toFixed(4) : '-';
    }

    async function runTest() {
      const btn = document.getElementById('runBtn');
      btn.disabled = true;
      btn.textContent = 'Menjalankan...';
      try {
        const payload = {
          algo: document.getElementById('algo').value,
          mode: document.getElementById('mode').value,
          scenario: document.getElementById('scenario').value,
          sizes: document.getElementById('sizes').value,
          reps: parseInt(document.getElementById('reps').value || '200', 10)
        };

        const res = await fetch('/api/benchmark', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        lastData = Array.isArray(data.results) ? data.results : [];
        document.getElementById('complexityBox').textContent = data.complexity || '';

        const tbody = document.getElementById('tbody');
        tbody.innerHTML = lastData.map(r => (
          '<tr>' +
            '<td>' + r.n + '</td>' +
            '<td>' + fmtNum(r.iterUs) + '</td>' +
            '<td>' + fmtNum(r.recUs) + '</td>' +
            '<td>' + fmtNum(r.diffUs) + '</td>' +
            '<td>' + (r.status || 'OK') + '</td>' +
          '</tr>'
        )).join('');

        const ctx = document.getElementById('chart').getContext('2d');
        if (chart) chart.destroy();
        const datasets = [];
        if (payload.mode !== 'rec') {
          datasets.push({
            label: 'Iteratif (us)',
            data: lastData.map(r => r.iterUs),
            borderColor: '#38bdf8',
            tension: 0.2
          });
        }
        if (payload.mode !== 'iter') {
          datasets.push({
            label: 'Rekursif (us)',
            data: lastData.map(r => r.recUs),
            borderColor: '#f87171',
            tension: 0.2
          });
        }
        chart = new Chart(ctx, {
          type: 'line',
          data: { labels: lastData.map(r => r.n), datasets },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { title: { display: true, text: (data.algoName || 'Benchmark') + ' (' + payload.scenario + ')', color: '#e2e8f0' } },
            scales: {
              x: { ticks: { color: '#94a3b8' } },
              y: { beginAtZero: true, ticks: { color: '#94a3b8' } }
            }
          }
        });
      } finally {
        btn.disabled = false;
        btn.textContent = 'Jalankan Benchmark';
      }
    }

    function downloadCSV() {
      if (!lastData.length) return;
      const lines = ['n,iter_us,rec_us,diff_us,status'];
      for (const r of lastData) {
        lines.push([r.n, r.iterUs ?? '', r.recUs ?? '', r.diffUs ?? '', r.status ?? ''].join(','));
      }
      const blob = new Blob([lines.join('\\n')], { type: 'text/csv' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'hasil_benchmark_aka_python.csv';
      a.click();
    }

    runTest();
  </script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/api/benchmark":
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length)
            payload = json.loads(raw.decode("utf-8"))
            result = run_benchmark(payload)
            body = json.dumps(result).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    host = "127.0.0.1"
    port = 8080
    print(f"Server web AKA (Python) berjalan di http://localhost:{port}")
    print("Tekan Ctrl + C untuk menghentikan server.")
    HTTPServer((host, port), Handler).serve_forever()