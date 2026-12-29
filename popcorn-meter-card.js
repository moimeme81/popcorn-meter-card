// Popcorn Meter: a cartoon Lovelace card. Bucket fills with the odds.
const KALSHI = "https://api.elections.kalshi.com/trade-api/v2/markets?status=open&limit=100&series_ticker=";
const DAY = 86400000;
const RETRY = 600000;
const pending = {};

// Odds (0-100) for the longest-range open market in a Kalshi series, cached for a day.
function seriesOdds(series) {
  const key = `popcorn-meter:kalshi:${series}`;
  let cached = null;
  try { cached = JSON.parse(localStorage.getItem(key)); } catch (e) { /* no storage */ }
  if (cached && Date.now() - cached.at < DAY) return Promise.resolve(cached);
  if (!pending[series]) {
    pending[series] = fetch(KALSHI + encodeURIComponent(series))
      .then((r) => { if (!r.ok) throw new Error(`Kalshi answered ${r.status}`); return r.json(); })
      .then((data) => {
        const market = (data.markets || [])
          .sort((a, b) => Date.parse(a.close_time) - Date.parse(b.close_time)).pop();
        const price = market ? Number.parseFloat(market.last_price_dollars) : NaN;
        if (!Number.isFinite(price)) throw new Error(`No open market found for ${series}`);
        const result = { value: Math.round(price * 100), at: Date.now() };
        try { localStorage.setItem(key, JSON.stringify(result)); } catch (e) { /* no storage */ }
        return result;
      })
      .catch((err) => {
        setTimeout(() => delete pending[series], RETRY);
        if (cached) return { ...cached, at: Date.now() - DAY + RETRY };
        throw err;
      })
      .then((result) => { setTimeout(() => delete pending[series], RETRY); return result; });
  }
  return pending[series];
}

