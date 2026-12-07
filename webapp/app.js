(() => {
  "use strict";

  const RING_CIRCUMFERENCE = 2 * Math.PI * 76; // 477.522

  // =========================================================================
  // Localization Dictionary (RU / EN / RO)
  // =========================================================================
  const I18N = {
    ru: {
      demoBanner: "Демо-режим предпросмотра · откройте в Telegram для синхронизации",
      greetMorning: "Доброе утро",
      greetDay: "Добрый день",
      greetEvening: "Добрый вечер",
      roleAdmin: "Администратор",
      roleEmployee: "Сотрудник",
      navHome: "Смена",
      navStatus: "Статус",
      navProfile: "Профиль",

      onbTitle: "Добро пожаловать!",
      onbSubtitle: "Выберите язык и представьтесь, чтобы начать отмечать рабочее время.",
      onbNameLabel: "Имя и Фамилия",
      onbNamePlaceholder: "Максим Кистол",
      onbNameError: "Введите Имя и Фамилию через пробел (минимум 2 слова).",
      onbContinue: "Продолжить",
      onbVerifyLabel: "Проверьте введённое ФИО",
      onbVerifyHint: "Если нашли опечатку — нажмите «Изменить».",
      onbEdit: "Изменить",
      onbConfirm: "Подтвердить",

      statusIdle: "День не начат",
      statusOffice: "В офисе",
      statusRemote: "На дистанционке",
      statusLunch: "На обеде",
      statusAbsent: "В отлучке",
      statusLate: "Опаздываю",
      statusFinished: "День завершён",

      timerToday: "Сегодня",
      timerWorked: "Отработано",
      timerLunch: "Обед",
      timerAbsent: "Отсутствие",
      timerLate: "Опоздание",
      timerDone: "Итог смены",
      scheduleFmt: "График {start} – {end}",

      lblArrival: "Приход",
      lblAbsence: "Отлучки",
      lblLunch: "Обед",

      absKickerLate: "Предупреждение об опоздании",
      absKickerLunch: "Обеденный перерыв",
      absKickerOut: "Активная отлучка",
      absMetaSince: "С {hm} · прошло {dur}",
      absMetaExpected: "С {hm} · прошло {dur} (план {exp})",
      btnReturnWork: "Вернуться к работе",
      btnArrivedOffice: "Я прибыл в офис",

      modeTitle: "Формат работы",
      modeCaptionIdle: "Начните смену в офисе или на дистанционке",
      modeCaptionActive: "Переключайтесь между офисом и дистанционкой в 1 тап",
      modeCaptionAbsent: "Вернитесь в офис или перейдите на дистанционку в 1 тап",
      modeOffice: "В офисе",
      modeRemote: "Дистанционка",

      actionsHeading: "Действия",
      tileStartOfficeTitle: "Начать работу в офисе",
      tileStartOfficeDesc: "Зафиксировать приход и запустить смену",
      tileArrivedOfficeTitle: "Я прибыл в офис",
      tileArrivedOfficeDesc: "Закрыть опоздание и начать смену",
      tileResumeOfficeTitle: "Возобновить в офисе",
      tileResumeOfficeDesc: "Продолжить сегодняшний рабочий день",
      tileLateTitle: "Предупредить об опоздании",
      tileLateDesc: "Указать время ползунком и причину",
      tileLateUpdateTitle: "Изменить время опоздания",
      tileLateUpdateDesc: "Обновить минуты задержки или причину",
      tileLeaveTitle: "Выйти / Отлучиться / Обед",
      tileLeaveDesc: "Личные дела, обед, врач, выезд по работе",
      tileFinishTitle: "Завершить рабочий день",
      tileFinishDesc: "Закрыть смену и сохранить итоги дня",

      statusPageTitle: "Мой статус",
      stLblMode: "Режим дня",
      stLblOffice: "В офисе",
      stLblArrival: "Приход",
      stLblDeparture: "Уход",
      stLblLunch: "Обеденный перерыв",
      stLunchBadge: "{used} / {free} мин",
      stLunchNoteOk: "Бесплатный лимит — {free} мин",
      stLunchNoteOver: "Превышение лимита на {excess} мин",
      stTotalAbsence: "Отсутствие: {dur}",
      stLblTimeline: "Хронология за сегодня",
      timelineEmpty: "Сегодня событий ещё нет. Начните рабочий день на вкладке «Смена».",
      timelineLive: "сейчас",

      profPageTitle: "Профиль",
      profLangTitle: "Язык интерфейса",
      profLangSub: "Мгновенно меняется и в приложении, и в Telegram-боте",
      profScheduleTitle: "Рабочий график",
      profLblHours: "Часы работы",
      profLblTz: "Часовой пояс",
      profLblLunchLimit: "Бесплатный обед",
      profThemeTitle: "Оформление",
      profThemeSub: "Подстраивается под Telegram или вручную",
      themeDark: "Тёмная",
      themeLight: "Светлая",

      lateSheetTitle: "Предупредить об опоздании",
      lateSheetSub: "Выберите ползунком на сколько задерживаетесь и причину",
      lateUnitMin: "мин",
      lateEta: "Ожидаемое прибытие ~{hm}",
      lateReasonLabel: "Причина опоздания",
      lateCustomPlaceholder: "Опишите причину опоздания...",
      btnSubmitLate: "Отправить предупреждение",

      leaveSheetTitle: "Выйти / Отлучиться",
      leaveSheetSub: "Выберите причину и примерное время отсутствия",
      leaveDurLabel: "Ориентировочно на сколько",
      leaveNoTimer: "Без таймера",
      leaveCommentLabel: "Комментарий (необязательно)",
      leaveCommentPlaceholder: "Например: поликлиника, банк, встреча...",
      btnSubmitLeave: "Отметить выход",
      btnSubmitLunch: "Начать обед",

      finishSheetTitle: "Завершить рабочий день?",
      finishSheetSub: "Проверьте итоги смены перед закрытием",
      finLblArrival: "Приход",
      finLblWorked: "В офисе / всего",
      finLblAbsence: "Отсутствие",
      finOpenAbsWarn: "Активная отлучка будет закрыта автоматически при завершении дня.",
      finCancel: "Отмена",
      finConfirm: "Завершить смену",

      unitMin: "мин",
      unitHour: "ч",
      freeTag: "беспл.",

      celebRegistered: "Добро пожаловать!",
      celebOfficeStart: "Смена в офисе начата!",
      celebOfficeSwitch: "Переключено: В офисе",
      celebOfficeResume: "Смена возобновлена!",
      celebRemoteStart: "Дистанционка запущена!",
      celebRemoteSwitch: "Переключено: Дистанционка",
      celebLate: "Опоздание зафиксировано",
      celebLunch: "Приятного аппетита!",
      celebLeave: "Отлучка отмечена",
      celebReturn: "С возвращением!",
      celebFinish: "Рабочий день завершён!",

      toastAlreadyOffice: "Вы уже отмечены в офисе",
      toastAlreadyRemote: "Вы уже на дистанционной работе",
      toastReturnFirst: "Сначала нажмите «Вернуться к работе»",
      toastLangUpdated: "Язык обновлён",
      toastRefreshed: "Статус обновлён",
      toastNeedCustomReason: "Напишите причину",
      toastNetError: "Не удалось связаться с сервером",

      lateReasons: [
        { id: "traffic", icon: "🚗", label: "Пробки / транспорт" },
        { id: "personal", icon: "👤", label: "По личным причинам" },
        { id: "doctor", icon: "🏥", label: "Врач / клиника" },
        { id: "family", icon: "🏡", label: "Семейные дела" },
        { id: "weather", icon: "🌧", label: "Погода / задержка" },
        { id: "custom", icon: "✏️", label: "Другая причина" },
      ],
      leaveReasons: [
        { id: "lunch", icon: "🍽", type: "lunch", isLunch: true, defaultMin: 30, badge: "30m free", title: "Обед", sub: "Не в счёт отлучек" },
        { id: "short_15", icon: "☕", type: "short_break", isLunch: false, defaultMin: 15, badge: "15m", title: "Короткий перерыв", sub: "Кофе, проветриться" },
        { id: "personal", icon: "👤", type: "personal", isLunch: false, defaultMin: 60, badge: "60m", title: "Личные причины", sub: "По личным делам" },
        { id: "doctor", icon: "🏥", type: "personal", isLunch: false, defaultMin: 60, badge: "60m", title: "Врач / аптека", sub: "Приём или анализы" },
        { id: "bank", icon: "🏦", type: "personal", isLunch: false, defaultMin: 45, badge: "45m", title: "Банк / документы", sub: "Срочные бумаги" },
        { id: "work_trip", icon: "🚗", type: "work_trip", isLunch: false, defaultMin: 90, badge: "90m", title: "Выезд по работе", sub: "Встреча или объект" },
        { id: "family", icon: "🏡", type: "personal", isLunch: false, defaultMin: 60, badge: "60m", title: "Семейные дела", sub: "Дети / близкие" },
        { id: "other", icon: "✏️", type: "personal", isLunch: false, defaultMin: 30, badge: "30m", title: "Другая причина", sub: "Указать в комментарии" },
      ],
    },

    en: {
      demoBanner: "Preview demo mode · open from Telegram bot to sync",
      greetMorning: "Good morning",
      greetDay: "Good afternoon",
      greetEvening: "Good evening",
      roleAdmin: "Administrator",
      roleEmployee: "Employee",
      navHome: "Shift",
      navStatus: "Status",
      navProfile: "Profile",

      onbTitle: "Welcome!",
      onbSubtitle: "Choose your language and enter your name to start tracking work hours.",
      onbNameLabel: "First and Last Name",
      onbNamePlaceholder: "John Smith",
      onbNameError: "Please enter your First and Last Name separated by a space.",
      onbContinue: "Continue",
      onbVerifyLabel: "Verify your full name",
      onbVerifyHint: "Found a typo? Tap «Edit» to fix it.",
      onbEdit: "Edit",
      onbConfirm: "Confirm",

      statusIdle: "Not started",
      statusOffice: "In office",
      statusRemote: "Working remotely",
      statusLunch: "On lunch break",
      statusAbsent: "Stepped out",
      statusLate: "Running late",
      statusFinished: "Shift finished",

      timerToday: "Today",
      timerWorked: "Worked",
      timerLunch: "Lunch",
      timerAbsent: "Away",
      timerLate: "Late",
      timerDone: "Shift total",
      scheduleFmt: "Schedule {start} – {end}",

      lblArrival: "Arrival",
      lblAbsence: "Away",
      lblLunch: "Lunch",

      absKickerLate: "Late arrival notice",
      absKickerLunch: "Lunch break",
      absKickerOut: "Active absence",
      absMetaSince: "Since {hm} · {dur} elapsed",
      absMetaExpected: "Since {hm} · {dur} elapsed (est. {exp})",
      btnReturnWork: "Return to work",
      btnArrivedOffice: "I arrived at the office",

      modeTitle: "Work mode",
      modeCaptionIdle: "Start your shift in the office or remotely",
      modeCaptionActive: "Switch between office and remote in 1 tap",
      modeCaptionAbsent: "Return to office or switch to remote in 1 tap",
      modeOffice: "In office",
      modeRemote: "Remote",

      actionsHeading: "Actions",
      tileStartOfficeTitle: "Start workday in office",
      tileStartOfficeDesc: "Log arrival and start your shift timer",
      tileArrivedOfficeTitle: "I arrived at the office",
      tileArrivedOfficeDesc: "Close late interval and begin shift",
      tileResumeOfficeTitle: "Resume in office",
      tileResumeOfficeDesc: "Continue today's workday",
      tileLateTitle: "Notify late arrival",
      tileLateDesc: "Set delay with slider and pick a reason",
      tileLateUpdateTitle: "Update late notice",
      tileLateUpdateDesc: "Adjust delay minutes or reason",
      tileLeaveTitle: "Step out / Break / Lunch",
      tileLeaveDesc: "Personal errand, lunch, doctor, work trip",
      tileFinishTitle: "Finish workday",
      tileFinishDesc: "Close shift and save today's totals",

      statusPageTitle: "My Status",
      stLblMode: "Day mode",
      stLblOffice: "In office",
      stLblArrival: "Arrival",
      stLblDeparture: "Departure",
      stLblLunch: "Lunch break",
      stLunchBadge: "{used} / {free} min",
      stLunchNoteOk: "Free allowance — {free} min",
      stLunchNoteOver: "Exceeded free limit by {excess} min",
      stTotalAbsence: "Total away: {dur}",
      stLblTimeline: "Today's timeline",
      timelineEmpty: "No events logged today yet. Start your workday on the Shift tab.",
      timelineLive: "live",

      profPageTitle: "Profile",
      profLangTitle: "Interface language",
      profLangSub: "Updates immediately in both the Mini App and Telegram bot",
      profScheduleTitle: "Work schedule",
      profLblHours: "Working hours",
      profLblTz: "Time zone",
      profLblLunchLimit: "Free lunch",
      profThemeTitle: "Appearance",
      profThemeSub: "Follows Telegram theme or manual override",
      themeDark: "Dark",
      themeLight: "Light",

      lateSheetTitle: "Notify late arrival",
      lateSheetSub: "Slide to set your expected delay and pick a reason",
      lateUnitMin: "min",
      lateEta: "Estimated arrival ~{hm}",
      lateReasonLabel: "Reason for delay",
      lateCustomPlaceholder: "Describe the reason...",
      btnSubmitLate: "Send late notice",

      leaveSheetTitle: "Step out / Break",
      leaveSheetSub: "Pick a reason and approximate duration",
      leaveDurLabel: "Approximate duration",
      leaveNoTimer: "No timer",
      leaveCommentLabel: "Comment (optional)",
      leaveCommentPlaceholder: "e.g., clinic, bank, client visit...",
      btnSubmitLeave: "Log departure",
      btnSubmitLunch: "Start lunch",

      finishSheetTitle: "Finish workday?",
      finishSheetSub: "Review today's shift summary before closing",
      finLblArrival: "Arrival",
      finLblWorked: "In office / total",
      finLblAbsence: "Absence",
      finOpenAbsWarn: "Your active absence will be closed automatically.",
      finCancel: "Cancel",
      finConfirm: "Finish shift",

      unitMin: "min",
      unitHour: "h",
      freeTag: "free",

      celebRegistered: "Welcome aboard!",
      celebOfficeStart: "Office shift started!",
      celebOfficeSwitch: "Switched to Office",
      celebOfficeResume: "Shift resumed!",
      celebRemoteStart: "Remote shift started!",
      celebRemoteSwitch: "Switched to Remote",
      celebLate: "Late notice sent",
      celebLunch: "Enjoy your lunch!",
      celebLeave: "Break logged",
      celebReturn: "Welcome back!",
      celebFinish: "Workday completed!",

      toastAlreadyOffice: "You are already checked in at the office",
      toastAlreadyRemote: "You are already working remotely",
      toastReturnFirst: "Tap «Return to work» first",
      toastLangUpdated: "Language updated",
      toastRefreshed: "Status refreshed",
      toastNeedCustomReason: "Please enter a reason",
      toastNetError: "Could not reach the server",

      lateReasons: [
        { id: "traffic", icon: "🚗", label: "Traffic / transit" },
        { id: "personal", icon: "👤", label: "Personal reasons" },
        { id: "doctor", icon: "🏥", label: "Doctor / clinic" },
        { id: "family", icon: "🏡", label: "Family matters" },
        { id: "weather", icon: "🌧", label: "Weather / delay" },
        { id: "custom", icon: "✏️", label: "Other reason" },
      ],
      leaveReasons: [
        { id: "lunch", icon: "🍽", type: "lunch", isLunch: true, defaultMin: 30, badge: "30m free", title: "Lunch", sub: "Excluded from away time" },
        { id: "short_15", icon: "☕", type: "short_break", isLunch: false, defaultMin: 15, badge: "15m", title: "Short break", sub: "Coffee, quick break" },
        { id: "personal", icon: "👤", type: "personal", isLunch: false, defaultMin: 60, badge: "60m", title: "Personal reasons", sub: "Personal errand" },
        { id: "doctor", icon: "🏥", type: "personal", isLunch: false, defaultMin: 60, badge: "60m", title: "Doctor / pharmacy", sub: "Appointment or clinic" },
        { id: "bank", icon: "🏦", type: "personal", isLunch: false, defaultMin: 45, badge: "45m", title: "Bank / paperwork", sub: "Urgent documents" },
        { id: "work_trip", icon: "🚗", type: "work_trip", isLunch: false, defaultMin: 90, badge: "90m", title: "Work trip", sub: "Client or site visit" },
        { id: "family", icon: "🏡", type: "personal", isLunch: false, defaultMin: 60, badge: "60m", title: "Family matters", sub: "Family / kids" },
        { id: "other", icon: "✏️", type: "personal", isLunch: false, defaultMin: 30, badge: "30m", title: "Other reason", sub: "Add details below" },
      ],
    },

    ro: {
      demoBanner: "Mod demo previzualizare · deschideți din botul Telegram pentru sincronizare",
      greetMorning: "Bună dimineața",
      greetDay: "Bună ziua",
      greetEvening: "Bună seara",
      roleAdmin: "Administrator",
      roleEmployee: "Angajat",
      navHome: "Tura",
      navStatus: "Status",
      navProfile: "Profil",

      onbTitle: "Bine ați venit!",
      onbSubtitle: "Alegeți limba și introduceți numele pentru a începe evidența timpului.",
      onbNameLabel: "Nume și Prenume",
      onbNamePlaceholder: "Ion Popescu",
      onbNameError: "Introduceți Numele și Prenumele separate prin spațiu.",
      onbContinue: "Continuă",
      onbVerifyLabel: "Verificați numele introdus",
      onbVerifyHint: "Ați găsit o greșeală? Apăsați «Modifică».",
      onbEdit: "Modifică",
      onbConfirm: "Confirmă",

      statusIdle: "Ziua nu a început",
      statusOffice: "La birou",
      statusRemote: "La distanță",
      statusLunch: "La prânz",
      statusAbsent: "Plecat temporar",
      statusLate: "Întârzii",
      statusFinished: "Ziua încheiată",

      timerToday: "Azi",
      timerWorked: "Lucrat",
      timerLunch: "Prânz",
      timerAbsent: "Absență",
      timerLate: "Întârziere",
      timerDone: "Total tură",
      scheduleFmt: "Program {start} – {end}",

      lblArrival: "Sosire",
      lblAbsence: "Absențe",
      lblLunch: "Prânz",

      absKickerLate: "Avertizare de întârziere",
      absKickerLunch: "Pauză de prânz",
      absKickerOut: "Absență activă",
      absMetaSince: "De la {hm} · au trecut {dur}",
      absMetaExpected: "De la {hm} · au trecut {dur} (est. {exp})",
      btnReturnWork: "Revino la muncă",
      btnArrivedOffice: "Am ajuns la birou",

      modeTitle: "Regim de lucru",
      modeCaptionIdle: "Începeți tura la birou sau la distanță",
      modeCaptionActive: "Comutați între birou și distanță dintr-o atingere",
      modeCaptionAbsent: "Reveniți la birou sau treceți la distanță dintr-o atingere",
      modeOffice: "La birou",
      modeRemote: "La distanță",

      actionsHeading: "Acțiuni",
      tileStartOfficeTitle: "Începe munca la birou",
      tileStartOfficeDesc: "Marchează sosirea și pornește cronometrul",
      tileArrivedOfficeTitle: "Am ajuns la birou",
      tileArrivedOfficeDesc: "Închide întârzierea și începe tura",
      tileResumeOfficeTitle: "Reia la birou",
      tileResumeOfficeDesc: "Continuă ziua de lucru de azi",
      tileLateTitle: "Anunță întârziere",
      tileLateDesc: "Alege minutele pe cursor și motivul",
      tileLateUpdateTitle: "Modifică întârzierea",
      tileLateUpdateDesc: "Actualizează minutele sau motivul",
      tileLeaveTitle: "Ieși / Absență / Prânz",
      tileLeaveDesc: "Motive personale, prânz, medic, deplasare",
      tileFinishTitle: "Încheie ziua de lucru",
      tileFinishDesc: "Închide tura și salvează totalurile",

      statusPageTitle: "Statusul meu",
      stLblMode: "Regim",
      stLblOffice: "La birou",
      stLblArrival: "Sosire",
      stLblDeparture: "Plecare",
      stLblLunch: "Pauza de prânz",
      stLunchBadge: "{used} / {free} min",
      stLunchNoteOk: "Limită gratuită — {free} min",
      stLunchNoteOver: "Depășire cu {excess} min",
      stTotalAbsence: "Absență: {dur}",
      stLblTimeline: "Cronologia de azi",
      timelineEmpty: "Nu există încă evenimente azi. Începeți tura în fila «Tura».",
      timelineLive: "acum",

      profPageTitle: "Profil",
      profLangTitle: "Limba interfeței",
      profLangSub: "Se actualizează instant în aplicație și în botul Telegram",
      profScheduleTitle: "Program de lucru",
      profLblHours: "Ore de lucru",
      profLblTz: "Fus orar",
      profLblLunchLimit: "Prânz gratuit",
      profThemeTitle: "Aspect",
      profThemeSub: "Se adaptează după Telegram sau manual",
      themeDark: "Întunecată",
      themeLight: "Luminoasă",

      lateSheetTitle: "Anunță întârziere",
      lateSheetSub: "Alegeți durata cu cursorul și selectați motivul",
      lateUnitMin: "min",
      lateEta: "Sosire estimată ~{hm}",
      lateReasonLabel: "Motivul întârzierii",
      lateCustomPlaceholder: "Specificați motivul...",
      btnSubmitLate: "Trimite avertizarea",

      leaveSheetTitle: "Ieși / Absență",
      leaveSheetSub: "Alegeți motivul și durata aproximativă",
      leaveDurLabel: "Durată estimată",
      leaveNoTimer: "Fără timer",
      leaveCommentLabel: "Comentariu (opțional)",
      leaveCommentPlaceholder: "De ex.: clinică, bancă, întâlnire...",
      btnSubmitLeave: "Marchează ieșirea",
      btnSubmitLunch: "Începe prânzul",

      finishSheetTitle: "Încheiați ziua de lucru?",
      finishSheetSub: "Verificați totalurile turei înainte de închidere",
      finLblArrival: "Sosire",
      finLblWorked: "La birou / total",
      finLblAbsence: "Absență",
      finOpenAbsWarn: "Absența activă va fi închisă automat la finalizarea zilei.",
      finCancel: "Anulare",
      finConfirm: "Încheie tura",

      unitMin: "min",
      unitHour: "h",
      freeTag: "gratuit",

      celebRegistered: "Bine ați venit!",
      celebOfficeStart: "Tura la birou a început!",
      celebOfficeSwitch: "Comutat: La birou",
      celebOfficeResume: "Tura a fost reluată!",
      celebRemoteStart: "Lucrul la distanță a început!",
      celebRemoteSwitch: "Comutat: La distanță",
      celebLate: "Întârzierea a fost anunțată",
      celebLunch: "Poftă bună!",
      celebLeave: "Absența a fost marcată",
      celebReturn: "Bine ați revenit!",
      celebFinish: "Ziua de lucru încheiată!",

      toastAlreadyOffice: "Sunteți deja marcat la birou",
      toastAlreadyRemote: "Lucrați deja la distanță",
      toastReturnFirst: "Apăsați mai întâi «Revino la muncă»",
      toastLangUpdated: "Limba actualizată",
      toastRefreshed: "Status actualizat",
      toastNeedCustomReason: "Introduceți un motiv",
      toastNetError: "Eroare de conexiune la server",

      lateReasons: [
        { id: "traffic", icon: "🚗", label: "Trafic / transport" },
        { id: "personal", icon: "👤", label: "Motive personale" },
        { id: "doctor", icon: "🏥", label: "Medic / clinică" },
        { id: "family", icon: "🏡", label: "Treburi de familie" },
        { id: "weather", icon: "🌧", label: "Vreme / întârziere" },
        { id: "custom", icon: "✏️", label: "Alt motiv" },
      ],
      leaveReasons: [
        { id: "lunch", icon: "🍽", type: "lunch", isLunch: true, defaultMin: 30, badge: "30m free", title: "Prânz", sub: "Nu se scade din program" },
        { id: "short_15", icon: "☕", type: "short_break", isLunch: false, defaultMin: 15, badge: "15m", title: "Pauză scurtă", sub: "Cafea, relaxare" },
        { id: "personal", icon: "👤", type: "personal", isLunch: false, defaultMin: 60, badge: "60m", title: "Motive personale", sub: "Treburi personale" },
        { id: "doctor", icon: "🏥", type: "personal", isLunch: false, defaultMin: 60, badge: "60m", title: "Medic / farmacie", sub: "Consultație sau analize" },
        { id: "bank", icon: "🏦", type: "personal", isLunch: false, defaultMin: 45, badge: "45m", title: "Bancă / acte", sub: "Documente urgente" },
        { id: "work_trip", icon: "🚗", type: "work_trip", isLunch: false, defaultMin: 90, badge: "90m", title: "Deplasare serviciu", sub: "Întâlnire sau teren" },
        { id: "family", icon: "🏡", type: "personal", isLunch: false, defaultMin: 60, badge: "60m", title: "Treburi familie", sub: "Copii / apropiați" },
        { id: "other", icon: "✏️", type: "personal", isLunch: false, defaultMin: 30, badge: "30m", title: "Alt motiv", sub: "Detalii mai jos" },
      ],
    },
  };

  // =========================================================================
  // Telegram WebApp SDK & Runtime State
  // =========================================================================
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  const INIT_DATA = tg && typeof tg.initData === "string" ? tg.initData : "";
  const IS_DEMO = !INIT_DATA;

  const state = {
    lang: "ru",
    theme: "light",
    activeTab: "tabHome",
    openSheetId: null,
    data: null,
    fetchedAtMs: Date.now(),
    serverOffsetMs: 0,
    busy: false,

    // Onboarding local state
    pendingName: "",

    // Late sheet state
    lateMinutes: 15,
    lateReasonId: "traffic",

    // Leave sheet state
    leaveReasonId: "lunch",
    leaveMinutes: 30,
    leaveNoTimer: false,
  };

  // Demo state backing store (used only when opened outside Telegram)
  const demoStore = {
    registered: true,
    full_name: "Максим Кистол",
    role: "employee",
    language: "ru",
    work_day: null,
    segments: [],
    absences: [],
  };

  // =========================================================================
  // Helpers
  // =========================================================================
  const $ = (id) => document.getElementById(id);

  function tr(key, vars = {}) {
    const dict = I18N[state.lang] || I18N.ru;
    let str = dict[key];
    if (typeof str !== "string") {
      str = I18N.ru[key] || key;
    }
    for (const [k, v] of Object.entries(vars)) {
      str = str.replace(new RegExp(`\\{${k}\\}`, "g"), String(v));
    }
    return str;
  }

  function haptic(type, style = "light") {
    try {
      if (!tg || !tg.HapticFeedback) return;
      if (type === "impact") tg.HapticFeedback.impactOccurred(style);
      else if (type === "selection") tg.HapticFeedback.selectionChanged();
      else if (type === "notify") tg.HapticFeedback.notificationOccurred(style);
    } catch (_) {
      // Ignore if unsupported in older Telegram clients
    }
  }

  function formatDuration(minutes) {
    const mins = Math.max(0, Math.floor(Number(minutes) || 0));
    const h = Math.floor(mins / 60);
    const m = mins % 60;
    const uH = tr("unitHour");
    const uM = tr("unitMin");
    if (h > 0 && m > 0) return `${h} ${uH} ${m} ${uM}`;
    if (h > 0) return `${h} ${uH} 00 ${uM}`;
    return `${m} ${uM}`;
  }

  function formatHMS(totalSeconds) {
    const sec = Math.max(0, Math.floor(totalSeconds));
    const h = Math.floor(sec / 3600);
    const m = Math.floor((sec % 3600) / 60);
    const s = sec % 60;
    return [h, m, s].map((v) => String(v).padStart(2, "0")).join(":");
  }

  function getInitials(name) {
    if (!name) return "TT";
    const parts = name.trim().split(/\s+/).filter(Boolean);
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase();
    }
    return parts[0].slice(0, 2).toUpperCase();
  }

  function getOfficeNow() {
    return new Date(Date.now() + state.serverOffsetMs);
  }

  function formatClockInTz(date, includeSeconds = false) {
    const tz = state.data?.schedule?.timezone;
    try {
      return new Intl.DateTimeFormat("en-GB", {
        timeZone: tz || undefined,
        hour: "2-digit",
        minute: "2-digit",
        second: includeSeconds ? "2-digit" : undefined,
        hour12: false,
      }).format(date);
    } catch (_) {
      const hh = String(date.getHours()).padStart(2, "0");
      const mm = String(date.getMinutes()).padStart(2, "0");
      if (!includeSeconds) return `${hh}:${mm}`;
      const ss = String(date.getSeconds()).padStart(2, "0");
      return `${hh}:${mm}:${ss}`;
    }
  }

  function getOfficeHour(date) {
    const hm = formatClockInTz(date, false);
    const h = parseInt(hm.split(":")[0], 10);
    return Number.isFinite(h) ? h : date.getHours();
  }

  let toastTimer = null;
  function showToast(message, variant = "default") {
    const el = $("toast");
    if (!el) return;
    el.textContent = message;
    el.className = "toast show" + (variant !== "default" ? ` ${variant}` : "");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      el.classList.remove("show");
    }, 2800);
  }

  let celebTimer = null;
  function triggerCelebration(text, tone = "emerald") {
    const overlay = $("celebrationOverlay");
    const textEl = $("celebrationText");
    const burstLayer = $("burstLayer");
    if (!overlay || !textEl || !burstLayer) return;

    clearTimeout(celebTimer);
    overlay.classList.remove("show", "hidden");
    overlay.dataset.tone = tone;
    textEl.textContent = text;

    // Reset SVG draw animations by cloning or forcing reflow
    void overlay.offsetWidth;

    // Generate particle burst
    burstLayer.textContent = "";
    const palette =
      tone === "ocean"
        ? ["#0284c7", "#38bdf8", "#0e9f6e", "#f59e0b"]
        : tone === "amber"
        ? ["#d97706", "#f59e0b", "#fbbf24", "#0e9f6e"]
        : ["#0e9f6e", "#10b981", "#38bdf8", "#f59e0b"];

    for (let i = 0; i < 18; i++) {
      const dot = document.createElement("span");
      dot.className = "burst-dot";
      const angle = (Math.PI * 2 * i) / 18 + (Math.random() - 0.5) * 0.25;
      const dist = 70 + Math.random() * 85;
      const tx = Math.cos(angle) * dist;
      const ty = Math.sin(angle) * dist;
      dot.style.setProperty("--tx", `${tx.toFixed(1)}px`);
      dot.style.setProperty("--ty", `${ty.toFixed(1)}px`);
      dot.style.setProperty("--rot", `${Math.round((Math.random() - 0.5) * 320)}deg`);
      dot.style.setProperty("--color", palette[i % palette.length]);
      dot.style.setProperty("--delay", `${(Math.random() * 0.1).toFixed(2)}s`);
      burstLayer.appendChild(dot);
    }

    overlay.classList.add("show");
    haptic("notify", "success");

    celebTimer = setTimeout(() => {
      overlay.classList.remove("show");
      setTimeout(() => {
        if (!overlay.classList.contains("show")) {
          overlay.classList.add("hidden");
        }
      }, 280);
    }, 1180);
  }

  function updateRangeFill(inputEl) {
    if (!inputEl) return;
    const min = Number(inputEl.min) || 0;
    const max = Number(inputEl.max) || 100;
    const val = Number(inputEl.value) || min;
    const pct = Math.max(0, Math.min(100, ((val - min) / (max - min)) * 100));
    inputEl.style.setProperty("--pct", `${pct}%`);
  }

  // =========================================================================
  // Theme Sync (Telegram + Manual Toggle)
  // =========================================================================
  function applyTheme(themeName, persist = false) {
    const resolved = themeName === "dark" ? "dark" : "light";
    state.theme = resolved;
    if (resolved === "dark") {
      document.documentElement.setAttribute("data-theme", "dark");
    } else {
      document.documentElement.removeAttribute("data-theme");
    }
    if (persist) {
      try {
        localStorage.setItem("tt_theme", resolved);
      } catch (_) {}
    }
    if (tg) {
      const bg = resolved === "dark" ? "#111317" : "#f5f4ef";
      try {
        if (typeof tg.setHeaderColor === "function") tg.setHeaderColor(bg);
        if (typeof tg.setBackgroundColor === "function") tg.setBackgroundColor(bg);
      } catch (_) {}
    }
    updateThemeButtonText();
  }

  function updateThemeButtonText() {
    const el = $("btnToggleThemeText");
    if (!el) return;
    el.textContent = state.theme === "dark" ? tr("themeLight") : tr("themeDark");
  }

  function initTheme() {
    let saved = null;
    try {
      saved = localStorage.getItem("tt_theme");
    } catch (_) {}
    if (saved === "dark" || saved === "light") {
      applyTheme(saved, false);
    } else if (tg && tg.colorScheme) {
      applyTheme(tg.colorScheme === "dark" ? "dark" : "light", false);
    } else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
      applyTheme("dark", false);
    } else {
      applyTheme("light", false);
    }

    if (tg && typeof tg.onEvent === "function") {
      tg.onEvent("themeChanged", () => {
        try {
          if (!localStorage.getItem("tt_theme")) {
            applyTheme(tg.colorScheme === "dark" ? "dark" : "light", false);
          }
        } catch (_) {}
      });
    }
  }

  // =========================================================================
  // Demo Engine (when previewed outside Telegram)
  // =========================================================================
  function buildDemoPayload() {
    const now = new Date();
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || "Europe/Chisinau";
    const todayStr = now.toISOString().slice(0, 10);
    const todayRu = `${String(now.getDate()).padStart(2, "0")}.${String(now.getMonth() + 1).padStart(2, "0")}.${now.getFullYear()}`;
    const startToday = new Date(now);
    startToday.setHours(9, 0, 0, 0);
    const endToday = new Date(now);
    endToday.setHours(18, 0, 0, 0);

    const lang = demoStore.language;
    const schedule = {
      work_start: "09:00",
      work_end: "18:00",
      work_start_iso: startToday.toISOString(),
      work_end_iso: endToday.toISOString(),
      timezone: tz,
      lunch_free_minutes: 30,
      reminder_grace_minutes: 5,
      now_iso: now.toISOString(),
      now_hm: formatClockInTz(now, false),
      today_date: todayStr,
      today_ru: todayRu,
    };

    if (!demoStore.registered) {
      return {
        ok: true,
        registered: false,
        language: lang,
        user: null,
        telegram_user: { id: 0, first_name: "Demo", last_name: "User", full_name: "Demo User", language_code: lang },
        schedule,
        work_day: null,
        open_absence: null,
        metrics: null,
        timeline: [],
      };
    }

    const wd = demoStore.work_day;
    let officeMin = 0;
    let remoteMin = 0;
    let lunchMin = 0;
    let absMin = 0;
    const timeline = [];

    for (const seg of demoStore.segments) {
      const sDt = new Date(seg.start_time);
      const eDt = seg.end_time ? new Date(seg.end_time) : now;
      const dur = Math.max(0, Math.round((eDt - sDt) / 60000));
      if (seg.mode === "office") officeMin += dur;
      else remoteMin += dur;
      timeline.push({
        kind: "segment",
        mode: seg.mode,
        title: seg.mode === "office" ? I18N[lang].modeOffice : I18N[lang].modeRemote,
        start_iso: seg.start_time,
        start_hm: formatClockInTz(sDt, false),
        end_hm: seg.end_time ? formatClockInTz(eDt, false) : I18N[lang].timelineLive,
        duration_minutes: dur,
        is_open: !seg.end_time,
        detail: "",
      });
    }

    let openAbs = null;
    for (const ab of demoStore.absences) {
      const sDt = new Date(ab.start_time);
      const eDt = ab.end_time ? new Date(ab.end_time) : now;
      const dur = Math.max(0, Math.round((eDt - sDt) / 60000));
      if (ab.is_lunch) lunchMin += dur;
      else absMin += dur;
      if (!ab.end_time) {
        openAbs = { ...ab, start_hm: formatClockInTz(sDt, false), elapsed_minutes: dur };
      }
      timeline.push({
        kind: ab.is_lunch ? "lunch" : ab.absence_type === "late" ? "late" : "absence",
        mode: ab.absence_type,
        title: ab.is_lunch ? I18N[lang].lblLunch : ab.absence_type === "late" ? I18N[lang].timerLate : I18N[lang].lblAbsence,
        start_iso: ab.start_time,
        start_hm: formatClockInTz(sDt, false),
        end_hm: ab.end_time ? formatClockInTz(eDt, false) : I18N[lang].timelineLive,
        duration_minutes: dur,
        is_open: !ab.end_time,
        detail: ab.reason,
      });
    }
    timeline.sort((a, b) => a.start_iso.localeCompare(b.start_iso));

    const lunchExcess = Math.max(0, lunchMin - 30);
    const totalAbsence = absMin + lunchExcess;
    const totalWorked = officeMin + remoteMin;

    let modeLabel = I18N[lang].statusIdle;
    if (wd) {
      if (wd.had_office && wd.had_remote) modeLabel = `${I18N[lang].modeOffice} + ${I18N[lang].modeRemote}`;
      else if (wd.had_remote) modeLabel = I18N[lang].modeRemote;
      else if (wd.had_office) modeLabel = I18N[lang].modeOffice;
      else if (wd.current_status === "late_notice") modeLabel = I18N[lang].statusLate;
    }

    return {
      ok: true,
      registered: true,
      language: lang,
      user: {
        id: 1,
        telegram_id: 100001,
        full_name: demoStore.full_name,
        role: demoStore.role,
        is_admin: false,
        language: lang,
      },
      telegram_user: { id: 100001, first_name: "Demo", last_name: "", full_name: demoStore.full_name, language_code: lang },
      schedule,
      work_day: wd
        ? {
            ...wd,
            first_start_hm: wd.first_start_time ? formatClockInTz(new Date(wd.first_start_time), false) : "—",
            end_hm: wd.end_time ? formatClockInTz(new Date(wd.end_time), false) : "—",
          }
        : null,
      open_absence: openAbs,
      metrics: {
        mode_label: modeLabel,
        arrival_display: wd && wd.first_start_time ? formatClockInTz(new Date(wd.first_start_time), false) : "—",
        departure_display: wd && wd.end_time ? formatClockInTz(new Date(wd.end_time), false) : "—",
        lunch_display: lunchMin > 0 ? formatDuration(lunchMin) : "—",
        lunch_total_minutes: lunchMin,
        lunch_excess_minutes: lunchExcess,
        late_minutes: wd ? wd.late_minutes || 0 : 0,
        total_absence_minutes: totalAbsence,
        office_presence_minutes: officeMin,
        remote_worked_minutes: remoteMin,
        office_total_display: officeMin > 0 ? formatDuration(officeMin) : remoteMin > 0 ? formatDuration(remoteMin) : "—",
        total_worked_minutes: totalWorked,
      },
      timeline,
    };
  }

  async function demoApiCall(endpoint, body = {}) {
    const nowIso = new Date().toISOString();
    const closeOpenSegments = () => {
      for (const seg of demoStore.segments) {
        if (!seg.end_time) seg.end_time = nowIso;
      }
    };
    const closeOpenAbsences = () => {
      for (const ab of demoStore.absences) {
        if (!ab.end_time) ab.end_time = nowIso;
      }
    };

    if (endpoint === "state") {
      return buildDemoPayload();
    }
    if (endpoint === "language") {
      demoStore.language = body.language || "ru";
      return buildDemoPayload();
    }
    if (endpoint === "register") {
      demoStore.registered = true;
      demoStore.full_name = String(body.full_name || "Demo User").trim();
      demoStore.language = body.language || demoStore.language;
      return buildDemoPayload();
    }
    if (endpoint === "office") {
      const wd = demoStore.work_day;
      if (wd && wd.current_status === "office") {
        const payload = buildDemoPayload();
        payload.action_result = { already_in_office: true };
        return payload;
      }
      const switched = Boolean(wd && wd.current_status === "remote");
      const resumed = Boolean(wd && wd.current_status === "finished");
      closeOpenSegments();
      closeOpenAbsences();
      if (!wd) {
        demoStore.work_day = {
          id: 1,
          work_date: nowIso.slice(0, 10),
          current_status: "office",
          current_mode: "office",
          first_start_time: nowIso,
          office_first_arrival: nowIso,
          end_time: null,
          late_minutes: 0,
          had_office: true,
          had_remote: false,
        };
      } else {
        wd.current_status = "office";
        wd.current_mode = "office";
        wd.end_time = null;
        wd.had_office = true;
        if (!wd.first_start_time) wd.first_start_time = nowIso;
        if (!wd.office_first_arrival) wd.office_first_arrival = nowIso;
      }
      demoStore.segments.push({ mode: "office", start_time: nowIso, end_time: null });
      const payload = buildDemoPayload();
      payload.action_result = { already_in_office: false, switched_from_remote: switched, resumed };
      return payload;
    }
    if (endpoint === "remote") {
      const wd = demoStore.work_day;
      if (wd && wd.current_status === "remote") {
        const payload = buildDemoPayload();
        payload.action_result = { already_remote: true };
        return payload;
      }
      const switched = Boolean(wd && wd.current_status === "office");
      const resumed = Boolean(wd && wd.current_status === "finished");
      closeOpenSegments();
      closeOpenAbsences();
      if (!wd) {
        demoStore.work_day = {
          id: 1,
          work_date: nowIso.slice(0, 10),
          current_status: "remote",
          current_mode: "remote",
          first_start_time: nowIso,
          office_first_arrival: null,
          end_time: null,
          late_minutes: 0,
          had_office: false,
          had_remote: true,
        };
      } else {
        wd.current_status = "remote";
        wd.current_mode = "remote";
        wd.end_time = null;
        wd.had_remote = true;
        if (!wd.first_start_time) wd.first_start_time = nowIso;
      }
      demoStore.segments.push({ mode: "remote", start_time: nowIso, end_time: null });
      const payload = buildDemoPayload();
      payload.action_result = { already_remote: false, switched_from_office: switched, resumed };
      return payload;
    }
    if (endpoint === "late") {
      const mins = Number(body.minutes) || 15;
      const reasonText = body.reason
        ? `${body.reason} (+${mins} ${tr("unitMin")})`
        : `+${mins} ${tr("unitMin")}`;
      if (!demoStore.work_day) {
        demoStore.work_day = {
          id: 1,
          work_date: nowIso.slice(0, 10),
          current_status: "late_notice",
          current_mode: "office",
          first_start_time: null,
          office_first_arrival: null,
          end_time: null,
          late_minutes: 0,
          had_office: false,
          had_remote: false,
        };
      }
      const openLate = demoStore.absences.find((a) => !a.end_time && a.absence_type === "late");
      if (openLate) {
        openLate.expected_minutes = mins;
        openLate.reason = reasonText;
      } else {
        demoStore.absences.push({
          id: demoStore.absences.length + 1,
          absence_type: "late",
          reason: reasonText,
          expected_minutes: mins,
          during_mode: "office",
          start_time: nowIso,
          end_time: null,
          is_lunch: false,
        });
      }
      return buildDemoPayload();
    }
    if (endpoint === "absence") {
      if (!demoStore.work_day || !["office", "remote"].includes(demoStore.work_day.current_status)) {
        throw new Error(tr("toastReturnFirst"));
      }
      const duringMode = demoStore.work_day.current_mode || "office";
      closeOpenSegments();
      demoStore.work_day.current_status = "absent";
      demoStore.absences.push({
        id: demoStore.absences.length + 1,
        absence_type: body.absence_type || "personal",
        reason: body.reason || "Personal",
        expected_minutes: body.expected_minutes ?? null,
        during_mode: duringMode,
        start_time: nowIso,
        end_time: null,
        is_lunch: Boolean(body.is_lunch),
      });
      return buildDemoPayload();
    }
    if (endpoint === "return") {
      const openAb = demoStore.absences.find((a) => !a.end_time);
      if (!openAb || !demoStore.work_day) throw new Error("No active absence");
      openAb.end_time = nowIso;
      const mode = openAb.during_mode === "remote" ? "remote" : "office";
      demoStore.work_day.current_status = mode;
      demoStore.work_day.current_mode = mode;
      demoStore.segments.push({ mode, start_time: nowIso, end_time: null });
      return buildDemoPayload();
    }
    if (endpoint === "finish") {
      if (!demoStore.work_day) throw new Error("Not started");
      closeOpenSegments();
      closeOpenAbsences();
      demoStore.work_day.current_status = "finished";
      demoStore.work_day.end_time = nowIso;
      return buildDemoPayload();
    }
    return buildDemoPayload();
  }

  // =========================================================================
  // Backend API Transport
  // =========================================================================
  async function apiCall(endpoint, body = {}) {
    if (IS_DEMO) {
      return await demoApiCall(endpoint, body);
    }

    const res = await fetch(`/api/webapp/${endpoint}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Telegram-Init-Data": INIT_DATA,
      },
      body: JSON.stringify(body),
    });

    let data = null;
    try {
      data = await res.json();
    } catch (_) {
      throw new Error(tr("toastNetError"));
    }
    if (!res.ok || !data || data.ok === false) {
      throw new Error((data && data.error) || tr("toastNetError"));
    }
    return data;
  }

  function ingestState(payload) {
    state.data = payload;
    state.fetchedAtMs = Date.now();
    if (payload.schedule && payload.schedule.now_iso) {
      const serverMs = Date.parse(payload.schedule.now_iso);
      if (Number.isFinite(serverMs)) {
        state.serverOffsetMs = serverMs - Date.now();
      }
    }
    if (payload.language && I18N[payload.language]) {
      state.lang = payload.language;
    }
    renderAll();
  }

  // =========================================================================
  // UI Translations & Language Switchers
  // =========================================================================
  function syncLanguageUI() {
    const langIndex = { ru: 0, en: 1, ro: 2 }[state.lang] ?? 0;
    const thumb = $("headerLangThumb");
    if (thumb) {
      thumb.style.transform = `translateX(${langIndex * 100}%)`;
    }
    document.querySelectorAll("#headerLangSwitch .lang-opt").forEach((btn) => {
      const isAct = btn.dataset.lang === state.lang;
      btn.classList.toggle("active", isAct);
      btn.setAttribute("aria-selected", isAct ? "true" : "false");
    });
    document.querySelectorAll(".lang-card").forEach((card) => {
      card.classList.toggle("active", card.dataset.lang === state.lang);
    });
    document.documentElement.lang = state.lang;
  }

  function applyStaticTranslations() {
    const setText = (id, key, vars) => {
      const el = $(id);
      if (el) el.textContent = tr(key, vars);
    };

    setText("demoBannerText", "demoBanner");
    setText("navHomeLabel", "navHome");
    setText("navStatusLabel", "navStatus");
    setText("navProfileLabel", "navProfile");

    setText("onbTitle", "onbTitle");
    setText("onbSubtitle", "onbSubtitle");
    setText("onbNameLabel", "onbNameLabel");
    if ($("onbFullNameInput")) $("onbFullNameInput").placeholder = tr("onbNamePlaceholder");
    setText("onbContinueText", "onbContinue");
    setText("onbVerifyLabel", "onbVerifyLabel");
    setText("onbVerifyHint", "onbVerifyHint");
    setText("onbEditText", "onbEdit");
    setText("onbConfirmText", "onbConfirm");

    setText("lblHeroArrival", "lblArrival");
    setText("lblHeroAbsence", "lblAbsence");
    setText("lblHeroLunch", "lblLunch");

    setText("lblModeTitle", "modeTitle");
    setText("btnModeOfficeText", "modeOffice");
    setText("btnModeRemoteText", "modeRemote");

    setText("lblActionsHeading", "actionsHeading");
    setText("tileLeaveTitle", "tileLeaveTitle");
    setText("tileLeaveDesc", "tileLeaveDesc");
    setText("tileFinishTitle", "tileFinishTitle");
    setText("tileFinishDesc", "tileFinishDesc");

    setText("statusPageTitle", "statusPageTitle");
    setText("stLblMode", "stLblMode");
    setText("stLblOffice", "stLblOffice");
    setText("stLblArrival", "stLblArrival");
    setText("stLblDeparture", "stLblDeparture");
    setText("stLblLunch", "stLblLunch");
    setText("stLblTimeline", "stLblTimeline");

    setText("profPageTitle", "profPageTitle");
    setText("profLangTitle", "profLangTitle");
    setText("profLangSub", "profLangSub");
    setText("profScheduleTitle", "profScheduleTitle");
    setText("profLblHours", "profLblHours");
    setText("profLblTz", "profLblTz");
    setText("profLblLunchLimit", "profLblLunchLimit");
    setText("profThemeTitle", "profThemeTitle");
    setText("profThemeSub", "profThemeSub");
    updateThemeButtonText();

    setText("lateSheetTitle", "lateSheetTitle");
    setText("lateSheetSub", "lateSheetSub");
    setText("lateSliderUnit", "lateUnitMin");
    setText("lateReasonLabel", "lateReasonLabel");
    if ($("lateCustomInput")) $("lateCustomInput").placeholder = tr("lateCustomPlaceholder");
    setText("btnSubmitLateText", "btnSubmitLate");

    setText("leaveSheetTitle", "leaveSheetTitle");
    setText("leaveSheetSub", "leaveSheetSub");
    setText("leaveDurLabel", "leaveDurLabel");
    setText("leaveNoTimerLabel", "leaveNoTimer");
    setText("leaveCommentLabel", "leaveCommentLabel");
    if ($("leaveCommentInput")) $("leaveCommentInput").placeholder = tr("leaveCommentPlaceholder");

    setText("finishSheetTitle", "finishSheetTitle");
    setText("finishSheetSub", "finishSheetSub");
    setText("finLblArrival", "finLblArrival");
    setText("finLblWorked", "finLblWorked");
    setText("finLblAbsence", "finLblAbsence");
    setText("finCancelText", "finCancel");
    setText("finConfirmText", "finConfirm");

    syncLanguageUI();
    renderLateReasonsGrid();
    renderLeaveReasonsGrid();
    updateLateSliderUI();
    updateLeaveSliderUI();
  }

  // =========================================================================
  // Derived State & Main Rendering
  // =========================================================================
  function getVisualState() {
    const wd = state.data?.work_day;
    const openAbs = state.data?.open_absence;
    if (!wd) return "idle";
    if (wd.current_status === "office") return "office";
    if (wd.current_status === "remote") return "remote";
    if (wd.current_status === "late_notice") return "late_notice";
    if (wd.current_status === "finished") return "finished";
    if (wd.current_status === "absent") {
      return openAbs && openAbs.is_lunch ? "lunch" : "absent";
    }
    return "idle";
  }

  function renderHeader() {
    const now = getOfficeNow();
    const hour = getOfficeHour(now);
    let greetKey = "greetDay";
    if (hour >= 5 && hour < 12) greetKey = "greetMorning";
    else if (hour >= 18 || hour < 5) greetKey = "greetEvening";
    $("headerGreeting").textContent = tr(greetKey);

    const user = state.data?.user;
    const tgUser = state.data?.telegram_user;
    const displayName = user?.full_name || tgUser?.full_name || "TimeTrack";
    $("headerName").textContent = displayName;
    $("headerAvatar").textContent = getInitials(displayName);
  }

  function renderHeroAndHome() {
    const vState = getVisualState();
    const wd = state.data?.work_day;
    const openAbs = state.data?.open_absence;
    const metrics = state.data?.metrics;
    const schedule = state.data?.schedule;

    const heroCard = $("heroCard");
    heroCard.dataset.state = vState;

    const statusKeyMap = {
      idle: "statusIdle",
      office: "statusOffice",
      remote: "statusRemote",
      lunch: "statusLunch",
      absent: "statusAbsent",
      late_notice: "statusLate",
      finished: "statusFinished",
    };
    $("heroStatusText").textContent = tr(statusKeyMap[vState] || "statusIdle");

    $("valHeroArrival").textContent = metrics?.arrival_display || "—";
    $("valHeroAbsence").textContent = metrics ? formatDuration(metrics.total_absence_minutes) : "0 " + tr("unitMin");
    $("valHeroLunch").textContent = metrics?.lunch_display || "—";

    // Active absence / late banner
    const absCard = $("activeAbsenceCard");
    if (openAbs && (vState === "absent" || vState === "lunch" || vState === "late_notice")) {
      absCard.classList.remove("hidden");
      const iconEl = $("activeAbsenceIcon");
      const kickerEl = $("activeAbsenceKicker");
      const reasonEl = $("activeAbsenceReason");
      const returnBtnText = $("btnReturnNowText");

      if (vState === "late_notice") {
        iconEl.textContent = "⏰";
        kickerEl.textContent = tr("absKickerLate");
        returnBtnText.textContent = tr("btnArrivedOffice");
      } else if (vState === "lunch") {
        iconEl.textContent = "🍽";
        kickerEl.textContent = tr("absKickerLunch");
        returnBtnText.textContent = tr("btnReturnWork");
      } else {
        iconEl.textContent = "🚪";
        kickerEl.textContent = tr("absKickerOut");
        returnBtnText.textContent = tr("btnReturnWork");
      }
      reasonEl.textContent = openAbs.reason || tr("lblAbsence");
    } else {
      absCard.classList.add("hidden");
    }

    // Office <-> Remote Mode Switcher
    const modeSeg = $("modeSegmented");
    const btnOff = $("btnModeOffice");
    const btnRem = $("btnModeRemote");
    const modeCaption = $("lblModeCaption");

    if (vState === "office") {
      modeSeg.dataset.active = "office";
      btnOff.classList.add("active");
      btnRem.classList.remove("active");
      modeCaption.textContent = tr("modeCaptionActive");
    } else if (vState === "remote") {
      modeSeg.dataset.active = "remote";
      btnOff.classList.remove("active");
      btnRem.classList.add("active");
      modeCaption.textContent = tr("modeCaptionActive");
    } else if (vState === "absent" || vState === "lunch") {
      modeSeg.dataset.active = wd?.current_mode === "remote" ? "remote" : "office";
      btnOff.classList.toggle("active", wd?.current_mode !== "remote");
      btnRem.classList.toggle("active", wd?.current_mode === "remote");
      modeCaption.textContent = tr("modeCaptionAbsent");
    } else {
      modeSeg.dataset.active = "none";
      btnOff.classList.remove("active");
      btnRem.classList.remove("active");
      modeCaption.textContent = tr("modeCaptionIdle");
    }

    // Dynamic Action Tiles
    const tileStartOffice = $("tileStartOffice");
    const tileLate = $("tileLate");
    const tileLeave = $("tileLeave");
    const tileFinish = $("tileFinish");

    const showStart = vState === "idle" || vState === "late_notice" || vState === "finished";
    const showLate = vState === "idle" || vState === "late_notice";
    const showLeave = vState === "office" || vState === "remote";
    const showFinish = vState === "office" || vState === "remote" || vState === "absent" || vState === "lunch" || vState === "late_notice";

    tileStartOffice.classList.toggle("hidden", !showStart);
    tileLate.classList.toggle("hidden", !showLate);
    tileLeave.classList.toggle("hidden", !showLeave);
    tileFinish.classList.toggle("hidden", !showFinish);

    if (vState === "late_notice") {
      $("tileStartOfficeTitle").textContent = tr("tileArrivedOfficeTitle");
      $("tileStartOfficeDesc").textContent = tr("tileArrivedOfficeDesc");
      $("tileLateTitle").textContent = tr("tileLateUpdateTitle");
      $("tileLateDesc").textContent = tr("tileLateUpdateDesc");
    } else if (vState === "finished") {
      $("tileStartOfficeTitle").textContent = tr("tileResumeOfficeTitle");
      $("tileStartOfficeDesc").textContent = tr("tileResumeOfficeDesc");
    } else {
      $("tileStartOfficeTitle").textContent = tr("tileStartOfficeTitle");
      $("tileStartOfficeDesc").textContent = tr("tileStartOfficeDesc");
      $("tileLateTitle").textContent = tr("tileLateTitle");
      $("tileLateDesc").textContent = tr("tileLateDesc");
    }

    if (schedule) {
      $("heroTimerSub").textContent = tr("scheduleFmt", {
        start: schedule.work_start,
        end: schedule.work_end,
      });
    }

    updateLiveTick();
  }

  function renderStatusTab() {
    const schedule = state.data?.schedule;
    const metrics = state.data?.metrics;
    const timeline = state.data?.timeline || [];

    $("statusPageDate").textContent = schedule?.today_ru || "—";
    $("stValMode").textContent = metrics?.mode_label || tr("statusIdle");
    $("stValOffice").textContent = metrics?.office_total_display || "—";
    $("stValArrival").textContent = metrics?.arrival_display || "—";
    $("stValDeparture").textContent = metrics?.departure_display || "—";

    const freeLunch = schedule?.lunch_free_minutes || 30;
    const usedLunch = metrics?.lunch_total_minutes || 0;
    const excessLunch = metrics?.lunch_excess_minutes || 0;

    $("stValLunchBadge").textContent = tr("stLunchBadge", { used: usedLunch, free: freeLunch });
    const pct = Math.min(100, Math.round((usedLunch / Math.max(1, freeLunch)) * 100));
    const meterFill = $("stLunchMeterFill");
    meterFill.style.width = `${pct}%`;
    meterFill.classList.toggle("over", excessLunch > 0);

    $("stValLunchNote").textContent =
      excessLunch > 0
        ? tr("stLunchNoteOver", { excess: excessLunch })
        : tr("stLunchNoteOk", { free: freeLunch });
    $("stValTotalAbsence").textContent = tr("stTotalAbsence", {
      dur: formatDuration(metrics?.total_absence_minutes || 0),
    });

    // Build Timeline safely via DOM
    const container = $("timelineContainer");
    container.textContent = "";
    if (!timeline.length) {
      const empty = document.createElement("div");
      empty.className = "timeline-empty";
      empty.textContent = tr("timelineEmpty");
      container.appendChild(empty);
      return;
    }

    for (const item of timeline) {
      const row = document.createElement("div");
      row.className = "timeline-item";

      const rail = document.createElement("div");
      rail.className = "timeline-rail";
      const dot = document.createElement("span");
      const dotKind =
        item.kind === "segment"
          ? item.mode === "remote"
            ? "remote"
            : "office"
          : item.kind;
      dot.className = `timeline-dot ${dotKind}`;
      const line = document.createElement("span");
      line.className = "timeline-line";
      rail.appendChild(dot);
      rail.appendChild(line);

      const content = document.createElement("div");
      content.className = "timeline-content";

      const top = document.createElement("div");
      top.className = "timeline-top";
      const title = document.createElement("span");
      title.className = "timeline-title";
      title.textContent = item.title || "";
      const dur = document.createElement("span");
      dur.className = "timeline-dur";
      dur.textContent = formatDuration(item.duration_minutes || 0);
      top.appendChild(title);
      top.appendChild(dur);

      const timeRow = document.createElement("div");
      timeRow.className = "timeline-time";
      timeRow.textContent = `${item.start_hm || "—"} – ${item.end_hm || "—"}`;
      if (item.is_open) {
        const badge = document.createElement("span");
        badge.className = "timeline-live-badge";
        badge.textContent = tr("timelineLive");
        timeRow.appendChild(badge);
      }

      content.appendChild(top);
      content.appendChild(timeRow);

      if (item.detail) {
        const detail = document.createElement("div");
        detail.className = "timeline-detail";
        detail.textContent = item.detail;
        content.appendChild(detail);
      }

      row.appendChild(rail);
      row.appendChild(content);
      container.appendChild(row);
    }
  }

  function renderProfileTab() {
    const user = state.data?.user;
    const schedule = state.data?.schedule;
    if (!user) return;

    $("profAvatar").textContent = getInitials(user.full_name);
    $("profName").textContent = user.full_name;
    $("profRole").textContent = user.is_admin ? tr("roleAdmin") : tr("roleEmployee");

    if (schedule) {
      $("profValHours").textContent = `${schedule.work_start} – ${schedule.work_end}`;
      $("profValTz").textContent = schedule.timezone;
      $("profValLunchLimit").textContent = `${schedule.lunch_free_minutes} ${tr("unitMin")}`;
    }
  }

  function renderAll() {
    applyStaticTranslations();
    renderHeader();

    $("demoBanner").classList.toggle("hidden", !IS_DEMO);
    $("loadingView").classList.add("hidden");

    if (!state.data?.registered) {
      $("onboardingView").classList.remove("hidden");
      $("mainView").classList.add("hidden");
      $("bottomNav").classList.add("hidden");
      const input = $("onbFullNameInput");
      if (input && !input.value && state.data?.telegram_user?.full_name) {
        input.value = state.data.telegram_user.full_name;
      }
      return;
    }

    $("onboardingView").classList.add("hidden");
    $("mainView").classList.remove("hidden");
    $("bottomNav").classList.remove("hidden");

    renderHeroAndHome();
    renderStatusTab();
    renderProfileTab();
  }

  // =========================================================================
  // Live 1-second Clock & Ring Ticker
  // =========================================================================
  function updateLiveTick() {
    const now = getOfficeNow();
    const clockEl = $("liveClock");
    if (clockEl) {
      clockEl.textContent = formatClockInTz(now, true);
    }

    if (!state.data || !state.data.registered) return;

    const vState = getVisualState();
    const metrics = state.data.metrics;
    const openAbs = state.data.open_absence;
    const schedule = state.data.schedule;
    const extraSec = Math.max(0, Math.floor((Date.now() - state.fetchedAtMs) / 1000));

    // Shift total length in seconds (default 9h)
    let shiftTotalSec = 9 * 3600;
    if (schedule?.work_start_iso && schedule?.work_end_iso) {
      const diff = (Date.parse(schedule.work_end_iso) - Date.parse(schedule.work_start_iso)) / 1000;
      if (Number.isFinite(diff) && diff > 1800) shiftTotalSec = diff;
    }

    const timerLabelEl = $("heroTimerLabel");
    const timerValEl = $("heroTimerValue");
    const ringEl = $("heroRingFill");
    let ratio = 0;

    if (vState === "office" || vState === "remote") {
      const workedSec = (metrics?.total_worked_minutes || 0) * 60 + extraSec;
      timerLabelEl.textContent = tr("timerWorked");
      timerValEl.textContent = formatHMS(workedSec);
      ratio = Math.max(0.03, Math.min(1, workedSec / shiftTotalSec));
    } else if (vState === "lunch" || vState === "absent" || vState === "late_notice") {
      const baseAbsSec = openAbs ? (openAbs.elapsed_minutes || 0) * 60 : 0;
      const absSec = baseAbsSec + extraSec;
      timerLabelEl.textContent =
        vState === "lunch"
          ? tr("timerLunch")
          : vState === "late_notice"
          ? tr("timerLate")
          : tr("timerAbsent");
      timerValEl.textContent = formatHMS(absSec);

      const targetMin =
        vState === "lunch"
          ? schedule?.lunch_free_minutes || 30
          : openAbs?.expected_minutes || 60;
      ratio = Math.max(0.04, Math.min(1, absSec / (targetMin * 60)));

      // Update active absence elapsed text
      if (openAbs) {
        const elapsedMin = Math.floor(absSec / 60);
        const metaEl = $("activeAbsenceMeta");
        if (metaEl) {
          if (openAbs.expected_minutes) {
            metaEl.textContent = tr("absMetaExpected", {
              hm: openAbs.start_hm || "—",
              dur: formatDuration(elapsedMin),
              exp: formatDuration(openAbs.expected_minutes),
            });
          } else {
            metaEl.textContent = tr("absMetaSince", {
              hm: openAbs.start_hm || "—",
              dur: formatDuration(elapsedMin),
            });
          }
        }
      }
    } else if (vState === "finished") {
      const workedSec = (metrics?.total_worked_minutes || 0) * 60;
      timerLabelEl.textContent = tr("timerDone");
      timerValEl.textContent = formatHMS(workedSec);
      ratio = Math.max(0.05, Math.min(1, workedSec / shiftTotalSec));
    } else {
      timerLabelEl.textContent = tr("timerToday");
      timerValEl.textContent = "00:00:00";
      ratio = 0;
    }

    if (ringEl) {
      ringEl.style.strokeDashoffset = String((RING_CIRCUMFERENCE * (1 - ratio)).toFixed(2));
    }

    // Also keep Late ETA badge fresh if Late sheet is currently open
    if (state.openSheetId === "lateSheet") {
      updateLateEtaBadge();
    }
  }

  // =========================================================================
  // Tab Navigation
  // =========================================================================
  function switchTab(tabId, index) {
    state.activeTab = tabId;
    document.querySelectorAll(".tab-panel").forEach((panel) => {
      panel.classList.toggle("active", panel.id === tabId);
    });
    document.querySelectorAll("#bottomNav .nav-item").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.tab === tabId);
    });
    const ind = $("bottomNavIndicator");
    if (ind) {
      ind.style.transform = `translateX(${index * 100}%)`;
    }
    haptic("selection");
  }

  // =========================================================================
  // Bottom Sheets Management
  // =========================================================================
  function openSheet(sheetId) {
    closeAllSheets(false);
    const sheet = $(sheetId);
    const backdrop = $("sheetBackdrop");
    if (!sheet || !backdrop) return;
    state.openSheetId = sheetId;
    backdrop.classList.add("open");
    sheet.classList.add("open");
    document.body.style.overflow = "hidden";
    if (tg && tg.BackButton) {
      try {
        tg.BackButton.show();
      } catch (_) {}
    }
    haptic("impact", "light");
  }

  function closeAllSheets(withHaptic = false) {
    state.openSheetId = null;
    const backdrop = $("sheetBackdrop");
    if (backdrop) backdrop.classList.remove("open");
    document.querySelectorAll(".bottom-sheet.open").forEach((el) => {
      el.classList.remove("open");
    });
    document.body.style.overflow = "";
    if (tg && tg.BackButton) {
      try {
        tg.BackButton.hide();
      } catch (_) {}
    }
    if (withHaptic) haptic("selection");
  }

  // =========================================================================
  // Late Arrival Sheet (Slider + Preset Chips + Reason Chips)
  // =========================================================================
  function updateLateEtaBadge() {
    const now = getOfficeNow();
    let baseMs = now.getTime();
    const startIso = state.data?.schedule?.work_start_iso;
    if (startIso) {
      const startMs = Date.parse(startIso);
      if (Number.isFinite(startMs) && startMs > baseMs) {
        baseMs = startMs;
      }
    }
    const etaDate = new Date(baseMs + state.lateMinutes * 60000);
    const etaHm = formatClockInTz(etaDate, false);
    const badge = $("lateEtaBadge");
    if (badge) badge.textContent = tr("lateEta", { hm: etaHm });
  }

  function updateLateSliderUI() {
    const slider = $("lateSlider");
    if (slider) {
      slider.value = String(state.lateMinutes);
      updateRangeFill(slider);
    }
    const valEl = $("lateSliderValue");
    if (valEl) valEl.textContent = String(state.lateMinutes);

    document.querySelectorAll("#latePresetChips .preset-chip").forEach((chip) => {
      chip.classList.toggle("active", Number(chip.dataset.min) === state.lateMinutes);
    });
    updateLateEtaBadge();
  }

  function renderLateReasonsGrid() {
    const grid = $("lateReasonsGrid");
    if (!grid) return;
    const reasons = (I18N[state.lang] || I18N.ru).lateReasons;
    grid.textContent = "";

    for (const item of reasons) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "reason-chip" + (state.lateReasonId === item.id ? " active" : "");
      btn.dataset.reasonId = item.id;

      const icon = document.createElement("span");
      icon.className = "reason-chip-icon";
      icon.textContent = item.icon;
      const lbl = document.createElement("span");
      lbl.className = "reason-chip-label";
      lbl.textContent = item.label;

      btn.appendChild(icon);
      btn.appendChild(lbl);
      btn.addEventListener("click", () => {
        state.lateReasonId = item.id;
        haptic("selection");
        renderLateReasonsGrid();
        const customWrap = $("lateCustomWrap");
        const isCustom = item.id === "custom";
        customWrap.classList.toggle("hidden", !isCustom);
        if (isCustom) {
          setTimeout(() => $("lateCustomInput")?.focus(), 100);
        }
      });
      grid.appendChild(btn);
    }

    $("lateCustomWrap").classList.toggle("hidden", state.lateReasonId !== "custom");
  }

  // =========================================================================
  // Leave / Absence / Lunch Sheet (Reason Cards + Duration Slider)
  // =========================================================================
  function getSelectedLeaveItem() {
    const list = (I18N[state.lang] || I18N.ru).leaveReasons;
    return list.find((r) => r.id === state.leaveReasonId) || list[0];
  }

  function updateLeaveSliderUI() {
    const item = getSelectedLeaveItem();
    const durSection = $("leaveDurationSection");
    const sliderBox = $("leaveSliderBox");
    const slider = $("leaveSlider");
    const submitBtnText = $("btnSubmitLeaveText");

    if (item.isLunch) {
      durSection.classList.add("hidden");
      if (submitBtnText) submitBtnText.textContent = tr("btnSubmitLunch");
    } else {
      durSection.classList.remove("hidden");
      sliderBox.classList.toggle("disabled", state.leaveNoTimer);
      if (slider) {
        slider.value = String(state.leaveMinutes);
        updateRangeFill(slider);
      }
      const valEl = $("leaveSliderValue");
      if (valEl) valEl.textContent = formatDuration(state.leaveMinutes);
      if (submitBtnText) submitBtnText.textContent = tr("btnSubmitLeave");
    }
  }

  function renderLeaveReasonsGrid() {
    const grid = $("leaveReasonsGrid");
    if (!grid) return;
    const list = (I18N[state.lang] || I18N.ru).leaveReasons;
    const freeMin = state.data?.schedule?.lunch_free_minutes || 30;
    grid.textContent = "";

    for (const item of list) {
      const card = document.createElement("button");
      card.type = "button";
      card.className = "leave-card" + (state.leaveReasonId === item.id ? " active" : "");
      card.dataset.leaveId = item.id;

      const top = document.createElement("div");
      top.className = "leave-card-top";
      const icon = document.createElement("span");
      icon.className = "leave-card-icon";
      icon.textContent = item.icon;
      const badge = document.createElement("span");
      badge.className = "leave-card-badge";
      badge.textContent = item.isLunch ? `${freeMin}m ${tr("freeTag")}` : item.badge;
      top.appendChild(icon);
      top.appendChild(badge);

      const title = document.createElement("span");
      title.className = "leave-card-title";
      title.textContent = item.title;
      const sub = document.createElement("span");
      sub.className = "leave-card-sub";
      sub.textContent = item.sub;

      card.appendChild(top);
      card.appendChild(title);
      card.appendChild(sub);

      card.addEventListener("click", () => {
        state.leaveReasonId = item.id;
        state.leaveMinutes = item.defaultMin;
        state.leaveNoTimer = false;
        const noTimerEl = $("leaveNoTimerToggle");
        if (noTimerEl) noTimerEl.checked = false;
        haptic("selection");
        renderLeaveReasonsGrid();
        updateLeaveSliderUI();
        if (item.id === "other") {
          setTimeout(() => $("leaveCommentInput")?.focus(), 100);
        }
      });

      grid.appendChild(card);
    }
  }

  // =========================================================================
  // Finish Shift Sheet Preview
  // =========================================================================
  function openFinishSheet() {
    const metrics = state.data?.metrics;
    const openAbs = state.data?.open_absence;

    $("finValArrival").textContent = metrics?.arrival_display || "—";
    $("finValWorked").textContent = metrics?.office_total_display || formatDuration(metrics?.total_worked_minutes || 0);
    $("finValAbsence").textContent = formatDuration(metrics?.total_absence_minutes || 0);

    const warn = $("finishOpenAbsWarn");
    if (openAbs) {
      warn.textContent = tr("finOpenAbsWarn");
      warn.classList.remove("hidden");
    } else {
      warn.classList.add("hidden");
    }
    openSheet("finishSheet");
  }

  // =========================================================================
  // Actions (API Mutations)
  // =========================================================================
  async function runAction(btnEl, fn) {
    if (state.busy) return;
    state.busy = true;
    if (btnEl) btnEl.classList.add("loading");
    try {
      await fn();
    } catch (err) {
      haptic("notify", "error");
      showToast(err && err.message ? err.message : tr("toastNetError"), "error");
    } finally {
      state.busy = false;
      if (btnEl) btnEl.classList.remove("loading");
    }
  }

  async function handleLanguageChange(newLang) {
    if (!I18N[newLang] || newLang === state.lang) return;
    state.lang = newLang;
    haptic("selection");
    applyStaticTranslations();
    renderHeader();
    if (state.data?.registered) {
      renderHeroAndHome();
      renderStatusTab();
      renderProfileTab();
    }
    try {
      const updated = await apiCall("language", { language: newLang });
      ingestState(updated);
      showToast(tr("toastLangUpdated"), "success");
    } catch (err) {
      showToast(err.message || tr("toastNetError"), "error");
    }
  }

  async function handleModeSelect(mode) {
    const vState = getVisualState();
    if (mode === "office" && vState === "office") {
      haptic("impact", "light");
      showToast(tr("toastAlreadyOffice"));
      return;
    }
    if (mode === "remote" && vState === "remote") {
      haptic("impact", "light");
      showToast(tr("toastAlreadyRemote"));
      return;
    }

    await runAction(null, async () => {
      haptic("impact", "medium");
      const res = await apiCall(mode);
      ingestState(res);
      const ar = res.action_result || {};
      if (mode === "office") {
        if (ar.switched_from_remote) triggerCelebration(tr("celebOfficeSwitch"), "emerald");
        else if (ar.resumed) triggerCelebration(tr("celebOfficeResume"), "emerald");
        else triggerCelebration(tr("celebOfficeStart"), "emerald");
      } else {
        if (ar.switched_from_office) triggerCelebration(tr("celebRemoteSwitch"), "ocean");
        else triggerCelebration(tr("celebRemoteStart"), "ocean");
      }
    });
  }

  async function handleSubmitLate() {
    const reasons = (I18N[state.lang] || I18N.ru).lateReasons;
    const picked = reasons.find((r) => r.id === state.lateReasonId) || reasons[0];
    let reasonText = picked.label;

    if (picked.id === "custom") {
      const customVal = ($("lateCustomInput")?.value || "").trim();
      if (!customVal) {
        haptic("notify", "warning");
        showToast(tr("toastNeedCustomReason"), "error");
        $("lateCustomInput")?.focus();
        return;
      }
      reasonText = customVal;
    }

    await runAction($("btnSubmitLate"), async () => {
      const res = await apiCall("late", {
        minutes: state.lateMinutes,
        reason: reasonText,
      });
      closeAllSheets(false);
      ingestState(res);
      triggerCelebration(tr("celebLate"), "amber");
    });
  }

  async function handleSubmitLeave() {
    const item = getSelectedLeaveItem();
    const comment = ($("leaveCommentInput")?.value || "").trim();

    if (item.id === "other" && !comment) {
      haptic("notify", "warning");
      showToast(tr("toastNeedCustomReason"), "error");
      $("leaveCommentInput")?.focus();
      return;
    }

    let reason = item.title;
    if (comment) {
      reason = item.id === "other" ? comment : `${item.title}: ${comment}`;
    }

    const expectedMinutes = item.isLunch
      ? state.data?.schedule?.lunch_free_minutes || 30
      : state.leaveNoTimer
      ? null
      : state.leaveMinutes;

    await runAction($("btnSubmitLeave"), async () => {
      const res = await apiCall("absence", {
        absence_type: item.type,
        is_lunch: item.isLunch,
        expected_minutes: expectedMinutes,
        reason,
      });
      if ($("leaveCommentInput")) $("leaveCommentInput").value = "";
      closeAllSheets(false);
      ingestState(res);
      triggerCelebration(item.isLunch ? tr("celebLunch") : tr("celebLeave"), "amber");
    });
  }

  async function handleReturnAction() {
    const vState = getVisualState();
    if (vState === "late_notice") {
      await handleModeSelect("office");
      return;
    }
    await runAction($("btnReturnNow"), async () => {
      const res = await apiCall("return");
      ingestState(res);
      triggerCelebration(tr("celebReturn"), "emerald");
    });
  }

  async function handleConfirmFinish() {
    await runAction($("btnConfirmFinish"), async () => {
      const res = await apiCall("finish");
      closeAllSheets(false);
      ingestState(res);
      triggerCelebration(tr("celebFinish"), "emerald");
    });
  }

  // =========================================================================
  // Onboarding Handlers
  // =========================================================================
  function isValidFullName(val) {
    const cleaned = val.trim().replace(/\s+/g, " ");
    if (cleaned.length < 3 || cleaned.length > 100 || cleaned.startsWith("/")) return false;
    const parts = cleaned.split(" ");
    if (parts.length < 2) return false;
    const alphaParts = parts.filter((p) => /\p{L}/u.test(p));
    return alphaParts.length >= 2;
  }

  function handleOnbContinue() {
    const raw = ($("onbFullNameInput")?.value || "").trim().replace(/\s+/g, " ");
    const errEl = $("onbNameError");
    if (!isValidFullName(raw)) {
      errEl.textContent = tr("onbNameError");
      errEl.classList.remove("hidden");
      haptic("notify", "warning");
      return;
    }
    errEl.classList.add("hidden");
    state.pendingName = raw;
    $("onbVerifyValue").textContent = raw;
    $("onbInputStep").classList.add("hidden");
    $("onbConfirmStep").classList.remove("hidden");
    haptic("selection");
  }

  function handleOnbEdit() {
    $("onbConfirmStep").classList.add("hidden");
    $("onbInputStep").classList.remove("hidden");
    $("onbFullNameInput")?.focus();
    haptic("selection");
  }

  async function handleOnbConfirm() {
    await runAction($("onbConfirmBtn"), async () => {
      const res = await apiCall("register", {
        full_name: state.pendingName,
        language: state.lang,
      });
      ingestState(res);
      triggerCelebration(tr("celebRegistered"), "emerald");
    });
  }

  // =========================================================================
  // Event Binding & Bootstrap
  // =========================================================================
  function bindEvents() {
    // Header + Onboarding + Profile language buttons
    document.querySelectorAll("#headerLangSwitch .lang-opt, #onbLangGrid .lang-card, #profLangGrid .lang-card").forEach((btn) => {
      btn.addEventListener("click", () => handleLanguageChange(btn.dataset.lang));
    });

    // Onboarding
    $("onbContinueBtn")?.addEventListener("click", handleOnbContinue);
    $("onbEditBtn")?.addEventListener("click", handleOnbEdit);
    $("onbConfirmBtn")?.addEventListener("click", handleOnbConfirm);
    $("onbFullNameInput")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        handleOnbContinue();
      }
    });

    // Bottom Navigation
    document.querySelectorAll("#bottomNav .nav-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        switchTab(btn.dataset.tab, Number(btn.dataset.index) || 0);
      });
    });

    // Mode Toggle (Office <-> Remote)
    $("btnModeOffice")?.addEventListener("click", () => handleModeSelect("office"));
    $("btnModeRemote")?.addEventListener("click", () => handleModeSelect("remote"));

    // Active absence return / arrived
    $("btnReturnNow")?.addEventListener("click", handleReturnAction);

    // Home action tiles
    $("tileStartOffice")?.addEventListener("click", () => handleModeSelect("office"));
    $("tileLate")?.addEventListener("click", () => {
      const openAbs = state.data?.open_absence;
      if (openAbs && openAbs.absence_type === "late" && openAbs.expected_minutes) {
        state.lateMinutes = Math.max(5, Math.min(120, Math.round(openAbs.expected_minutes / 5) * 5));
      }
      updateLateSliderUI();
      renderLateReasonsGrid();
      openSheet("lateSheet");
    });
    $("tileLeave")?.addEventListener("click", () => {
      renderLeaveReasonsGrid();
      updateLeaveSliderUI();
      openSheet("leaveSheet");
    });
    $("tileFinish")?.addEventListener("click", openFinishSheet);

    // Late slider + presets + submit
    $("lateSlider")?.addEventListener("input", (e) => {
      const next = Number(e.target.value) || 15;
      if (next !== state.lateMinutes) {
        state.lateMinutes = next;
        haptic("selection");
        updateLateSliderUI();
      }
    });
    document.querySelectorAll("#latePresetChips .preset-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        state.lateMinutes = Number(chip.dataset.min) || 15;
        haptic("selection");
        updateLateSliderUI();
      });
    });
    $("btnSubmitLate")?.addEventListener("click", handleSubmitLate);

    // Leave slider + no-timer toggle + submit
    $("leaveSlider")?.addEventListener("input", (e) => {
      const next = Number(e.target.value) || 30;
      if (next !== state.leaveMinutes) {
        state.leaveMinutes = next;
        haptic("selection");
        updateLeaveSliderUI();
      }
    });
    $("leaveNoTimerToggle")?.addEventListener("change", (e) => {
      state.leaveNoTimer = Boolean(e.target.checked);
      haptic("selection");
      updateLeaveSliderUI();
    });
    $("btnSubmitLeave")?.addEventListener("click", handleSubmitLeave);

    // Finish confirm
    $("btnConfirmFinish")?.addEventListener("click", handleConfirmFinish);

    // Sheet backdrop & close buttons
    $("sheetBackdrop")?.addEventListener("click", () => closeAllSheets(true));
    document.querySelectorAll("[data-close-sheet]").forEach((btn) => {
      btn.addEventListener("click", () => closeAllSheets(true));
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && state.openSheetId) {
        closeAllSheets(false);
      }
    });

    if (tg && tg.BackButton && typeof tg.BackButton.onClick === "function") {
      tg.BackButton.onClick(() => {
        if (state.openSheetId) closeAllSheets(true);
      });
    }

    // Refresh button in Status tab
    $("btnRefreshStatus")?.addEventListener("click", async () => {
      const btn = $("btnRefreshStatus");
      btn.classList.add("spinning");
      haptic("impact", "light");
      try {
        const fresh = await apiCall("state");
        ingestState(fresh);
        showToast(tr("toastRefreshed"), "success");
      } catch (err) {
        showToast(err.message || tr("toastNetError"), "error");
      } finally {
        setTimeout(() => btn.classList.remove("spinning"), 350);
      }
    });

    // Theme toggle button in Profile tab
    $("btnToggleTheme")?.addEventListener("click", () => {
      haptic("selection");
      applyTheme(state.theme === "dark" ? "light" : "dark", true);
    });
  }

  async function bootstrap() {
    if (tg) {
      try {
        tg.ready();
        tg.expand();
      } catch (_) {}
    }

    // Auto-detect browser language in Demo mode
    if (IS_DEMO) {
      const navLang = (navigator.language || "ru").slice(0, 2).toLowerCase();
      if (I18N[navLang]) {
        state.lang = navLang;
        demoStore.language = navLang;
      }
    }

    initTheme();
    bindEvents();
    applyStaticTranslations();

    try {
      const initial = await apiCall("state");
      ingestState(initial);
    } catch (err) {
      $("loadingView").classList.add("hidden");
      showToast(err.message || tr("toastNetError"), "error");
    }

    setInterval(updateLiveTick, 1000);
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
