def get_dashboard_html():
    return """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <title>Dashboard Chấm Công Khuôn Mặt</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #f2e9dc;
      --panel: rgba(255, 249, 241, 0.95);
      --line: rgba(23, 42, 34, 0.12);
      --text: #162821;
      --muted: #617166;
      --ok: #156b59;
      --warn: #b2702f;
      --danger: #b53d33;
      --dark: #102123;
      --shadow: 0 20px 60px rgba(22, 40, 33, 0.14);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    html, body {
      width: 1920px;
      height: 1080px;
      overflow: hidden;
      font-family: 'Be Vietnam Pro', 'Segoe UI', sans-serif;
      color: var(--text);
      background: radial-gradient(circle at top left, rgba(21, 107, 89, 0.18), transparent 28%),
                  radial-gradient(circle at bottom right, rgba(178, 112, 47, 0.16), transparent 22%),
                  linear-gradient(135deg, #f7f1e8, #ebddca);
    }

    .shell {
      width: 1920px;
      height: 1080px;
      display: grid;
      grid-template-columns: 1340px 1fr;
      gap: 16px;
      padding: 16px;
    }

    .panel {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 24px;
      box-shadow: var(--shadow);
      backdrop-filter: blur(16px);
      overflow: hidden;
    }

    .left {
      display: grid;
      grid-template-rows: auto auto 1fr auto;
    }

    .head {
      padding: 20px 24px 16px;
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 18px;
      border-bottom: 1px solid var(--line);
    }

    .tag {
      display: inline-flex;
      padding: 8px 14px;
      border-radius: 999px;
      background: rgba(21, 107, 89, 0.12);
      color: var(--ok);
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }

    h1 {
      margin: 10px 0 6px;
      font-size: 42px;
      line-height: 1;
      letter-spacing: -0.03em;
      font-weight: 800;
    }

    .sub {
      max-width: 800px;
      color: var(--muted);
      font-size: 14px;
      line-height: 1.5;
    }

    .clock {
      text-align: right;
    }

    .time {
      font-size: 52px;
      font-weight: 800;
      letter-spacing: -0.04em;
      line-height: 1;
    }

    .date, .sync {
      font-size: 14px;
      color: var(--muted);
      margin-top: 6px;
    }

    .strip {
      padding: 12px 24px 0;
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
    }

    .pill {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 10px 14px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.6);
      border: 1px solid var(--line);
      font-size: 13px;
      font-weight: 600;
    }

    .dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: #7b8a80;
    }

    .dot.ok {
      background: var(--ok);
      animation: pulse-dot 2s ease-in-out infinite;
    }

    .dot.warn {
      background: var(--warn);
    }

    .dot.danger {
      background: var(--danger);
      animation: pulse-dot 1s ease-in-out infinite;
    }

    @keyframes pulse-dot {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.7; transform: scale(1.1); }
    }

    .video-wrap {
      padding: 16px 24px;
      flex: 1;
    }

    .video {
      position: relative;
      height: 620px;
      border-radius: 20px;
      overflow: hidden;
      background: var(--dark);
    }

    .video img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }

    .overlay {
      position: absolute;
      left: 16px;
      right: 16px;
      bottom: 16px;
      display: flex;
      gap: 12px;
      justify-content: space-between;
      align-items: flex-end;
    }

    .overlay-card {
      max-width: 360px;
      padding: 14px 18px;
      border-radius: 16px;
      background: rgba(9, 16, 18, 0.65);
      color: #fbf4eb;
      border: 1px solid rgba(255, 255, 255, 0.12);
      backdrop-filter: blur(10px);
    }

    .overlay-label {
      font-size: 11px;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      opacity: 0.75;
      font-weight: 600;
    }

    .overlay-main {
      margin-top: 6px;
      font-size: 22px;
      font-weight: 800;
      line-height: 1.1;
    }

    .overlay-sub {
      margin-top: 8px;
      font-size: 13px;
      line-height: 1.4;
      opacity: 0.85;
    }

    .guide {
      padding: 0 24px 20px;
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
    }

    .guide-item {
      padding: 14px 16px;
      border-radius: 16px;
      background: rgba(255, 255, 255, 0.6);
      border: 1px solid var(--line);
      font-size: 13px;
      color: var(--muted);
      line-height: 1.45;
    }

    .guide-item strong {
      color: var(--text);
      font-weight: 600;
    }

    .right {
      padding: 16px;
      display: grid;
      grid-template-rows: auto auto auto 1fr auto;
      gap: 14px;
      height: calc(1080px - 32px);
      overflow: hidden;
    }

    .card {
      padding: 16px;
      border-radius: 20px;
      background: rgba(255, 255, 255, 0.6);
      border: 1px solid var(--line);
      min-height: 0;
    }

    .title {
      margin: 0 0 12px;
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--muted);
    }

    .stats {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
    }

    .metric {
      padding: 14px;
      border-radius: 16px;
      background: rgba(255, 255, 255, 0.8);
      border: 1px solid var(--line);
    }

    .metric .k {
      font-size: 11px;
      color: var(--muted);
      letter-spacing: 0.08em;
      text-transform: uppercase;
      font-weight: 600;
    }

    .metric .v {
      margin-top: 8px;
      font-size: 30px;
      font-weight: 800;
      line-height: 1;
      letter-spacing: -0.03em;
    }

    .metric .f {
      margin-top: 6px;
      font-size: 12px;
      color: var(--muted);
    }

    .hero {
      padding: 16px;
      border-radius: 16px;
      background: linear-gradient(135deg, #183a43, #24524f);
      color: #f9f2ea;
    }

    .hero .badge {
      display: inline-flex;
      padding: 6px 12px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.15);
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }

    .hero .name {
      margin-top: 12px;
      font-size: 28px;
      font-weight: 800;
      line-height: 1;
      letter-spacing: -0.02em;
    }

    .hero .code {
      margin-top: 6px;
      font-size: 16px;
      opacity: 0.85;
    }

    .hero .meta {
      margin-top: 10px;
      display: grid;
      gap: 4px;
      font-size: 13px;
      opacity: 0.9;
    }

    .empty {
      padding: 14px;
      border-radius: 14px;
      border: 1px dashed var(--line);
      color: var(--muted);
      line-height: 1.5;
      font-size: 13px;
    }

    .alerts, .feed {
      display: grid;
      gap: 8px;
    }

    .feed {
      overflow: auto;
      padding-right: 4px;
      max-height: 220px;
    }

    .feed::-webkit-scrollbar {
      width: 6px;
    }

    .feed::-webkit-scrollbar-track {
      background: transparent;
    }

    .feed::-webkit-scrollbar-thumb {
      background: var(--line);
      border-radius: 3px;
    }

    .alert, .row {
      padding: 12px 14px;
      border-radius: 14px;
      border: 1px solid transparent;
      font-size: 13px;
    }

    .alert.ok {
      background: rgba(21, 107, 89, 0.12);
      color: var(--ok);
      border-color: rgba(21, 107, 89, 0.18);
    }

    .alert.warning {
      background: rgba(178, 112, 47, 0.12);
      color: var(--warn);
      border-color: rgba(178, 112, 47, 0.18);
    }

    .alert.critical {
      background: rgba(181, 61, 51, 0.12);
      color: var(--danger);
      border-color: rgba(181, 61, 51, 0.18);
    }

    .row {
      display: grid;
      grid-template-columns: auto 1fr auto;
      gap: 12px;
      align-items: center;
      background: rgba(255, 255, 255, 0.75);
      border-color: var(--line);
    }

    .evt {
      min-width: 70px;
      text-align: center;
      padding: 6px 10px;
      border-radius: 10px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
    }

    .evt.in {
      background: rgba(21, 107, 89, 0.15);
      color: var(--ok);
    }

    .evt.out {
      background: rgba(22, 40, 33, 0.1);
      color: #23424a;
    }

    .row .name {
      font-size: 14px;
      font-weight: 700;
    }

    .row .code, .row .extra, .row .when {
      font-size: 12px;
      color: var(--muted);
      line-height: 1.4;
    }

    .actions {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
    }

    button {
      border: none;
      border-radius: 14px;
      padding: 12px 18px;
      cursor: pointer;
      font-size: 13px;
      font-weight: 700;
      color: #f8f1e8;
      background: linear-gradient(135deg, #156b59, #103f37);
      box-shadow: 0 10px 20px rgba(21, 107, 89, 0.2);
      transition: transform 0.15s ease, box-shadow 0.15s ease;
      font-family: inherit;
    }

    button:hover {
      transform: translateY(-2px);
      box-shadow: 0 14px 26px rgba(21, 107, 89, 0.25);
    }

    button:active {
      transform: translateY(0);
    }

    button.alt {
      background: linear-gradient(135deg, #26454f, #1a3035);
      box-shadow: 0 10px 20px rgba(38, 69, 79, 0.18);
    }

    .note {
      margin-top: 10px;
      font-size: 12px;
      color: var(--muted);
      min-height: 18px;
      line-height: 1.4;
    }

    code {
      font-family: 'Consolas', 'Monaco', monospace;
      background: rgba(22, 40, 33, 0.08);
      padding: 2px 8px;
      border-radius: 6px;
      font-size: 12px;
    }

    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .hero.new-event {
      animation: fadeIn 0.4s ease-out;
    }
  </style>
</head>
<body>
  <div class="shell">
    <section class="panel left">
      <div class="head">
        <div>
          <div class="tag">Dashboard Cố Định</div>
          <h1>Chấm Công Khuôn Mặt Realtime</h1>
          <p class="sub">Dashboard được tối ưu cho màn hình treo cố định 16:9. Khi nhân viên được nhận diện, hệ thống lưu check-in ở lần đầu, cập nhật check-out ở lần cuối.</p>
        </div>
        <div class="clock">
          <div class="time" id="clockTime">--:--:--</div>
          <div class="date" id="clockDate">--</div>
          <div class="sync" id="lastSync">Đang tải dữ liệu...</div>
        </div>
      </div>
      <div class="strip">
        <div class="pill"><span class="dot" id="cameraDot"></span><span id="cameraState">Camera</span></div>
        <div class="pill"><span class="dot" id="engineDot"></span><span id="engineState">Recognition</span></div>
        <div class="pill"><span class="dot" id="datasetDot"></span><span id="datasetState">Dataset</span></div>
      </div>
      <div class="video-wrap">
        <div class="video">
          <img src="/video_feed" alt="camera" />
          <div class="overlay">
            <div class="overlay-card">
              <div class="overlay-label">Sự kiện mới nhất</div>
              <div class="overlay-main" id="overlayName">Đang đợi nhận diện</div>
              <div class="overlay-sub" id="overlayMeta">Thông tin chấm công sẽ hiện ở đây ngay khi hợp lệ.</div>
            </div>
            <div class="overlay-card">
              <div class="overlay-label">Chế độ vận hành</div>
              <div class="overlay-main">Laptop Local</div>
              <div class="overlay-sub" id="overlayStatus">1 ảnh / nhân viên, đổi file tên theo dạng Axxxxx.</div>
            </div>
          </div>
        </div>
      </div>
      <div class="guide">
        <div class="guide-item"><strong>Đặt tên ảnh:</strong> Ảnh tham chiếu nên đặt tên <code>A00001.jpg</code> hoặc <code>A00001_TenNhanVien.jpg</code>.</div>
        <div class="guide-item"><strong>Cách chấm công:</strong> Đứng cách webcam 40-70 cm và xoay đầu nhẹ để vượt qua live check.</div>
        <div class="guide-item"><strong>Cảnh báo:</strong> Nếu cảnh báo màu vàng/đỏ xuất hiện, ưu tiên kiểm tra camera, dataset và ảnh tham chiếu.</div>
      </div>
    </section>
    <aside class="panel right">
      <section class="card">
        <div class="title">Tổng Quan Hôm Nay</div>
        <div class="stats">
          <div class="metric"><div class="k">Tổng Mốc Lưu</div><div class="v" id="metricTotal">0</div><div class="f" id="metricDate">Ngày hiện tại</div></div>
          <div class="metric"><div class="k">Nhân Viên Hôm Nay</div><div class="v" id="metricIn">0</div><div class="f">Đã được ghi nhận</div></div>
          <div class="metric"><div class="k">Check-in Đầu</div><div class="v" id="metricOut">--:--</div><div class="f">Mốc đầu tiên trong ngày</div></div>
          <div class="metric"><div class="k">Lần Cuối</div><div class="v" id="metricEmployees">--:--</div><div class="f" id="metricDatasetFoot">Dataset hợp lệ</div></div>
        </div>
      </section>
      <section class="card">
        <div class="title">Sự Kiện Gần Nhất</div>
        <div id="latestEvent"></div>
      </section>
      <section class="card">
        <div class="title">Cảnh Báo Hệ Thống</div>
        <div class="alerts" id="alertList"></div>
      </section>
      <section class="card">
        <div class="title">Bảng Nhân Viên Hôm Nay</div>
        <div class="feed" id="recentFeed"></div>
      </section>
      <section class="card">
        <div class="title">Tác Vụ Nhanh</div>
        <div class="actions">
          <button onclick="reloadDataset()">Tải Lại Dataset</button>
          <button class="alt" onclick="toggleFullscreen()">Toàn Màn Hình</button>
          <button class="alt" onclick="refreshDashboard()">Làm Mới</button>
        </div>
        <div class="note" id="actionNote">Sẵn sàng.</div>
      </section>
    </aside>
  </div>
  <script>
    const timeFormatter = new Intl.DateTimeFormat('vi-VN', {hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false});
    const dateFormatter = new Intl.DateTimeFormat('vi-VN', {weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'});

    function esc(v) {
      return String(v ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    }

    function fmtIso(v) {
      if (!v) return '--';
      const d = new Date(v);
      return Number.isNaN(d.getTime()) ? v : d.toLocaleString('vi-VN');
    }

    function fmtTime(v) {
      if (!v) return '--:--';
      const d = new Date(v);
      return Number.isNaN(d.getTime()) ? v : d.toLocaleTimeString('vi-VN', {hour: '2-digit', minute: '2-digit', hour12: false});
    }

    function setClock() {
      const now = new Date();
      document.getElementById('clockTime').textContent = timeFormatter.format(now);
      document.getElementById('clockDate').textContent = dateFormatter.format(now);
    }

    async function getJson(url, options) {
      const res = await fetch(url, options);
      if (!res.ok) {
        throw new Error(await res.text() || res.statusText);
      }
      return res.json();
    }

    function setPill(dotId, textId, level, text) {
      const dot = document.getElementById(dotId);
      dot.className = `dot ${level}`;
      document.getElementById(textId).textContent = text;
    }

    function renderLatest(event) {
      const box = document.getElementById('latestEvent');
      if (!event) {
        box.innerHTML = '<div class="empty">Chưa có sự kiện chấm công hợp lệ trong hôm nay.</div>';
        document.getElementById('overlayName').textContent = 'Chưa có sự kiện';
        document.getElementById('overlayMeta').textContent = 'Hệ thống đang theo dõi camera realtime.';
        return;
      }

      box.innerHTML = `
        <div class="hero new-event">
          <div class="badge">${esc(event.recognition_count)} mốc đã lưu</div>
          <div class="name">${esc(event.name)}</div>
          <div class="code">${esc(event.user_id)}</div>
          <div class="meta">
            <div>Check-in: ${esc(fmtIso(event.check_in_at))}</div>
            <div>Check-out cuối: ${esc(fmtIso(event.check_out_at))}</div>
            <div>Lần giữa: ${esc(event.tracking_times.length ? event.tracking_times.map(fmtTime).join(' · ') : 'Không có')}</div>
          </div>
        </div>`;

      document.getElementById('overlayName').textContent = event.name;
      document.getElementById('overlayMeta').textContent = `${event.user_id} | vào ${fmtTime(event.check_in_at)} | ra ${fmtTime(event.check_out_at)}`;
    }

    function renderAlerts(summary) {
      const box = document.getElementById('alertList');
      if (!summary.alerts.length) {
        box.innerHTML = '<div class="alert ok">Hệ thống đang ổn định. Không có cảnh báo nghiêm trọng.</div>';
        return;
      }
      box.innerHTML = summary.alerts.map(a => `<div class="alert ${esc(a.level)}">${esc(a.message)}</div>`).join('');
    }

    function renderFeed(items) {
      const box = document.getElementById('recentFeed');
      if (!items.length) {
        box.innerHTML = '<div class="empty">Chưa có nhân viên nào được ghi nhận trong hôm nay.</div>';
        return;
      }
      box.innerHTML = items.map(item => {
        const middle = item.tracking_times.length ? item.tracking_times.map(fmtTime).join(' · ') : 'Không có';
        return `
          <div class="row">
            <div class="evt in">${esc(item.user_id)}</div>
            <div>
              <div class="name">${esc(item.name)}</div>
              <div class="code">Check-in: ${esc(fmtTime(item.check_in_at))} | Check-out: ${esc(fmtTime(item.check_out_at))}</div>
              <div class="extra">Lần giữa: ${esc(middle)}</div>
            </div>
            <div class="when">${esc(item.recognition_count)} lần</div>
          </div>`;
      }).join('');
    }

    function renderSummary(summary) {
      document.getElementById('metricTotal').textContent = summary.today.total_saved_events;
      document.getElementById('metricDate').textContent = summary.today.date;
      document.getElementById('metricIn').textContent = summary.today.employees_seen;
      document.getElementById('metricOut').textContent = fmtTime(summary.today.earliest_check_in);
      document.getElementById('metricEmployees').textContent = fmtTime(summary.today.latest_check_out);
      document.getElementById('metricDatasetFoot').textContent = `${summary.dataset.employees} NV dataset | ${summary.dataset.invalid_files} file lỗi`;

      setPill('cameraDot', 'cameraState',
        summary.camera.ready ? 'ok' : 'danger',
        summary.camera.ready ? `Camera sẵn sàng | index ${summary.camera.camera_index}` : 'Camera gặp lỗi');

      setPill('engineDot', 'engineState',
        summary.recognition.provider ? 'ok' : 'warn',
        summary.recognition.provider ? `Engine ${summary.recognition.provider}` : 'Engine chưa sẵn sàng');

      const datasetOk = summary.dataset.employees > 0 && summary.dataset.invalid_files === 0 && summary.dataset.duplicate_codes === 0;
      setPill('datasetDot', 'datasetState',
        datasetOk ? 'ok' : 'warn',
        datasetOk ? `Dataset ${summary.dataset.employees} nhân viên` : 'Dataset cần kiểm tra');

      document.getElementById('lastSync').textContent = `Cập nhật lần cuối: ${fmtIso(summary.generated_at)}`;
      document.getElementById('overlayStatus').textContent = `Provider ${summary.recognition.provider || 'n/a'} | threshold ${summary.recognition.threshold} | lưu mỗi ${summary.recognition.recognition_save_interval_seconds}s`;

      renderLatest(summary.today.latest_presence);
      renderAlerts(summary);
      renderFeed(summary.employee_board);
    }

    async function refreshDashboard() {
      try {
        const summary = await getJson('/dashboard_summary');
        renderSummary(summary);
        document.getElementById('actionNote').textContent = 'Dashboard đã đồng bộ thành công.';
      } catch (error) {
        document.getElementById('actionNote').textContent = error.message;
        setPill('cameraDot', 'cameraState', 'danger', 'Mất kết nối dashboard');
      }
    }

    async function reloadDataset() {
      const note = document.getElementById('actionNote');
      note.textContent = 'Đang tải lại dataset...';
      try {
        const response = await getJson('/reload_dataset', {method: 'POST'});
        const scan = response.report.scan;
        note.textContent = `Đã tải lại dataset: ${scan.synced_users} nhân viên, ${scan.invalid_files.length} file lỗi, ${scan.duplicate_codes.length} mã trùng.`;
        await refreshDashboard();
      } catch (error) {
        note.textContent = error.message;
      }
    }

    async function toggleFullscreen() {
      if (!document.fullscreenElement) {
        await document.documentElement.requestFullscreen();
      } else {
        await document.exitFullscreen();
      }
    }

    setClock();
    refreshDashboard();
    setInterval(setClock, 1000);
    setInterval(refreshDashboard, 5000);
  </script>
</body>
</html>"""
