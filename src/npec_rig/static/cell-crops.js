// The Cell crops tab of the Data page (#586): every tray cell of one photo, cropped and named,
// with a CSV and the researcher's own grid-assembly script. One photo, chosen by tapping a
// calendar day, then an hour, then a photo -- never stepped through, which is impossible to aim
// on a touch screen (Aaron, 2026-11-29). The zip is built synchronously (cell_crops.py): no job
// id, no polling, the response is the zip itself.
window.cellCrops = (() => {
  let root, experimentId, bounds;
  // The chosen photo, once picked: its capture path, a line to show, and its UTC day (for the
  // calendar to reopen on).
  let chosen = null;
  // The crop window: null means "the default for each tray type", never a number guessed here.
  let windowMm = null;
  let includePhoto = true;
  let status, photoButton, widthRow, makeButton;

  function esc(text) {
    const div = document.createElement("div");
    div.textContent = text ?? "";
    return div.innerHTML;
  }

  function monthOf(iso) {
    return iso.slice(0, 7);
  }

  // Monday-first calendar grid for `month` (YYYY-MM): one entry per cell, `null` for the padding
  // before day 1 and after the month's last day.
  function monthGrid(month) {
    const [y, m] = month.split("-").map(Number);
    const first = new Date(Date.UTC(y, m - 1, 1));
    const daysInMonth = new Date(Date.UTC(y, m, 0)).getUTCDate();
    const leadIn = (first.getUTCDay() + 6) % 7; // Monday = 0
    const cells = Array(leadIn).fill(null);
    for (let d = 1; d <= daysInMonth; d += 1) cells.push(d);
    return cells;
  }

  function addMonths(month, by) {
    const [y, m] = month.split("-").map(Number);
    const d = new Date(Date.UTC(y, m - 1 + by, 1));
    return `${d.getUTCFullYear()}-${String(d.getUTCMonth() + 1).padStart(2, "0")}`;
  }

  const MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August",
    "September", "October", "November", "December"];

  function photoPicker() {
    // Reopen on the day already chosen, if there is one, rather than always the latest month
    // (found in review 2026-11-30: this was promised by a comment on `chosen` and never done).
    const state = { month: chosen ? monthOf(chosen.day) : monthOf(bounds.last), days: [],
      day: null, hours: {}, hour: null, path: null, time: null };
    const panel = ui.openPanel({
      title: "Choose the photo",
      sub: "Times are UTC.",
      body: `<div class="cc-month">
          <button type="button" class="btn hit" id="cc-month-prev" aria-label="Month before">${ui.icon("chev")}</button>
          <strong id="cc-month-label"></strong>
          <button type="button" class="btn hit" id="cc-month-next" aria-label="Month after">${ui.icon("chev")}</button>
        </div>
        <div class="cc-weekdays"><span>Mo</span><span>Tu</span><span>We</span><span>Th</span><span>Fr</span><span>Sa</span><span>Su</span></div>
        <div class="cc-days" id="cc-days" role="group" aria-label="Day"></div>
        <div class="cc-picker" style="margin-top:16px">
          <div><h3>Hour, UTC</h3><div class="cc-hours" id="cc-hours" role="group" aria-label="Hour"></div></div>
          <div><h3 id="cc-photos-label">Photo</h3><div class="cc-photos" id="cc-photos" role="group" aria-label="Photo"></div></div>
        </div>`,
      actions: `<span class="grow"></span><button type="button" class="btn hit" data-act="cancel">Cancel</button>`
        + `<button type="button" class="btn primary hit" data-act="use" disabled>Use this photo</button>`,
      onEscape: () => panel.close(),
    });
    const monthLabel = panel.querySelector("#cc-month-label");
    const daysEl = panel.querySelector("#cc-days");
    const hoursEl = panel.querySelector("#cc-hours");
    const photosEl = panel.querySelector("#cc-photos");
    const useButton = panel.querySelector('[data-act="use"]');

    function paintDays() {
      const [y, m] = state.month.split("-").map(Number);
      monthLabel.textContent = `${MONTH_NAMES[m - 1]} ${y}`;
      const atStart = state.month <= monthOf(bounds.first);
      const atEnd = state.month >= monthOf(bounds.last);
      panel.querySelector("#cc-month-prev").disabled = atStart;
      panel.querySelector("#cc-month-next").disabled = atEnd;
      const have = new Set(state.days);
      daysEl.innerHTML = monthGrid(state.month).map((day) => {
        if (day === null) return "<span></span>";
        const iso = `${state.month}-${String(day).padStart(2, "0")}`;
        if (!have.has(iso)) return `<span>${day}</span>`;
        const on = state.day === iso;
        return `<button type="button" data-value="${iso}" aria-pressed="${on}">${day}<span class="dot"></span></button>`;
      }).join("");
    }
    function paintHours() {
      const have = Object.keys(state.hours).sort();
      hoursEl.innerHTML = have.map((h) => {
        const on = state.hour === h;
        return `<button type="button" class="btn hit" data-value="${h}" aria-pressed="${on}">${h}:00</button>`;
      }).join("");
    }
    function paintPhotos() {
      const photos = state.hour ? (state.hours[state.hour] || []) : [];
      panel.querySelector("#cc-photos-label").textContent = state.hour
        ? `Photo — ${photos.length} of them` : "Photo";
      photosEl.innerHTML = photos.map((p) => {
        const on = state.path === p.path;
        return `<button type="button" class="btn hit" data-value="${p.path}" aria-pressed="${on}">${p.time.slice(0, 5)}</button>`;
      }).join("");
      useButton.disabled = !state.path;
    }
    async function loadMonth() {
      daysEl.innerHTML = "";
      const r = await fetch(`/api/data/cell-crops/days?experiment_id=${experimentId}&month=${state.month}`);
      state.days = (await r.json()).days;
      paintDays();
    }
    async function loadDay(day) {
      state.day = day;
      state.hour = null;
      state.path = null;
      state.time = null;
      paintDays();
      const r = await fetch(`/api/data/cell-crops/photos?experiment_id=${experimentId}&day=${day}`);
      state.hours = (await r.json()).hours;
      paintHours();
      paintPhotos();
    }
    panel.querySelector("#cc-month-prev").addEventListener("click", () => { state.month = addMonths(state.month, -1); loadMonth(); });
    panel.querySelector("#cc-month-next").addEventListener("click", () => { state.month = addMonths(state.month, 1); loadMonth(); });
    daysEl.addEventListener("click", (e) => {
      const b = e.target.closest("[data-value]");
      if (b) loadDay(b.dataset.value);
    });
    hoursEl.addEventListener("click", (e) => {
      const b = e.target.closest("[data-value]");
      if (!b) return;
      state.hour = b.dataset.value;
      state.path = null;
      state.time = null;
      paintHours();
      paintPhotos();
    });
    photosEl.addEventListener("click", (e) => {
      const b = e.target.closest("[data-value]");
      if (!b) return;
      state.path = b.dataset.value;
      state.time = (state.hours[state.hour] || []).find((p) => p.path === state.path)?.time;
      paintPhotos();
    });
    panel.addEventListener("click", (e) => {
      const act = e.target.closest("[data-act]")?.dataset.act;
      if (act === "cancel") panel.close();
      if (act === "use" && state.day && state.path) {
        onChosen(state.day, state.time, state.path);
        panel.close();
      }
    });
    (async () => {
      await loadMonth();
      if (!chosen) return;
      await loadDay(chosen.day);
      const hour = Object.keys(state.hours).find((h) => state.hours[h].some((p) => p.path === chosen.path));
      const entry = hour && state.hours[hour].find((p) => p.path === chosen.path);
      if (!entry) return;
      state.hour = hour;
      state.path = chosen.path;
      state.time = entry.time;
      paintHours();
      paintPhotos();
    })();
  }

  function onChosen(day, time, path) {
    chosen = { path, line: `${day}, ${time} UTC`, day };
    paintPhoto();
    status.innerHTML = "";
  }

  function paintPhoto() {
    if (!chosen) {
      photoButton.innerHTML = `<span>No photo chosen</span><span class="change btn hit">Choose</span>`;
      widthRow.hidden = true;
      makeButton.disabled = true;
      return;
    }
    photoButton.innerHTML = `<span><strong>${esc(chosen.line)}</strong></span><span class="change btn hit">Change</span>`;
    widthRow.hidden = false;
    makeButton.disabled = false;
  }

  // The crop window stepper. windowMm null means "the default for that tray type": the field
  // shows DEFAULT_SHOWN as a starting point to step or type from, but nothing is sent to the
  // build until the field is actually touched, so a photo never asked about keeps its real
  // per-tray-type default (89 mm for a 4 x 5, 163 mm for a 2 x 2, #586).
  const DEFAULT_SHOWN = 89;
  const WIDTH_MIN = 20, WIDTH_MAX = 300;
  function widthHtml() {
    const value = windowMm === null ? DEFAULT_SHOWN : windowMm;
    return `<div class="stepper hit" id="cc-width" data-step="10">
        <button type="button" class="btn hit" data-step-by="-1" aria-label="Crop width, narrower">${ui.icon("minus")}</button>
        <button type="button" class="field-btn hit" id="cc-width-value" data-kind="number" data-label="Crop width"
          data-value="${value}" data-unit="mm" data-min="${WIDTH_MIN}" data-max="${WIDTH_MAX}" data-decimals="0">
          <span><span class="value">${value}</span> <span class="unit">mm</span></span>${ui.icon("edit")}</button>
        <button type="button" class="btn hit" data-step-by="1" aria-label="Crop width, wider">${ui.icon("plus")}</button>
      </div>`;
  }

  function mount(el, id, experimentBounds) {
    root = el;
    experimentId = id;
    bounds = experimentBounds;
    // The (?) texts are templates in data.html (ui.help), copied here so the markup exists once.
    // Each (?) sits outside the checkbox's label, so a tap on it never ticks the box.
    const help = (hid) => document.getElementById(hid)?.innerHTML ?? "";
    el.innerHTML = `<div id="cc-status" role="status"></div>
      <div class="cc-row"><h3>Photo</h3><div class="cc-opt"><button type="button" class="cc-photo hit" id="cc-photo-btn"></button>
        <p class="cc-line">The one photo whose cells are cropped.</p>${help("help-cc-photo")}</div></div>
      <div class="cc-row" id="cc-width-row"><h3>Crop width</h3><div class="cc-opt">
        <div style="display:flex;align-items:center;gap:16px">
          <span id="cc-width-wrap"></span>
          <p style="margin:0;font-size:0.85rem;color:var(--fg-2);max-width:260px">Default is one and a half cell
            openings: 89 mm on a 4 x 5 tray, 163 mm on a 2 x 2 one.</p></div>
        <p class="cc-line">How much of the tray around each cell is kept.</p>${help("help-cc-width")}</div></div>
      <div class="cc-row"><h3>Also include</h3><div class="cc-opt"><label class="cc-check"><input type="checkbox" id="cc-include-photo" checked>
        The original photo</label>
        <p class="cc-line">The full photo the crops came from.</p>${help("help-cc-original")}</div></div>
      <div class="cc-actions"><button type="button" class="btn primary hit" id="cc-make">Make the crops</button></div>`;
    status = el.querySelector("#cc-status");
    photoButton = el.querySelector("#cc-photo-btn");
    widthRow = el.querySelector("#cc-width-row");
    makeButton = el.querySelector("#cc-make");
    const widthWrap = el.querySelector("#cc-width-wrap");

    function paintWidth() {
      widthWrap.innerHTML = `${widthHtml()}<button type="button" class="btn hit" id="cc-width-reset"${windowMm === null ? " disabled" : ""}>Back to default</button>`;
      ui.bindStepper(el.querySelector("#cc-width"), (v) => { windowMm = Number(v); paintWidth(); });
      el.querySelector("#cc-width-reset").addEventListener("click", () => { windowMm = null; paintWidth(); });
    }
    paintWidth();
    paintPhoto();

    photoButton.addEventListener("click", photoPicker);
    el.querySelector("#cc-include-photo").addEventListener("change", (e) => { includePhoto = e.target.checked; });

    makeButton.addEventListener("click", async () => {
      if (!chosen) return;
      makeButton.disabled = true;
      status.innerHTML = "Making the crops…";
      try {
        const r = await fetch("/api/data/cell-crops", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ capture_path: chosen.path, window_mm: windowMm, include_photo: includePhoto }),
        });
        if (!r.ok) {
          const body = await r.json();
          status.innerHTML = `${ui.chip("fail", "Not made")} ${ui.esc(Array.isArray(body.detail) ? body.detail.map((d) => d.msg).join("; ") : body.detail)}`;
          return;
        }
        const blob = await r.blob();
        const disposition = r.headers.get("content-disposition") || "";
        const name = /filename="?([^"]+)"?/.exec(disposition)?.[1] || "cell-crops.zip";
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = name;
        a.click();
        URL.revokeObjectURL(url);
        status.innerHTML = `${ui.chip("ok", "Ready")} ${ui.esc(chosen.line)}: downloaded as ${ui.esc(name)}.`;
      } finally {
        makeButton.disabled = !chosen;
      }
    });
  }

  return { mount };
})();
