def get_dashboard_html():
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Realtime Face Attendance</title>
  <style>
    :root {
      --bg: #f4efe6;
      --card: rgba(255, 250, 241, 0.92);
      --text: #1e2a24;
      --muted: #5d675f;
      --line: rgba(30, 42, 36, 0.12);
      --accent: #146356;
      --accent-soft: #d2efe8;
      --warn: #bf6d24;
      --danger: #b03930;
      --shadow: 0 24px 60px rgba(25, 36, 31, 0.12);
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", "Arial", sans-serif;
      color: var(--text);
      background:
        radial-gradient(circle at top left, rgba(20, 99, 86, 0.18), transparent 34%),
        radial-gradient(circle at bottom right, rgba(191, 109, 36, 0.16), transparent 28%),
        linear-gradient(135deg, #f8f3ea 0%, #efe4d4 100%);
      min-height: 100vh;
    }

    .shell {
      width: min(1240px, calc(100% - 32px));
      margin: 24px auto;
      display: grid;
      grid-template-columns: 1.5fr 1fr;
      gap: 18px;
    }

    .panel {
      background: var(--card);
      backdrop-filter: blur(14px);
      border: 1px solid var(--line);
      border-radius: 24px;
      box-shadow: var(--shadow);
      overflow: hidden;
    }

    .hero {
      padding: 24px;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 20px;
      border-bottom: 1px solid var(--line);
    }

    .hero h1 {
      margin: 0;
      font-size: clamp(28px, 4vw, 44px);
      line-height: 1;
      letter-spacing: -0.04em;
    }

    .hero p {
      margin: 12px 0 0;
      max-width: 680px;
      color: var(--muted);
      line-height: 1.55;
    }

    .badge {
      display: inline-flex;
      align-items: center;
      padding: 8px 12px;
      border-radius: 999px;
      background: var(--accent-soft);
      color: var(--accent);
      font-weight: 600;
      font-size: 13px;
      gap: 8px;
      white-space: nowrap;
    }

    .video-wrap {
      padding: 20px 24px 24px;
    }

    .video-card {
      border-radius: 22px;
      overflow: hidden;
      border: 1px solid var(--line);
      background: #121917;
      position: relative;
    }

    .video-card img {
      display: block;
      width: 100%;
      background: #121917;
      min-height: 320px;
      object-fit: cover;
    }

    .hint {
      margin-top: 16px;
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
    }

    .tip {
      padding: 14px;
      border-radius: 18px;
      background: rgba(255, 255, 255, 0.55);
      border: 1px solid var(--line);
      color: var(--muted);
      line-height: 1.45;
      min-height: 84px;
    }

    .side {
      padding: 18px;
      display: grid;
      gap: 16px;
      align-content: start;
    }

    .card {
      border: 1px solid var(--line);
      border-radius: 20px;
      padding: 16px;
      background: rgba(255, 255, 255, 0.55);
    }

    .card h2 {
      margin: 0 0 12px;
      font-size: 16px;
      letter-spacing: 0.02em;
      text-transform: uppercase;
    }

    .controls {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-bottom: 12px;
    }

    button {
      border: none;
      border-radius: 14px;
      padding: 12px 16px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      color: white;
      background: linear-gradient(135deg, #146356 0%, #0e4a40 100%);
      transition: transform 0.18s ease, box-shadow 0.18s ease;
      box-shadow: 0 10px 24px rgba(20, 99, 86, 0.22);
    }

    button:hover {
      transform: translateY(-1px);
    }

    pre, .list {
      margin: 0;
      white-space: pre-wrap;
      word-break: break-word;
      color: var(--muted);
      line-height: 1.5;
      font-size: 13px;
    }

    .event {
      padding: 10px 0;
      border-top: 1px solid var(--line);
    }

    .event:first-child {
      border-top: none;
      padding-top: 0;
    }

    .ok { color: var(--accent); }
    .warn { color: var(--warn); }
    .danger { color: var(--danger); }

    @media (max-width: 980px) {
      .shell {
        grid-template-columns: 1fr;
      }

      .hint {
        grid-template-columns: 1fr;
      }
    }
  </style>
</head>
<body>
  <div class="shell">
    <section class="panel">
      <div class="hero">
        <div>
          <div class="badge">Local laptop test mode</div>
          <h1>Realtime Face Attendance</h1>
          <p>
            Add one reference image per employee inside the <code>dataset</code> folder
            using the file name format <code>Axxxxx.jpg</code>. The live camera flow will
            only mark attendance after stable recognition and basic liveness checks.
          </p>
        </div>
      </div>
      <div class="video-wrap">
        <div class="video-card">
          <img src="/video_feed" alt="Realtime camera feed" />
        </div>
        <div class="hint">
          <div class="tip">Keep only one employee photo per code. Example: <code>A00001.jpg</code></div>
          <div class="tip">Stand 40-70 cm from the webcam, look at the camera, then turn your head slightly.</div>
          <div class="tip">Use <code>/docs</code> to test upload-based recognition and dataset reload.</div>
        </div>
      </div>
    </section>

    <aside class="panel side">
      <section class="card">
        <h2>Controls</h2>
        <div class="controls">
          <button onclick="reloadDataset()">Reload Dataset</button>
          <button onclick="refreshStatus()">Refresh Status</button>
        </div>
        <pre id="reloadResult">Ready.</pre>
      </section>

      <section class="card">
        <h2>System Status</h2>
        <pre id="systemStatus">Loading...</pre>
      </section>

      <section class="card">
        <h2>Employees</h2>
        <div class="list" id="userList">Loading...</div>
      </section>

      <section class="card">
        <h2>Recent Attendance</h2>
        <div class="list" id="attendanceList">Loading...</div>
      </section>
    </aside>
  </div>

  <script>
    async function getJson(url, options) {
      const response = await fetch(url, options);
      if (!response.ok) {
        const text = await response.text();
        throw new Error(text || response.statusText);
      }
      return response.json();
    }

    async function refreshStatus() {
      try {
        const [status, users, attendance] = await Promise.all([
          getJson('/system_status'),
          getJson('/users'),
          getJson('/today_attendance')
        ]);

        document.getElementById('systemStatus').textContent = JSON.stringify(status, null, 2);
        document.getElementById('userList').innerHTML = users.users.length
          ? users.users.map(user => `<div class="event"><strong>${user.id}</strong><br>${user.name}</div>`).join('')
          : '<span class="warn">No employees loaded yet.</span>';

        document.getElementById('attendanceList').innerHTML = attendance.records.length
          ? attendance.records.slice(0, 12).map(item => `
              <div class="event">
                <strong>${item.user_id}</strong> - ${item.name}<br>
                <span class="ok">${item.event}</span><br>
                ${item.captured_at}<br>
                similarity=${item.similarity ?? 'n/a'} | live=${item.liveness_score ?? 'n/a'}
              </div>
            `).join('')
          : '<span class="warn">No attendance records for today.</span>';
      } catch (error) {
        document.getElementById('systemStatus').textContent = error.message;
      }
    }

    async function reloadDataset() {
      const output = document.getElementById('reloadResult');
      output.textContent = 'Reloading dataset...';
      try {
        const response = await getJson('/reload_dataset', { method: 'POST' });
        output.textContent = JSON.stringify(response, null, 2);
        refreshStatus();
      } catch (error) {
        output.textContent = error.message;
      }
    }

    refreshStatus();
    setInterval(refreshStatus, 10000);
  </script>
</body>
</html>
"""
