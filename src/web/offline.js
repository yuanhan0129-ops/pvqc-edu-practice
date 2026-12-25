  /* ---------- 離線使用 ---------- */
  async function saveOffline(root, pages) {
    const registration = await navigator.serviceWorker.register(`${root}sw.js`, { scope: root });
    const stored = async () => (await Promise.all(pages.map(page => caches.match(new URL(page, location.href).href, { ignoreSearch: true })))).every(Boolean);
    let working = false;
    for (let idle = 0; idle < 40;) {
      if (await stored()) { navigator.storage?.persist?.(); return; }
      if (registration.installing || registration.waiting) { working = true; idle = 0; }
      else if (working) break;
      else idle += 1;
      await new Promise(resolve => setTimeout(resolve, 500));
    }
    if (!await stored()) throw new Error('offline');
  }
  function showOffline(root, pages, saved) {
    const state = document.getElementById('offline-state');
    if (!('serviceWorker' in navigator)) { state.textContent = '這個瀏覽器無法離線使用。'; return; }
    state.textContent = '正在存入離線資料，請先不要關閉。';
    saveOffline(root, pages).then(() => { state.textContent = saved; }, () => { state.textContent = '離線資料沒有存成功，請連上網路後重新開啟。'; });
  }
