/*!
 * 놀이터 공용 스크립트 (playground-shared.js) — 2026-12-21
 * ------------------------------------------------------------------
 * 허브(index.html)와 각 코너 모듈이 함께 쓰는 공용 유틸:
 *   1) GA4(G-958D5B9T8Y) 로더·이벤트 헬퍼
 *      hub_view / module_enter / ticket_earn / ticket_spend / reward_ad_intent
 *   2) 놀이터 티켓 지갑 (localStorage 'pg_tickets_v1') — 광고 없이도 플레이로 적립
 *   3) 보상형 광고 모드 분리: AD_MODE = 'own' | 'portal' | 'off'
 *      · own    : 자사 AdSense 승인 전 — '광고 보고 티켓 3장' 버튼은 의향 클릭만 측정
 *                 (무료 대안: '오늘의 무료 티켓 1장' 하루 1회)
 *      · portal : CrazyGames SDK 래퍼 — rewarded 광고 adFinished 성공 시에만 티켓 3장 지급
 *      · off    : 광고 버튼 숨김 (무료 티켓 대안은 유지)
 *   4) 결과 카드 PNG(1080×1350) 생성·저장·공유 공용 유틸
 *   5) 날짜 시드 셔플·토스트 등 소도구
 *
 * 개인정보 직접 수집 없음(이벤트 이름·익명 게임 파라미터만 GA4로 전송, 광고 쿠키 안내는 /privacy.html).
 * AD_MODE 변경: 페이지에서 이 스크립트보다 먼저 window.PG_AD_MODE='portal' 지정,
 *               또는 URL에 ?ad=own|portal|off (검증·테스트용).
 * ------------------------------------------------------------------
 */
