  /* ---------- 語音另外下載 ---------- */
  // 頁面先開，語音在背景下載並存進這台裝置；內容沒變就不再重抓
  const audioFiles = __AUDIO_FILES__;
  const audioCache = 'pvqc-audio';
  async function loadAudio(progress) {
    const cache = await globalThis.caches?.open(audioCache).catch(() => null);
    const total = audioFiles.reduce((sum, file) => sum + file.size, 0);
    let done = 0;
    let saved = Boolean(cache);
    const [words1, spell] = await Promise.all(audioFiles.map(async file => {
      const key = new URL(file.path, location.href).href;
      const hit = await cache?.match(key);
      if (hit) { done += file.size; return hit.json(); }
      const response = await fetch(key);
      if (!response.ok) throw new Error('audio');
      const parts = [];
      const reader = response.body.getReader();
      for (let step = await reader.read(); !step.done; step = await reader.read()) {
        parts.push(step.value);
        done += step.value.length;
        progress(Math.min(99, Math.floor(done / total * 100)));
      }
      const blob = new Blob(parts, { type: 'application/json' });
      const data = JSON.parse(await blob.text());
      try { await cache.put(key, new Response(blob)); } catch { saved = false; }
      return data;
    }));
    clips = words1;
    spellAudio = spell;
    byId('audio-alert').textContent = '';
    // 清掉這一類的舊版語音
    if (cache) for (const request of await cache.keys()) {
      const mine = audioFiles.some(file => request.url.split('?')[0] === new URL(file.path, location.href).href.split('?')[0]);
      if (mine && !audioFiles.some(file => request.url === new URL(file.path, location.href).href)) await cache.delete(request);
    }
    return saved;
  }
  (async () => {
    const state = byId('offline-state');
    const page = 'serviceWorker' in navigator ? saveOffline('../', ['./']).then(() => true, () => false) : false;
    for (let wait = 2000; ; wait = Math.min(wait * 2, 30000)) {
      try {
        state.textContent = '語音下載中，可以先開始拼寫。';
        const saved = await loadAudio(percent => { state.textContent = `語音下載中 ${percent}%，可以先開始拼寫。`; });
        state.textContent = await page && saved ? '語音已存好，可離線使用。' : '語音已載入，但沒有存到這台裝置，離線時無法使用。';
        return;
      } catch {
        state.textContent = '語音沒有下載完，稍後會自動再試。拼寫練習可以照常使用。';
        await new Promise(resolve => setTimeout(resolve, wait));
      }
    }
  })();
  // 有新版時：停在今日練習首頁就直接換上，正在作答則不打斷，下次開啟再換
  if (navigator.serviceWorker?.controller) navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (!byId('today').hidden && byId('drill').hidden && !quiz && document.activeElement?.id !== 'exam-date') location.reload();
  }, { once: true });

