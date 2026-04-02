def get_dashboard_html():
    return """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Dashboard Cham Cong</title>
  <style>
    :root{--bg:#f2e9dc;--panel:rgba(255,249,241,.9);--line:rgba(23,42,34,.12);--text:#162821;--muted:#617166;--ok:#156b59;--warn:#b2702f;--danger:#b53d33;--dark:#102123;--shadow:0 20px 60px rgba(22,40,33,.14)}
    *{box-sizing:border-box} body{margin:0;min-height:100vh;overflow:hidden;font-family:"Bahnschrift","Trebuchet MS",sans-serif;color:var(--text);background:radial-gradient(circle at top left,rgba(21,107,89,.18),transparent 28%),radial-gradient(circle at bottom right,rgba(178,112,47,.16),transparent 22%),linear-gradient(135deg,#f7f1e8,#ebddca)}
    .shell{width:min(1920px,calc(100% - 24px));height:calc(100vh - 24px);margin:12px auto;display:grid;grid-template-columns:2.2fr 1fr;gap:14px}
    .panel{background:var(--panel);border:1px solid var(--line);border-radius:26px;box-shadow:var(--shadow);backdrop-filter:blur(16px);overflow:hidden}
    .left{display:grid;grid-template-rows:auto auto 1fr auto}.head{padding:22px 24px 16px;display:grid;grid-template-columns:1fr auto;gap:18px;border-bottom:1px solid var(--line)}
    .tag{display:inline-flex;padding:8px 12px;border-radius:999px;background:rgba(21,107,89,.12);color:var(--ok);font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
    h1{margin:12px 0 8px;font-size:clamp(30px,4vw,52px);line-height:.95;letter-spacing:-.05em}.sub{margin:0;max-width:720px;color:var(--muted);font-size:15px;line-height:1.5}
    .clock{text-align:right}.time{font-size:clamp(34px,5vw,56px);font-weight:800;letter-spacing:-.05em;line-height:.9}.date,.sync{font-size:14px;color:var(--muted);margin-top:6px}
    .strip{padding:12px 24px 0;display:flex;gap:10px;flex-wrap:wrap}.pill{display:flex;align-items:center;gap:8px;padding:10px 14px;border-radius:999px;background:rgba(255,255,255,.55);border:1px solid var(--line);font-size:13px;font-weight:700}
    .dot{width:10px;height:10px;border-radius:50%;background:#7b8a80}.dot.ok{background:var(--ok)}.dot.warn{background:var(--warn)}.dot.danger{background:var(--danger)}
    .video-wrap{padding:16px 24px;flex:1}.video{position:relative;height:100%;min-height:600px;border-radius:24px;overflow:hidden;background:var(--dark)} .video img{width:100%;height:100%;object-fit:cover;display:block}
    .overlay{position:absolute;left:18px;right:18px;bottom:18px;display:flex;gap:12px;justify-content:space-between;align-items:end}
    .overlay-card{max-width:340px;padding:14px 16px;border-radius:18px;background:rgba(9,16,18,.58);color:#fbf4eb;border:1px solid rgba(255,255,255,.14);backdrop-filter:blur(10px)}
    .overlay-label{font-size:11px;letter-spacing:.1em;text-transform:uppercase;opacity:.72}.overlay-main{margin-top:6px;font-size:24px;font-weight:800;line-height:1}.overlay-sub{margin-top:8px;font-size:13px;line-height:1.45;opacity:.84}
    .guide{padding:0 24px 22px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.guide-item{padding:14px 16px;border-radius:18px;background:rgba(255,255,255,.56);border:1px solid var(--line);font-size:14px;color:var(--muted);line-height:1.45}
    .right{padding:16px;display:grid;grid-template-rows:auto auto auto 1.2fr auto;gap:14px;min-height:0}.card{padding:16px;border-radius:22px;background:rgba(255,255,255,.56);border:1px solid var(--line);min-height:0}
    .title{margin:0 0 14px;font-size:13px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--muted)}
    .stats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.metric{padding:15px;border-radius:18px;background:rgba(255,255,255,.72);border:1px solid var(--line)}
    .metric .k{font-size:12px;color:var(--muted);letter-spacing:.08em;text-transform:uppercase}.metric .v{margin-top:10px;font-size:34px;font-weight:800;line-height:1;letter-spacing:-.05em}.metric .f{margin-top:8px;font-size:13px;color:var(--muted)}
    .hero{padding:18px;border-radius:18px;background:linear-gradient(135deg,#183a43,#24524f);color:#f9f2ea}.hero .badge{display:inline-flex;padding:7px 12px;border-radius:999px;background:rgba(255,255,255,.12);font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
    .hero .name{margin-top:14px;font-size:36px;font-weight:800;line-height:.95;letter-spacing:-.05em}.hero .code{margin-top:8px;font-size:18px;opacity:.86}.hero .meta{margin-top:12px;display:grid;gap:6px;font-size:14px;opacity:.9}
    .empty{padding:15px;border-radius:18px;border:1px dashed var(--line);color:var(--muted);line-height:1.5}
    .alerts,.feed{display:grid;gap:10px}.feed{overflow:auto;padding-right:4px}.alert,.row{padding:13px 14px;border-radius:16px;border:1px solid transparent}
    .alert.ok{background:rgba(21,107,89,.12);color:var(--ok);border-color:rgba(21,107,89,.16)}.alert.warning{background:rgba(178,112,47,.12);color:var(--warn);border-color:rgba(178,112,47,.16)}.alert.critical{background:rgba(181,61,51,.12);color:var(--danger);border-color:rgba(181,61,51,.16)}
    .row{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:center;background:rgba(255,255,255,.72);border-color:var(--line)}.evt{min-width:86px;text-align:center;padding:8px 10px;border-radius:12px;font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
    .evt.in{background:rgba(21,107,89,.12);color:var(--ok)}.evt.out{background:rgba(22,40,33,.08);color:#23424a}.name{font-size:16px;font-weight:800}.code,.extra,.when{font-size:13px;color:var(--muted);line-height:1.4}
    .actions{display:flex;gap:10px;flex-wrap:wrap} button{border:none;border-radius:15px;padding:12px 16px;cursor:pointer;font-size:14px;font-weight:800;color:#f8f1e8;background:linear-gradient(135deg,#156b59,#103f37);box-shadow:0 12px 22px rgba(21,107,89,.18)} button.alt{background:linear-gradient(135deg,#26454f,#1a3035);box-shadow:0 12px 22px rgba(38,69,79,.15)}
    .note{margin-top:12px;font-size:13px;color:var(--muted);min-height:18px;line-height:1.45} code{font-family:"Consolas",monospace;background:rgba(22,40,33,.06);padding:1px 6px;border-radius:8px}
    @media (min-width:1920px){.overlay-card{max-width:380px;font-size:16px}}
    @media (max-width:1400px){body{overflow:auto}.shell{height:auto;grid-template-columns:1fr}.guide,.stats{grid-template-columns:1fr}}
  </style>
</head>
<body>
  <div class="shell">
    <section class="panel left">
      <div class="head">
        <div>
          <div class="tag">Dashboard Co Dinh</div>
          <h1>Cham Cong Khuon Mat Realtime</h1>
          <p class="sub">Dashboard nay duoc toi uu cho man hinh treo co dinh: khi nhan vien duoc nhan dien, he thong luu check-in o lan dau, cap nhat check-out o lan cuoi, va giu cac lan giua de hien thi tren cung mot dong.</p>
        </div>
        <div class="clock">
          <div class="time" id="clockTime">--:--:--</div>
          <div class="date" id="clockDate">--</div>
          <div class="sync" id="lastSync">Dang tai du lieu...</div>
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
              <div class="overlay-label">Su kien moi nhat</div>
              <div class="overlay-main" id="overlayName">Dang doi nhan dien</div>
              <div class="overlay-sub" id="overlayMeta">Thong tin cham cong se hien o day ngay khi hop le.</div>
            </div>
            <div class="overlay-card">
              <div class="overlay-label">Che do van hanh</div>
              <div class="overlay-main">Laptop Local</div>
              <div class="overlay-sub" id="overlayStatus">1 anh / nhan vien, doi file ten theo dang Axxxxx.</div>
            </div>
          </div>
        </div>
      </div>
      <div class="guide">
        <div class="guide-item">Anh tham chieu nen dat ten <code>A00001.jpg</code> hoac <code>A00001_TenNhanVien.jpg</code>.</div>
        <div class="guide-item">Nguoi cham cong dung cach webcam 40-70 cm va xoay dau nhe de vuot qua live check.</div>
        <div class="guide-item">Neu canh bao mau vang/do xuat hien, uu tien kiem tra camera, dataset va anh tham chieu.</div>
      </div>
    </section>
    <aside class="panel right">
      <section class="card">
        <div class="title">Tong Quan Hom Nay</div>
        <div class="stats">
          <div class="metric"><div class="k">Tong Moc Luu</div><div class="v" id="metricTotal">0</div><div class="f" id="metricDate">Ngay hien tai</div></div>
          <div class="metric"><div class="k">Nhan Vien Hom Nay</div><div class="v" id="metricIn">0</div><div class="f">Da duoc ghi nhan</div></div>
          <div class="metric"><div class="k">Check-in Dau</div><div class="v" id="metricOut">--:--</div><div class="f">Moc dau tien trong ngay</div></div>
          <div class="metric"><div class="k">Lan Cuoi</div><div class="v" id="metricEmployees">--:--</div><div class="f" id="metricDatasetFoot">Dataset hop le</div></div>
        </div>
      </section>
      <section class="card">
        <div class="title">Su Kien Gan Nhat</div>
        <div id="latestEvent"></div>
      </section>
      <section class="card">
        <div class="title">Canh Bao He Thong</div>
        <div class="alerts" id="alertList"></div>
      </section>
      <section class="card">
        <div class="title">Bang Nhan Vien Hom Nay</div>
        <div class="feed" id="recentFeed"></div>
      </section>
      <section class="card">
        <div class="title">Tac Vu Nhanh</div>
        <div class="actions">
          <button onclick="reloadDataset()">Tai Lai Dataset</button>
          <button class="alt" onclick="toggleFullscreen()">Toan Man Hinh</button>
          <button class="alt" onclick="refreshDashboard()">Lam Moi</button>
        </div>
        <div class="note" id="actionNote">San sang.</div>
      </section>
    </aside>
  </div>
  <script>
    const timeFormatter = new Intl.DateTimeFormat('vi-VN',{hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false});
    const dateFormatter = new Intl.DateTimeFormat('vi-VN',{weekday:'long',year:'numeric',month:'long',day:'numeric'});
    function esc(v){return String(v ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;')}
    function fmtIso(v){if(!v) return '--'; const d = new Date(v); return Number.isNaN(d.getTime()) ? v : d.toLocaleString('vi-VN')}
    function fmtTime(v){if(!v) return '--:--'; const d = new Date(v); return Number.isNaN(d.getTime()) ? v : d.toLocaleTimeString('vi-VN',{hour:'2-digit',minute:'2-digit',hour12:false})}
    function setClock(){const now=new Date(); document.getElementById('clockTime').textContent=timeFormatter.format(now); document.getElementById('clockDate').textContent=dateFormatter.format(now)}
    async function getJson(url, options){const res=await fetch(url, options); if(!res.ok){throw new Error(await res.text() || res.statusText)} return res.json()}
    function setPill(dotId,textId,level,text){const dot=document.getElementById(dotId); dot.className=`dot ${level}`; document.getElementById(textId).textContent=text}
    function renderLatest(event){
      const box=document.getElementById('latestEvent');
      if(!event){box.innerHTML='<div class="empty">Chua co su kien cham cong hop le trong hom nay.</div>'; document.getElementById('overlayName').textContent='Chua co su kien'; document.getElementById('overlayMeta').textContent='He thong dang theo doi camera realtime.'; return}
      box.innerHTML=`<div class="hero"><div class="badge">${esc(event.recognition_count)} moc da luu</div><div class="name">${esc(event.name)}</div><div class="code">${esc(event.user_id)}</div><div class="meta"><div>Check-in: ${esc(fmtIso(event.check_in_at))}</div><div>Check-out cuoi: ${esc(fmtIso(event.check_out_at))}</div><div>Lan giua: ${esc(event.tracking_times.length ? event.tracking_times.map(fmtTime).join(' · ') : 'Khong co')}</div></div></div>`;
      document.getElementById('overlayName').textContent=event.name;
      document.getElementById('overlayMeta').textContent=`${event.user_id} | vao ${fmtTime(event.check_in_at)} | ra ${fmtTime(event.check_out_at)}`;
    }
    function renderAlerts(summary){
      const box=document.getElementById('alertList');
      if(!summary.alerts.length){box.innerHTML='<div class="alert ok">He thong dang on dinh. Khong co canh bao nghiem trong.</div>'; return}
      box.innerHTML=summary.alerts.map(a=>`<div class="alert ${esc(a.level)}">${esc(a.message)}</div>`).join('');
    }
    function renderFeed(items){
      const box=document.getElementById('recentFeed');
      if(!items.length){box.innerHTML='<div class="empty">Chua co nhan vien nao duoc ghi nhan trong hom nay.</div>'; return}
      box.innerHTML=items.map(item=>{const middle=item.tracking_times.length ? item.tracking_times.map(fmtTime).join(' · ') : 'Khong co'; return `<div class="row"><div class="evt in">${esc(item.user_id)}</div><div><div class="name">${esc(item.name)}</div><div class="code">Check-in: ${esc(fmtTime(item.check_in_at))} | Check-out: ${esc(fmtTime(item.check_out_at))}</div><div class="extra">Lan giua: ${esc(middle)}</div></div><div class="when">${esc(item.recognition_count)} lan</div></div>`}).join('');
    }
    function renderSummary(summary){
      document.getElementById('metricTotal').textContent=summary.today.total_saved_events;
      document.getElementById('metricDate').textContent=summary.today.date;
      document.getElementById('metricIn').textContent=summary.today.employees_seen;
      document.getElementById('metricOut').textContent=fmtTime(summary.today.earliest_check_in);
      document.getElementById('metricEmployees').textContent=fmtTime(summary.today.latest_check_out);
      document.getElementById('metricDatasetFoot').textContent=`${summary.dataset.employees} NV dataset | ${summary.dataset.invalid_files} file loi`;
      setPill('cameraDot','cameraState',summary.camera.ready?'ok':'danger',summary.camera.ready?`Camera san sang | index ${summary.camera.camera_index}`:'Camera gap loi');
      setPill('engineDot','engineState',summary.recognition.provider?'ok':'warn',summary.recognition.provider?`Engine ${summary.recognition.provider}`:'Engine chua san sang');
      const datasetOk=summary.dataset.employees>0 && summary.dataset.invalid_files===0 && summary.dataset.duplicate_codes===0;
      setPill('datasetDot','datasetState',datasetOk?'ok':'warn',datasetOk?`Dataset ${summary.dataset.employees} nhan vien`:'Dataset can kiem tra');
      document.getElementById('lastSync').textContent=`Cap nhat lan cuoi: ${fmtIso(summary.generated_at)}`;
      document.getElementById('overlayStatus').textContent=`Provider ${summary.recognition.provider || 'n/a'} | threshold ${summary.recognition.threshold} | luu moi ${summary.recognition.recognition_save_interval_seconds}s`;
      renderLatest(summary.today.latest_presence); renderAlerts(summary); renderFeed(summary.employee_board);
    }
    async function refreshDashboard(){
      try{const summary=await getJson('/dashboard_summary'); renderSummary(summary); document.getElementById('actionNote').textContent='Dashboard da dong bo thanh cong.'}
      catch(error){document.getElementById('actionNote').textContent=error.message; setPill('cameraDot','cameraState','danger','Mat ket noi dashboard')}
    }
    async function reloadDataset(){
      const note=document.getElementById('actionNote'); note.textContent='Dang tai lai dataset...';
      try{const response=await getJson('/reload_dataset',{method:'POST'}); const scan=response.report.scan; note.textContent=`Da tai lai dataset: ${scan.synced_users} nhan vien, ${scan.invalid_files.length} file loi, ${scan.duplicate_codes.length} ma trung.`; await refreshDashboard()}
      catch(error){note.textContent=error.message}
    }
    async function toggleFullscreen(){if(!document.fullscreenElement){await document.documentElement.requestFullscreen()} else {await document.exitFullscreen()}}
    setClock(); refreshDashboard(); setInterval(setClock,1000); setInterval(refreshDashboard,5000);
  </script>
</body>
</html>"""
