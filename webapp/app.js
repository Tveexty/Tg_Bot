(() => {
  "use strict";

  const I18N = {
    ru: {
      brandSub: "Учёт рабочего времени",
      demoBanner: "Демо-режим предпросмотра · откройте через Telegram для синхронизации",
      greetPrefix: "Привет,",
      roleAdmin: "Администратор",
      roleEmployee: "Сотрудник",
      navHome: "Главная",
      navCal: "Календарь",
      navProfile: "Профиль",

      onbTitle: "Добро пожаловать!",
      onbSubtitle: "Выберите язык и представьтесь, чтобы отмечать отпуска, дистанционку и выходы.",
      onbNameLabel: "Имя и Фамилия",
      onbNamePlaceholder: "Вадим Попеску",
      onbNameError: "Введите Имя и Фамилию через пробел (минимум 2 слова).",
      onbContinue: "Продолжить",
      onbVerifyLabel: "Проверьте введённое ФИО",
      onbVerifyHint: "Если допустили опечатку — нажмите «Изменить».",
      onbEdit: "Изменить",
      onbConfirm: "Подтвердить",

      todayKicker: "Статус на сегодня:",
      statusDefaultSub: "Полный рабочий день ({h} ч) засчитывается автоматически",
      statusDeductedSub: "Вычет личных выходов: −{ded} ч · из нормы {h} ч",
      statusRemoteSub: "Удалённая работа · полный рабочий день ({h} ч)",
      statusConcediuSub: "Отпуск · нерабочий день (0 ч)",
      statusMedicalSub: "Больничный лист · нерабочий день (0 ч)",
      statusDayOffSub: "Выходной день",
      statusAbsentSub: "Отсутствие",

      openExitKicker: "Вы сейчас вне офиса",
      openExitPersonal: "По личным делам",
      openExitBusiness: "По рабочим делам",
      openExitMeta: "С {hm} · прошло {dur}",
      btnReturnOffice: "✅ Вернулся в офис",

      lblActionsKicker: "Отметить отсутствие или режим",
      subConcediu: "Отпуск · 1 день / период",
      subMedical: "Больничный · 1 день / период",
      subRemote: "Удалёнка · 1 день / период",
      subExit: "По работе / личные дела",
      lblTodayExits: "Выходы из офиса сегодня",
      lblMyLeavesTitle: "Мои записи и отпуска",
      emptyLeaves: "Запланированных записей пока нет.",
      deleteBtn: "Удалить",

      kpiHours: "Часы",
      profLangTitle: "Язык интерфейса",
      profLangSub: "Мгновенно синхронизируется с Telegram-ботом",
      profNormTitle: "Правила учёта",
      profLblNorm: "Норма по умолчанию",
      profLblHours: "Рабочий график",
      profLblTz: "Часовой пояс",
      adminPromoTitle: "Веб-Админка табеля",
      adminPromoSub: "Ручное редактирование дней/часов и выгрузка 2 форматов Excel",
      btnOpenAdmin: "🌐 Открыть Веб-Админку",

      leaveSheetSub: "Выберите один день или период дат",
      scopeOne: "Один день",
      scopePeriod: "Период (С / По)",
      pickSinglePrompt: "Нажмите дату в календаре",
      pickStartPrompt: "Выберите дату начала («С»)",
      pickEndPrompt: "С {start} · теперь выберите дату окончания («По»)",
      pickedSingle: "Выбрано: {date} (1 день)",
      pickedRange: "{start} – {end} ({days} раб. дн.)",
      lblLeaveComment: "Комментарий (необязательно)",
      phLeaveComment: "Например: плановый отпуск, работа из дома...",
      btnSaveEntry: "Сохранить запись",

      exitSheetSub: "Выберите причину выхода из офиса",
      badgeExitBusiness: "8ч сохраняется",
      titleExitBusiness: "По рабочим делам",
      descExitBusiness: "Фиксируется в логах, часы не вычитаются",
      badgeExitPersonal: "Вычет часов",
      titleExitPersonal: "По личным делам",
      descExitPersonal: "Время отсутствия вычитается из дня",
      pmodeHours: "Указать часы",
      pmodeNow: "Выхожу сейчас",
      netPreview: "Итого за день: {net} ч",
      personalNowHint: "Зафиксируем время выхода сейчас. Когда вернётесь — нажмите «Вернулся в офис», и время вычтется автоматически.",
      lblExitComment: "Комментарий (необязательно)",
      phExitComment: "Встреча с клиентом, банк, поликлиника...",
      btnSubmitExit: "Зафиксировать выход",

      exitBusinessTag: "0ч вычет",
      exitPersonalTag: "вычет",

      unitH: "ч",
      unitMin: "мин",
      normDayFmt: "{h} ч / день",

      celebSaved: "Запись сохранена!",
      celebExit: "Выход зафиксирован!",
      celebReturn: "С возвращением!",
      celebReg: "Добро пожаловать!",
      toastLangUpdated: "Язык обновлён",
      toastDeleted: "Запись удалена",
      toastSelectDate: "Выберите дату в календаре",
      toastNetError: "Ошибка связи с сервером",

      months: ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"],
      monthsGen: ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"],
      weekdaysFull: ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"],
      weekdaysShort: ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
    },

    ro: {
      brandSub: "Evidența timpului de lucru",
      demoBanner: "Mod demo · deschideți din Telegram pentru sincronizare",
      greetPrefix: "Salut,",
      roleAdmin: "Administrator",
      roleEmployee: "Angajat",
      navHome: "Acasă",
      navCal: "Calendar",
      navProfile: "Profil",

      onbTitle: "Bine ați venit!",
      onbSubtitle: "Alegeți limba și introduceți numele pentru a marca concedii, distanță și ieșiri.",
      onbNameLabel: "Nume și Prenume",
      onbNamePlaceholder: "Vadim Popescu",
      onbNameError: "Introduceți Numele și Prenumele separate prin spațiu.",
      onbContinue: "Continuă",
      onbVerifyLabel: "Verificați numele introdus",
      onbVerifyHint: "Ați găsit o greșeală? Apăsați «Modifică».",
      onbEdit: "Modifică",
      onbConfirm: "Confirmă",

      todayKicker: "Statusul pentru azi:",
      statusDefaultSub: "Ziua completă ({h} h) se calculează automat",
      statusDeductedSub: "Deducere ieșiri personale: −{ded} h · din {h} h",
      statusRemoteSub: "Lucru la distanță · zi completă ({h} h)",
      statusConcediuSub: "Concediu · zi nelucrătoare (0 h)",
      statusMedicalSub: "Concediu medical · zi nelucrătoare (0 h)",
      statusDayOffSub: "Zi liberă (weekend)",
      statusAbsentSub: "Absență",

      openExitKicker: "Sunteți plecat din oficiu",
      openExitPersonal: "Motive personale",
      openExitBusiness: "În interes de serviciu",
      openExitMeta: "De la {hm} · au trecut {dur}",
      btnReturnOffice: "✅ Am revenit la oficiu",

      lblActionsKicker: "Marchează absență sau regim",
      subConcediu: "Concediu · 1 zi / perioadă",
      subMedical: "Medical · 1 zi / perioadă",
      subRemote: "De acasă · 1 zi / perioadă",
      subExit: "Serviciu / motive personale",
      lblTodayExits: "Ieșiri din oficiu azi",
      lblMyLeavesTitle: "Înregistrările mele",
      emptyLeaves: "Nu aveți înregistrări planificate.",
      deleteBtn: "Șterge",

      kpiHours: "Ore",
      profLangTitle: "Limba interfeței",
      profLangSub: "Se sincronizează instant cu botul Telegram",
      profNormTitle: "Reguli de evidență",
      profLblNorm: "Normă implicită",
      profLblHours: "Program",
      profLblTz: "Fus orar",
      adminPromoTitle: "Web Admin Pontaj",
      adminPromoSub: "Editare manuală zile/ore și descărcare 2 rapoarte Excel",
      btnOpenAdmin: "🌐 Deschide Web Admin",

      leaveSheetSub: "Alegeți o singură zi sau o perioadă",
      scopeOne: "O zi",
      scopePeriod: "Perioadă (De la / Până la)",
      pickSinglePrompt: "Selectați o dată din calendar",
      pickStartPrompt: "Selectați data de început («De la»)",
      pickEndPrompt: "De la {start} · alegeți data de sfârșit («Până la»)",
      pickedSingle: "Selectat: {date} (1 zi)",
      pickedRange: "{start} – {end} ({days} zile lucr.)",
      lblLeaveComment: "Comentariu (opțional)",
      phLeaveComment: "De ex.: concediu planificat...",
      btnSaveEntry: "Salvează",

      exitSheetSub: "Alegeți motivul ieșirii din oficiu",
      badgeExitBusiness: "8h se păstrează",
      titleExitBusiness: "În interes de serviciu",
      descExitBusiness: "Informativ în jurnal, orele nu se scad",
      badgeExitPersonal: "Se scad orele",
      titleExitPersonal: "Motive personale",
      descExitPersonal: "Orele lipsă se scad din ziua de lucru",
      pmodeHours: "Indică orele",
      pmodeNow: "Ies acum",
      netPreview: "Total azi: {net} h",
      personalNowHint: "Înregistrăm ora ieșirii acum. Când reveniți, apăsați «Am revenit la oficiu» și orele se vor calcula automat.",
      lblExitComment: "Comentariu (opțional)",
      phExitComment: "Client, bancă, medic...",
      btnSubmitExit: "Înregistrează ieșirea",

      exitBusinessTag: "0h deducere",
      exitPersonalTag: "deducere",

      unitH: "h",
      unitMin: "min",
      normDayFmt: "{h} h / zi",

      celebSaved: "Salvat!",
      celebExit: "Ieșire înregistrată!",
      celebReturn: "Bine ați revenit!",
      celebReg: "Bine ați venit!",
      toastLangUpdated: "Limba actualizată",
      toastDeleted: "Înregistrare ștearsă",
      toastSelectDate: "Selectați o dată din calendar",
      toastNetError: "Eroare de conexiune",

      months: ["Ianuarie", "Februarie", "Martie", "Aprilie", "Mai", "Iunie", "Iulie", "August", "Septembrie", "Octombrie", "Noiembrie", "Decembrie"],
      monthsGen: ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie"],
      weekdaysFull: ["Luni", "Marți", "Miercuri", "Joi", "Vineri", "Sâmbătă", "Duminică"],
      weekdaysShort: ["Lu", "Ma", "Mi", "Jo", "Vi", "Sâ", "Du"],
    },

    en: {
      brandSub: "Work Time Tracking",
      demoBanner: "Preview demo mode · open from Telegram bot to sync",
      greetPrefix: "Hi,",
      roleAdmin: "Administrator",
      roleEmployee: "Employee",
      navHome: "Home",
      navCal: "Calendar",
      navProfile: "Profile",

      onbTitle: "Welcome!",
      onbSubtitle: "Pick your language and enter your name to log leaves, remote days, and office exits.",
      onbNameLabel: "First and Last Name",
      onbNamePlaceholder: "John Smith",
      onbNameError: "Enter First and Last Name separated by a space.",
      onbContinue: "Continue",
      onbVerifyLabel: "Verify your full name",
      onbVerifyHint: "Found a typo? Tap «Edit».",
      onbEdit: "Edit",
      onbConfirm: "Confirm",

      todayKicker: "Status for today:",
      statusDefaultSub: "Full workday ({h} h) is credited automatically",
      statusDeductedSub: "Personal exit deduction: −{ded} h · of {h} h",
      statusRemoteSub: "Working remotely · full workday ({h} h)",
      statusConcediuSub: "Vacation · non-working day (0 h)",
      statusMedicalSub: "Sick leave · non-working day (0 h)",
      statusDayOffSub: "Weekend / Day off",
      statusAbsentSub: "Absent",

      openExitKicker: "Currently out of office",
      openExitPersonal: "Personal reasons",
      openExitBusiness: "Work business",
      openExitMeta: "Since {hm} · {dur} elapsed",
      btnReturnOffice: "✅ Returned to Office",

      lblActionsKicker: "Log leave, remote or exit",
      subConcediu: "Vacation · 1 day / period",
      subMedical: "Sick leave · 1 day / period",
      subRemote: "Remote · 1 day / period",
      subExit: "Business / personal exit",
      lblTodayExits: "Office exits today",
      lblMyLeavesTitle: "My leaves & remote entries",
      emptyLeaves: "No entries scheduled yet.",
      deleteBtn: "Remove",

      kpiHours: "Hours",
      profLangTitle: "Interface language",
      profLangSub: "Synced immediately with Telegram bot",
      profNormTitle: "Tracking rules",
      profLblNorm: "Default daily norm",
      profLblHours: "Work schedule",
      profLblTz: "Time zone",
      adminPromoTitle: "Web Admin Panel",
      adminPromoSub: "Manual day/hour overrides & 2 Excel report formats",
      btnOpenAdmin: "🌐 Open Web Admin",

      leaveSheetSub: "Select a single day or date range",
      scopeOne: "One Day",
      scopePeriod: "Period (From / To)",
      pickSinglePrompt: "Tap a date in the calendar",
      pickStartPrompt: "Pick start date («From»)",
      pickEndPrompt: "From {start} · now pick end date («To»)",
      pickedSingle: "Selected: {date} (1 day)",
      pickedRange: "{start} – {end} ({days} work days)",
      lblLeaveComment: "Comment (optional)",
      phLeaveComment: "e.g., annual vacation...",
      btnSaveEntry: "Save Entry",

      exitSheetSub: "Choose reason for stepping out",
      badgeExitBusiness: "8h kept",
      titleExitBusiness: "Work Business",
      descExitBusiness: "Logged for visibility, 0h deducted",
      badgeExitPersonal: "Hours deducted",
      titleExitPersonal: "Personal Reasons",
      descExitPersonal: "Absence time deducted from workday",
      pmodeHours: "Set Hours",
      pmodeNow: "Leaving Now",
      netPreview: "Net day total: {net} h",
      personalNowHint: "We'll record exit time now. Tap «Returned to Office» when back to auto-deduct.",
      lblExitComment: "Comment (optional)",
      phExitComment: "Client visit, bank, clinic...",
      btnSubmitExit: "Log Office Exit",

      exitBusinessTag: "0h ded.",
      exitPersonalTag: "deducted",

      unitH: "h",
      unitMin: "min",
      normDayFmt: "{h} h / day",

      celebSaved: "Entry saved!",
      celebExit: "Exit logged!",
      celebReturn: "Welcome back!",
      celebReg: "Welcome aboard!",
      toastLangUpdated: "Language updated",
      toastDeleted: "Entry removed",
      toastSelectDate: "Pick a date first",
      toastNetError: "Server connection error",

      months: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
      monthsGen: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
      weekdaysFull: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
      weekdaysShort: ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"],
    },
  };

  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  const INIT_DATA = tg && typeof tg.initData === "string" ? tg.initData : "";
  const IS_DEMO = !INIT_DATA;
  const $ = (id) => document.getElementById(id);

  const nowInit = new Date();
  const state = {
    lang: "ru",
    theme: "dark", // Warm espresso dark default (matches reference screenshot!)
    activeTab: "tabHome",
    openSheetId: null,
    data: null,
    fetchedAtMs: Date.now(),
    busy: false,
    pendingName: "",

    // Personal calendar month
    calYear: nowInit.getFullYear(),
    calMonth: nowInit.getMonth() + 1,

    // Leave/Remote sheet picker
    leaveType: "concediu",
    leaveScope: "one", // one | period
    pickerYear: nowInit.getFullYear(),
    pickerMonth: nowInit.getMonth() + 1,
    pickStart: null, // YYYY-MM-DD
    pickEnd: null,

    // Exit sheet
    exitReason: "business", // business | personal
    personalMode: "hours", // hours | now
    exitDurationMin: 60,
  };

  // Interactive demo store (used when opened outside Telegram)
  const demoStore = {
    full_name: "Вадим Попеску",
    is_admin: true,
    lang: "ru",
    timesheets: {}, // YYYY-MM-DD -> { status, deducted_minutes, note }
    leaves: [],
    exits: [],
    nextId: 1,
  };

  function tr(key, vars = {}) {
    const dict = I18N[state.lang] || I18N.ru;
    let s = dict[key];
    if (typeof s !== "string") s = I18N.ru[key] || key;
    for (const [k, v] of Object.entries(vars)) {
      s = s.replace(new RegExp(`\\{${k}\\}`, "g"), String(v));
    }
    return s;
  }

  function haptic(type, style = "light") {
    try {
      if (!tg || !tg.HapticFeedback) return;
      if (type === "impact") tg.HapticFeedback.impactOccurred(style);
      else if (type === "selection") tg.HapticFeedback.selectionChanged();
      else if (type === "notify") tg.HapticFeedback.notificationOccurred(style);
    } catch (_) {}
  }

  function isoDate(d) {
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }

  function dmy(iso) {
    if (!iso || iso.length < 10) return "—";
    return `${iso.slice(8, 10)}.${iso.slice(5, 7)}.${iso.slice(0, 4)}`;
  }

  function fmtHours(minutes) {
    const h = Math.round((Math.max(0, Number(minutes) || 0) / 60) * 100) / 100;
    return Number.isInteger(h) ? String(h) : String(h);
  }

  function fmtDur(minutes) {
    const m = Math.max(0, Math.floor(Number(minutes) || 0));
    const h = Math.floor(m / 60);
    const rem = m % 60;
    if (h > 0 && rem > 0) return `${h} ${tr("unitH")} ${rem} ${tr("unitMin")}`;
    if (h > 0) return `${h} ${tr("unitH")} 00 ${tr("unitMin")}`;
    return `${rem} ${tr("unitMin")}`;
  }

  function initials(name) {
    if (!name) return "TT";
    const parts = name.trim().split(/\s+/).filter(Boolean);
    return parts.length >= 2 ? (parts[0][0] + parts[1][0]).toUpperCase() : parts[0].slice(0, 1).toUpperCase();
  }

  function countWorkingDays(startIso, endIso) {
    const s = new Date(startIso + "T00:00:00");
    const e = new Date(endIso + "T00:00:00");
    if (e < s) return 0;
    let total = 0;
    let weekdays = 0;
    for (let d = new Date(s); d <= e; d.setDate(d.getDate() + 1)) {
      total++;
      const wd = d.getDay();
      if (wd !== 0 && wd !== 6) weekdays++;
    }
    if (total === 1) return 1;
    return weekdays > 0 ? weekdays : total;
  }

  let toastTimer = null;
  function showToast(msg, variant = "default") {
    const el = $("toast");
    if (!el) return;
    el.textContent = msg;
    el.className = "toast show" + (variant !== "default" ? ` ${variant}` : "");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2700);
  }

  let celebTimer = null;
  function triggerCelebration(text) {
    const overlay = $("celebrationOverlay");
    const textEl = $("celebrationText");
    const burst = $("burstLayer");
    if (!overlay || !textEl || !burst) return;
    clearTimeout(celebTimer);
    overlay.classList.remove("show", "hidden");
    textEl.textContent = text;
    void overlay.offsetWidth;
    burst.textContent = "";
    const colors = ["#f59e0b", "#fbbf24", "#10b981", "#38bdf8", "#fb7185"];
    for (let i = 0; i < 16; i++) {
      const dot = document.createElement("span");
      dot.className = "burst-dot";
      const ang = (Math.PI * 2 * i) / 16 + (Math.random() - 0.5) * 0.25;
      const dist = 68 + Math.random() * 82;
      dot.style.setProperty("--tx", `${(Math.cos(ang) * dist).toFixed(1)}px`);
      dot.style.setProperty("--ty", `${(Math.sin(ang) * dist).toFixed(1)}px`);
      dot.style.setProperty("--rot", `${Math.round((Math.random() - 0.5) * 300)}deg`);
      dot.style.setProperty("--color", colors[i % colors.length]);
      dot.style.setProperty("--delay", `${(Math.random() * 0.08).toFixed(2)}s`);
      burst.appendChild(dot);
    }
    overlay.classList.add("show");
    haptic("notify", "success");
    celebTimer = setTimeout(() => {
      overlay.classList.remove("show");
      setTimeout(() => {
        if (!overlay.classList.contains("show")) overlay.classList.add("hidden");
      }, 260);
    }, 1050);
  }

  // =========================================================================
  // Theme (Default dark warm espresso matching reference screenshot)
  // =========================================================================
  function applyTheme(theme, persist = false) {
    const resolved = theme === "light" ? "light" : "dark";
    state.theme = resolved;
    if (resolved === "dark") document.documentElement.setAttribute("data-theme", "dark");
    else document.documentElement.removeAttribute("data-theme");
    $("headerThemeIcon").textContent = resolved === "dark" ? "☀️" : "🌙";
    if (persist) {
      try { localStorage.setItem("tt_theme_v2", resolved); } catch (_) {}
    }
    if (tg) {
      try {
        if (typeof tg.setHeaderColor === "function") tg.setHeaderColor("#f59e0b");
        if (typeof tg.setBackgroundColor === "function") tg.setBackgroundColor(resolved === "dark" ? "#18130c" : "#f8f5ee");
      } catch (_) {}
    }
  }

  function initTheme() {
    let saved = null;
    try { saved = localStorage.getItem("tt_theme_v2"); } catch (_) {}
    if (saved === "light" || saved === "dark") applyTheme(saved, false);
    else applyTheme("dark", false);
  }

  // =========================================================================
  // Demo Engine (when opened in regular browser)
  // =========================================================================
  function buildDemoPayload(monthParam = null) {
    const now = new Date();
    const todayIso = isoDate(now);
    const y = monthParam ? Number(monthParam.slice(0, 4)) : state.calYear;
    const m = monthParam ? Number(monthParam.slice(5, 7)) : state.calMonth;
    const daysInMonth = new Date(y, m, 0).getDate();

    const resolve = (dIso) => {
      const dt = new Date(dIso + "T00:00:00");
      const isWknd = dt.getDay() === 0 || dt.getDay() === 6;
      const ov = demoStore.timesheets[dIso];
      const dayExits = demoStore.exits.filter((e) => e.work_date === dIso);
      const ded = dayExits
        .filter((e) => e.is_deductible && e.duration_minutes != null)
        .reduce((a, b) => a + b.duration_minutes, 0);
      const status = ov ? ov.status : isWknd ? "day_off" : "present";
      const base = status === "present" || status === "remote" ? 480 : 0;
      const worked = base > 0 ? Math.max(0, base - ded) : 0;
      return {
        date: dIso,
        status,
        status_label: { present: "Prezent", remote: "Distanță", concediu: "Concediu", medical: "Medical", absent: "Absent", day_off: "Liber" }[status],
        code: { present: "P", remote: "D", concediu: "C", medical: "M", absent: "A", day_off: "L" }[status],
        is_weekend: isWknd,
        is_default: !ov && ded === 0,
        is_manual_override: false,
        worked_minutes: worked,
        worked_hours: Math.round((worked / 60) * 100) / 100,
        worked_hours_str: fmtHours(worked),
        deducted_minutes: ded,
        deducted_hours: Math.round((ded / 60) * 100) / 100,
        note: ov?.note || "",
        exits: dayExits,
      };
    };

    const monthDays = [];
    let totW = 0, cP = 0, cR = 0, cC = 0, cM = 0;
    for (let d = 1; d <= daysInMonth; d++) {
      const dIso = `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
      const r = resolve(dIso);
      totW += r.worked_minutes;
      if (r.status === "present") cP++;
      else if (r.status === "remote") cR++;
      else if (r.status === "concediu") cC++;
      else if (r.status === "medical") cM++;
      monthDays.push(r);
    }

    const openExit = demoStore.exits.find((e) => e.is_open) || null;
    return {
      ok: true,
      registered: true,
      language: demoStore.lang,
      user: { id: 1, telegram_id: 1, full_name: demoStore.full_name, role: "admin", is_admin: demoStore.is_admin, language: demoStore.lang },
      schedule: {
        work_start: "09:00",
        work_end: "18:00",
        standard_work_hours: 8,
        standard_work_minutes: 480,
        timezone: "Europe/Chisinau",
        now_iso: now.toISOString(),
        now_hm: `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`,
        today_date: todayIso,
        today_dmy: dmy(todayIso),
        weekday: (now.getDay() + 6) % 7,
      },
      today: resolve(todayIso),
      open_exit: openExit,
      month: {
        ym: `${y}-${String(m).padStart(2, "0")}`,
        year: y,
        month: m,
        days: monthDays,
        summary: { worked_hours: Math.round((totW / 60) * 100) / 100, present_days: cP, remote_days: cR, concediu_days: cC, medical_days: cM },
      },
      leaves: demoStore.leaves,
      admin_link: "/admin",
    };
  }

  async function demoCall(endpoint, body = {}) {
    const now = new Date();
    const hm = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
    if (endpoint === "state") return buildDemoPayload(body.month || null);
    if (endpoint === "language") { demoStore.lang = body.language || "ru"; return buildDemoPayload(); }
    if (endpoint === "leave") {
      const s = new Date(body.start_date + "T00:00:00");
      const e = new Date(body.end_date + "T00:00:00");
      const single = body.start_date === body.end_date;
      for (let d = new Date(s); d <= e; d.setDate(d.getDate() + 1)) {
        const isWk = d.getDay() === 0 || d.getDay() === 6;
        if (single || !isWk) {
          demoStore.timesheets[isoDate(d)] = { status: body.event_type, note: body.comment || "" };
        }
      }
      const titles = { concediu: "🏖 Concediu", medical: "🏥 Concediu medical", remote: "🏠 Lucru la distanță" };
      demoStore.leaves.unshift({
        id: demoStore.nextId++,
        event_type: body.event_type,
        title: titles[body.event_type],
        start_date: body.start_date,
        end_date: body.end_date,
        start_dmy: dmy(body.start_date),
        end_dmy: dmy(body.end_date),
        comment: body.comment || "",
      });
      return buildDemoPayload();
    }
    if (endpoint === "leave/cancel") {
      const idx = demoStore.leaves.findIndex((l) => l.id === body.event_id);
      if (idx >= 0) {
        const [lv] = demoStore.leaves.splice(idx, 1);
        const s = new Date(lv.start_date + "T00:00:00");
        const e = new Date(lv.end_date + "T00:00:00");
        for (let d = new Date(s); d <= e; d.setDate(d.getDate() + 1)) {
          delete demoStore.timesheets[isoDate(d)];
        }
      }
      return buildDemoPayload();
    }
    if (endpoint === "exit") {
      const isBus = body.reason_type === "business";
      const isNow = !isBus && body.mode === "now";
      const dur = isBus ? 0 : isNow ? null : Number(body.duration_minutes) || 60;
      demoStore.exits.push({
        id: demoStore.nextId++,
        work_date: isoDate(now),
        reason_type: body.reason_type,
        is_deductible: !isBus,
        start_hm: hm,
        end_hm: isNow ? null : hm,
        duration_minutes: dur,
        elapsed_minutes: dur || 0,
        is_open: isNow,
        comment: body.comment || "",
      });
      return buildDemoPayload();
    }
    if (endpoint === "exit/return") {
      const open = demoStore.exits.find((e) => e.is_open);
      if (open) {
        open.is_open = false;
        open.end_hm = hm;
        open.duration_minutes = Math.max(15, open.elapsed_minutes || 30);
      }
      return buildDemoPayload();
    }
    if (endpoint === "exit/delete") {
      demoStore.exits = demoStore.exits.filter((e) => e.id !== body.exit_id);
      return buildDemoPayload();
    }
    return buildDemoPayload();
  }

  async function apiCall(endpoint, body = {}) {
    if (IS_DEMO) return await demoCall(endpoint, body);
    const res = await fetch(`/api/webapp/${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Telegram-Init-Data": INIT_DATA },
      body: JSON.stringify(body),
    });
    let data = null;
    try { data = await res.json(); } catch (_) { throw new Error(tr("toastNetError")); }
    if (!res.ok || !data || data.ok === false) {
      throw new Error((data && data.error) || tr("toastNetError"));
    }
    return data;
  }

  function ingestState(payload) {
    state.data = payload;
    state.fetchedAtMs = Date.now();
    if (payload.language && I18N[payload.language]) state.lang = payload.language;
    if (payload.month) {
      state.calYear = payload.month.year;
      state.calMonth = payload.month.month;
    }
    renderAll();
  }

  // =========================================================================
  // Rendering
  // =========================================================================
  function syncLangSwitchers() {
    const idx = { ro: 0, ru: 1, en: 2 }[state.lang] ?? 1;
    const thumb = $("headerLangThumb");
    if (thumb) thumb.style.transform = `translateX(${idx * 100}%)`;
    document.querySelectorAll("#headerLangSwitch .lang-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.lang === state.lang);
    });
    document.querySelectorAll(".lang-card").forEach((c) => {
      c.classList.toggle("active", c.dataset.lang === state.lang);
    });
    document.documentElement.lang = state.lang;
  }

  function formatHeroDatePill() {
    const todayIso = state.data?.schedule?.today_date || isoDate(new Date());
    const d = new Date(todayIso + "T12:00:00");
    const wdIdx = (d.getDay() + 6) % 7;
    const dict = I18N[state.lang] || I18N.ru;
    const wdName = dict.weekdaysFull[wdIdx];
    const dayNum = d.getDate();
    const monGen = dict.monthsGen[d.getMonth()];
    return state.lang === "en" ? `${wdName}, ${monGen} ${dayNum}` : `${wdName}, ${dayNum} ${monGen}`;
  }

  function applyStaticTranslations() {
    const set = (id, key, vars) => { const el = $(id); if (el) el.textContent = tr(key, vars); };
    set("heroBrandSub", "brandSub");
    set("demoBannerText", "demoBanner");
    set("greetingPrefix", "greetPrefix");
    set("navHomeLabel", "navHome");
    set("navCalLabel", "navCal");
    set("navProfileLabel", "navProfile");

    set("onbTitle", "onbTitle");
    set("onbSubtitle", "onbSubtitle");
    set("onbNameLabel", "onbNameLabel");
    if ($("onbFullNameInput")) $("onbFullNameInput").placeholder = tr("onbNamePlaceholder");
    set("onbContinueText", "onbContinue");
    set("onbVerifyLabel", "onbVerifyLabel");
    set("onbVerifyHint", "onbVerifyHint");
    set("onbEditText", "onbEdit");
    set("onbConfirmText", "onbConfirm");

    set("todayStatusKicker", "todayKicker");
    set("openExitKicker", "openExitKicker");
    set("btnReturnOfficeText", "btnReturnOffice");
    set("lblActionsKicker", "lblActionsKicker");
    set("subConcediu", "subConcediu");
    set("subMedical", "subMedical");
    set("subRemote", "subRemote");
    set("subExit", "subExit");
    set("lblTodayExits", "lblTodayExits");
    set("lblMyLeavesTitle", "lblMyLeavesTitle");

    set("kpiLblHours", "kpiHours");
    set("profLangTitle", "profLangTitle");
    set("profLangSub", "profLangSub");
    set("profNormTitle", "profNormTitle");
    set("profLblNorm", "profLblNorm");
    set("profLblHours", "profLblHours");
    set("profLblTz", "profLblTz");
    set("adminPromoTitle", "adminPromoTitle");
    set("adminPromoSub", "adminPromoSub");
    set("btnOpenAdminPanelText", "btnOpenAdmin");

    set("leaveSheetSub", "leaveSheetSub");
    set("btnScopeOne", "scopeOne");
    set("btnScopePeriod", "scopePeriod");
    set("lblLeaveComment", "lblLeaveComment");
    if ($("leaveCommentInput")) $("leaveCommentInput").placeholder = tr("phLeaveComment");
    set("btnSubmitLeaveText", "btnSaveEntry");

    set("exitSheetSub", "exitSheetSub");
    set("badgeExitBusiness", "badgeExitBusiness");
    set("titleExitBusiness", "titleExitBusiness");
    set("descExitBusiness", "descExitBusiness");
    set("badgeExitPersonal", "badgeExitPersonal");
    set("titleExitPersonal", "titleExitPersonal");
    set("descExitPersonal", "descExitPersonal");
    set("btnPmodeHours", "pmodeHours");
    set("btnPmodeNow", "pmodeNow");
    set("personalNowHint", "personalNowHint");
    set("lblExitComment", "lblExitComment");
    if ($("exitCommentInput")) $("exitCommentInput").placeholder = tr("phExitComment");
    set("btnSubmitExitText", "btnSubmitExit");

    $("heroDatePillText").textContent = formatHeroDatePill();
    syncLangSwitchers();
  }

  function renderHome() {
    const user = state.data.user;
    const today = state.data.today;
    const openExit = state.data.open_exit;
    const stdH = state.data.schedule.standard_work_hours || 8;

    $("userAvatar").textContent = initials(user.full_name);
    $("userDisplayName").textContent = user.full_name.split(" ")[0] || user.full_name;

    const card = $("todayStatusCard");
    card.dataset.status = today.status;

    const iconMap = { present: "✅", remote: "🏠", concediu: "🏖", medical: "🏥", absent: "⚠️", day_off: "📅" };
    $("todayStatusIcon").textContent = iconMap[today.status] || "✅";

    if (today.status === "present" || today.status === "remote") {
      $("todayStatusTitle").textContent = `${today.status_label} — ${today.worked_hours_str} ${tr("unitH")}`;
    } else {
      $("todayStatusTitle").textContent = today.status_label;
    }

    if (today.status === "present") {
      if (today.deducted_minutes > 0) {
        $("todayStatusSub").textContent = tr("statusDeductedSub", { ded: fmtHours(today.deducted_minutes), h: stdH });
      } else {
        $("todayStatusSub").textContent = tr("statusDefaultSub", { h: stdH });
      }
    } else if (today.status === "remote") {
      $("todayStatusSub").textContent = today.deducted_minutes > 0
        ? tr("statusDeductedSub", { ded: fmtHours(today.deducted_minutes), h: stdH })
        : tr("statusRemoteSub", { h: stdH });
    } else if (today.status === "concediu") {
      $("todayStatusSub").textContent = tr("statusConcediuSub");
    } else if (today.status === "medical") {
      $("todayStatusSub").textContent = tr("statusMedicalSub");
    } else if (today.status === "day_off") {
      $("todayStatusSub").textContent = tr("statusDayOffSub");
    } else {
      $("todayStatusSub").textContent = tr("statusAbsentSub");
    }

    // Open Exit Banner
    const openCard = $("openExitCard");
    if (openExit) {
      openCard.classList.remove("hidden");
      $("openExitIcon").textContent = openExit.reason_type === "business" ? "💼" : "👤";
      $("openExitTitle").textContent = openExit.comment || (openExit.reason_type === "business" ? tr("openExitBusiness") : tr("openExitPersonal"));
      const extraMin = Math.floor((Date.now() - state.fetchedAtMs) / 60000);
      $("openExitSub").textContent = tr("openExitMeta", { hm: openExit.start_hm, dur: fmtDur((openExit.elapsed_minutes || 0) + extraMin) });
    } else {
      openCard.classList.add("hidden");
    }

    // Today exits list
    const exitsCard = $("todayExitsCard");
    const exitsList = $("todayExitsList");
    exitsList.textContent = "";
    const exits = today.exits || [];
    exitsCard.classList.toggle("hidden", exits.length === 0);

    for (const ex of exits) {
      const row = document.createElement("div");
      row.className = "record-item";
      const left = document.createElement("div");
      left.className = "record-left";
      const em = document.createElement("span");
      em.className = "record-emoji";
      em.textContent = ex.reason_type === "business" ? "💼" : "👤";
      const info = document.createElement("div");
      const title = document.createElement("strong");
      title.className = "record-title";
      title.textContent = ex.reason_type === "business"
        ? `${tr("titleExitBusiness")} (${tr("exitBusinessTag")})`
        : `${tr("titleExitPersonal")} (−${fmtDur(ex.duration_minutes || ex.elapsed_minutes || 0)})`;
      const sub = document.createElement("span");
      sub.className = "record-sub";
      sub.textContent = `${ex.start_hm}${ex.end_hm ? " – " + ex.end_hm : ""}${ex.comment ? " · " + ex.comment : ""}`;
      info.appendChild(title);
      info.appendChild(sub);
      left.appendChild(em);
      left.appendChild(info);

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "record-del-btn";
      delBtn.textContent = tr("deleteBtn");
      delBtn.addEventListener("click", () => handleDeleteExit(ex.id));

      row.appendChild(left);
      row.appendChild(delBtn);
      exitsList.appendChild(row);
    }
  }

  function renderPersonalCalendar() {
    const month = state.data.month;
    if (!month) return;
    const dict = I18N[state.lang] || I18N.ru;
    $("calMonthTitle").textContent = `${dict.months[month.month - 1]} ${month.year}`;
    $("calMonthSummary").textContent = `${month.summary.worked_hours} ${tr("unitH")}`;

    $("kpiValHours").textContent = `${month.summary.worked_hours}${tr("unitH")}`;
    $("kpiValConcediu").textContent = String(month.summary.concediu_days);
    $("kpiValMedical").textContent = String(month.summary.medical_days);
    $("kpiValRemote").textContent = String(month.summary.remote_days);

    const wdRow = $("personalCalWeekdays");
    wdRow.textContent = "";
    for (const wd of dict.weekdaysShort) {
      const s = document.createElement("span");
      s.textContent = wd;
      wdRow.appendChild(s);
    }

    const grid = $("personalCalGrid");
    grid.textContent = "";
    const firstDt = new Date(month.year, month.month - 1, 1);
    const padStart = (firstDt.getDay() + 6) % 7;
    for (let i = 0; i < padStart; i++) {
      const empty = document.createElement("div");
      empty.className = "cal-cell empty";
      grid.appendChild(empty);
    }

    const todayIso = state.data.schedule.today_date;
    for (const d of month.days) {
      const cell = document.createElement("div");
      cell.className = `cal-cell ${d.status}` + (d.date === todayIso ? " today-ring" : "");
      const num = document.createElement("span");
      num.textContent = String(Number(d.date.slice(8, 10)));
      const sub = document.createElement("span");
      sub.className = "cal-cell-sub";
      sub.textContent = d.status === "present" || d.status === "remote" ? `${d.worked_hours}h` : d.code;
      cell.appendChild(num);
      cell.appendChild(sub);
      grid.appendChild(cell);
    }

    // My Leaves list
    const list = $("myLeavesList");
    list.textContent = "";
    const leaves = state.data.leaves || [];
    if (!leaves.length) {
      const empty = document.createElement("p");
      empty.className = "empty-note";
      empty.textContent = tr("emptyLeaves");
      list.appendChild(empty);
      return;
    }

    for (const lv of leaves) {
      const row = document.createElement("div");
      row.className = "record-item";
      const left = document.createElement("div");
      left.className = "record-left";
      const info = document.createElement("div");
      const title = document.createElement("strong");
      title.className = "record-title";
      title.textContent = lv.title;
      const sub = document.createElement("span");
      sub.className = "record-sub";
      const dLabel = lv.start_date === lv.end_date ? lv.start_dmy : `${lv.start_dmy} – ${lv.end_dmy}`;
      sub.textContent = dLabel + (lv.comment ? ` · ${lv.comment}` : "");
      info.appendChild(title);
      info.appendChild(sub);
      left.appendChild(info);

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "record-del-btn";
      delBtn.textContent = tr("deleteBtn");
      delBtn.addEventListener("click", () => handleCancelLeave(lv.id));

      row.appendChild(left);
      row.appendChild(delBtn);
      list.appendChild(row);
    }
  }

  function renderProfile() {
    const user = state.data.user;
    const sched = state.data.schedule;
    $("profAvatar").textContent = initials(user.full_name);
    $("profName").textContent = user.full_name;
    $("profRole").textContent = user.is_admin ? tr("roleAdmin") : tr("roleEmployee");
    $("profValNorm").textContent = tr("normDayFmt", { h: sched.standard_work_hours });
    $("profValHours").textContent = `${sched.work_start} – ${sched.work_end}`;
    $("profValTz").textContent = sched.timezone;

    const adminCard = $("adminPromoCard");
    adminCard.classList.toggle("hidden", !user.is_admin);
  }

  function renderAll() {
    applyStaticTranslations();
    $("demoBanner").classList.toggle("hidden", !IS_DEMO);
    $("loadingView").classList.add("hidden");

    if (!state.data?.registered) {
      $("onboardingView").classList.remove("hidden");
      $("mainView").classList.add("hidden");
      $("bottomNav").classList.add("hidden");
      const inp = $("onbFullNameInput");
      if (inp && !inp.value && state.data?.telegram_user?.full_name) {
        inp.value = state.data.telegram_user.full_name;
      }
      return;
    }

    $("onboardingView").classList.add("hidden");
    $("mainView").classList.remove("hidden");
    $("bottomNav").classList.remove("hidden");

    renderHome();
    renderPersonalCalendar();
    renderProfile();
    updateClock();
  }

  function updateClock() {
    const now = new Date();
    const el = $("liveClock");
    if (el) {
      el.textContent = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
    }
  }

  // =========================================================================
  // Bottom Sheets & Interactive Calendar Picker
  // =========================================================================
  function openSheet(id) {
    closeAllSheets(false);
    state.openSheetId = id;
    $("sheetBackdrop").classList.add("open");
    $(id).classList.add("open");
    document.body.style.overflow = "hidden";
    if (tg && tg.BackButton) { try { tg.BackButton.show(); } catch (_) {} }
    haptic("impact", "light");
  }

  function closeAllSheets(withHaptic = false) {
    state.openSheetId = null;
    $("sheetBackdrop").classList.remove("open");
    document.querySelectorAll(".bottom-sheet.open").forEach((s) => s.classList.remove("open"));
    document.body.style.overflow = "";
    if (tg && tg.BackButton) { try { tg.BackButton.hide(); } catch (_) {} }
    if (withHaptic) haptic("selection");
  }

  function openLeaveSheet(eventType) {
    state.leaveType = eventType;
    state.leaveScope = "one";
    const todayIso = state.data?.schedule?.today_date || isoDate(new Date());
    const d = new Date(todayIso + "T12:00:00");
    state.pickerYear = d.getFullYear();
    state.pickerMonth = d.getMonth() + 1;
    state.pickStart = todayIso;
    state.pickEnd = todayIso;
    if ($("leaveCommentInput")) $("leaveCommentInput").value = "";

    const titles = { concediu: "🏖 Concediu", medical: "🏥 Concediu medical", remote: "🏠 Lucru la distanță" };
    $("leaveSheetTitle").textContent = titles[eventType] || "Concediu";
    $("leaveSheet").dataset.accent = eventType;
    updateLeaveScopeUI();
    renderSheetCalendar();
    openSheet("leaveSheet");
  }

  function updateLeaveScopeUI() {
    const toggle = $("leaveScopeToggle");
    toggle.dataset.pos = state.leaveScope === "period" ? "1" : "0";
    $("btnScopeOne").classList.toggle("active", state.leaveScope === "one");
    $("btnScopePeriod").classList.toggle("active", state.leaveScope === "period");
    updatePickerSummary();
  }

  function updatePickerSummary() {
    const txt = $("leavePickerSummaryText");
    if (state.leaveScope === "one") {
      txt.textContent = state.pickStart ? tr("pickedSingle", { date: dmy(state.pickStart) }) : tr("pickSinglePrompt");
    } else if (!state.pickStart) {
      txt.textContent = tr("pickStartPrompt");
    } else if (!state.pickEnd) {
      txt.textContent = tr("pickEndPrompt", { start: dmy(state.pickStart) });
    } else {
      const cnt = countWorkingDays(state.pickStart, state.pickEnd);
      txt.textContent = tr("pickedRange", { start: dmy(state.pickStart), end: dmy(state.pickEnd), days: cnt });
    }
  }

  function renderSheetCalendar() {
    const dict = I18N[state.lang] || I18N.ru;
    $("sheetCalMonthLabel").textContent = `${dict.months[state.pickerMonth - 1]} ${state.pickerYear}`;

    const wdRow = $("sheetCalWeekdays");
    wdRow.textContent = "";
    for (const wd of dict.weekdaysShort) {
      const s = document.createElement("span");
      s.textContent = wd;
      wdRow.appendChild(s);
    }

    const grid = $("sheetCalGrid");
    grid.textContent = "";
    const first = new Date(state.pickerYear, state.pickerMonth - 1, 1);
    const pad = (first.getDay() + 6) % 7;
    const daysInMonth = new Date(state.pickerYear, state.pickerMonth, 0).getDate();
    const todayIso = state.data?.schedule?.today_date || isoDate(new Date());

    for (let i = 0; i < pad; i++) {
      grid.appendChild(document.createElement("div"));
    }

    for (let day = 1; day <= daysInMonth; day++) {
      const dIso = `${state.pickerYear}-${String(state.pickerMonth).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
      const dt = new Date(state.pickerYear, state.pickerMonth - 1, day);
      const isWknd = dt.getDay() === 0 || dt.getDay() === 6;

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "picker-day";
      btn.textContent = String(day);
      btn.dataset.date = dIso;
      if (isWknd) btn.classList.add("weekend");
      if (dIso === todayIso) btn.classList.add("today");

      if (state.pickStart && state.pickEnd) {
        if (dIso === state.pickStart || dIso === state.pickEnd) btn.classList.add("selected");
        else if (dIso > state.pickStart && dIso < state.pickEnd) btn.classList.add("in-range");
      } else if (state.pickStart && dIso === state.pickStart) {
        btn.classList.add("selected");
      }

      btn.addEventListener("click", () => {
        haptic("selection");
        if (state.leaveScope === "one") {
          state.pickStart = dIso;
          state.pickEnd = dIso;
        } else {
          if (!state.pickStart || (state.pickStart && state.pickEnd)) {
            state.pickStart = dIso;
            state.pickEnd = null;
          } else if (dIso < state.pickStart) {
            state.pickStart = dIso;
            state.pickEnd = null;
          } else {
            state.pickEnd = dIso;
          }
        }
        renderSheetCalendar();
        updatePickerSummary();
      });
      grid.appendChild(btn);
    }
    updatePickerSummary();
  }

  // Exit Sheet UI
  function updateExitSheetUI() {
    $("optExitBusiness").classList.toggle("active", state.exitReason === "business");
    $("optExitPersonal").classList.toggle("active", state.exitReason === "personal");
    $("personalExitOptions").classList.toggle("hidden", state.exitReason !== "personal");

    const pmToggle = $("personalModeToggle");
    pmToggle.dataset.pos = state.personalMode === "now" ? "1" : "0";
    $("btnPmodeHours").classList.toggle("active", state.personalMode === "hours");
    $("btnPmodeNow").classList.toggle("active", state.personalMode === "now");
    $("personalSliderBlock").classList.toggle("hidden", state.personalMode !== "hours");
    $("personalNowHint").classList.toggle("hidden", state.personalMode !== "now");

    const slider = $("exitDurationSlider");
    slider.value = String(state.exitDurationMin);
    const pct = ((state.exitDurationMin - 15) / (360 - 15)) * 100;
    slider.style.setProperty("--pct", `${Math.max(0, Math.min(100, pct))}%`);
    $("exitSliderVal").textContent = fmtDur(state.exitDurationMin);

    const stdMin = state.data?.schedule?.standard_work_minutes || 480;
    const alreadyDed = state.data?.today?.deducted_minutes || 0;
    const netMin = Math.max(0, stdMin - alreadyDed - state.exitDurationMin);
    $("exitNetPreview").textContent = tr("netPreview", { net: fmtHours(netMin) });

    document.querySelectorAll("#exitPresetRow .preset-btn").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.min) === state.exitDurationMin);
    });
  }

  // =========================================================================
  // Actions
  // =========================================================================
  async function runBusy(btn, fn) {
    if (state.busy) return;
    state.busy = true;
    if (btn) btn.classList.add("loading");
    try { await fn(); }
    catch (err) {
      haptic("notify", "error");
      showToast((err && err.message) || tr("toastNetError"), "error");
    } finally {
      state.busy = false;
      if (btn) btn.classList.remove("loading");
    }
  }

  async function handleLanguageChange(newLang) {
    if (!I18N[newLang] || newLang === state.lang) return;
    state.lang = newLang;
    haptic("selection");
    applyStaticTranslations();
    if (state.data?.registered) {
      renderHome();
      renderPersonalCalendar();
      renderProfile();
    }
    try {
      const updated = await apiCall("language", { language: newLang });
      ingestState(updated);
      showToast(tr("toastLangUpdated"), "success");
    } catch (err) {
      showToast(err.message || tr("toastNetError"), "error");
    }
  }

  async function handleSubmitLeave() {
    if (!state.pickStart) {
      showToast(tr("toastSelectDate"), "error");
      return;
    }
    const endDate = state.leaveScope === "one" ? state.pickStart : (state.pickEnd || state.pickStart);
    const comment = ($("leaveCommentInput")?.value || "").trim();

    await runBusy($("btnSubmitLeave"), async () => {
      const res = await apiCall("leave", {
        event_type: state.leaveType,
        start_date: state.pickStart,
        end_date: endDate,
        comment,
      });
      closeAllSheets(false);
      ingestState(res);
      triggerCelebration(tr("celebSaved"));
    });
  }

  async function handleCancelLeave(eventId) {
    await runBusy(null, async () => {
      const res = await apiCall("leave/cancel", { event_id: eventId });
      ingestState(res);
      showToast(tr("toastDeleted"), "success");
    });
  }

  async function handleSubmitExit() {
    const comment = ($("exitCommentInput")?.value || "").trim();
    await runBusy($("btnSubmitExit"), async () => {
      const payload = {
        reason_type: state.exitReason,
        mode: state.exitReason === "business" ? "log" : state.personalMode,
        duration_minutes: state.exitDurationMin,
        comment,
      };
      const res = await apiCall("exit", payload);
      if ($("exitCommentInput")) $("exitCommentInput").value = "";
      closeAllSheets(false);
      ingestState(res);
      triggerCelebration(tr("celebExit"));
    });
  }

  async function handleReturnOffice() {
    await runBusy($("btnReturnOffice"), async () => {
      const res = await apiCall("exit/return");
      ingestState(res);
      triggerCelebration(tr("celebReturn"));
    });
  }

  async function handleDeleteExit(exitId) {
    await runBusy(null, async () => {
      const res = await apiCall("exit/delete", { exit_id: exitId });
      ingestState(res);
      showToast(tr("toastDeleted"), "success");
    });
  }

  async function loadMonth(year, month) {
    const ym = `${year}-${String(month).padStart(2, "0")}`;
    state.calYear = year;
    state.calMonth = month;
    try {
      const res = await apiCall("state", { month: ym });
      ingestState(res);
    } catch (err) {
      showToast(err.message || tr("toastNetError"), "error");
    }
  }

  // Onboarding
  function isValidName(val) {
    const c = val.trim().replace(/\s+/g, " ");
    if (c.length < 3 || c.length > 100 || c.startsWith("/")) return false;
    const parts = c.split(" ");
    return parts.length >= 2 && parts.filter((p) => /\p{L}/u.test(p)).length >= 2;
  }

  function bindEvents() {
    document.querySelectorAll("#headerLangSwitch .lang-btn, #onbLangGrid .lang-card, #profLangGrid .lang-card").forEach((el) => {
      el.addEventListener("click", () => handleLanguageChange(el.dataset.lang));
    });

    $("btnHeaderTheme")?.addEventListener("click", () => {
      haptic("selection");
      applyTheme(state.theme === "dark" ? "light" : "dark", true);
    });

    // Bottom nav
    document.querySelectorAll("#bottomNav .nav-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tab = btn.dataset.tab;
        const idx = Number(btn.dataset.index) || 0;
        state.activeTab = tab;
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === tab));
        document.querySelectorAll("#bottomNav .nav-item").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
        $("bottomNavIndicator").style.transform = `translateX(${idx * 100}%)`;
        haptic("selection");
      });
    });

    // 4 main employee buttons
    $("btnOpenConcediu")?.addEventListener("click", () => openLeaveSheet("concediu"));
    $("btnOpenMedical")?.addEventListener("click", () => openLeaveSheet("medical"));
    $("btnOpenRemote")?.addEventListener("click", () => openLeaveSheet("remote"));
    $("btnOpenExit")?.addEventListener("click", () => {
      state.exitReason = "business";
      state.personalMode = "hours";
      state.exitDurationMin = 60;
      updateExitSheetUI();
      openSheet("exitSheet");
    });
    $("btnReturnOffice")?.addEventListener("click", handleReturnOffice);

    // Leave sheet controls
    $("btnScopeOne")?.addEventListener("click", () => {
      state.leaveScope = "one";
      if (state.pickStart) state.pickEnd = state.pickStart;
      haptic("selection");
      updateLeaveScopeUI();
      renderSheetCalendar();
    });
    $("btnScopePeriod")?.addEventListener("click", () => {
      state.leaveScope = "period";
      state.pickStart = null;
      state.pickEnd = null;
      haptic("selection");
      updateLeaveScopeUI();
      renderSheetCalendar();
    });
    $("btnSheetCalPrev")?.addEventListener("click", () => {
      if (state.pickerMonth === 1) { state.pickerYear--; state.pickerMonth = 12; }
      else state.pickerMonth--;
      haptic("selection");
      renderSheetCalendar();
    });
    $("btnSheetCalNext")?.addEventListener("click", () => {
      if (state.pickerMonth === 12) { state.pickerYear++; state.pickerMonth = 1; }
      else state.pickerMonth++;
      haptic("selection");
      renderSheetCalendar();
    });
    $("btnSubmitLeave")?.addEventListener("click", handleSubmitLeave);

    // Exit sheet controls
    $("optExitBusiness")?.addEventListener("click", () => {
      state.exitReason = "business";
      haptic("selection");
      updateExitSheetUI();
    });
    $("optExitPersonal")?.addEventListener("click", () => {
      state.exitReason = "personal";
      haptic("selection");
      updateExitSheetUI();
    });
    $("btnPmodeHours")?.addEventListener("click", () => {
      state.personalMode = "hours";
      haptic("selection");
      updateExitSheetUI();
    });
    $("btnPmodeNow")?.addEventListener("click", () => {
      state.personalMode = "now";
      haptic("selection");
      updateExitSheetUI();
    });
    $("exitDurationSlider")?.addEventListener("input", (e) => {
      const next = Number(e.target.value) || 60;
      if (next !== state.exitDurationMin) {
        state.exitDurationMin = next;
        haptic("selection");
        updateExitSheetUI();
      }
    });
    document.querySelectorAll("#exitPresetRow .preset-btn").forEach((b) => {
      b.addEventListener("click", () => {
        state.exitDurationMin = Number(b.dataset.min) || 60;
        haptic("selection");
        updateExitSheetUI();
      });
    });
    $("btnSubmitExit")?.addEventListener("click", handleSubmitExit);

    // Personal calendar month nav
    $("btnPrevMonth")?.addEventListener("click", () => {
      const y = state.calMonth === 1 ? state.calYear - 1 : state.calYear;
      const m = state.calMonth === 1 ? 12 : state.calMonth - 1;
      loadMonth(y, m);
    });
    $("btnNextMonth")?.addEventListener("click", () => {
      const y = state.calMonth === 12 ? state.calYear + 1 : state.calYear;
      const m = state.calMonth === 12 ? 1 : state.calMonth + 1;
      loadMonth(y, m);
    });

    // Open Web Admin Panel
    $("btnOpenAdminPanel")?.addEventListener("click", () => {
      const url = state.data?.admin_link || "/admin";
      if (tg && typeof tg.openLink === "function" && url.startsWith("https://")) {
        tg.openLink(url);
      } else {
        window.location.href = url;
      }
    });

    // Onboarding
    $("onbContinueBtn")?.addEventListener("click", () => {
      const raw = ($("onbFullNameInput")?.value || "").trim().replace(/\s+/g, " ");
      const err = $("onbNameError");
      if (!isValidName(raw)) {
        err.textContent = tr("onbNameError");
        err.classList.remove("hidden");
        return;
      }
      err.classList.add("hidden");
      state.pendingName = raw;
      $("onbVerifyValue").textContent = raw;
      $("onbInputStep").classList.add("hidden");
      $("onbConfirmStep").classList.remove("hidden");
    });
    $("onbEditBtn")?.addEventListener("click", () => {
      $("onbConfirmStep").classList.add("hidden");
      $("onbInputStep").classList.remove("hidden");
      $("onbFullNameInput")?.focus();
    });
    $("onbConfirmBtn")?.addEventListener("click", () => {
      runBusy($("onbConfirmBtn"), async () => {
        const res = await apiCall("register", { full_name: state.pendingName, language: state.lang });
        ingestState(res);
        triggerCelebration(tr("celebReg"));
      });
    });

    // Sheet close
    $("sheetBackdrop")?.addEventListener("click", () => closeAllSheets(true));
    document.querySelectorAll("[data-close-sheet]").forEach((b) => b.addEventListener("click", () => closeAllSheets(true)));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && state.openSheetId) closeAllSheets(false); });
    if (tg && tg.BackButton && typeof tg.BackButton.onClick === "function") {
      tg.BackButton.onClick(() => { if (state.openSheetId) closeAllSheets(true); });
    }
  }

  async function bootstrap() {
    if (tg) { try { tg.ready(); tg.expand(); } catch (_) {} }
    initTheme();
    bindEvents();
    applyStaticTranslations();
    try {
      const initial = await apiCall("state");
      ingestState(initial);
    } catch (err) {
      $("loadingView").classList.add("hidden");
      showToast((err && err.message) || tr("toastNetError"), "error");
    }
    setInterval(updateClock, 15000);
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
