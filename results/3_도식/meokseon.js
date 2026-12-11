/* 먹선(Meokseon) 도식 보조 스크립트 v1.2 (2026-12-08)
   - Meokseon.connect(edges): 배치가 끝난 상자(id)의 실제 크기로 연결선과 라벨을 그린다. 상자 높이가 글자 때문에 바뀌어도 선이 상자를 지나가지 않는다.
       edge = [from, to, label, style, offset]
       style: 생략 = 실선
                다른 열 = 가로 S곡선. 받는 상자가 왼쪽 열이면 오른쪽→왼쪽으로 그린다(v1.1).
                같은 열 = 세로 직선. 받는 상자가 위에 있으면 아래→위로 그린다(v1.1).
              'd'  = 회색 점선(다른 열 상자 사이, 아래로 돌아가는 참고 관계). 두 상자 아래 빈 띠를 지나므로 같은 행 또는 인접 상자에만 쓴다.
              'r'  = 같은 열의 오른쪽 바깥으로 돌아가는 꺾은선(offset px만큼 바깥, 라벨은 세로쓰기). 받는 상자가 위에 있어도 된다(v1.1).
              'a'  = 실선 + 화살촉. 'ra'처럼 글자를 붙여 쓰면 합쳐진다(v1.1). 'd'는 점선이라 'da'로 화살촉을 달 수 있다.
       열 판정: 두 상자의 왼쪽 좌표 차가 5px 미만이면 같은 열이다. 다른 열 상자는 가로로 겹치지 않게 놓는다.
       없는 id를 쓰면 오류를 던진다(v1.1).
   - Meokseon.svg(tag, attrs, text): 시간 축·점 같은 SVG 요소를 바로 그릴 때 쓴다(#ms-svg에 붙음).
   - Meokseon.check(opt): 배치 검사 묶음(v1.2). 주소 끝에 ?check 를 붙여 열면 load 때 저절로 돈다. 기본 렌더에는 영향이 없다.
       align: 열(.lane) 밖 상자(.box·.e·.grp, 예: 머리 행)의 왼쪽·오른쪽 끝이 가장 가까운 열 왼쪽·오른쪽 경계에서 tol(기본 4px)보다 벗어나면 경고.
       overlap: 상자끼리 겹침(부모·자식 사이는 뺌). lines: connect 선이 양 끝 상자 말고 다른 상자를 지나감.
       결과는 console.warn과 화면 오른쪽 위 빨간 표(문제 상자는 빨간 점선 테두리)로 낸다. 렌더 PNG에서 보인다. 문제 0건이면 초록 "검사 통과" 표를 낸다.
       Meokseon.checkAlign(tol)만 따로 부를 수도 있다. 반환값은 문제 목록 배열이다.
       열 밖에서 검사를 뺄 요소에는 data-ms-free 속성을 단다.
   HTML에 <svg id="ms-svg" width=W height=H></svg> 와 <div id="ms-lb"></div> 를 두고, 본문 끝에서 부른다. */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const sv = () => document.getElementById('ms-svg');
  const lb = () => document.getElementById('ms-lb');
  function svg(t, a, txt) { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); if (txt != null) e.textContent = txt; sv().appendChild(e); return e; }
  function label(x, y, t, opt = {}) { const d = document.createElement('div'); d.className = 'c'; d.textContent = t; d.style.left = x + 'px'; d.style.top = (y - 9) + 'px'; if (opt.color) d.style.color = opt.color; if (opt.vertical) { d.style.writingMode = 'vertical-rl'; d.style.padding = '3px 0'; } lb().appendChild(d); }
  function ensureMarker() {
    if (document.getElementById('ms-arrow')) return;
    const defs = svg('defs', {}); const m = document.createElementNS(NS, 'marker');
    for (const [k, v] of Object.entries({ id: 'ms-arrow', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' })) m.setAttribute(k, v);
    const p = document.createElementNS(NS, 'path'); p.setAttribute('d', 'M0,0 L10,5 L0,10 z'); p.setAttribute('fill', '#444'); m.appendChild(p); defs.appendChild(m);
  }
  function connect(edges) {
    const R = id => { const e = document.getElementById(id); if (!e) throw new Error('Meokseon.connect: id 없음 → ' + id); return e.getBoundingClientRect(); };
    for (const [a, b, t, st = '', off = 26] of edges) {
      const A = R(a), B = R(b); let d, lx, ly;
      const has = c => st.indexOf(c) >= 0;
      const same = Math.abs(A.left - B.left) < 5;
      if (same && has('r')) {
        // 같은 열 오른쪽 바깥으로 돌아가는 꺾은선. 받는 상자가 위에 있으면 위로 올라간다.
        const y1 = A.top + A.height / 2, y2 = B.top + B.height / 2, cx = A.right + off, s = y2 >= y1 ? 1 : -1;
        d = `M${A.right},${y1} L${cx - 8},${y1} Q${cx},${y1} ${cx},${y1 + 8 * s} L${cx},${y2 - 8 * s} Q${cx},${y2} ${cx - 8},${y2} L${B.right},${y2}`;
        if (t) label(cx - 8, (y1 + y2) / 2 - 36, t, { vertical: true });
      } else if (same) {
        // 같은 열 세로 직선. 받는 상자가 위에 있으면 위쪽 변에서 나가 아래쪽 변으로 들어간다.
        const x = A.left + A.width / 2, up = B.top < A.top;
        const y1 = up ? A.top : A.bottom, y2 = up ? B.bottom : B.top;
        d = `M${x},${y1} L${x},${y2}`; lx = x + 8; ly = (y1 + y2) / 2;
        if (t) label(lx, ly, t);
      } else if (has('d')) {
        const yy = Math.max(A.bottom, B.bottom) + 34, ax = A.left + A.width * 0.75, bx = B.left + B.width * 0.3;
        d = `M${ax},${A.bottom} C${ax},${yy} ${bx},${yy} ${bx},${B.bottom}`;
        if (t) label((A.right + B.left) / 2 - 80, yy - 4, t, { color: '#666' });
      } else {
        // 다른 열 가로 S곡선. 받는 상자가 왼쪽 열이면 A의 왼쪽 변에서 B의 오른쪽 변으로 이어 오른쪽→왼쪽으로 그린다.
        const left = B.left + B.width / 2 < A.left + A.width / 2;
        const x1 = left ? A.left : A.right, x2 = left ? B.right : B.left;
        const y1 = A.top + A.height / 2, y2 = B.top + B.height / 2, mx = (x1 + x2) / 2;
        d = `M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`;
        if (t) label(mx - 24, (y1 + y2) / 2 - 12, t);
      }
      const dotted = has('d') && !same;
      const attrs = { d, fill: 'none', stroke: dotted ? '#888' : '#444', 'stroke-width': 1.5 };
      if (dotted) attrs['stroke-dasharray'] = '5 4';
      if (has('a')) { ensureMarker(); attrs['marker-end'] = 'url(#ms-arrow)'; }
      attrs['data-from'] = a; attrs['data-to'] = b;
      svg('path', attrs);
    }
  }
  // ── 배치 검사(v1.2) ──
  const BOX = '.box, .e, .grp';
  const name = el => el.id ? '#' + el.id : (el.className ? '.' + String(el.className).split(' ')[0] : el.tagName) + '「' + (el.textContent || '').trim().slice(0, 12) + '」';
  const free = el => el.closest('[data-ms-free], #ms-check');
  function lanes() { return [...document.querySelectorAll('.lane')].map(e => e.getBoundingClientRect()); }
  function checkAlign(tol = 4) {
    const L = lanes(), out = []; if (!L.length) return out;
    const minX = Math.min(...L.map(r => r.left)), maxX = Math.max(...L.map(r => r.right));
    const inLane = r => L.some(l => r.left >= l.left - 1 && r.right <= l.right + 1 && r.top >= l.top - 1 && r.bottom <= l.bottom + 1);
    for (const el of document.querySelectorAll(BOX)) {
      if (free(el)) continue;
      const r = el.getBoundingClientRect();
      if (inLane(r) || r.right <= minX || r.left >= maxX) continue;
      // 다른 열 밖 상자 안에 든 요소는 바깥 상자만 본다
      const p = el.parentElement && el.parentElement.closest(BOX); if (p && !inLane(p.getBoundingClientRect())) continue;
      const dl = Math.min(...L.map(l => Math.abs(r.left - l.left))), dr = Math.min(...L.map(l => Math.abs(r.right - l.right)));
      if (dl > tol || dr > tol) out.push({ kind: 'align', el, msg: `${name(el)} 열 격자 어긋남: 왼쪽 ${Math.round(dl)}px · 오른쪽 ${Math.round(dr)}px (x ${Math.round(r.left)}–${Math.round(r.right)})` });
    }
    return out;
  }
  function checkOverlap(tol = 2) {
    const els = [...document.querySelectorAll(BOX)].filter(e => !free(e) && !e.classList.contains('grp')), out = [];
    for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) {
      const a = els[i], b = els[j]; if (a.contains(b) || b.contains(a)) continue;
      const A = a.getBoundingClientRect(), B = b.getBoundingClientRect();
      const w = Math.min(A.right, B.right) - Math.max(A.left, B.left), h = Math.min(A.bottom, B.bottom) - Math.max(A.top, B.top);
      if (w > tol && h > tol) out.push({ kind: 'overlap', el: b, msg: `${name(a)}·${name(b)} 겹침 ${Math.round(w)}×${Math.round(h)}px` });
    }
    return out;
  }
  function checkLines(pad = 4) {
    const s = sv(); if (!s) return [];
    const els = [...document.querySelectorAll(BOX)].filter(e => !free(e) && !e.classList.contains('grp')), out = [];
    const sr = s.getBoundingClientRect();
    for (const p of s.querySelectorAll('path[data-from]')) {
      const ends = [p.getAttribute('data-from'), p.getAttribute('data-to')].map(id => document.getElementById(id));
      const skip = e => ends.some(x => x && (e === x || e.contains(x) || x.contains(e)));
      const len = p.getTotalLength(), hit = new Set();
      for (let t = 0; t <= len; t += 4) {
        const q = p.getPointAtLength(t), x = q.x + sr.left, y = q.y + sr.top;
        for (const e of els) {
          if (hit.has(e) || skip(e)) continue;
          const r = e.getBoundingClientRect();
          if (x > r.left + pad && x < r.right - pad && y > r.top + pad && y < r.bottom - pad) hit.add(e);
        }
      }
      for (const e of hit) out.push({ kind: 'line', el: e, msg: `선 ${ends[0] ? name(ends[0]) : '?'}→${ends[1] ? name(ends[1]) : '?'} 이 ${name(e)} 를 지나감` });
    }
    return out;
  }
  function check(opt = {}) {
    const res = [...checkAlign(opt.tol), ...checkOverlap(), ...checkLines()];
    res.forEach(r => console.warn('[Meokseon.check] ' + r.msg));
    if (opt.show !== false) {
      const old = document.getElementById('ms-check'); if (old) old.remove();
      const ok = !res.length, d = document.createElement('div'); d.id = 'ms-check';
      d.style.cssText = `position:fixed;right:8px;top:8px;z-index:99999;max-width:560px;background:#fff;border:3px solid ${ok ? '#1a7f37' : '#d00'};color:${ok ? '#1a7f37' : '#d00'};font:700 13px/1.45 'Malgun Gothic',sans-serif;padding:8px 12px;`;
      d.textContent = ok ? 'Meokseon.check 검사 통과(정렬·겹침·선)' : `Meokseon.check 문제 ${res.length}건`;
      res.slice(0, 20).forEach(r => { const li = document.createElement('div'); li.style.fontWeight = 400; li.textContent = '· ' + r.msg; d.appendChild(li); });
      if (res.length > 20) d.appendChild(document.createTextNode(`… 외 ${res.length - 20}건`));
      document.body.appendChild(d);
      res.forEach(r => { r.el.style.outline = '3px dashed #d00'; r.el.style.outlineOffset = '2px'; });
    }
    return res;
  }
  if (/[?&]check\b/.test(location.search)) window.addEventListener('load', () => check());
  window.Meokseon = { connect, svg, label, check, checkAlign, checkOverlap, checkLines };
})();