class PopcornMeterCard extends HTMLElement {
  setConfig(config) {
    // without an entity the card fetches the odds from Kalshi itself
    this.config = config.entity ? config : {
      title: "Impeach-o-Meter",
      secondary_label: "Impeached AND removed",
      series: "KXIMPEACH",
      removal_series: "KXTRUMPREMOVE",
      ...config,
    };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this._last = undefined;
    this._next = 0;
    this._error = "";
  }
  getCardSize() { return 6; }
  static getStubConfig() {
    return {};
  }
  static getConfigForm() {
    return {
      schema: [
        { name: "entity", selector: { entity: { domain: ["sensor", "input_number", "number"] } } },
        { name: "title", selector: { text: {} } },
        { name: "removal_entity", selector: { entity: { domain: ["sensor", "input_number", "number"] } } },
        { name: "secondary_label", selector: { text: {} } },
      ],
    };
  }
  _load() {
    if (Date.now() < this._next) return;
    this._next = Date.now() + RETRY;
    const config = this.config;
    let main = null;
    let removal = null;
    let error = "";
    const first = seriesOdds(config.series).then((r) => { main = r.value; this._next = r.at + DAY; })
      .catch((e) => { error = e instanceof TypeError ? "Your browser couldn't reach Kalshi" : e.message; });
    const second = config.removal_series
      ? seriesOdds(config.removal_series).then((r) => { removal = r.value; }).catch(() => {})
      : null;
    Promise.all([first, second]).then(() => {
      if (config !== this.config) return;
      this._error = error;
      this._show(main, removal);
    });
  }
  set hass(hass) {
    if (!this.config.entity) {
      if (this._last === undefined) this._show(null, null);
      this._load();
      return;
    }
    const read = (id) => {
      const s = id && hass.states[id];
      const n = s ? Number.parseFloat(s.state) : NaN;
      return Number.isFinite(n) ? Math.min(100, Math.max(0, n)) : null;
    };
    const main = read(this.config.entity);
    const removal = read(this.config.removal_entity);
    this._show(main, removal);
  }
  _show(main, removal) {
    const key = `${main}|${removal}|${this._error}`;
    if (key === this._last) return;
    this._last = key;
    this._render(main, removal);
  }
  _jumped(value) {
    const k = `popcorn-meter:${this.config.entity || this.config.series}`;
    try {
      const before = Number.parseFloat(localStorage.getItem(k));
      if (value !== null) localStorage.setItem(k, value);
      return value !== null && value - before >= 5;
    } catch (e) { return false; }
  }
  _render(main, removal) {
    const esc = (t) => String(t).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
    const pct = main === null ? 0 : main;
    // popcorn pile: fixed spots, filled from the bottom up
    const spots = [];
    for (let row = 0; row < 7; row++)
      for (let i = 0; i < 6; i++)
        spots.push([62 + i * 35 + (row % 2) * 10 + ((i * 7 + row) % 5), 196 - row * 24 + ((i * 11) % 7)]);
    const n = Math.round((pct / 100) * spots.length);
    const kernel = ([x, y], i) => `
      <g transform="translate(${x} ${y})"><g class="pop" style="animation-delay:${(i % 9) * 0.17}s">
        <path d="M-13 3 C-23 -5 -13 -19 -3 -13 C0 -25 19 -20 14 -8 C26 -5 19 14 7 9 C3 20 -15 16 -13 3Z"
          fill="${i % 3 ? "#fff6c9" : "#ffe58a"}" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
      </g></g>`;
    const mood = main === null ? (this._error ? esc(this._error) : "Waiting for data...") :
      pct < 20 ? "Kernels are still cold" : pct < 40 ? "I hear a pop" :
      pct < 60 ? "Butter is melting" : pct < 80 ? "Grab a seat!" : "MOVIE NIGHT";
    const confetti = this._jumped(main) ? Array.from({ length: 30 }, (_, i) =>
      `<i style="left:${(i * 37) % 100}%;background:${["#ff5d5d", "#4db8ff", "#ffd23f", "#6fdc8c"][i % 4]};animation-delay:${(i % 10) * 0.12}s"></i>`).join("") : "";
    const show = (v) => (v === null ? "?" : `${Math.round(v)}%`);
    this.shadowRoot.innerHTML = `
      <style>
        ha-card{display:block;position:relative;overflow:hidden;padding:14px;text-align:center;background:#8fd3ff;color:#222;
          border:4px solid #222;border-radius:24px;box-shadow:6px 6px 0 #222;
          font-family:"Comic Sans MS","Chalkboard SE","Comic Neue",cursive;font-weight:700}
        .title{font-size:22px}
        svg{display:block;width:100%;max-width:300px;margin:0 auto}
        .pop{animation:hop 1.6s ease-in-out infinite}
        @keyframes hop{0%,70%,100%{transform:translateY(0)}80%{transform:translateY(-7px) rotate(8deg)}}
        .big{font-size:52px;line-height:1.1}
        .bubble{display:inline-block;background:#fff;border:3px solid #222;border-radius:18px;padding:4px 14px;margin-top:6px}
        .small{margin-top:10px;font-size:15px}
        i{position:absolute;top:-12px;width:9px;height:14px;border:2px solid #222;animation:fall 2.6s linear 2 forwards}
        @keyframes fall{to{transform:translateY(520px) rotate(540deg)}}
        @media (prefers-reduced-motion:reduce){.pop,i{animation:none}i{display:none}}
      </style>
      <ha-card>
        <div class="title">${esc(this.config.title || "Popcorn Meter")}</div>
        <svg viewBox="0 0 300 350" role="img" aria-label="Popcorn bucket filled to ${show(main)}">
          ${spots.slice(0, n).map(kernel).join("")}
          <path d="M45 200 L255 200 L230 340 L70 340 Z" fill="#fff"/>
          <path d="M45 200 H87 L103 340 H70Z M129 200 H171 L164 340 H136Z M213 200 H255 L230 340 H197Z" fill="#ff4d4d"/>
          <path d="M45 200 L255 200 L230 340 L70 340 Z" fill="none" stroke="#222" stroke-width="5" stroke-linejoin="round"/>
          <rect x="36" y="188" width="228" height="22" rx="11" fill="#ffd23f" stroke="#222" stroke-width="5"/>
          <g stroke="#222" stroke-width="4" stroke-linecap="round">
            <ellipse cx="120" cy="250" rx="17" ry="20" fill="#fff"/><ellipse cx="180" cy="250" rx="17" ry="20" fill="#fff"/>
            <circle cx="123" cy="${pct > 50 ? 246 : 255}" r="6" fill="#222"/><circle cx="177" cy="${pct > 50 ? 246 : 255}" r="6" fill="#222"/>
            <path d="${pct < 40 ? "M128 298 Q150 292 172 298" : "M122 288 Q150 " + (pct < 70 ? 312 : 328) + " 178 288"}" fill="none"/>
          </g>
        </svg>
        <div class="big">${show(main)}</div>
        <div class="bubble">${mood}</div>
        ${(this.config.entity ? this.config.removal_entity : this.config.removal_series) ? `<div class="small">${esc(this.config.secondary_label || "Also")}: ${show(removal)}</div>` : ""}
        ${confetti}
      </ha-card>`;
  }
}
customElements.define("popcorn-meter-card", PopcornMeterCard);
window.customCards = window.customCards || [];
window.customCards.push({ type: "popcorn-meter-card", name: "Popcorn Meter", description: "Cartoon odds bucket, works with no setup", preview: true });
