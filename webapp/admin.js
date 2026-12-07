(() => {
  "use strict";

  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  const $ = (id) => document.getElementById(id);

  const WEEKDAYS = {
    ru: ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
    ro: ["Lu", "Ma", "Mi", "Jo", "Vi", "Sâ", "Du"],
    en: ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"],
  };

  const state = {
    token: "",
    password: "",
    initData: tg && typeof tg.initData === "string" ? tg.initData : "",
    lang: "ru",
    theme: "light",
    periodMode: "month", // day | range | month
    startDate: "",
    endDate: "",
    search: "",
    data: null,
    editing: null, // { userId, fullName, dateIso, status, cell }
  };

  function isoDate(d) {
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }

  function dmy(iso) {
    if (!iso || iso.length < 10) return "—";
    return `${iso.slice(8, 10)}.${iso.slice(5, 7)}.${iso.slice(0, 4)}`;
  }

  function fmtHours(mins) {
    const h = Math.round((Math.max(0, Number(mins) || 0) / 60) * 100) / 100;
    return Number.isInteger(h) ? String(h) : String(h);
  }

  let toastTimer = null;
  function showToast(msg, variant = "default") {
    const el = $("toast");
    el.textContent = msg;
    el.className = "toast show" + (variant !== "default" ? ` ${variant}` : "");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2600);
  }

  function authHeaders() {
    const h = { "Content-Type": "application/json" };
    if (state.token) h["X-Admin-Token"] = state.token;
    if (state.initData) h["X-Telegram-Init-Data"] = state.initData;
    if (state.password) h["X-Admin-Password"] = state.password;
    return h;
  }

  async function adminFetch(url, options = {}) {
    const res = await fetch(url, {
      ...options,
      headers: { ...authHeaders(), ...(options.headers || {}) },
    });
    let payload = null;
    try { payload = await res.json(); } catch (_) {}
    if (res.status === 401 || res.status === 403) {
      showAuthGate(payload?.error || "Требуется авторизация администратора");
      throw new Error(payload?.error || "Unauthorized");
    }
    if (!res.ok || !payload || payload.ok === false) {
      throw new Error(payload?.error || "Ошибка сервера");
    }
    return payload;
  }

  function showAuthGate(errText = "") {
    $("dashboardMain").classList.add("hidden");
    $("authGate").classList.remove("hidden");
    if (errText) {
      $("authError").textContent = errText;
      $("authError").classList.remove("hidden");
    }
  }

  function initPeriodInputs() {
    const now = new Date();
    const y = now.getFullYear();
    const m = now.getMonth() + 1;
    const lastDay = new Date(y, m, 0).getDate();
    const ym = `${y}-${String(m).padStart(2, "0")}`;
    const todayStr = isoDate(now);

    $("inpSingleDay").value = todayStr;
    $("inpRangeStart").value = `${ym}-01`;
    $("inpRangeEnd").value = todayStr;
    $("inpMonth").value = ym;

    state.startDate = `${ym}-01`;
    state.endDate = `${ym}-${String(lastDay).padStart(2, "0")}`;
  }

  function computeSelectedPeriod() {
    if (state.periodMode === "day") {
      const d = $("inpSingleDay").value || isoDate(new Date());
      state.startDate = d;
      state.endDate = d;
    } else if (state.periodMode === "range") {
      const s = $("inpRangeStart").value;
      const e = $("inpRangeEnd").value || s;
      state.startDate = s;
      state.endDate = e;
    } else {
      const ym = $("inpMonth").value;
      if (ym && ym.length === 7) {
        const y = Number(ym.slice(0, 4));
        const m = Number(ym.slice(5, 7));
        const lastDay = new Date(y, m, 0).getDate();
        state.startDate = `${ym}-01`;
        state.endDate = `${ym}-${String(lastDay).padStart(2, "0")}`;
      }
    }
  }

  function setPeriodMode(mode) {
    state.periodMode = mode;
    document.querySelectorAll("#periodModeGroup .mode-pill").forEach((b) => {
      b.classList.toggle("active", b.dataset.mode === mode);
    });
    $("inpSingleDay").classList.toggle("hidden", mode !== "day");
    $("rangeInputs").classList.toggle("hidden", mode !== "range");
    $("inpMonth").classList.toggle("hidden", mode !== "month");
  }

  async function loadTimesheet() {
    computeSelectedPeriod();
    const url = `/api/admin/timesheet?start=${encodeURIComponent(state.startDate)}&end=${encodeURIComponent(state.endDate)}`;
    const data = await adminFetch(url);
    state.data = data;
    $("authGate").classList.add("hidden");
    $("dashboardMain").classList.remove("hidden");
    renderDashboard();
  }

  function renderDashboard() {
    const data = state.data;
    if (!data) return;

    // KPIs
    $("kpiValEmp").textContent = String(data.kpi.employees);
    $("kpiValPresent").textContent = String(data.kpi.present_today);
    $("kpiValRemote").textContent = String(data.kpi.remote_today);
    $("kpiValLeave").textContent = `${data.kpi.concediu_today} / ${data.kpi.medical_today}`;
    $("kpiValDed").textContent = `${data.kpi.deducted_hours_period} ч`;
    $("kpiValEdits").textContent = String(data.kpi.manual_edits);

    renderMatrix();
    renderLogs();
    renderUsers();
  }

  function renderMatrix() {
    const data = state.data;
    const wdNames = WEEKDAYS[state.lang] || WEEKDAYS.ru;
    const head = $("matrixHead");
    const body = $("matrixBody");
    head.textContent = "";
    body.textContent = "";

    const trHead = document.createElement("tr");
    const thName = document.createElement("th");
    thName.className = "col-sticky";
    thName.textContent = "Сотрудник";
    trHead.appendChild(thName);

    for (const d of data.dates) {
      const th = document.createElement("th");
      if (d.is_weekend) th.className = "wknd-col";
      th.textContent = `${String(d.day).padStart(2, "0")} ${wdNames[d.weekday]}`;
      trHead.appendChild(th);
    }

    const thTotal = document.createElement("th");
    thTotal.textContent = "Итого ч";
    trHead.appendChild(thTotal);
    head.appendChild(trHead);

    const q = state.search.trim().toLowerCase();
    const rows = data.rows.filter((r) => !q || r.user.full_name.toLowerCase().includes(q));

    if (!rows.length) {
      const trEmpty = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = data.dates.length + 2;
      td.style.padding = "26px";
      td.textContent = "Сотрудники не найдены.";
      trEmpty.appendChild(td);
      body.appendChild(trEmpty);
      return;
    }

    for (const r of rows) {
      const tr = document.createElement("tr");

      const tdName = document.createElement("td");
      tdName.className = "col-sticky";
      tdName.textContent = r.user.full_name;
      tr.appendChild(tdName);

      for (const d of data.dates) {
        const cell = r.cells[d.iso];
        const td = document.createElement("td");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `day-cell-btn ${cell.status}`;
        btn.dataset.userId = String(r.user.id);
        btn.dataset.date = d.iso;

        const codeSpan = document.createElement("span");
        codeSpan.className = "cell-code";
        codeSpan.textContent = cell.code;

        const hrsSpan = document.createElement("span");
        hrsSpan.className = "cell-hrs";
        hrsSpan.textContent =
          cell.status === "present" || cell.status === "remote" || cell.worked_minutes > 0
            ? `${cell.worked_hours_str}h`
            : "—";

        btn.appendChild(codeSpan);
        btn.appendChild(hrsSpan);

        if (cell.is_manual_override || cell.deducted_minutes > 0) {
          const mark = document.createElement("span");
          mark.className = "cell-ded-dot";
          mark.textContent = cell.is_manual_override ? "✎" : "−";
          btn.appendChild(mark);
        }

        btn.addEventListener("click", () => openEditModal(r.user, d.iso, cell));
        td.appendChild(btn);
        tr.appendChild(td);
      }

      const tdTot = document.createElement("td");
      tdTot.className = "total-col";
      tdTot.textContent = `${r.total_worked_hours}h`;
      tr.appendChild(tdTot);
      body.appendChild(tr);
    }
  }

  function renderLogs() {
    const exitsBody = $("exitsLogBody");
    const leavesBody = $("leavesLogBody");
    exitsBody.textContent = "";
    leavesBody.textContent = "";

    const exits = state.data.exits || [];
    if (!exits.length) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 7;
      td.textContent = "Выходов из офиса за период нет.";
      tr.appendChild(td);
      exitsBody.appendChild(tr);
    } else {
      for (const ex of exits) {
        const tr = document.createElement("tr");
        const cols = [
          dmy(ex.work_date),
          ex.full_name,
          ex.reason_type === "business" ? "💼 По работе (0h)" : "👤 Личные дела",
          `${ex.start_hm}${ex.end_hm ? " – " + ex.end_hm : " (вышел)"}`,
          ex.is_deductible ? `−${fmtHours(ex.duration_minutes || 0)}h` : "0h",
          ex.comment || "—",
        ];
        for (const val of cols) {
          const td = document.createElement("td");
          td.textContent = val;
          tr.appendChild(td);
        }
        const tdAct = document.createElement("td");
        const del = document.createElement("button");
        del.type = "button";
        del.className = "btn btn-ghost-danger btn-sm";
        del.textContent = "Удалить";
        del.addEventListener("click", async () => {
          await adminFetch("/api/admin/exit/delete", {
            method: "POST",
            body: JSON.stringify({ exit_id: ex.id }),
          });
          showToast("Запись выхода удалена", "success");
          await loadTimesheet();
        });
        tdAct.appendChild(del);
        tr.appendChild(tdAct);
        exitsBody.appendChild(tr);
      }
    }

    const leaves = state.data.leaves || [];
    if (!leaves.length) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 5;
      td.textContent = "Заявок за период нет.";
      tr.appendChild(td);
      leavesBody.appendChild(tr);
    } else {
      for (const lv of leaves) {
        const tr = document.createElement("tr");
        const per = lv.start_date === lv.end_date ? dmy(lv.start_date) : `${dmy(lv.start_date)} – ${dmy(lv.end_date)}`;
        const cols = [per, lv.full_name, lv.event_type.toUpperCase(), lv.comment || "—"];
        for (const val of cols) {
          const td = document.createElement("td");
          td.textContent = val;
          tr.appendChild(td);
        }
        const tdAct = document.createElement("td");
        const del = document.createElement("button");
        del.type = "button";
        del.className = "btn btn-ghost-danger btn-sm";
        del.textContent = "Удалить";
        del.addEventListener("click", async () => {
          await adminFetch("/api/admin/leave/delete", {
            method: "POST",
            body: JSON.stringify({ leave_id: lv.id }),
          });
          showToast("Заявка удалена", "success");
          await loadTimesheet();
        });
        tdAct.appendChild(del);
        tr.appendChild(tdAct);
        leavesBody.appendChild(tr);
      }
    }
  }

  function renderUsers() {
    const tbody = $("usersTableBody");
    tbody.textContent = "";
    for (const r of state.data.rows) {
      const u = r.user;
      const tr = document.createElement("tr");
      const vals = [u.full_name, String(u.telegram_id), u.is_admin ? "👑 Admin" : "Сотрудник", u.language.toUpperCase()];
      for (const v of vals) {
        const td = document.createElement("td");
        td.textContent = v;
        tr.appendChild(td);
      }
      const tdAct = document.createElement("td");
      tdAct.style.display = "flex";
      tdAct.style.gap = "6px";

      const btnRename = document.createElement("button");
      btnRename.type = "button";
      btnRename.className = "btn btn-secondary btn-sm";
      btnRename.textContent = "✏️ ФИО";
      btnRename.addEventListener("click", async () => {
        const nextName = window.prompt("Новые Имя и Фамилия:", u.full_name);
        if (!nextName || nextName.trim() === u.full_name) return;
        try {
          await adminFetch("/api/admin/user/rename", {
            method: "POST",
            body: JSON.stringify({ user_id: u.id, full_name: nextName.trim() }),
          });
          showToast("ФИО обновлено", "success");
          await loadTimesheet();
        } catch (err) {
          showToast(err.message, "error");
        }
      });

      const btnDel = document.createElement("button");
      btnDel.type = "button";
      btnDel.className = "btn btn-ghost-danger btn-sm";
      btnDel.textContent = "🗑 Удалить";
      btnDel.addEventListener("click", async () => {
        if (!window.confirm(`Удалить сотрудника ${u.full_name} и все его записи?`)) return;
        await adminFetch("/api/admin/user/delete", {
          method: "POST",
          body: JSON.stringify({ user_id: u.id }),
        });
        showToast("Сотрудник удалён", "success");
        await loadTimesheet();
      });

      tdAct.appendChild(btnRename);
      tdAct.appendChild(btnDel);
      tr.appendChild(tdAct);
      tbody.appendChild(tr);
    }
  }

  // =========================================================================
  // Edit Cell Modal
  // =========================================================================
  function updateModalPreview() {
    if (!state.editing) return;
    const stdMin = state.data?.period?.standard_work_minutes || 480;
    const st = state.editing.status;
    const ded = Math.max(0, Number($("modalDeductedMin").value) || 0);
    const ovRaw = $("modalWorkedOverride").value.trim();

    let netMin = 0;
    if (ovRaw !== "") {
      netMin = Math.max(0, Math.round(Number(ovRaw) * 60));
    } else if (st === "present" || st === "remote") {
      netMin = Math.max(0, stdMin - ded);
    }
    $("modalNetPreview").textContent = `Итого к учёту: ${fmtHours(netMin)} ч`;
  }

  function openEditModal(user, dateIso, cell) {
    state.editing = { userId: user.id, fullName: user.full_name, dateIso, status: cell.status, cell };
    $("modalTitle").textContent = user.full_name;
    $("modalSubtitle").textContent = `Дата: ${dmy(dateIso)} (${dateIso})`;

    document.querySelectorAll("#modalStatusGrid .st-choice").forEach((b) => {
      b.classList.toggle("active", b.dataset.status === cell.status);
    });
    $("modalDeductedMin").value = String(cell.deducted_minutes || 0);
    $("modalWorkedOverride").value =
      cell.worked_minutes_override != null ? fmtHours(cell.worked_minutes_override) : "";
    $("modalNote").value = cell.note || "";

    const exitsSec = $("modalExitsSection");
    const exitsList = $("modalExitsList");
    exitsList.textContent = "";
    const dayExits = cell.exits || [];
    exitsSec.classList.toggle("hidden", dayExits.length === 0);

    for (const ex of dayExits) {
      const row = document.createElement("div");
      row.className = "modal-exit-row";
      const txt = document.createElement("span");
      txt.textContent = `${ex.reason_type === "business" ? "💼 По работе (0h)" : "👤 Личный (−" + fmtHours(ex.duration_minutes || 0) + "h)"} · ${ex.start_hm}${ex.comment ? " · " + ex.comment : ""}`;
      const del = document.createElement("button");
      del.type = "button";
      del.className = "btn btn-ghost-danger btn-sm";
      del.textContent = "Удалить";
      del.addEventListener("click", async () => {
        await adminFetch("/api/admin/exit/delete", {
          method: "POST",
          body: JSON.stringify({ exit_id: ex.id }),
        });
        closeModal();
        showToast("Выход удалён", "success");
        await loadTimesheet();
      });
      row.appendChild(txt);
      row.appendChild(del);
      exitsList.appendChild(row);
    }

    updateModalPreview();
    $("modalBackdrop").classList.remove("hidden");
  }

  function closeModal() {
    state.editing = null;
    $("modalBackdrop").classList.add("hidden");
  }

  async function saveModalEdit() {
    if (!state.editing) return;
    const ded = Math.max(0, Number($("modalDeductedMin").value) || 0);
    const ovRaw = $("modalWorkedOverride").value.trim();
    const workedOverrideMin = ovRaw !== "" ? Math.max(0, Math.round(Number(ovRaw) * 60)) : null;
    const note = $("modalNote").value.trim();

    try {
      await adminFetch("/api/admin/timesheet/update", {
        method: "POST",
        body: JSON.stringify({
          user_id: state.editing.userId,
          work_date: state.editing.dateIso,
          status: state.editing.status,
          deducted_minutes: ded,
          worked_minutes_override: workedOverrideMin,
          note,
        }),
      });
      closeModal();
      showToast("Изменения сохранены!", "success");
      await loadTimesheet();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  async function resetModalDay() {
    if (!state.editing) return;
    try {
      await adminFetch("/api/admin/timesheet/reset", {
        method: "POST",
        body: JSON.stringify({
          user_id: state.editing.userId,
          work_date: state.editing.dateIso,
        }),
      });
      closeModal();
      showToast("Сброшено к авто-расчёту", "success");
      await loadTimesheet();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // =========================================================================
  // Excel Downloads (Brief & Detailed)
  // =========================================================================
  async function downloadExcel(format) {
    computeSelectedPeriod();
    const params = new URLSearchParams({
      format,
      start: state.startDate,
      end: state.endDate,
      lang: state.lang,
    });
    if (state.token) params.set("token", state.token);
    if (state.password) params.set("password", state.password);
    const url = `/api/admin/export?${params.toString()}`;

    try {
      const res = await fetch(url, { headers: authHeaders() });
      if (!res.ok) throw new Error("Не удалось сформировать Excel");
      const blob = await res.blob();
      const dlUrl = URL.createObjectURL(blob);
      const a = document.createElement("a");
      const prefix = format === "brief" ? "tabel_pontaj" : "raport_ore_detaliat";
      const suf = state.startDate === state.endDate ? state.startDate : `${state.startDate}_${state.endDate}`;
      a.href = dlUrl;
      a.download = `${prefix}_${suf}.xlsx`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(dlUrl), 3000);
      showToast("Excel-файл скачан!", "success");
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  function applyTheme(t) {
    state.theme = t === "dark" ? "dark" : "light";
    if (state.theme === "dark") document.documentElement.setAttribute("data-theme", "dark");
    else document.documentElement.removeAttribute("data-theme");
    $("btnToggleTheme").textContent = state.theme === "dark" ? "☀️" : "🌙";
    try { localStorage.setItem("tt_admin_theme", state.theme); } catch (_) {}
  }

  function bindEvents() {
    document.querySelectorAll("#adminLangSwitch .lang-btn").forEach((b) => {
      b.addEventListener("click", () => {
        state.lang = b.dataset.lang;
        document.querySelectorAll("#adminLangSwitch .lang-btn").forEach((x) => x.classList.toggle("active", x === b));
        if (state.data) renderMatrix();
      });
    });

    $("btnToggleTheme")?.addEventListener("click", () => applyTheme(state.theme === "dark" ? "light" : "dark"));

    document.querySelectorAll("#periodModeGroup .mode-pill").forEach((b) => {
      b.addEventListener("click", () => {
        setPeriodMode(b.dataset.mode);
        loadTimesheet().catch(() => {});
      });
    });

    $("btnApplyPeriod")?.addEventListener("click", () => loadTimesheet().catch((e) => showToast(e.message, "error")));
    $("inpSingleDay")?.addEventListener("change", () => loadTimesheet().catch(() => {}));
    $("inpMonth")?.addEventListener("change", () => loadTimesheet().catch(() => {}));
    $("inpRangeStart")?.addEventListener("change", () => loadTimesheet().catch(() => {}));
    $("inpRangeEnd")?.addEventListener("change", () => loadTimesheet().catch(() => {}));

    $("inpSearchEmployee")?.addEventListener("input", (e) => {
      state.search = e.target.value || "";
      if (state.data) renderMatrix();
    });

    $("btnExportBrief")?.addEventListener("click", () => downloadExcel("brief"));
    $("btnExportDetailed")?.addEventListener("click", () => downloadExcel("detailed"));

    document.querySelectorAll("#adminTabs .view-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.dataset.view;
        document.querySelectorAll("#adminTabs .view-tab").forEach((b) => b.classList.toggle("active", b === btn));
        document.querySelectorAll(".view-section").forEach((s) => s.classList.toggle("active", s.id === target));
      });
    });

    // Modal controls
    document.querySelectorAll("#modalStatusGrid .st-choice").forEach((b) => {
      b.addEventListener("click", () => {
        if (!state.editing) return;
        state.editing.status = b.dataset.status;
        document.querySelectorAll("#modalStatusGrid .st-choice").forEach((x) => x.classList.toggle("active", x === b));
        updateModalPreview();
      });
    });
    document.querySelectorAll(".quick-mins .q-min").forEach((b) => {
      b.addEventListener("click", () => {
        $("modalDeductedMin").value = b.dataset.min;
        updateModalPreview();
      });
    });
    $("modalDeductedMin")?.addEventListener("input", updateModalPreview);
    $("modalWorkedOverride")?.addEventListener("input", updateModalPreview);
    $("btnCloseModal")?.addEventListener("click", closeModal);
    $("btnModalCancel")?.addEventListener("click", closeModal);
    $("btnModalSave")?.addEventListener("click", saveModalEdit);
    $("btnModalReset")?.addEventListener("click", resetModalDay);
    $("modalBackdrop")?.addEventListener("click", (e) => { if (e.target === $("modalBackdrop")) closeModal(); });

    // Password login
    $("btnPasswordLogin")?.addEventListener("click", async () => {
      state.password = ($("adminPasswordInput")?.value || "").trim();
      if (!state.password) return;
      try {
        await loadTimesheet();
      } catch (_) {}
    });
  }

  async function bootstrap() {
    if (tg) { try { tg.ready(); tg.expand(); } catch (_) {} }
    try {
      const savedTheme = localStorage.getItem("tt_admin_theme");
      if (savedTheme === "dark") applyTheme("dark");
    } catch (_) {}

    const params = new URLSearchParams(window.location.search);
    const urlToken = params.get("token");
    if (urlToken) {
      state.token = urlToken;
      try { sessionStorage.setItem("tt_admin_token", urlToken); } catch (_) {}
    } else {
      try { state.token = sessionStorage.getItem("tt_admin_token") || ""; } catch (_) {}
    }

    initPeriodInputs();
    bindEvents();

    try {
      await loadTimesheet();
    } catch (_) {
      // Auth gate already shown
    }
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