(function () {
  'use strict';

  var GA4_ID = 'G-958D5B9T8Y';
  var STORE_KEYS = {
    wallet: 'pg_tickets_v1',
    freeAlt: 'pg_free_alt_v1'
  };
  var VALID_AD_MODES = ['own', 'portal', 'off'];

  function readAdMode() {
    var m = null;
    try {
      if (window.PG_AD_MODE) m = String(window.PG_AD_MODE);
      else if (window.location && window.location.search) {
        m = new URLSearchParams(window.location.search).get('ad');
      }
    } catch (e) { m = null; }
    m = (m || 'own').toLowerCase();
    return VALID_AD_MODES.indexOf(m) >= 0 ? m : 'own';
  }
  var AD_MODE = readAdMode();

  /* ───────────── GA4 ───────────── */
  function ensureGtag() {
    if (window.__pgGtagReady) return;
    window.__pgGtagReady = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', GA4_ID, { send_page_view: true });
    try {
      var s = document.createElement('script');
      s.async = true;
      s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(GA4_ID);
      document.head.appendChild(s);
    } catch (e) { /* 오프라인 등: 이벤트는 큐에만 남음 */ }
  }

  function track(name, params) {
    if (typeof window.gtag !== 'function') return;
    var clean = {};
    if (params && typeof params === 'object') {
      Object.keys(params).forEach(function (k) {
        var v = params[k];
        if (v !== undefined && v !== null && v !== '') clean[k] = v;
      });
    }
    try {
      if (Object.keys(clean).length) window.gtag('event', name, clean);
      else window.gtag('event', name);
    } catch (e) { /* ignore */ }
  }

  /** 페이지 이동 직전에도 이벤트가 확실히 전송되게 event_callback 후 cb 호출(타임아웃 폴백). */
  function trackThen(name, params, cb, timeoutMs) {
    var called = false;
    function once() { if (called) return; called = true; if (typeof cb === 'function') cb(); }
    if (typeof window.gtag === 'function') {
      var p = {};
      if (params && typeof params === 'object') {
        Object.keys(params).forEach(function (k) {
          var v = params[k];
          if (v !== undefined && v !== null && v !== '') p[k] = v;
        });
      }
      p.event_callback = once;
      p.event_timeout = 700;
      try { window.gtag('event', name, p); } catch (e) { /* ignore */ }
    }
    setTimeout(once, timeoutMs || 700);
  }

  /* ───────────── localStorage helpers ───────────── */
  var memStore = {};
  function lsGet(key) {
    try { return window.localStorage.getItem(key); } catch (e) { return memStore[key] || null; }
  }
  function lsSet(key, val) {
    try { window.localStorage.setItem(key, val); } catch (e) { memStore[key] = val; }
  }
  function readJson(key, fallback) {
    var raw = lsGet(key);
    if (!raw) return fallback;
    try {
      var v = JSON.parse(raw);
      return (v === null || v === undefined) ? fallback : v;
    } catch (e) { return fallback; }
  }
  function writeJson(key, value) {
    lsSet(key, JSON.stringify(value));
  }

  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function todayKey(d) {
    d = d || new Date();
    return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate());
  }
  function yesterdayKey(d) {
    d = d || new Date();
    var y = new Date(d.getFullYear(), d.getMonth(), d.getDate() - 1);
    return todayKey(y);
  }
  function fmtDateKo(d) {
    d = d || new Date();
    var wd = ['일', '월', '화', '수', '목', '금', '토'][d.getDay()];
    return d.getFullYear() + '.' + pad2(d.getMonth() + 1) + '.' + pad2(d.getDate()) + ' ' + wd + '요일';
  }

  /* ───────────── 날짜 시드 셔플 ───────────── */
  function hashSeed(str) {
    var h = 2166136261 >>> 0;
    str = String(str);
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return h >>> 0;
  }
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function shuffleWithSeed(arr, seed) {
    var a = arr.slice();
    var rnd = mulberry32(typeof seed === 'string' ? hashSeed(seed) : (seed >>> 0));
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(rnd() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  /* ───────────── 티켓 지갑 ───────────── */
  function getWallet() {
    var w = readJson(STORE_KEYS.wallet, null);
    if (!w || typeof w !== 'object') w = { balance: 0, earned: 0, spent: 0, history: [] };
    w.balance = Math.max(0, Number(w.balance) || 0);
    w.earned = Math.max(0, Number(w.earned) || 0);
    w.spent = Math.max(0, Number(w.spent) || 0);
    if (!Array.isArray(w.history)) w.history = [];
    return w;
  }
  function saveWallet(w) {
    w.history = (w.history || []).slice(-20);
    writeJson(STORE_KEYS.wallet, w);
    try {
      window.dispatchEvent(new CustomEvent('pg:tickets', { detail: w }));
    } catch (e) { /* old browsers */ }
  }
  function addTickets(amount, reason) {
    amount = Math.max(0, Math.floor(Number(amount) || 0));
    var w = getWallet();
    if (amount <= 0) return w;
    w.balance += amount;
    w.earned += amount;
    w.history.push({ t: Date.now(), delta: amount, reason: reason || 'earn', balance: w.balance });
    saveWallet(w);
    track('ticket_earn', { amount: amount, reason: reason || 'earn', balance: w.balance });
    return w;
  }
  function spendTickets(amount, reason) {
    amount = Math.max(0, Math.floor(Number(amount) || 0));
    var w = getWallet();
    if (amount <= 0) return true;
    if (w.balance < amount) return false;
    w.balance -= amount;
    w.spent += amount;
    w.history.push({ t: Date.now(), delta: -amount, reason: reason || 'spend', balance: w.balance });
    saveWallet(w);
    track('ticket_spend', { amount: amount, reason: reason || 'spend', balance: w.balance });
    return true;
  }

  /* ───────────── 무료 티켓 대안 (하루 1장) ───────────── */
  function freeAltClaimedToday() {
    return readJson(STORE_KEYS.freeAlt, null) === todayKey();
  }
  function claimFreeAlt() {
    if (freeAltClaimedToday()) return { granted: false, reason: 'already_claimed_today', amount: 0 };
    writeJson(STORE_KEYS.freeAlt, todayKey());
    var w = addTickets(1, 'free_alt');
    return { granted: true, amount: 1, balance: w.balance, reason: 'free_alt' };
  }

  /* ───────────── 보상형 광고 의향/래퍼 ───────────── */
  function hasCrazySdk() {
    try {
      return !!(window.CrazyGames && window.CrazyGames.SDK && window.CrazyGames.SDK.ad &&
        typeof window.CrazyGames.SDK.ad.requestAd === 'function');
    } catch (e) { return false; }
  }
  function requestRewardAd(purpose) {
    purpose = purpose || 'hub';
    // 의향 클릭은 모든 모드에서 항상 측정 (own = AdSense 승인 전)
    track('reward_ad_intent', { ad_mode: AD_MODE, purpose: purpose });
    if (AD_MODE === 'off') {
      return Promise.resolve({ granted: false, mode: AD_MODE, reason: 'ad_off' });
    }
    if (AD_MODE === 'portal' && hasCrazySdk()) {
      return new Promise(function (resolve) {
        try {
          window.CrazyGames.SDK.ad.requestAd('rewarded', {
            adStarted: function () {},
            adFinished: function () {
              var w = addTickets(3, 'reward_ad');
              resolve({ granted: true, amount: 3, balance: w.balance, mode: AD_MODE, reason: 'ad_finished' });
            },
            adError: function () {
              resolve({ granted: false, mode: AD_MODE, reason: 'ad_error' });
            }
          });
        } catch (e) {
          resolve({ granted: false, mode: AD_MODE, reason: 'ad_exception' });
        }
      });
    }
    // own(AdSense 승인 전) 또는 portal SDK 미탑재 → 의향만 기록, 광고 지급 없음.
    // 무료 대안은 claimFreeAlt() (하루 1장) + 정답·완주 적립으로 제공.
    return Promise.resolve({
      granted: false, mode: AD_MODE,
      reason: AD_MODE === 'own' ? 'own_ad_not_ready' : 'portal_sdk_missing'
    });
  }

  /* ───────────── 토스트 ───────────── */
  function showToast(message, ms) {
    if (!message) return;
    var el = document.getElementById('pgToast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'pgToast';
      el.className = 'pg-toast';
      el.setAttribute('role', 'status');
      el.setAttribute('aria-live', 'polite');
      document.body.appendChild(el);
    }
    el.textContent = message;
    el.classList.add('show');
    clearTimeout(el.__hideTimer);
    el.__hideTimer = setTimeout(function () { el.classList.remove('show'); }, ms || 2800);
  }

  /* ───────────── 결과 카드 PNG (1080×1350) 공용 유틸 ───────────── */
  var CARD_W = 1080, CARD_H = 1350;
  var FONT = '"Pretendard Variable", Pretendard, "Noto Sans CJK KR", "Noto Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif';

  function roundRect(ctx, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  /**
   * 결과 카드(1080×1350)를 canvas에 그린다.
   * data: { corner, title, subtitle, score, scoreLabel, stats:[{label,value}],
   *         badges:[string], footnote, url, aiNotice, accent }
   */
  function drawResultCard(canvas, data) {
    data = data || {};
    if (!canvas) canvas = document.createElement('canvas');
    canvas.width = CARD_W;
    canvas.height = CARD_H;
    var ctx = canvas.getContext('2d');
    var W = CARD_W, H = CARD_H;

    // 배경 그라데이션
    var bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, '#190a3d');
    bg.addColorStop(0.5, '#3b1d7a');
    bg.addColorStop(1, '#0b4f6c');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // 네온 글로우 장식
    function glow(cx, cy, r, color, alpha) {
      var g = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
      g.addColorStop(0, color);
      g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.fillStyle = g;
      ctx.fillRect(cx - r, cy - r, r * 2, r * 2);
      ctx.restore();
    }
    glow(140, 120, 420, '#22d3ee', 0.35);
    glow(980, 220, 420, '#f472b6', 0.3);
    glow(880, 1220, 460, '#a855f7', 0.35);

    // 떠다니는 작은 점
    ctx.save();
    ctx.fillStyle = 'rgba(255,255,255,.55)';
    var dots = [[90, 320, 5], [990, 470, 6], [140, 760, 4], [950, 900, 5], [540, 80, 4], [1010, 120, 4], [70, 1100, 5]];
    dots.forEach(function (d) { ctx.beginPath(); ctx.arc(d[0], d[1], d[2], 0, Math.PI * 2); ctx.fill(); });
    ctx.restore();

    // 메인 카드 패널
    ctx.save();
    ctx.shadowColor = 'rgba(0,0,0,.45)';
    ctx.shadowBlur = 40;
    ctx.shadowOffsetY = 18;
    roundRect(ctx, 70, 90, W - 140, H - 180, 56);
    ctx.fillStyle = 'rgba(12, 8, 34, 0.72)';
    ctx.fill();
    ctx.restore();
    roundRect(ctx, 70, 90, W - 140, H - 180, 56);
    ctx.lineWidth = 4;
    ctx.strokeStyle = 'rgba(103, 232, 249, 0.55)';
    ctx.stroke();

    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    // 상단 코너 라벨
    var corner = data.corner || '놀이터 · 코너 1';
    ctx.font = '700 36px ' + FONT;
    var cw = ctx.measureText(corner).width + 76;
    roundRect(ctx, W / 2 - cw / 2, 150, cw, 66, 33);
    ctx.fillStyle = 'rgba(34, 211, 238, 0.18)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(103, 232, 249, 0.7)';
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.fillStyle = '#a5f3fc';
    ctx.fillText(corner, W / 2, 185);

    // 제목
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 112px ' + FONT;
    ctx.fillText(data.title || '뇌정지 1초 컷', W / 2, 330);

    // 부제
    ctx.fillStyle = '#c4b5fd';
    ctx.font = '600 42px ' + FONT;
    ctx.fillText(data.subtitle || '', W / 2, 420);

    // 점수 원형 배지
    var cx = W / 2, cy = 660;
    ctx.save();
    var ringGrad = ctx.createLinearGradient(cx - 190, cy - 190, cx + 190, cy + 190);
    ringGrad.addColorStop(0, '#22d3ee');
    ringGrad.addColorStop(0.5, '#a855f7');
    ringGrad.addColorStop(1, '#f472b6');
    ctx.beginPath();
    ctx.arc(cx, cy, 188, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(24, 16, 64, 0.9)';
    ctx.fill();
    ctx.lineWidth = 18;
    ctx.strokeStyle = ringGrad;
    ctx.stroke();
    ctx.restore();

    ctx.fillStyle = '#fef08a';
    ctx.font = '900 148px ' + FONT;
    ctx.fillText(String(data.score || '0'), cx, cy - 14);
    ctx.fillStyle = '#e9d5ff';
    ctx.font = '700 40px ' + FONT;
    ctx.fillText(data.scoreLabel || '정답', cx, cy + 106);

    // 통계 3칸
    var stats = data.stats || [];
    var n = Math.max(1, stats.length);
    var boxW = 240, gap = 26, totalW = n * boxW + (n - 1) * gap;
    var startX = (W - totalW) / 2;
    for (var i = 0; i < n; i++) {
      var bx = startX + i * (boxW + gap);
      roundRect(ctx, bx, 900, boxW, 150, 30);
      ctx.fillStyle = 'rgba(255,255,255,0.08)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.16)';
      ctx.lineWidth = 2.5;
      ctx.stroke();
      ctx.fillStyle = '#67e8f9';
      ctx.font = '800 52px ' + FONT;
      ctx.fillText(String(stats[i].value), bx + boxW / 2, 956);
      ctx.fillStyle = '#cbd5e1';
      ctx.font = '600 30px ' + FONT;
      ctx.fillText(String(stats[i].label), bx + boxW / 2, 1016);
    }

    // 모드별 배지 줄
    var badges = data.badges || [];
    if (badges.length) {
      var bFont = '700 32px ' + FONT;
      ctx.font = bFont;
      var widths = badges.map(function (b) { return ctx.measureText(b).width + 56; });
      var totalBW = widths.reduce(function (a, b) { return a + b; }, 0) + (badges.length - 1) * 16;
      if (totalBW > W - 240) {
        bFont = '700 28px ' + FONT;
        ctx.font = bFont;
        widths = badges.map(function (b) { return ctx.measureText(b).width + 48; });
        totalBW = widths.reduce(function (a, b) { return a + b; }, 0) + (badges.length - 1) * 12;
      }
      var bx0 = (W - totalBW) / 2;
      badges.forEach(function (b, idx) {
        var bw = widths[idx];
        roundRect(ctx, bx0, 1086, bw, 56, 28);
        ctx.fillStyle = 'rgba(168, 85, 247, 0.25)';
        ctx.fill();
        ctx.strokeStyle = 'rgba(216, 180, 254, 0.6)';
        ctx.lineWidth = 2.5;
        ctx.stroke();
        ctx.fillStyle = '#f5d0fe';
        ctx.fillText(b, bx0 + bw / 2, 1116);
        bx0 += bw + (bFont.indexOf('28px') >= 0 ? 12 : 16);
      });
    }

    // 하단 문구
    ctx.fillStyle = '#a5b4fc';
    ctx.font = '700 34px ' + FONT;
    ctx.fillText(data.footnote || '3초 안에 찾기 도전 · 눈썰미·두뇌 회전 오락 챌린지', W / 2, 1196);

    ctx.fillStyle = '#67e8f9';
    ctx.font = '800 36px ' + FONT;
    ctx.fillText(data.url || 'stepbystep-sketch.github.io/playground', W / 2, 1250);

    ctx.fillStyle = 'rgba(203, 213, 225, 0.78)';
    ctx.font = '500 26px ' + FONT;
    ctx.fillText(data.aiNotice || 'AI 생성 일러스트 포함 · 오락용(실제 IQ 측정 아님)', W / 2, 1302);

    return canvas;
  }

  function canvasToBlob(canvas) {
    return new Promise(function (resolve) {
      if (canvas.toBlob) {
        canvas.toBlob(function (b) { resolve(b); }, 'image/png');
      } else {
        try {
          var dataUrl = canvas.toDataURL('image/png');
          var bin = atob(dataUrl.split(',')[1]);
          var arr = new Uint8Array(bin.length);
          for (var i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
          resolve(new Blob([arr], { type: 'image/png' }));
        } catch (e) { resolve(null); }
      }
    });
  }

  function triggerDownload(blob, filename) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = filename || 'playground-result.png';
    a.rel = 'noopener';
    document.body.appendChild(a);
    a.click();
    setTimeout(function () {
      try { document.body.removeChild(a); } catch (e) {}
      URL.revokeObjectURL(url);
    }, 1200);
  }

  function copyText(text) {
    if (!text) return Promise.resolve(false);
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(function () { return true; }).catch(function () { return fallbackCopy(text); });
    }
    return Promise.resolve(fallbackCopy(text));
  }
  function fallbackCopy(text) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }

  function downloadCanvas(canvas, filename) {
    return canvasToBlob(canvas).then(function (blob) {
      if (!blob) return { ok: false, method: 'download' };
      triggerDownload(blob, filename || 'playground-result.png');
      return { ok: true, method: 'download', size: blob.size };
    });
  }

  /**
   * 결과 카드 공유: 지원 기기에서는 네이티브 공유 시트(PNG 파일 첨부),
   * 미지원이면 PNG 다운로드 + 안내 문구 복사로 폴백. GA4 'share' 이벤트 전송.
   */
  function shareResultCard(canvas, opts) {
    opts = opts || {};
    var filename = opts.filename || 'playground-result.png';
    var text = opts.text || '';
    var content = opts.content || 'result_card';
    return canvasToBlob(canvas).then(function (blob) {
      if (blob && navigator.share) {
        try {
          var file = new File([blob], filename, { type: 'image/png' });
          var shareData = { files: [file], title: opts.title || '놀이터 결과', text: text };
          var canFiles = !navigator.canShare || navigator.canShare({ files: [file] });
          if (canFiles) {
            return navigator.share(shareData).then(function () {
              track('share', { method: 'native', content: content });
              return { ok: true, method: 'native' };
            }).catch(function (err) {
              if (err && err.name === 'AbortError') return { ok: false, method: 'native', aborted: true };
              return downloadFallback();
            });
          }
        } catch (e) { /* fall through */ }
      }
      return downloadFallback();

      function downloadFallback() {
        if (blob) triggerDownload(blob, filename);
        return copyText(text).then(function (copied) {
          var method = copied && !blob ? 'copy' : 'download';
          track('share', { method: method, content: content, copied_text: copied ? 1 : 0 });
          return { ok: !!blob || copied, method: method, copied: copied };
        });
      }
    });
  }

  /* ───────────── 초기화 ───────────── */
  ensureGtag();

  window.Playground = {
    GA4_ID: GA4_ID,
    config: { adMode: AD_MODE,
      // 결과 카드·문구 공통 상수
      siteUrl: 'stepbystep-sketch.github.io/playground',
      notice: '눈썰미·두뇌 회전 오락 챌린지 · 실제 IQ 측정 아님 · AI 생성 일러스트 포함'
    },
    track: track,
    trackThen: trackThen,
    todayKey: todayKey,
    yesterdayKey: yesterdayKey,
    fmtDateKo: fmtDateKo,
    hashSeed: hashSeed,
    shuffleWithSeed: shuffleWithSeed,
    getWallet: getWallet,
    addTickets: addTickets,
    spendTickets: spendTickets,
    freeAltClaimedToday: freeAltClaimedToday,
    claimFreeAlt: claimFreeAlt,
    requestRewardAd: requestRewardAd,
    showToast: showToast,
    cardSize: { width: CARD_W, height: CARD_H },
    drawResultCard: drawResultCard,
    canvasToBlob: canvasToBlob,
    downloadCanvas: downloadCanvas,
    shareResultCard: shareResultCard,
    copyText: copyText,
    triggerDownload: triggerDownload
  };
})();
