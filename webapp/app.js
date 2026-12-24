/* Crowe Portal · Employee Mini App Client Controller
 * Features: Strict 3-step registration (Name -> Dept -> Position), Partial-day leave/remote,
 * Office exit "Will you return today?" (Yes/No -> Remote rest / Absent rest), Extra hours,
 * Bilingual Employee Guide modal (RU/RO/EN), Calendar, Text Assistant (no voice), and ?demo=1 preview mode.
 */
(function () {
  'use strict';

  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  if (tg) {
    try {
      tg.ready();
      tg.expand();
      if (typeof tg.disableVerticalSwipes === 'function') {
        tg.disableVerticalSwipes();
      }
    } catch (_) {}
  }

  function resetDocumentScroll() {
    try {
      if (window.scrollX !== 0 || window.scrollY !== 0) {
        window.scrollTo(0, 0);
      }
      if (document.documentElement.scrollLeft !== 0) document.documentElement.scrollLeft = 0;
      if (document.documentElement.scrollTop !== 0) document.documentElement.scrollTop = 0;
      if (document.body) {
        if (document.body.scrollLeft !== 0) document.body.scrollLeft = 0;
        if (document.body.scrollTop !== 0) document.body.scrollTop = 0;
      }
    } catch (_) {}
  }

  function syncViewportMetrics() {
    const root = document.documentElement;
    const vv = window.visualViewport;
    const vh = (vv && vv.height) || (tg && tg.viewportStableHeight) || window.innerHeight || 0;
    if (vh > 0) {
      root.style.setProperty('--app-vh', `${Math.round(vh)}px`);
    }
    const safeTop =
      ((tg && tg.safeAreaInset && Number(tg.safeAreaInset.top)) || 0) +
      ((tg && tg.contentSafeAreaInset && Number(tg.contentSafeAreaInset.top)) || 0);
    const safeBottom =
      ((tg && tg.safeAreaInset && Number(tg.safeAreaInset.bottom)) || 0) +
      ((tg && tg.contentSafeAreaInset && Number(tg.contentSafeAreaInset.bottom)) || 0);
    root.style.setProperty('--tg-js-safe-top', `${Math.max(0, Math.round(safeTop))}px`);
    root.style.setProperty('--tg-js-safe-bottom', `${Math.max(0, Math.round(safeBottom))}px`);
    resetDocumentScroll();
  }

  syncViewportMetrics();
  window.addEventListener('resize', syncViewportMetrics, { passive: true });
  if (window.visualViewport) {
    window.visualViewport.addEventListener('resize', syncViewportMetrics, { passive: true });
    window.visualViewport.addEventListener('scroll', resetDocumentScroll, { passive: true });
  }
  if (tg && typeof tg.onEvent === 'function') {
    try {
      tg.onEvent('viewportChanged', syncViewportMetrics);
      tg.onEvent('safeAreaChanged', syncViewportMetrics);
      tg.onEvent('contentSafeAreaChanged', syncViewportMetrics);
    } catch (_) {}
  }

  document.addEventListener('focusin', (e) => {
    resetDocumentScroll();
    requestAnimationFrame(resetDocumentScroll);
    setTimeout(resetDocumentScroll, 120);
    const target = e.target;
    if (
      target &&
      typeof target.matches === 'function' &&
      target.matches('input, textarea, select') &&
      typeof target.closest === 'function' &&
      target.closest('.modal-body')
    ) {
      setTimeout(() => {
        try {
          target.scrollIntoView({ block: 'nearest', inline: 'nearest' });
        } catch (_) {}
        resetDocumentScroll();
      }, 150);
    }
  });
  document.addEventListener('focusout', () => {
    resetDocumentScroll();
    requestAnimationFrame(resetDocumentScroll);
    setTimeout(() => {
      syncViewportMetrics();
      resetDocumentScroll();
    }, 120);
  });

  // iOS WKWebView overscroll boundary guard: block rubber-banding into empty void.
  let _touchStartX = 0;
  let _touchStartY = 0;
  document.addEventListener('touchstart', (e) => {
    if (!e.touches || e.touches.length !== 1) return;
    _touchStartX = e.touches[0].clientX;
    _touchStartY = e.touches[0].clientY;
  }, { passive: true });

  document.addEventListener('touchmove', (e) => {
    if (!e.touches || e.touches.length !== 1) return;
    const dx = e.touches[0].clientX - _touchStartX;
    const dy = e.touches[0].clientY - _touchStartY;
    let node = e.target;
    if (Math.abs(dx) > Math.abs(dy)) {
      while (node && node !== document.body && node !== document.documentElement) {
        if (node.matches && node.matches('.roster-filter-bar, .table-wrap')) {
          if (node.scrollWidth > node.clientWidth + 1) return;
        }
        node = node.parentElement;
      }
      e.preventDefault();
      return;
    }
    let scroller = null;
    while (node && node !== document.body && node !== document.documentElement) {
      if (node.nodeType === 1) {
        const cs = window.getComputedStyle(node);
        const oy = cs.overflowY;
        if ((oy === 'auto' || oy === 'scroll') && node.scrollHeight > node.clientHeight + 1) {
          scroller = node;
          break;
        }
      }
      node = node.parentElement;
    }
    if (!scroller) {
      e.preventDefault();
      return;
    }
    const atTop = scroller.scrollTop <= 0;
    const atBottom = scroller.scrollTop + scroller.clientHeight >= scroller.scrollHeight - 1;
    if ((dy > 0 && atTop) || (dy < 0 && atBottom)) {
      e.preventDefault();
    }
  }, { passive: false });

  const URL_PARAMS = new URLSearchParams(window.location.search);
  const DEMO_MODE = URL_PARAMS.get('demo') === '1';
  const DEMO_ONBOARDING = DEMO_MODE && URL_PARAMS.get('onboarding') === '1';

  const I18N = {
    ru: {
      brandSub: 'Учёт рабочего времени',
      navHome: 'Сегодня',
      navCalendar: 'Календарь',
      navHistory: 'Заявки и Extra',
      navHistoryShort: 'Заявки',
      navAssistant: 'Ассистент',
      navOffice: 'Команда / Офис',
      navOfficeShort: 'Команда',
      navInfo: 'Инструкция',
      navInvite: 'QR-приглашение',
      navAdminPortal: 'HR Админ-панель',
      btnInfoShort: 'Инструкция',
      backBtn: '← Назад',
      presetToday: 'Сегодня',
      presetTomorrow: 'Завтра',
      presetYesterday: 'Вчера',
      preset3Days: '3 дня',
      presetWeek: 'Неделя',
      monthsGen: ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'],
      calNotesTitle: 'Заметки на день',
      calNotePlaceholder: 'Напишите заметку на этот день...',
      addNoteBtn: 'Добавить',
      noNotes: 'На этот день заметок пока нет.',
      noteAddedToast: 'Заметка сохранена',
      noteDeletedToast: 'Заметка удалена',
      stepName: 'ФИО',
      stepDept: 'Департамент',
      stepPos: 'Должность',
      sumName: 'Сотрудник',
      sumDept: 'Департамент',
      sumPos: 'Должность',
      onbKicker: 'Crowe Portal · Регистрация сотрудника',
      onbTitle: 'Добро пожаловать в Crowe TimeTrack',
      onbSubtitle: 'Укажите Имя и Фамилию, выберите Департамент и Должность из корпоративного списка HR.',
      onbNameLabel: '1. Имя и Фамилия',
      onbDeptLabel: '2. Департамент (выбор из списка)',
      onbPosLabel: '3. Должность / функция',
      onbSubmit: 'Завершить регистрацию',
      selectDeptPlaceholder: '— Выберите департамент —',
      selectPosPlaceholder: '— Сначала выберите департамент —',
      selectPosChoose: '— Выберите должность —',
      errName: 'Укажите Имя и Фамилию (минимум два слова).',
      errDeptPos: 'Выберите департамент и должность из выпадающего списка.',
      categoriesHeading: 'Отклонения, удалёнка и Extra-часы',
      categoriesHint: 'Весь день, часть дня или доп. часы',
      catVacation: 'Отпуск',
      catVacationSub: 'Несколько дней / часть дня',
      catMedical: 'Больничный',
      catMedicalSub: 'Несколько дней / часть дня',
      catRemote: 'Удалёнка',
      catRemoteSub: 'Несколько дней / остаток дня',
      catExtra: 'Extra часы',
      catExtraSub: 'Сверхурочно / вых.',
      kpiWorked: 'Часы',
      kpiDays: 'Офис / Уд.',
      kpiDeducted: 'Вычеты',
      kpiExtra: 'Extra',
      todayExitsHeading: 'Выходы за сегодня',
      leavesHistoryTitle: 'Мои заявки (отпуск, удалёнка, больничный)',
      extraHistoryTitle: 'Мои Extra-часы (переработки)',
      assistantTitle: 'Текстовый ассистент',
      assistantSub: 'Выберите быструю команду ниже или напишите свободным текстом на RU / RO / EN.',
      assistantQuickTitle: 'Быстрые команды (нажмите — отправится сразу)',
      assistantQuickItems: [
        { label: 'Я на работе', prompt: 'Я пришёл на работу', tone: 'green' },
        { label: 'Я ушёл с работы', prompt: 'Я ушёл с работы', tone: 'rose' },
        { label: 'Вышел по работе (1 ч)', prompt: 'Вышел по работе на 1 час', tone: 'navy' },
        { label: 'Личный выход (30 мин)', prompt: 'Вышел по личным делам на 30 минут', tone: 'gold' },
        { label: 'Я вернулся в офис', prompt: 'Я вернулся на работу', tone: 'green' },
        { label: 'Завтра удалёнка', prompt: 'Завтра работаю удалённо', tone: 'navy' },
        { label: 'Остаток дня удалённо', prompt: 'Остаток дня работаю удалённо', tone: 'navy' },
        { label: 'Сегодня больничный', prompt: 'Сегодня я на больничном', tone: 'rose' },
        { label: 'Отпуск на 3 дня', prompt: 'Отпуск на 3 дня с завтрашнего дня', tone: 'gold' },
        { label: '+2 ч Extra сегодня', prompt: 'Добавить 2 часа Extra сегодня', tone: 'violet' },
      ],
      clearChat: 'Очистить',
      sendBtn: 'Отправить',
      officeRosterTitle: 'Кто в офисе и на удалёнке',
      rosterFilterAll: 'Все',
      rosterFilterOffice: 'В офисе',
      rosterFilterRemote: 'Удалённо',
      rosterFilterOut: 'Вышли',
      rosterFilterOther: 'Нет на месте',
      rosterSearchPlaceholder: 'Поиск сотрудника...',
      rosterAllDepts: 'Все департаменты',
      rosterEmpty: 'По выбранному фильтру сотрудники не найдены.',
      rosterUpdatedToast: 'Список команды обновлён',
      rosterYouTag: 'Вы',
      rosterStatusInOffice: 'В офисе',
      rosterStatusRemote: 'Удалённо',
      rosterStatusOutNow: 'Вышел',
      rosterStatusDeparted: 'Завершил день',
      rosterOutSince: 'Вышел в',
      rosterRemoteSince: 'Удалённо с',
      rosterRemoteLater: 'удалённо с',
      rosterUpdatedAt: 'обновлено',
      refreshBtn: 'Обновить',
      openAdminBtn: 'HR Портал',
      checkInBtn: 'Присутствую на работе',
      checkInBtnSub: 'Отметить приход в офис',
      checkOutBtn: 'Я ушёл',
      checkOutBtnSub: 'Завершить рабочий день',
      undoCheckOutBtn: 'Я ещё на работе',
      undoCheckOutBtnSub: 'Отменить завершение дня',
      exitBtn: 'Выход из офиса',
      exitBtnSub: 'Отлучиться / остаток удалённо',
      returnBtn: 'Я вернулся на работу',
      returnBtnSub: 'Продолжить рабочий день',
      timelineLbl: 'Хронология',
      outElapsedPrefix: 'Вне офиса с',
      onbNameHint: 'Укажите только настоящие Фамилию и Имя — без никнеймов, цифр и @username.',
      errNameFio: 'Введите только настоящие Фамилию и Имя через пробел (только буквы, без никнеймов, цифр и @username).',
      hoursToday: 'Сегодня',
      normSub: 'Норма {h} ч · {start}–{end}',
      arrivalLbl: 'Приход',
      departureLbl: 'Уход',
      partialLbl: 'Часть дня',
      remoteRestLbl: 'Удалённо с',
      extraLbl: 'Extra сегодня',
      noExits: 'Сегодня выходов из офиса не зафиксировано.',
      noLeaves: 'Заявок пока нет.',
      noExtra: 'Записей Extra-часов пока нет.',
      leaveScopeLabel: 'Формат дня',
      scopeFull: 'Несколько дней',
      scopePartial: 'Часть дня',
      scopeRest: 'Остаток дня',
      dateFrom: 'Дата с',
      dateTo: 'Дата по',
      timeFrom: 'Время с',
      timeTo: 'Время до',
      leaveRestHint: 'Будет зафиксирован остаток рабочего дня начиная с текущего времени до конца смены.',
      commentLabel: 'Комментарий (обязательно) *',
      errCommentRequired: 'Комментарий обязателен — укажите причину или детали (минимум 2 символа).',
      cancelBtn: 'Отмена',
      saveBtn: 'Сохранить',
      closeBtn: 'Понятно',
      deleteBtn: 'Удалить',
      exitModalTitle: 'Выход из офиса',
      exitReturnQuestion: 'Вернёшься ли ты сегодня на работу?',
      exitRetYes: 'Да, вернусь',
      exitRetNo: 'Нет, не вернусь',
      exitReasonLabel: 'Причина выхода',
      exitBusiness: 'По рабочим делам',
      exitBusinessDesc: 'Встречи, банк, госорганы — часы не вычитаются',
      exitPersonal: 'По личным делам',
      exitPersonalDesc: 'Таймер до возвращения или указанное время (вычет часов)',
      exitPersonalMode: 'Способ фиксации',
      exitModeNow: 'Выхожу сейчас',
      exitModeHours: 'Указать время',
      exitNoReturnLabel: 'Как зафиксировать остаток дня?',
      exitRemoteRest: 'Остаток дня работаю удалённо',
      exitRemoteRestDesc: 'Рабочий день продолжается из дома — часы сохраняются полностью',
      exitAbsentRest: 'Отсутствую до конца дня',
      exitAbsentRestDesc: 'Смена закрывается сейчас, остаток рабочего дня вычитается',
      confirmExitBtn: 'Зафиксировать выход',
      extraModalTitle: 'Extra — Дополнительные часы',
      extraDateLabel: 'Дата переработки',
      extraInputMode: 'Способ указания',
      extraByHours: 'Кол-во часов',
      extraByRange: 'Интервал (с — до)',
      extraHoursLabel: 'Часы (например, 2 или 1.5)',
      extraCommentLabel: 'Описание задачи / проект (обязательно) *',
      infoModalTitle: 'Инструкция по учёту рабочего времени',
      savedToast: 'Сохранено',
      returnedToast: 'Возвращение на работу зафиксировано',
      checkedInToast: 'Присутствие отмечено',
      checkedOutToast: 'Уход зафиксирован',
      unitH: 'ч',
      weekdays: ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'],
      months: ['Январь','Февраль','Март','Апрель','Май','Июнь','Июль','Август','Сентябрь','Октябрь','Ноябрь','Декабрь'],
      statusLabels: { present: 'Присутствует', remote: 'Удалённо', concediu: 'Отпуск', medical: 'Больничный', absent: 'Отсутствует', weekend: 'Выходной', no_data: 'Нет данных' },
      checkinStatuses: { auto: 'В работе (авто)', on_time: 'На месте', late: 'Немного опаздывает' },
      morningAutoPrompt: 'Мы начинаем отсчёт с {start}. Ты на месте или немного опаздываешь?',
      morningOnTimeBtn: 'На месте',
      morningLateBtn: 'Опаздываю',
      morningLateBanner: 'Статус: «Немного опаздывает» (~{eta}). Отметь, когда придёшь, или скорректируй время старта.',
      lateArrivedNowBtn: 'Я уже на месте',
      adjustStartBtn: 'Изменить время старта',
      lateEtaTitle: 'Немного опаздываю',
      adjustStartTitle: 'Фактическое время старта',
      lateEtaLabel: 'Примерно во сколько будешь на месте?',
      adjustStartLabel: 'Укажи фактическое время старта',
      expectedArrivalLbl: 'Ожид.',
      autoTag: 'авто',
      inProgressElapsed: 'В работе',
      morningConfirmedToast: 'Статус обновлён: «На месте»',
      lateSavedToast: 'Статус обновлён: «Немного опаздывает»',
      startAdjustedToast: 'Время старта обновлено',
      invalidTimeErr: 'Укажите корректное время (ЧЧ:ММ).',
      leaveTitles: { concediu: 'Отпуск', medical: 'Больничный', remote: 'Удалёнка', absent: 'Отсутствие' },
      guide: [
        { icon: 'clock', tone: 'green', title: 'Приход и уход', impact: 'Норма 8 ч', text: 'Нажмите «Присутствую на работе» в начале смены и «Я ушёл» (завершить рабочий день) в конце. Если нажали случайно — верните статус кнопкой «Я ещё на работе».' },
        { icon: 'briefcase', tone: 'navy', title: 'Выход по рабочим делам', impact: 'Без вычета', text: 'Встречи с клиентами, банк, налоговая или госорганы. Выберите «Да, вернусь → По рабочим делам», а по возвращении нажмите «Я вернулся на работу».' },
        { icon: 'exit', tone: 'gold', title: 'Личный выход и «Вернёшься сегодня?»', impact: 'Вычет / Удалёнка', text: 'Если вернётесь — личные часы вычитаются по таймеру или интервалу. Если не вернётесь — выберите «Остаток дня удалённо» (часы сохраняются) или «Отсутствую».' },
        { icon: 'sun', tone: 'blue', title: 'Отпуск, удалёнка и часть дня', impact: 'Дни / Часы', text: 'Для отпуска, удалёнки или больничного выберите «Несколько дней», «Часть дня» (точное время с — до) или «Остаток дня». Часы пересчитываются автоматически.' },
        { icon: 'medical', tone: 'rose', title: 'Больничный (несколько дней / часть дня)', impact: 'Табель HR', text: 'Оформляется через «Больничный» на 1 или несколько дней (с — по) либо часть дня при визите к врачу.' },
        { icon: 'zap', tone: 'violet', title: 'Extra — дополнительные часы', impact: '+ к учёту', text: 'Сверхурочную работу после смены или в выходной фиксируйте в «Extra (Доп. часы)» с датой, длительностью и кратким описанием задачи.' },
        { icon: 'note', tone: 'navy', title: 'Календарь, заметки и свайпы', impact: 'Удобство', text: 'Свайпайте влево/вправо или используйте нижнее меню для переключения вкладок. В «Календаре» нажмите на любой день, чтобы добавить личную заметку.' }
      ]
    },
    ro: {
      brandSub: 'Evidența timpului de lucru',
      navHome: 'Astăzi',
      navCalendar: 'Calendar',
      navHistory: 'Cereri & Extra',
      navHistoryShort: 'Cereri',
      navAssistant: 'Asistent',
      navOffice: 'Echipa / Birou',
      navOfficeShort: 'Echipa',
      navInfo: 'Instrucțiune',
      navInvite: 'Invitație QR',
      navAdminPortal: 'Panou HR Admin',
      btnInfoShort: 'Instrucțiune',
      backBtn: '← Înapoi',
      presetToday: 'Azi',
      presetTomorrow: 'Mâine',
      presetYesterday: 'Ieri',
      preset3Days: '3 zile',
      presetWeek: 'Săptămână',
      monthsGen: ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie', 'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie'],
      calNotesTitle: 'Notițe pentru zi',
      calNotePlaceholder: 'Scrieți o notiță pentru această zi...',
      addNoteBtn: 'Adaugă',
      noNotes: 'Nu există notițe pentru această zi.',
      noteAddedToast: 'Notița a fost salvată',
      noteDeletedToast: 'Notița a fost ștearsă',
      stepName: 'Nume',
      stepDept: 'Departament',
      stepPos: 'Funcție',
      sumName: 'Angajat',
      sumDept: 'Departament',
      sumPos: 'Funcție',
      onbKicker: 'Crowe Portal · Înregistrare angajat',
      onbTitle: 'Bine ați venit în Crowe TimeTrack',
      onbSubtitle: 'Introduceți Numele și prenumele, apoi alegeți Departamentul și Funcția din lista aprobată de HR.',
      onbNameLabel: '1. Nume și prenume',
      onbDeptLabel: '2. Departament (din listă)',
      onbPosLabel: '3. Funcție / poziție',
      onbSubmit: 'Finalizează înregistrarea',
      selectDeptPlaceholder: '— Selectați departamentul —',
      selectPosPlaceholder: '— Selectați mai întâi departamentul —',
      selectPosChoose: '— Selectați funcția —',
      errName: 'Introduceți Numele și prenumele (minim două cuvinte).',
      errDeptPos: 'Selectați departamentul și funcția din listă.',
      categoriesHeading: 'Concedii, distanță și ore Extra',
      categoriesHint: 'Toată ziua, o parte din zi sau ore suplimentare',
      catVacation: 'Concediu',
      catVacationSub: 'Zi / parte din zi',
      catMedical: 'Medical',
      catMedicalSub: '1+ zile / parte',
      catRemote: 'La distanță',
      catRemoteSub: 'Zi / restul zilei',
      catExtra: 'Ore Extra',
      catExtraSub: 'Suplimentar / week.',
      kpiWorked: 'Ore',
      kpiDays: 'Birou / Dist.',
      kpiDeducted: 'Rețineri',
      kpiExtra: 'Extra',
      todayExitsHeading: 'Ieșiri astăzi',
      leavesHistoryTitle: 'Cererile mele (concediu, distanță, medical)',
      extraHistoryTitle: 'Orele mele Extra',
      assistantTitle: 'Asistent text',
      assistantSub: 'Alegeți o comandă rapidă mai jos sau scrieți liber în RO / RU / EN.',
      assistantQuickTitle: 'Comenzi rapide (apăsați — se trimite imediat)',
      assistantQuickItems: [
        { label: 'Sunt la lucru', prompt: 'Am ajuns la lucru', tone: 'green' },
        { label: 'Am plecat', prompt: 'Am plecat de la lucru', tone: 'rose' },
        { label: 'Ieșire serviciu (1 h)', prompt: 'Ies în interes de serviciu 1 oră', tone: 'navy' },
        { label: 'Ieșire personală (30 min)', prompt: 'Ies în interes personal 30 minute', tone: 'gold' },
        { label: 'M-am întors', prompt: 'M-am întors la oficiu', tone: 'green' },
        { label: 'Mâine la distanță', prompt: 'Mâine lucrez la distanță', tone: 'navy' },
        { label: 'Restul zilei la distanță', prompt: 'Restul zilei lucrez la distanță', tone: 'navy' },
        { label: 'Medical astăzi', prompt: 'Astăzi sunt în concediu medical', tone: 'rose' },
        { label: 'Concediu 3 zile', prompt: 'Concediu 3 zile de mâine', tone: 'gold' },
        { label: '+2 h Extra azi', prompt: 'Adaugă 2 ore Extra astăzi', tone: 'violet' },
      ],
      clearChat: 'Curăță',
      sendBtn: 'Trimite',
      officeRosterTitle: 'Cine este la birou și remote',
      rosterFilterAll: 'Toți',
      rosterFilterOffice: 'La birou',
      rosterFilterRemote: 'Remote',
      rosterFilterOut: 'Ieșiți',
      rosterFilterOther: 'Absenți',
      rosterSearchPlaceholder: 'Căutare angajat...',
      rosterAllDepts: 'Toate departamentele',
      rosterEmpty: 'Nu există angajați pentru filtrul ales.',
      rosterUpdatedToast: 'Lista echipei a fost actualizată',
      rosterYouTag: 'Dvs.',
      rosterStatusInOffice: 'La birou',
      rosterStatusRemote: 'La distanță',
      rosterStatusOutNow: 'Ieșit',
      rosterStatusDeparted: 'Zi încheiată',
      rosterOutSince: 'Ieșit la',
      rosterRemoteSince: 'Remote de la',
      rosterRemoteLater: 'remote de la',
      rosterUpdatedAt: 'actualizat',
      refreshBtn: 'Actualizează',
      openAdminBtn: 'Portal HR',
      checkInBtn: 'Sunt la lucru',
      checkInBtnSub: 'Marchează sosirea',
      checkOutBtn: 'Am plecat',
      checkOutBtnSub: 'Încheie ziua de lucru',
      undoCheckOutBtn: 'Încă sunt la lucru',
      undoCheckOutBtnSub: 'Anulează plecarea',
      exitBtn: 'Ieșire din oficiu',
      exitBtnSub: 'Temporar / restul la distanță',
      returnBtn: 'M-am întors la lucru',
      returnBtnSub: 'Continuă ziua de lucru',
      timelineLbl: 'Cronologie',
      outElapsedPrefix: 'În afara oficiului din',
      onbNameHint: 'Introduceți doar Numele și Prenumele real — fără porecle, cifre sau @username.',
      errNameFio: 'Introduceți doar Numele și Prenumele real (doar litere, fără porecle, cifre sau @username).',
      hoursToday: 'Astăzi',
      normSub: 'Normă {h} h · {start}–{end}',
      arrivalLbl: 'Sosire',
      departureLbl: 'Plecare',
      partialLbl: 'Parte din zi',
      remoteRestLbl: 'La distanță de la',
      extraLbl: 'Extra astăzi',
      noExits: 'Nu sunt ieșiri înregistrate astăzi.',
      noLeaves: 'Nu aveți cereri salvate.',
      noExtra: 'Nu aveți ore Extra salvate.',
      leaveScopeLabel: 'Tipul zilei',
      scopeFull: 'Mai multe zile',
      scopePartial: 'O parte din zi',
      scopeRest: 'Restul zilei',
      dateFrom: 'Data de la',
      dateTo: 'Data până la',
      timeFrom: 'Ora de la',
      timeTo: 'Ora până la',
      leaveRestHint: 'Se înregistrează restul zilei de lucru începând cu ora curentă până la finalul programului.',
      commentLabel: 'Comentariu (obligatoriu) *',
      errCommentRequired: 'Comentariul este obligatoriu — indicați motivul sau detaliile (minim 2 caractere).',
      cancelBtn: 'Anulare',
      saveBtn: 'Salvează',
      closeBtn: 'Am înțeles',
      deleteBtn: 'Șterge',
      exitModalTitle: 'Ieșire din oficiu',
      exitReturnQuestion: 'Te întorci astăzi la lucru?',
      exitRetYes: 'Da, revin astăzi',
      exitRetNo: 'Nu, nu mai revin',
      exitReasonLabel: 'Motivul ieșirii',
      exitBusiness: 'În interes de serviciu',
      exitBusinessDesc: 'Întâlniri, bancă, instituții — orele nu se rețin',
      exitPersonal: 'În interes personal',
      exitPersonalDesc: 'Cronometru până la revenire sau interval orar (se rețin orele)',
      exitPersonalMode: 'Mod de înregistrare',
      exitModeNow: 'Ies acum',
      exitModeHours: 'Indică intervalul',
      exitNoReturnLabel: 'Cum înregistrăm restul zilei?',
      exitRemoteRest: 'Restul zilei lucrez la distanță',
      exitRemoteRestDesc: 'Ziua continuă de acasă — orele rămân integrale',
      exitAbsentRest: 'Absent până la finalul zilei',
      exitAbsentRestDesc: 'Programul se închide acum, restul orelor se rețin',
      confirmExitBtn: 'Înregistrează ieșirea',
      extraModalTitle: 'Extra — Ore suplimentare',
      extraDateLabel: 'Data',
      extraInputMode: 'Mod de introducere',
      extraByHours: 'Număr de ore',
      extraByRange: 'Interval (de la — până la)',
      extraHoursLabel: 'Ore (de ex. 2 sau 1.5)',
      extraCommentLabel: 'Descriere / proiect (obligatoriu) *',
      infoModalTitle: 'Instrucțiune privind evidența timpului',
      savedToast: 'Salvat',
      returnedToast: 'Revenirea la lucru a fost înregistrată',
      checkedInToast: 'Prezența a fost marcată',
      checkedOutToast: 'Plecarea a fost înregistrată',
      unitH: 'h',
      weekdays: ['Lu', 'Ma', 'Mi', 'Jo', 'Vi', 'Sâ', 'Du'],
      months: ['Ianuarie','Februarie','Martie','Aprilie','Mai','Iunie','Iulie','August','Septembrie','Octombrie','Noiembrie','Decembrie'],
      statusLabels: { present: 'Prezent', remote: 'La distanță', concediu: 'Concediu', medical: 'Medical', absent: 'Absent', weekend: 'Weekend', no_data: 'Fără date' },
      checkinStatuses: { auto: 'În lucru (auto)', on_time: 'La birou', late: 'Întârzie puțin' },
      morningAutoPrompt: 'Începem pontajul de la {start}. Ești la birou sau întârzii puțin?',
      morningOnTimeBtn: 'La birou',
      morningLateBtn: 'Întârzii',
      morningLateBanner: 'Status: «Întârzie puțin» (~{eta}). Confirmă când ajungi sau corectează ora reală de start.',
      lateArrivedNowBtn: 'Am ajuns la birou',
      adjustStartBtn: 'Modifică ora de start',
      lateEtaTitle: 'Întârzii puțin',
      adjustStartTitle: 'Ora reală de start',
      lateEtaLabel: 'Aproximativ la ce oră vei ajunge?',
      adjustStartLabel: 'Indică ora reală de start',
      expectedArrivalLbl: 'Est.',
      autoTag: 'auto',
      inProgressElapsed: 'În lucru',
      morningConfirmedToast: 'Status actualizat: «La birou»',
      lateSavedToast: 'Status actualizat: «Întârzie puțin»',
      startAdjustedToast: 'Ora de start a fost actualizată',
      invalidTimeErr: 'Introduceți o oră validă (HH:MM).',
      leaveTitles: { concediu: 'Concediu', medical: 'Medical', remote: 'La distanță', absent: 'Absență' },
      guide: [
        { icon: 'clock', tone: 'green', title: 'Sosire și plecare', impact: 'Normă 8 h', text: 'Apăsați «Sunt la lucru» la începutul programului și «Am plecat» la final. Puteți reveni oricând cu «Încă sunt la lucru».' },
        { icon: 'briefcase', tone: 'navy', title: 'Ieșire în interes de serviciu', impact: 'Fără rețineri', text: 'Pentru întâlniri cu clienții, bancă sau instituții. Orele nu se rețin; la întoarcere apăsați «M-am întors la lucru».' },
        { icon: 'exit', tone: 'gold', title: 'Ieșire personală și «Te întorci?»', impact: 'Reținere / Dist.', text: 'Dacă reveniți — cronometru sau interval. Dacă nu reveniți — alegeți «Restul zilei la distanță» (ore păstrate) sau «Absent».' },
        { icon: 'sun', tone: 'blue', title: 'Concediu, distanță și parte din zi', impact: 'Zi / Ore', text: 'Selectați «Toată ziua», «O parte din zi» (de la — până la) sau «Restul zilei». Orele se recalculează automat.' },
        { icon: 'medical', tone: 'rose', title: 'Concediu medical (1+ zile)', impact: 'Pontaj HR', text: 'Se marchează din «Medical» pentru 1 zi, interval de date sau parte din zi pentru vizită medicală.' },
        { icon: 'zap', tone: 'violet', title: 'Extra — ore suplimentare', impact: '+ la pontaj', text: 'Munca peste program sau în weekend se înregistrează în «Extra» cu data, orele și un comentariu scurt.' },
        { icon: 'note', tone: 'navy', title: 'Calendar, notițe și glisare', impact: 'Navigare', text: 'Glisați stânga/dreapta sau folosiți bara de jos. În Calendar, apăsați pe o zi pentru a salva notițe.' }
      ]
    },
    en: {
      brandSub: 'Time & Attendance',
      navHome: 'Today',
      navCalendar: 'Calendar',
      navHistory: 'Requests & Extra',
      navHistoryShort: 'Requests',
      navAssistant: 'Assistant',
      navOffice: 'Team / Office',
      navOfficeShort: 'Team',
      navInfo: 'Guide',
      navInvite: 'QR Invite',
      navAdminPortal: 'HR Admin Panel',
      btnInfoShort: 'Guide',
      backBtn: '← Back',
      presetToday: 'Today',
      presetTomorrow: 'Tomorrow',
      presetYesterday: 'Yesterday',
      preset3Days: '3 days',
      presetWeek: 'Week',
      monthsGen: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
      calNotesTitle: 'Day Notes',
      calNotePlaceholder: 'Write a note for this day...',
      addNoteBtn: 'Add',
      noNotes: 'No notes for this day yet.',
      noteAddedToast: 'Note saved',
      noteDeletedToast: 'Note deleted',
      stepName: 'Full Name',
      stepDept: 'Department',
      stepPos: 'Position',
      sumName: 'Employee',
      sumDept: 'Department',
      sumPos: 'Position',
      onbKicker: 'Crowe Portal · Employee Onboarding',
      onbTitle: 'Welcome to Crowe TimeTrack',
      onbSubtitle: 'Enter your Full Name, then select your Department and Position from the HR directory.',
      onbNameLabel: '1. Full Name',
      onbDeptLabel: '2. Department (dropdown)',
      onbPosLabel: '3. Position / Role',
      onbSubmit: 'Complete Registration',
      selectDeptPlaceholder: '— Select department —',
      selectPosPlaceholder: '— Select department first —',
      selectPosChoose: '— Select position —',
      errName: 'Please enter First and Last name (at least two words).',
      errDeptPos: 'Please select a valid department and position from the list.',
      categoriesHeading: 'Leaves, Remote & Extra Hours',
      categoriesHint: 'Full day, partial day, or overtime',
      catVacation: 'Vacation',
      catVacationSub: 'Multiple days / partial',
      catMedical: 'Sick Leave',
      catMedicalSub: 'Multiple days / partial',
      catRemote: 'Remote',
      catRemoteSub: 'Multiple days / rest of day',
      catExtra: 'Extra Hours',
      catExtraSub: 'Overtime / weekend',
      kpiWorked: 'Hours',
      kpiDays: 'Office / Rem.',
      kpiDeducted: 'Deducted',
      kpiExtra: 'Extra',
      todayExitsHeading: 'Exits Today',
      leavesHistoryTitle: 'My Requests (Vacation, Remote, Sick)',
      extraHistoryTitle: 'My Extra Hours (Overtime)',
      assistantTitle: 'Text Assistant',
      assistantSub: 'Pick a quick command below or write naturally in EN / RO / RU.',
      assistantQuickTitle: 'Quick commands (tap to send instantly)',
      assistantQuickItems: [
        { label: 'Check In', prompt: 'I arrived at work', tone: 'green' },
        { label: 'Left Work', prompt: 'I left work for today', tone: 'rose' },
        { label: 'Business Exit (1h)', prompt: 'Business exit for 1 hour', tone: 'navy' },
        { label: 'Personal Exit (30m)', prompt: 'Personal exit for 30 minutes', tone: 'gold' },
        { label: 'Back at Office', prompt: 'I returned to the office', tone: 'green' },
        { label: 'Remote Tomorrow', prompt: 'Working remote tomorrow', tone: 'navy' },
        { label: 'Remote Rest of Day', prompt: 'Working remote for the rest of the day', tone: 'navy' },
        { label: 'Sick Leave Today', prompt: 'Sick leave today', tone: 'rose' },
        { label: 'Vacation 3 Days', prompt: 'Vacation for 3 days starting tomorrow', tone: 'gold' },
        { label: '+2h Extra Today', prompt: 'Add 2 Extra hours today', tone: 'violet' },
      ],
      clearChat: 'Clear',
      sendBtn: 'Send',
      officeRosterTitle: 'Who is in Office & Remote',
      rosterFilterAll: 'All',
      rosterFilterOffice: 'In Office',
      rosterFilterRemote: 'Remote',
      rosterFilterOut: 'Stepped Out',
      rosterFilterOther: 'Away',
      rosterSearchPlaceholder: 'Search employee...',
      rosterAllDepts: 'All departments',
      rosterEmpty: 'No employees match the selected filter.',
      rosterUpdatedToast: 'Team list updated',
      rosterYouTag: 'You',
      rosterStatusInOffice: 'In Office',
      rosterStatusRemote: 'Remote',
      rosterStatusOutNow: 'Stepped Out',
      rosterStatusDeparted: 'Finished',
      rosterOutSince: 'Out since',
      rosterRemoteSince: 'Remote since',
      rosterRemoteLater: 'remote from',
      rosterUpdatedAt: 'updated',
      refreshBtn: 'Refresh',
      openAdminBtn: 'HR Portal',
      checkInBtn: 'Check In (At Work)',
      checkInBtnSub: 'Mark shift arrival',
      checkOutBtn: 'Leave',
      checkOutBtnSub: 'End your workday',
      undoCheckOutBtn: 'Still at Work',
      undoCheckOutBtnSub: 'Cancel departure',
      exitBtn: 'Step Out of Office',
      exitBtnSub: 'Temporary / remote rest',
      returnBtn: 'I Returned to Work',
      returnBtnSub: 'Continue workday',
      timelineLbl: 'Timeline',
      outElapsedPrefix: 'Out of office since',
      onbNameHint: 'Enter your real First and Last Name only — no nicknames, digits, or @handles.',
      errNameFio: 'Please enter only your real First and Last Name (letters only, no nicknames, digits, or @handles).',
      hoursToday: 'Today',
      normSub: 'Norm {h} h · {start}–{end}',
      arrivalLbl: 'Arrival',
      departureLbl: 'Departure',
      partialLbl: 'Partial day',
      remoteRestLbl: 'Remote from',
      extraLbl: 'Extra today',
      noExits: 'No office exits logged today.',
      noLeaves: 'No requests yet.',
      noExtra: 'No Extra hours logged yet.',
      leaveScopeLabel: 'Day Scope',
      scopeFull: 'Multiple Days',
      scopePartial: 'Partial Day',
      scopeRest: 'Rest of Day',
      dateFrom: 'From date',
      dateTo: 'To date',
      timeFrom: 'From time',
      timeTo: 'To time',
      leaveRestHint: 'Logs the rest of the workday from now until end of shift.',
      commentLabel: 'Comment (required) *',
      errCommentRequired: 'A comment is required — please enter a reason or details (min. 2 characters).',
      cancelBtn: 'Cancel',
      saveBtn: 'Save',
      closeBtn: 'Got it',
      deleteBtn: 'Delete',
      exitModalTitle: 'Step Out of Office',
      exitReturnQuestion: 'Will you return to work today?',
      exitRetYes: 'Yes, returning',
      exitRetNo: 'No, not returning',
      exitReasonLabel: 'Exit Reason',
      exitBusiness: 'Work Business',
      exitBusinessDesc: 'Client meetings, bank, official errands — no deduction',
      exitPersonal: 'Personal Reasons',
      exitPersonalDesc: 'Live timer until return or fixed time range (deducted)',
      exitPersonalMode: 'Tracking Mode',
      exitModeNow: 'Leaving now',
      exitModeHours: 'Set time range',
      exitNoReturnLabel: 'How should we log the rest of the day?',
      exitRemoteRest: 'Work remotely for the rest of the day',
      exitRemoteRestDesc: 'Full paid working day preserved',
      exitAbsentRest: 'Absent for the rest of the day',
      exitAbsentRestDesc: 'Shift ends now, remaining hours are deducted',
      confirmExitBtn: 'Log Exit',
      extraModalTitle: 'Extra — Overtime Hours',
      extraDateLabel: 'Date',
      extraInputMode: 'Input Mode',
      extraByHours: 'Total Hours',
      extraByRange: 'Time Range (from — to)',
      extraHoursLabel: 'Hours (e.g. 2 or 1.5)',
      extraCommentLabel: 'Task / project note (required) *',
      infoModalTitle: 'Time Tracking Employee Guide',
      savedToast: 'Saved',
      returnedToast: 'Return to work logged',
      checkedInToast: 'Checked in at work',
      checkedOutToast: 'Departure logged',
      unitH: 'h',
      weekdays: ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'],
      months: ['January','February','March','April','May','June','July','August','September','October','November','December'],
      statusLabels: { present: 'Present', remote: 'Remote', concediu: 'Vacation', medical: 'Sick Leave', absent: 'Absent', weekend: 'Weekend', no_data: 'No Data' },
      checkinStatuses: { auto: 'At work (auto)', on_time: 'At work', late: 'Running late' },
      morningAutoPrompt: 'We are starting work tracking from {start}. Are you at work or running a bit late?',
      morningOnTimeBtn: 'At work',
      morningLateBtn: 'Running late',
      morningLateBanner: 'Status: "Running late" (~{eta}). Confirm when you arrive or adjust your actual start time.',
      lateArrivedNowBtn: "I've arrived",
      adjustStartBtn: 'Adjust start time',
      lateEtaTitle: 'Running late',
      adjustStartTitle: 'Actual start time',
      lateEtaLabel: 'Roughly what time will you arrive?',
      adjustStartLabel: 'Enter actual start time',
      expectedArrivalLbl: 'ETA',
      autoTag: 'auto',
      inProgressElapsed: 'Active',
      morningConfirmedToast: 'Status updated: "At work"',
      lateSavedToast: 'Status updated: "Running late"',
      startAdjustedToast: 'Start time updated',
      invalidTimeErr: 'Please enter a valid time (HH:MM).',
      leaveTitles: { concediu: 'Vacation', medical: 'Sick Leave', remote: 'Remote', absent: 'Absence' },
      guide: [
        { icon: 'clock', tone: 'green', title: 'Check-In & Check-Out', impact: '8h Norm', text: 'Tap "Check In" at shift start and "Leave" when finishing. You can revert with "Still at Work" anytime.' },
        { icon: 'briefcase', tone: 'navy', title: 'Work Business Exit', impact: 'No deduction', text: 'Client meetings, bank visits, or official errands. Tap "I Returned to Work" when back in the office.' },
        { icon: 'exit', tone: 'gold', title: 'Personal Exit & "Returning today?"', impact: 'Deduct / Remote', text: 'If returning, track by live timer or interval. If not returning, choose "Rest of day remote" (hours kept) or "Absent".' },
        { icon: 'sun', tone: 'blue', title: 'Vacation, Remote & Partial Day', impact: 'Day / Hours', text: 'Select Full Day, Partial Day (exact hours), or Rest of Day Remote. Worked hours update automatically.' },
        { icon: 'medical', tone: 'rose', title: 'Sick Leave (1+ days)', impact: 'HR Timesheet', text: 'Log via "Sick Leave" for 1 day, a date range, or a partial day medical appointment.' },
        { icon: 'zap', tone: 'violet', title: 'Extra Hours (Overtime)', impact: '+ Overtime', text: 'Record after-hours or weekend overtime with date, duration, and brief project description.' },
        { icon: 'note', tone: 'navy', title: 'Calendar, Notes & Swipes', impact: 'Navigation', text: 'Swipe left/right or tap bottom tabs to switch screens. Tap any calendar day to add personal notes.' }
      ]
    }
  };

  const DEFAULT_ORG_CATALOG = [
    {
      key: 'managing_partner',
      names: { ru: 'Кабинет Управляющего партнёра', ro: 'Cabinetul Managing Partner', en: 'Managing Partner Office' },
      short_names: { ru: 'Упр. партнёр', ro: 'Managing Partner', en: 'Managing Partner' },
      positions: [
        { key: 'managing_partner', names: { ru: 'Управляющий партнёр', ro: 'Managing Partner', en: 'Managing Partner' } },
        { key: 'personal_assistant', names: { ru: 'Персональный ассистент', ro: 'Asistent personal', en: 'Personal Assistant' } },
        { key: 'lawyer_assistant', names: { ru: 'Помощник юриста', ro: 'Asistent juridic', en: 'Lawyer Assistant' } }
      ]
    },
    {
      key: 'legal',
      names: { ru: 'Юридический отдел', ro: 'Departamentul Juridic', en: 'Legal Department' },
      short_names: { ru: 'Юристы', ro: 'Juriști', en: 'Legal' },
      positions: [
        { key: 'head_legal_senior_lawyer', names: { ru: 'Руководитель юротдела, старший юрист', ro: 'Șef secție juridică, Jurist senior', en: 'Head of Legal Section, Senior Lawyer' } },
        { key: 'junior_lawyer', names: { ru: 'Младший юрист', ro: 'Jurist junior', en: 'Junior Lawyer' } },
        { key: 'lawyer_assistant', names: { ru: 'Помощник юриста', ro: 'Asistent juridic', en: 'Lawyer Assistant' } }
      ]
    },
    {
      key: 'accounting',
      names: { ru: 'Бухгалтерия и финансы', ro: 'Contabilitate și Finanțe', en: 'Accounting & Finance' },
      short_names: { ru: 'Бухгалтерия', ro: 'Contabilitate', en: 'Accounting' },
      positions: [
        { key: 'accountant', names: { ru: 'Бухгалтер', ro: 'Contabil', en: 'Accountant' } },
        { key: 'accountant_assistant', names: { ru: 'Помощник бухгалтера', ro: 'Asistent contabil', en: 'Accountant Assistant' } }
      ]
    },
    {
      key: 'sales_marketing',
      names: { ru: 'Продажи и маркетинг', ro: 'Vânzări și Marketing', en: 'Sales & Marketing' },
      short_names: { ru: 'Продажи', ro: 'Vânzări', en: 'Sales' },
      positions: [
        { key: 'key_account_director', names: { ru: 'Директор по работе с клиентами', ro: 'Director clienți cheie', en: 'Key Account Director' } },
        { key: 'project_manager', names: { ru: 'Менеджер проектов', ro: 'Manager de proiect', en: 'Project Manager' } }
      ]
    },
    {
      key: 'administrative',
      names: { ru: 'Администрация и HR', ro: 'Administrație și HR', en: 'Administration & HR' },
      short_names: { ru: 'Администрация', ro: 'Administrație', en: 'Administration' },
      positions: [
        { key: 'chief_admin_officer_advocate', names: { ru: 'Административный директор, адвокат', ro: 'Director administrativ, Avocat', en: 'Chief Administrative Officer, Advocate' } },
        { key: 'office_manager', names: { ru: 'Офис-менеджер', ro: 'Office Manager', en: 'Office Manager' } },
        { key: 'hr_manager', names: { ru: 'HR-менеджер', ro: 'Manager Resurse Umane', en: 'HR Manager' } },
        { key: 'financial_investment_consultant', names: { ru: 'Финансовый и инвестиционный консультант', ro: 'Consultant financiar și investiții', en: 'Financial & Investment Consultant' } }
      ]
    },
    {
      key: 'it',
      names: { ru: 'IT-департамент', ro: 'Departamentul IT', en: 'IT Department' },
      short_names: { ru: 'IT', ro: 'IT', en: 'IT' },
      positions: [
        { key: 'it_project_manager', names: { ru: 'IT-менеджер проектов', ro: 'Manager proiecte IT', en: 'IT Project Manager' } },
        { key: 'it_specialist', names: { ru: 'IT-специалист', ro: 'Specialist IT', en: 'IT Specialist' } }
      ]
    }
  ];

  const state = {
    lang: localStorage.getItem('crowe_app_lang') || 'ru',
    theme: localStorage.getItem('crowe_app_theme') || 'light',
    activeTab: 'tabHome',
    data: null,
    calYear: new Date().getFullYear(),
    calMonth: new Date().getMonth() + 1,
    selectedCalDate: null,
    leaveScope: 'full',
    exitWillReturn: true,
    exitPmode: 'now',
    extraMode: 'hours',
    rosterFilter: 'all',
    rosterSearch: '',
    rosterDept: 'all',
    toastTimer: null,
    initData: tg && tg.initData ? tg.initData : '',
  };

  function tr(key) {
    const d = I18N[state.lang] || I18N.ru;
    return d[key] !== undefined ? d[key] : (I18N.ru[key] || key);
  }

  function $(id) { return document.getElementById(id); }

  function showToast(msg, isErr) {
    const el = $('toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.toggle('error', !!isErr);
    el.classList.remove('hidden');
    clearTimeout(state.toastTimer);
    state.toastTimer = setTimeout(() => el.classList.add('hidden'), 3000);
  }

  function initials(name) {
    const parts = String(name || 'CR').trim().split(/\s+/).filter(Boolean);
    if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase();
    return (parts[0] || 'CR').slice(0, 2).toUpperCase();
  }

  function labelFromObj(obj, useShort) {
    if (!obj) return '';
    const dict = (useShort && obj.short_names) ? obj.short_names : (obj.names || obj.labels);
    if (dict && typeof dict === 'object') {
      return dict[state.lang] || dict.ru || dict.ro || dict.en || obj.label || obj.key || '';
    }
    return obj.label || obj.key || '';
  }

  function todayIso() {
    if (state.data && state.data.schedule && state.data.schedule.today_date) {
      return state.data.schedule.today_date;
    }
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }

  function applyTheme(theme) {
    state.theme = theme === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', state.theme);
    localStorage.setItem('crowe_app_theme', state.theme);
    $('iconMoon')?.classList.toggle('hidden', state.theme === 'dark');
    $('iconSun')?.classList.toggle('hidden', state.theme !== 'dark');
  }

  function createGuideIconSvg(iconName) {
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('width', '18');
    svg.setAttribute('height', '18');
    svg.setAttribute('fill', 'none');
    svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', '2.1');
    svg.setAttribute('stroke-linecap', 'round');
    svg.setAttribute('stroke-linejoin', 'round');
    const add = (tag, attrs) => {
      const el = document.createElementNS(ns, tag);
      Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, String(v)));
      svg.appendChild(el);
    };
    if (iconName === 'clock') {
      add('circle', { cx: 12, cy: 12, r: 9 });
      add('polyline', { points: '12 7 12 12 15.5 14' });
    } else if (iconName === 'briefcase') {
      add('rect', { x: 2, y: 7, width: 20, height: 14, rx: 2 });
      add('path', { d: 'M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2' });
    } else if (iconName === 'exit') {
      add('path', { d: 'M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4' });
      add('polyline', { points: '16 17 21 12 16 7' });
      add('line', { x1: 21, y1: 12, x2: 9, y2: 12 });
    } else if (iconName === 'sun') {
      add('circle', { cx: 12, cy: 12, r: 4 });
      add('path', { d: 'M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41' });
    } else if (iconName === 'medical') {
      add('rect', { x: 3, y: 3, width: 18, height: 18, rx: 4 });
      add('path', { d: 'M12 7v10M7 12h10' });
    } else if (iconName === 'zap') {
      add('polygon', { points: '13 2 3 14 12 14 11 22 21 10 12 10 13 2' });
    } else {
      add('rect', { x: 3, y: 4, width: 18, height: 18, rx: 3 });
      add('line', { x1: 8, y1: 2, x2: 8, y2: 6 });
      add('line', { x1: 16, y1: 2, x2: 16, y2: 6 });
      add('line', { x1: 3, y1: 10, x2: 21, y2: 10 });
    }
    return svg;
  }

  function applyLanguageTexts() {
    document.documentElement.lang = state.lang;
    $('sidebarBrandSub').textContent = tr('brandSub');
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const k = el.getAttribute('data-i18n');
      if (k && typeof tr(k) === 'string') el.textContent = tr(k);
    });
    const activeCode = $('langActiveCode');
    if (activeCode) activeCode.textContent = state.lang.toUpperCase();
    document.querySelectorAll('#langPopoverMenu .lang-opt-btn').forEach((b) => {
      const isAct = b.dataset.lang === state.lang;
      b.classList.toggle('active', isAct);
      b.setAttribute('aria-selected', isAct ? 'true' : 'false');
    });
    $('onbKicker').textContent = tr('onbKicker');
    $('onbTitle').textContent = tr('onbTitle');
    $('onbSubtitle').textContent = tr('onbSubtitle');
    $('onbNameLabel').textContent = tr('onbNameLabel');
    $('onbDeptLabel').textContent = tr('onbDeptLabel');
    $('onbPosLabel').textContent = tr('onbPosLabel');
    $('onbSubmitBtn').textContent = tr('onbSubmit');
    $('btnReturnToWork').textContent = tr('returnBtn');
    $('heroHoursLabel').textContent = tr('hoursToday');
    $('exitModalTitle').textContent = tr('exitModalTitle');
    $('extraModalTitle').textContent = tr('extraModalTitle');
    $('infoModalTitle').textContent = tr('infoModalTitle');

    renderAssistantQuickActions();
    const noteInp = $('calNoteInput');
    if (noteInp) noteInp.placeholder = tr('calNotePlaceholder');
    const rosterInp = $('rosterSearchInput');
    if (rosterInp) rosterInp.placeholder = tr('rosterSearchPlaceholder');

    // Guide modal body with crisp SVG icon badges (safe DOM)
    const guideMount = $('infoGuideBody');
    if (guideMount) {
      guideMount.textContent = '';
      (tr('guide') || []).forEach((item) => {
        const box = document.createElement('div');
        box.className = 'guide-item';

        const iconWrap = document.createElement('div');
        iconWrap.className = `guide-icon ${item.tone || 'navy'}`;
        iconWrap.appendChild(createGuideIconSvg(item.icon || 'clock'));

        const content = document.createElement('div');
        content.className = 'guide-content';

        const headRow = document.createElement('div');
        headRow.className = 'guide-head-row';
        const h4 = document.createElement('h4');
        h4.textContent = item.title;
        headRow.appendChild(h4);
        if (item.impact) {
          const imp = document.createElement('span');
          imp.className = 'guide-impact';
          imp.textContent = item.impact;
          headRow.appendChild(imp);
        }

        const p = document.createElement('p');
        p.textContent = item.text;
        content.append(headRow, p);
        box.append(iconWrap, content);
        guideMount.appendChild(box);
      });
    }

    const activeBtn = document.querySelector(`#sidebarNav .nav-item[data-tab="${state.activeTab}"] span`);
    if (activeBtn && $('topbarTitle')) $('topbarTitle').textContent = activeBtn.textContent;

    if (state.data) {
      populateOnboardingCatalog();
      renderAll();
    }
  }

  function getCatalog() {
    return (state.data && Array.isArray(state.data.org_catalog) && state.data.org_catalog.length)
      ? state.data.org_catalog
      : DEFAULT_ORG_CATALOG;
  }

  function findDeptLabel(deptKey, useShort) {
    const d = getCatalog().find((x) => x.key === deptKey);
    return d ? labelFromObj(d, useShort) : '';
  }

  function findPosLabel(deptKey, posKey) {
    const d = getCatalog().find((x) => x.key === deptKey);
    if (!d) return '';
    const p = (d.positions || []).find((x) => x.key === posKey);
    return p ? labelFromObj(p) : '';
  }

  function populateOnboardingCatalog() {
    const deptSel = $('onbDeptSelect');
    const posSel = $('onbPosSelect');
    if (!deptSel || !posSel) return;
    const prevDept = deptSel.value;
    const prevPos = posSel.value;
    deptSel.textContent = '';

    const opt0 = document.createElement('option');
    opt0.value = '';
    opt0.textContent = tr('selectDeptPlaceholder');
    deptSel.appendChild(opt0);

    getCatalog().forEach((dept) => {
      const opt = document.createElement('option');
      opt.value = dept.key;
      opt.textContent = labelFromObj(dept);
      deptSel.appendChild(opt);
    });

    if (prevDept && getCatalog().some((d) => d.key === prevDept)) {
      deptSel.value = prevDept;
    }
    populateOnboardingPositions(deptSel.value, prevPos);
  }

  function populateOnboardingPositions(deptKey, selectedPos) {
    const posSel = $('onbPosSelect');
    if (!posSel) return;
    posSel.textContent = '';
    const dept = getCatalog().find((d) => d.key === deptKey);
    if (!dept) {
      posSel.disabled = true;
      const opt = document.createElement('option');
      opt.value = '';
      opt.textContent = tr('selectPosPlaceholder');
      posSel.appendChild(opt);
      updateOnboardingStepsUI();
      return;
    }
    posSel.disabled = false;
    const opt0 = document.createElement('option');
    opt0.value = '';
    opt0.textContent = tr('selectPosChoose');
    posSel.appendChild(opt0);
    (dept.positions || []).forEach((pos) => {
      const opt = document.createElement('option');
      opt.value = pos.key;
      opt.textContent = labelFromObj(pos);
      posSel.appendChild(opt);
    });
    if (selectedPos && (dept.positions || []).some((p) => p.key === selectedPos)) {
      posSel.value = selectedPos;
    }
    updateOnboardingStepsUI();
  }

  const FIO_WORD_RE = /^[A-Za-z\u00C0-\u024F\u0400-\u04FF]+(?:[-'’][A-Za-z\u00C0-\u024F\u0400-\u04FF]+)*$/;
  const FIO_REPEAT_RE = /(.)\1{3,}/i;
  const FIO_FORBIDDEN = new Set([
    'test', 'testing', 'tester', 'user', 'admin', 'administrator', 'guest', 'bot',
    'nick', 'nickname', 'qwerty', 'asdf', 'zxcv', 'anon', 'anonymous', 'unknown',
    'none', 'null', 'name', 'surname', 'fio', 'demo',
    'тест', 'тестер', 'юзер', 'админ', 'администратор', 'гость', 'бот', 'ник',
    'никнейм', 'имя', 'фамилия', 'фио', 'йцукен', 'фыва', 'демо',
    'utilizator', 'nume', 'prenume',
  ]);

  function titleWord(w) {
    return w.split('-').map((p) => (p ? p[0].toUpperCase() + p.slice(1).toLowerCase() : '')).join('-');
  }

  function validateFioClient(raw) {
    const cleaned = String(raw || '').trim().replace(/\s+/g, ' ');
    if (cleaned.length < 5 || cleaned.length > 100) return { ok: false, value: '' };
    const low = cleaned.toLowerCase();
    if (
      cleaned.startsWith('/') || cleaned.includes('@') || cleaned.includes('_') ||
      low.includes('http') || low.includes('t.me') || /\d/.test(cleaned)
    ) return { ok: false, value: '' };
    const parts = cleaned.split(' ');
    if (parts.length < 2 || parts.length > 4) return { ok: false, value: '' };
    const norm = [];
    for (const part of parts) {
      const letters = part.replace(/[-'’]/g, '');
      if (letters.length < 2 || letters.length > 36) return { ok: false, value: '' };
      if (!FIO_WORD_RE.test(part) || FIO_REPEAT_RE.test(part)) return { ok: false, value: '' };
      if (FIO_FORBIDDEN.has(part.toLowerCase())) return { ok: false, value: '' };
      norm.push(titleWord(part));
    }
    if (new Set(norm.map((w) => w.toLowerCase())).size < 2) return { ok: false, value: '' };
    return { ok: true, value: norm.join(' ') };
  }

  function updateOnboardingStepsUI() {
    const nameVal = ($('onbFullNameInput')?.value || '').trim();
    const deptKey = $('onbDeptSelect')?.value || '';
    const posKey = $('onbPosSelect')?.value || '';
    const fio = validateFioClient(nameVal);
    const nameOk = fio.ok;

    const steps = document.querySelectorAll('.onb-steps-bar .step-item');
    steps.forEach((el) => {
      const s = Number(el.dataset.step);
      el.classList.remove('active', 'done');
      if (s === 1) el.classList.add(nameOk ? 'done' : 'active');
      if (s === 2) el.classList.add(deptKey ? 'done' : (nameOk ? 'active' : 'pending'));
      if (s === 3) el.classList.add(posKey ? 'done' : (deptKey ? 'active' : 'pending'));
    });

    const summary = $('onbSummaryBox');
    if (nameOk && deptKey && posKey) {
      $('sumNameVal').textContent = fio.value;
      $('sumDeptVal').textContent = findDeptLabel(deptKey);
      $('sumPosVal').textContent = findPosLabel(deptKey, posKey);
      summary?.classList.remove('hidden');
    } else {
      summary?.classList.add('hidden');
    }
  }

  // ---- Demo Dataset for ?demo=1 ----
  function buildDemoState(registered) {
    const now = new Date();
    const y = now.getFullYear();
    const m = now.getMonth() + 1;
    const dStr = `${y}-${String(m).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
    const lastDay = new Date(y, m, 0).getDate();
    const days = [];
    for (let day = 1; day <= lastDay; day++) {
      const iso = `${y}-${String(m).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
      const dt = new Date(y, m - 1, day);
      const wd = (dt.getDay() + 6) % 7;
      const isWk = wd >= 5;
      let status = isWk ? 'weekend' : 'present';
      let extraMin = 0;
      let partialDisp = '';
      if (!isWk && day === 4) status = 'remote';
      if (!isWk && day === 9) status = 'concediu';
      if (!isWk && day === 11) { extraMin = 120; }
      if (!isWk && day === now.getDate()) { partialDisp = ''; }
      days.push({
        date: iso,
        status,
        has_data: !isWk && day <= now.getDate(),
        is_weekend: isWk,
        is_future: day > now.getDate(),
        worked_minutes: isWk || status === 'concediu' ? 0 : 480,
        worked_hours: isWk || status === 'concediu' ? 0 : 8,
        deducted_minutes: 0,
        extra_minutes: extraMin,
        extra_hours: extraMin / 60,
        partial_leave_display: partialDisp,
        remote_rest_from: null,
        arrival_time: isWk ? null : '09:02',
        departure_time: null,
        exits_count: 0,
      });
    }

    return {
      ok: true,
      registered,
      language: state.lang,
      company_name: 'Crowe',
      org_catalog: DEFAULT_ORG_CATALOG,
      schedule: {
        company_name: 'Crowe',
        work_start: '09:00',
        work_end: '18:00',
        standard_work_hours: 8,
        standard_work_minutes: 480,
        bot_username: 'CroweTime_bot',
        bot_register_link: 'https://t.me/CroweTime_bot?start=register',
        invite_url: '/invite',
        today_date: dStr,
        today_dmy: `${String(now.getDate()).padStart(2, '0')}.${String(m).padStart(2, '0')}.${y}`,
        now_hm: `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`,
      },
      user: registered ? {
        id: 101,
        full_name: 'Alina Degteva',
        department_key: 'legal',
        position_key: 'junior_lawyer',
        department_label: findDeptLabel('legal'),
        position_label: findPosLabel('legal', 'junior_lawyer'),
        is_admin: true,
        language: state.lang,
      } : null,
      today: registered ? {
        date: dStr,
        status: 'present',
        worked_minutes: 480,
        worked_hours: 8,
        worked_hours_str: '8.0',
        deducted_minutes: 0,
        deducted_hours: 0,
        extra_minutes: 0,
        extra_hours: 0,
        partial_leave_display: '',
        remote_rest_from: null,
        arrival_time: '09:02',
        departure_time: null,
        is_checked_in: true,
        is_departed: false,
        exits: [],
      } : null,
      open_exit: null,
      month: registered ? {
        ym: `${y}-${String(m).padStart(2, '0')}`,
        year: y,
        month: m,
        days,
        summary: {
          worked_hours: 112,
          deducted_hours: 0,
          extra_hours: 2,
          present_days: 12,
          remote_days: 2,
          concediu_days: 1,
          medical_days: 0,
        },
      } : null,
      calendar_notes: registered ? [
        { id: 1, note_date: dStr, text: 'Созвон с клиентом по договору в 15:00' },
        { id: 2, note_date: `${y}-${String(m).padStart(2, '0')}-04`, text: 'Подготовить документы для аудита' }
      ] : [],
      leaves: registered ? [
        { id: 1, event_type: 'remote', start_date: `${y}-${String(m).padStart(2, '0')}-04`, end_date: `${y}-${String(m).padStart(2, '0')}-04`, day_scope: 'full', comment: 'Работа над договорами' },
        { id: 2, event_type: 'concediu', start_date: `${y}-${String(m).padStart(2, '0')}-09`, end_date: `${y}-${String(m).padStart(2, '0')}-09`, day_scope: 'partial', start_time: '14:00', end_time: '18:00', duration_minutes: 240, comment: 'Половина дня' }
      ] : [],
      extra_hours: registered ? [
        { id: 1, work_date: `${y}-${String(m).padStart(2, '0')}-11`, duration_minutes: 120, hours: 2, start_time: '18:00', end_time: '20:00', comment: 'Подготовка документов к аудиту' }
      ] : [],
      admin_link: '/admin?demo=1',
      office_roster: registered ? {
        now_hm: '14:30',
        counts: { in_office: 2, remote: 2, out_now: 1, departed: 0, away: 1, active_total: 5, total: 6 },
        employees: [
          { id: 101, full_name: 'Alina Degteva', department_key: 'legal', position_key: 'junior_lawyer', bucket: 'in_office', status: 'present', arrival_time: '09:02', is_checked_in: true, is_departed: false },
          { id: 103, full_name: 'Dina Statnii', department_key: 'accounting', position_key: 'accountant', bucket: 'in_office', status: 'present', arrival_time: '08:55', is_checked_in: true, is_departed: false },
          { id: 102, full_name: 'Denis Fullstack', department_key: 'it', position_key: 'it_specialist', bucket: 'remote', status: 'remote', arrival_time: '09:00', is_checked_in: true, is_departed: false },
          { id: 105, full_name: 'Victor Ciobanu', department_key: 'sales_marketing', position_key: 'project_manager', bucket: 'remote', status: 'present', remote_rest_from: '13:00', is_checked_in: true, is_departed: false },
          { id: 104, full_name: 'Gabriela HR', department_key: 'administrative', position_key: 'hr_manager', bucket: 'out_now', status: 'present', open_exit_since: '14:05', is_checked_in: true, is_departed: false },
          { id: 106, full_name: 'Ion Popescu', department_key: 'legal', position_key: 'lawyer_assistant', bucket: 'away', status: 'concediu', is_checked_in: false, is_departed: false }
        ]
      } : null,
      assistant_history: [
        { role: 'bot', text: 'Здравствуйте! Я помогу оформить отпуск, больничный, удалёнку или выход из офиса. Просто напишите текстом.' }
      ],
    };
  }

  // ---- API Bridge (Real Backend OR Demo In-Memory) ----
  async function apiCall(endpoint, body) {
    if (DEMO_MODE) return demoApiHandler(endpoint, body || {});
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Telegram-Init-Data': state.initData,
      },
      body: JSON.stringify({ ...(body || {}), initData: state.initData }),
    });
    const data = await res.json().catch(() => ({ ok: false, error: 'Network error' }));
    if (!res.ok || data.ok === false) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  async function demoApiHandler(endpoint, body) {
    const d = state.data || buildDemoState(!DEMO_ONBOARDING);
    const hmNow = d.schedule.now_hm || '14:30';
    if (endpoint === '/api/webapp/state') {
      return d;
    }
    if (endpoint === '/api/webapp/register') {
      const next = buildDemoState(true);
      next.user.full_name = body.full_name;
      next.user.department_key = body.department_key;
      next.user.position_key = body.position_key;
      next.user.department_label = findDeptLabel(body.department_key);
      next.user.position_label = findPosLabel(body.department_key, body.position_key);
      state.data = next;
      return next;
    }
    if (endpoint === '/api/webapp/checkin') {
      d.today.is_checked_in = true;
      d.today.is_departed = false;
      if (d.today.checkin_status === 'late') {
        d.today.arrival_time = hmNow;
      } else {
        d.today.checkin_status = 'on_time';
        d.today.arrival_time = d.today.arrival_time || d.schedule.work_start || '09:00';
      }
      d.today.arrival_marked_by = 'self';
      d.today.departure_time = null;
      return d;
    }
    if (endpoint === '/api/webapp/morning/confirm') {
      d.today.is_checked_in = true;
      d.today.status = 'present';
      d.today.checkin_status = 'on_time';
      d.today.expected_arrival_time = null;
      d.today.arrival_time = d.today.arrival_time || d.schedule.work_start || '09:00';
      d.today.arrival_marked_by = 'self';
      return d;
    }
    if (endpoint === '/api/webapp/morning/late') {
      const eta = body.expected_arrival_time || '09:30';
      d.today.is_checked_in = true;
      d.today.status = 'present';
      d.today.checkin_status = 'late';
      d.today.expected_arrival_time = eta;
      d.today.arrival_time = eta;
      d.today.arrival_marked_by = 'self';
      return d;
    }
    if (endpoint === '/api/webapp/arrival/adjust') {
      const arr = body.arrival_time === 'now' ? hmNow : (body.arrival_time || hmNow);
      d.today.is_checked_in = true;
      d.today.arrival_time = arr;
      d.today.arrival_marked_by = 'self';
      return d;
    }
    if (endpoint === '/api/webapp/checkout') {
      d.today.is_departed = true;
      d.today.departure_time = hmNow;
      return d;
    }
    if (endpoint === '/api/webapp/checkout/undo') {
      d.today.is_departed = false;
      d.today.departure_time = null;
      return d;
    }
    if (endpoint === '/api/webapp/leave') {
      const newId = Date.now();
      d.leaves.unshift({
        id: newId,
        event_type: body.event_type,
        start_date: body.start_date,
        end_date: body.end_date || body.start_date,
        day_scope: body.day_scope || 'full',
        start_time: body.start_time || null,
        end_time: body.end_time || null,
        comment: body.comment || '',
      });
      if (body.start_date === d.today.date) {
        if (body.day_scope === 'full') {
          d.today.status = body.event_type;
          if (body.event_type === 'concediu' || body.event_type === 'medical') {
            d.today.worked_minutes = 0;
            d.today.worked_hours = 0;
          }
        } else if (body.day_scope === 'rest_of_day' && body.event_type === 'remote') {
          d.today.remote_rest_from = hmNow;
          d.today.partial_leave_display = `${hmNow}–18:00`;
        } else {
          d.today.partial_leave_display = `${body.start_time || '14:00'}–${body.end_time || '18:00'}`;
          if (body.event_type !== 'remote') {
            d.today.worked_minutes = Math.max(0, d.today.worked_minutes - 180);
            d.today.worked_hours = Math.round((d.today.worked_minutes / 60) * 100) / 100;
          }
        }
      }
      return d;
    }
    if (endpoint === '/api/webapp/leave/cancel') {
      d.leaves = d.leaves.filter((lv) => lv.id !== body.event_id);
      return d;
    }
    if (endpoint === '/api/webapp/exit') {
      if (body.will_return === false) {
        if (body.after_exit_mode === 'remote_rest') {
          d.today.remote_rest_from = hmNow;
          d.today.partial_leave_display = `${hmNow}–18:00`;
          d.today.exits.push({
            id: Date.now(), reason_type: 'business', start_hm: hmNow, end_hm: '18:00',
            is_open: false, will_return: false, after_exit_mode: 'remote_rest',
            comment: body.comment || 'Остаток дня удалённо'
          });
        } else {
          d.today.is_departed = true;
          d.today.departure_time = hmNow;
          d.today.deducted_minutes += 180;
          d.today.deducted_hours = Math.round((d.today.deducted_minutes / 60) * 100) / 100;
          d.today.worked_minutes = Math.max(0, 480 - d.today.deducted_minutes);
          d.today.worked_hours = Math.round((d.today.worked_minutes / 60) * 100) / 100;
          d.today.exits.push({
            id: Date.now(), reason_type: 'personal', start_hm: hmNow, end_hm: '18:00',
            duration_minutes: 180, is_open: false, is_deductible: true, will_return: false,
            after_exit_mode: 'absent_rest', comment: body.comment || 'Отсутствие до конца дня'
          });
        }
        return d;
      }
      const ex = {
        id: Date.now(),
        reason_type: body.reason_type || 'business',
        start_hm: hmNow,
        end_hm: body.mode === 'hours' ? (body.end_hm || '15:00') : null,
        duration_minutes: body.mode === 'hours' ? 60 : null,
        is_open: body.mode !== 'hours',
        is_returned: body.mode === 'hours',
        can_return: true,
        is_deductible: body.reason_type === 'personal',
        will_return: true,
        after_exit_mode: 'return',
        comment: body.comment || '',
      };
      d.today.exits.push(ex);
      if (ex.is_open) d.open_exit = ex;
      const arr0 = d.today.arrival_time || d.schedule.work_start || '09:00';
      d.today.has_exit_return = true;
      if (ex.is_open) {
        d.today.office_intervals_display = `${arr0}–${ex.start_hm}`;
        d.today.timeline_display = state.lang === 'ro'
          ? `Start ${arr0} → Ieșire ${ex.start_hm} (în afara oficiului)`
          : state.lang === 'en'
            ? `Start ${arr0} → Exit ${ex.start_hm} (out of office)`
            : `Старт ${arr0} → Выход ${ex.start_hm} (вне офиса)`;
      } else {
        d.today.office_intervals_display = `${arr0}–${ex.start_hm}; ${ex.end_hm}–...`;
        d.today.timeline_display = state.lang === 'ro'
          ? `Start ${arr0} → Ieșire ${ex.start_hm} → Revenire ${ex.end_hm} → În lucru`
          : state.lang === 'en'
            ? `Start ${arr0} → Exit ${ex.start_hm} → Return ${ex.end_hm} → Working`
            : `Старт ${arr0} → Выход ${ex.start_hm} → Возврат ${ex.end_hm} → В работе`;
      }
      return d;
    }
    if (endpoint === '/api/webapp/exit/return') {
      const target = d.open_exit || d.today.exits.find((x) => x.id === body.exit_id) || d.today.exits[d.today.exits.length - 1];
      if (target) {
        target.is_open = false;
        target.is_returned = true;
        target.can_return = false;
        target.end_hm = hmNow;
        target.returned_hm = hmNow;
        target.duration_minutes = target.duration_minutes || 30;
        const arr0 = d.today.arrival_time || d.schedule.work_start || '09:00';
        d.today.has_exit_return = true;
        d.today.office_intervals_display = `${arr0}–${target.start_hm}; ${hmNow}–...`;
        d.today.timeline_display = state.lang === 'ro'
          ? `Start ${arr0} → Ieșire ${target.start_hm} → Revenire ${hmNow} → În lucru`
          : state.lang === 'en'
            ? `Start ${arr0} → Exit ${target.start_hm} → Return ${hmNow} → Working`
            : `Старт ${arr0} → Выход ${target.start_hm} → Возврат ${hmNow} → В работе`;
      }
      d.open_exit = null;
      return d;
    }
    if (endpoint === '/api/webapp/extra') {
      const mins = body.duration_minutes || Math.round((Number(body.hours) || 2) * 60);
      const entry = {
        id: Date.now(),
        work_date: body.work_date || d.today.date,
        duration_minutes: mins,
        hours: Math.round((mins / 60) * 100) / 100,
        start_time: body.start_time || null,
        end_time: body.end_time || null,
        comment: body.comment || '',
      };
      d.extra_hours.unshift(entry);
      d.month.summary.extra_hours = Math.round((d.month.summary.extra_hours + entry.hours) * 100) / 100;
      if (entry.work_date === d.today.date) {
        d.today.extra_minutes += mins;
        d.today.extra_hours = Math.round((d.today.extra_minutes / 60) * 100) / 100;
      }
      return d;
    }
    if (endpoint === '/api/webapp/extra/delete') {
      const found = d.extra_hours.find((x) => x.id === body.extra_id);
      d.extra_hours = d.extra_hours.filter((x) => x.id !== body.extra_id);
      if (found) {
        d.month.summary.extra_hours = Math.max(0, Math.round((d.month.summary.extra_hours - found.hours) * 100) / 100);
      }
      return d;
    }
    if (endpoint === '/api/webapp/note') {
      d.calendar_notes = d.calendar_notes || [];
      d.calendar_notes.push({
        id: Date.now(),
        note_date: body.note_date || d.today.date,
        text: String(body.text || '').trim(),
      });
      return d;
    }
    if (endpoint === '/api/webapp/note/delete') {
      d.calendar_notes = (d.calendar_notes || []).filter((n) => n.id !== body.note_id);
      return d;
    }
    if (endpoint === '/api/webapp/assistant') {
      d.assistant_history.push({ role: 'user', text: body.message });
      const reply = state.lang === 'ro'
        ? `Primit (demo): «${body.message}». Cererea a fost înregistrată în asistent.`
        : state.lang === 'en'
          ? `Received (demo): "${body.message}". Processed by text assistant.`
          : `Принято (демо): «${body.message}». Запрос обработан текстовым ассистентом.`;
      d.assistant_history.push({ role: 'bot', text: reply });
      return { ok: true, reply, state: d };
    }
    if (endpoint === '/api/webapp/assistant/clear') {
      d.assistant_history = [];
      return { ok: true };
    }
    if (endpoint === '/api/webapp/roster') {
      return { ok: true, office_roster: d.office_roster };
    }
    return d;
  }

  // ---- Rendering ----
  function renderAll() {
    const d = state.data;
    if (!d) return;
    $('loadingView').classList.add('hidden');
    $('telegramOnlyView').classList.add('hidden');

    if (d.schedule) {
      const shortDate = d.schedule.today_dmy ? d.schedule.today_dmy.slice(0, 5) : '';
      if ($('topbarDate')) $('topbarDate').textContent = shortDate || todayIso().slice(5);
      const inviteHref = d.schedule.invite_url || '/invite';
      if ($('linkSidebarInvite')) $('linkSidebarInvite').href = inviteHref;
    }

    if (!d.registered) {
      $('onboardingView').classList.remove('hidden');
      $('mainView').classList.add('hidden');
      $('sidebarUserCard').classList.add('hidden');
      $('bottomTabBar')?.classList.add('hidden');
      populateOnboardingCatalog();
      return;
    }

    $('onboardingView').classList.add('hidden');
    $('mainView').classList.remove('hidden');
    $('sidebarUserCard').classList.remove('hidden');
    $('bottomTabBar')?.classList.remove('hidden');

    const u = d.user;
    const deptLbl = u.department_key ? (findDeptLabel(u.department_key) || u.department_label || '') : (u.department_label || '');
    const posLbl = u.position_key ? (findPosLabel(u.department_key, u.position_key) || u.position_label || '') : (u.position_label || '');
    const orgLine = [deptLbl, posLbl].filter(Boolean).join(' · ') || 'Crowe';

    $('sidebarAvatar').textContent = initials(u.full_name);
    $('sidebarUserName').textContent = u.full_name;
    $('sidebarUserOrg').textContent = orgLine;

    $('heroAvatar').textContent = initials(u.full_name);
    $('heroUserName').textContent = u.full_name;
    $('heroUserOrg').textContent = orgLine;

    const isAdmin = !!u.is_admin;
    $('navItemOffice')?.classList.remove('hidden');
    $('btabItemOffice')?.classList.remove('hidden');
    $('linkSidebarAdmin')?.classList.toggle('hidden', !isAdmin);
    $('btnOpenFullAdmin')?.classList.toggle('hidden', !isAdmin);
    if (d.admin_link) {
      if ($('linkSidebarAdmin')) $('linkSidebarAdmin').href = d.admin_link;
      if ($('btnOpenFullAdmin')) $('btnOpenFullAdmin').href = d.admin_link;
    }

    renderToday();
    renderCalendar();
    renderHistory();
    renderAssistant();
    if (d.office_roster) renderOfficeRoster();
  }

  function renderToday() {
    const d = state.data;
    const td = d.today;
    const sch = d.schedule || {};
    if (!td) return;

    const badge = $('heroStatusBadge');
    const openEx = d.open_exit;
    const isLateToday = td.status === 'present' && td.checkin_status === 'late';
    const isAutoToday = td.status === 'present' && td.checkin_status === 'auto';
    const csMap = tr('checkinStatuses') || {};
    if (openEx) {
      badge.setAttribute('data-status', 'out_now');
      badge.textContent = tr('rosterStatusOutNow');
    } else {
      badge.setAttribute('data-status', isLateToday ? 'late' : (isAutoToday ? 'auto' : td.status));
      badge.textContent = (td.status === 'present' && td.checkin_status && csMap[td.checkin_status])
        || td.display_status_label
        || (tr('statusLabels') || {})[td.status]
        || td.status_label
        || td.status;
    }

    $('heroHoursVal').textContent = `${td.worked_hours} ${tr('unitH')}`;
    $('heroHoursSub').textContent = tr('normSub')
      .replace('{h}', sch.standard_work_hours || 8)
      .replace('{start}', sch.work_start || '09:00')
      .replace('{end}', sch.work_end || '18:00');

    // Meta strip
    const meta = $('heroMetaStrip');
    meta.textContent = '';
    const items = [];
    if (td.has_exit_return && td.timeline_display) {
      items.push(td.timeline_display);
    } else if (td.arrival_time) {
      const aTag = td.arrival_marked_by === 'auto' ? ` (${tr('autoTag')})` : '';
      const arrTxt = (isLateToday && td.expected_arrival_time === td.arrival_time) ? `~${td.arrival_time}` : td.arrival_time;
      items.push(`${tr('arrivalLbl')}: ${arrTxt}${aTag}`);
    }
    if (isLateToday && td.expected_arrival_time && td.expected_arrival_time !== td.arrival_time) {
      items.push(`${tr('expectedArrivalLbl')}: ~${td.expected_arrival_time}`);
    }
    if (!td.is_departed && !openEx && (td.status === 'present' || td.status === 'remote') && td.arrival_time && typeof sch.now_seconds_of_day === 'number') {
      const startSec = typeof td.arrival_start_seconds === 'number'
        ? td.arrival_start_seconds
        : (Number(td.arrival_time.slice(0, 2)) * 3600 + Number(td.arrival_time.slice(3, 5)) * 60);
      const elapsedSec = Math.max(0, sch.now_seconds_of_day - startSec);
      const eh = Math.floor(elapsedSec / 3600);
      const em = Math.floor((elapsedSec % 3600) / 60);
      items.push(`${tr('inProgressElapsed')}: ${String(eh).padStart(2, '0')}:${String(em).padStart(2, '0')}`);
    }
    if (td.departure_time && !(td.has_exit_return && td.timeline_display)) items.push(`${tr('departureLbl')}: ${td.departure_time}`);
    if (td.remote_rest_from) items.push(`${tr('remoteRestLbl')}: ${td.remote_rest_from}`);
    if (td.partial_leave_display) items.push(`${tr('partialLbl')}: ${td.partial_leave_display}`);
    if (td.extra_hours > 0) items.push(`${tr('extraLbl')}: +${td.extra_hours} ${tr('unitH')}`);
    if (!items.length) items.push(`${sch.work_start || '09:00'}–${sch.work_end || '18:00'}`);
    items.forEach((txt) => {
      const sp = document.createElement('span');
      sp.className = 'mono';
      sp.textContent = txt;
      meta.appendChild(sp);
    });

    // Morning auto-start / late check-in bar
    const mBar = $('morningCheckinBar');
    if (mBar) {
      const showAuto = isAutoToday && !td.is_departed && !openEx;
      const showLate = isLateToday && !td.is_departed && !openEx;
      mBar.classList.toggle('hidden', !showAuto && !showLate);
      mBar.classList.toggle('is-late', showLate);
      if (showAuto) {
        $('morningCheckinText').textContent = tr('morningAutoPrompt').replace('{start}', td.arrival_time || sch.work_start || '09:00');
      } else if (showLate) {
        $('morningCheckinText').textContent = tr('morningLateBanner').replace('{eta}', td.expected_arrival_time || td.arrival_time || '—');
      }
      $('btnMorningOnTime')?.classList.toggle('hidden', !showAuto);
      $('btnMorningLate')?.classList.toggle('hidden', !showAuto);
      $('btnLateArrivedNow')?.classList.toggle('hidden', !showLate);
      $('btnAdjustStartTime')?.classList.toggle('hidden', !showLate);
    }

    // Quick presence buttons
    const canCheckIn = !td.is_checked_in && !td.is_departed && !openEx && (td.status === 'present' || td.status === 'remote');
    const canCheckOut = !td.is_departed && (td.status === 'present' || td.status === 'remote');
    const canExit = !td.is_departed && !openEx && (td.status === 'present' || td.status === 'remote');
    $('btnCheckIn').classList.toggle('hidden', !canCheckIn);
    $('btnCheckOut').classList.toggle('hidden', !canCheckOut);
    $('btnUndoCheckOut').classList.toggle('hidden', !td.is_departed);
    $('btnReturnToWorkHero')?.classList.toggle('hidden', !openEx);
    $('btnOpenExitModal')?.classList.toggle('hidden', !canExit);

    // Open exit banner
    if (openEx) {
      $('openExitBanner').classList.remove('hidden');
      $('openExitTitle').textContent = openEx.reason_type === 'business'
        ? `${tr('exitBusiness')} (${openEx.start_hm || ''})`
        : `${tr('exitPersonal')} (${openEx.start_hm || ''})`;
      const elMin = Number(openEx.elapsed_minutes || 0);
      const elTxt = `${String(Math.floor(elMin / 60)).padStart(2, '0')}:${String(elMin % 60).padStart(2, '0')}`;
      const parts = [`${tr('outElapsedPrefix')} ${openEx.start_hm || ''} · ${elTxt}`];
      if (openEx.comment) parts.push(openEx.comment);
      $('openExitSub').textContent = parts.join(' · ');
    } else {
      $('openExitBanner').classList.add('hidden');
    }

    // Month KPIs
    const sum = (d.month && d.month.summary) || {};
    $('kpiMonthHours').textContent = `${sum.worked_hours || 0} ${tr('unitH')}`;
    $('kpiMonthDays').textContent = `${sum.present_days || 0} / ${sum.remote_days || 0}`;
    $('kpiMonthDed').textContent = `${sum.deducted_hours || 0} ${tr('unitH')}`;
    $('kpiMonthExtra').textContent = `+${sum.extra_hours || 0} ${tr('unitH')}`;

    // Today's exits list
    const exits = td.exits || [];
    $('todayExitsCount').textContent = String(exits.length);
    const list = $('todayExitsList');
    list.textContent = '';
    if (!exits.length) {
      const emp = document.createElement('p');
      emp.className = 'empty-state';
      emp.textContent = tr('noExits');
      list.appendChild(emp);
    } else {
      exits.forEach((ex) => {
        const row = document.createElement('div');
        row.className = 'record-row';
        const main = document.createElement('div');
        main.className = 'record-main';
        const title = document.createElement('div');
        title.className = 'record-title';
        if (ex.after_exit_mode === 'remote_rest') {
          title.textContent = `${tr('exitRemoteRest')} (${ex.start_hm || ''}–${ex.end_hm || '18:00'})`;
        } else if (ex.after_exit_mode === 'absent_rest') {
          title.textContent = `${tr('exitAbsentRest')} (${ex.start_hm || ''}–${ex.end_hm || '18:00'})`;
        } else {
          const rLbl = ex.reason_type === 'business' ? tr('exitBusiness') : tr('exitPersonal');
          title.textContent = `${rLbl} · ${ex.start_hm || ''}${ex.end_hm ? '–' + ex.end_hm : ' ...'}`;
        }
        const sub = document.createElement('div');
        sub.className = 'record-sub';
        sub.textContent = ex.comment || (ex.duration_minutes ? `${ex.duration_minutes} min` : '—');
        main.append(title, sub);
        row.appendChild(main);

        if (ex.is_open || (ex.can_return && ex.will_return !== false && ex.after_exit_mode === 'return')) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'btn btn-primary btn-sm';
          btn.textContent = tr('returnBtn');
          btn.addEventListener('click', () => handleReturnFromExit(ex.id));
          row.appendChild(btn);
        }
        list.appendChild(row);
      });
    }
  }

  function getNotesForDate(isoDate) {
    const notes = (state.data && Array.isArray(state.data.calendar_notes)) ? state.data.calendar_notes : [];
    return notes.filter((n) => n.note_date === isoDate);
  }

  function formatHumanDate(isoDate) {
    if (!isoDate || isoDate.length < 10) return isoDate || '—';
    const [y, m, d] = isoDate.split('-').map(Number);
    const months = tr('monthsGen') || tr('months') || [];
    const mName = months[m - 1] || String(m);
    return `${d} ${mName} ${y}`;
  }

  function createTrashSvg() {
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('width', '15');
    svg.setAttribute('height', '15');
    svg.setAttribute('fill', 'none');
    svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', '2');
    svg.setAttribute('stroke-linecap', 'round');
    svg.setAttribute('stroke-linejoin', 'round');
    const p1 = document.createElementNS(ns, 'polyline');
    p1.setAttribute('points', '3 6 5 6 21 6');
    const p2 = document.createElementNS(ns, 'path');
    p2.setAttribute('d', 'M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2');
    svg.append(p1, p2);
    return svg;
  }

  function renderCalendarDayDetail(day) {
    const det = $('calDayDetail');
    if (!det || !day) return;
    state.selectedCalDate = day.date;
    det.classList.remove('hidden');

    $('calDetailDate').textContent = formatHumanDate(day.date);
    const badge = $('calDetailStatus');
    badge.setAttribute('data-status', day.status || 'no_data');
    badge.textContent = (tr('statusLabels') || {})[day.status] || day.status || '—';

    const parts = [`${day.worked_hours || 0} ${tr('unitH')}`];
    if (day.arrival_time) parts.push(`${tr('arrivalLbl')}: ${day.arrival_time}`);
    if (day.partial_leave_display) parts.push(`${tr('partialLbl')}: ${day.partial_leave_display}`);
    if (day.extra_hours > 0) parts.push(`Extra: +${day.extra_hours} ${tr('unitH')}`);
    $('calDetailSummary').textContent = parts.join(' · ');

    const list = $('calNotesList');
    list.textContent = '';
    const dayNotes = getNotesForDate(day.date);
    if ($('calNotesCount')) $('calNotesCount').textContent = String(dayNotes.length);
    if (!dayNotes.length) {
      const empty = document.createElement('div');
      empty.className = 'cal-note-empty';
      empty.textContent = tr('noNotes');
      list.appendChild(empty);
    } else {
      dayNotes.forEach((n) => {
        const item = document.createElement('div');
        item.className = 'cal-note-item';
        const txt = document.createElement('span');
        txt.className = 'cal-note-text';
        txt.textContent = n.text;
        const del = document.createElement('button');
        del.type = 'button';
        del.className = 'cal-note-del-btn';
        del.setAttribute('aria-label', tr('deleteBtn'));
        del.title = tr('deleteBtn');
        del.appendChild(createTrashSvg());
        del.addEventListener('click', async () => {
          try {
            state.data = await apiCall('/api/webapp/note/delete', { note_id: n.id, month: state.data?.month?.ym });
            renderCalendar();
            showToast(tr('noteDeletedToast'));
          } catch (err) { showToast(err.message, true); }
        });
        item.append(txt, del);
        list.appendChild(item);
      });
    }
  }

  function renderCalendar() {
    const mData = state.data && state.data.month;
    if (!mData) return;
    state.calYear = mData.year;
    state.calMonth = mData.month;
    const months = tr('months');
    $('calMonthLabel').textContent = `${months[mData.month - 1] || mData.month} ${mData.year}`;

    const wdRow = $('calWeekdays');
    wdRow.textContent = '';
    (tr('weekdays') || []).forEach((wd) => {
      const sp = document.createElement('span');
      sp.textContent = wd;
      wdRow.appendChild(sp);
    });

    const grid = $('calGrid');
    grid.textContent = '';
    const firstWd = (new Date(mData.year, mData.month - 1, 1).getDay() + 6) % 7;
    for (let i = 0; i < firstWd; i++) {
      const blank = document.createElement('div');
      blank.className = 'cal-cell empty';
      grid.appendChild(blank);
    }

    const today = todayIso();
    let selectedDayObj = null;
    (mData.days || []).forEach((day) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'cal-cell';
      if (day.is_weekend) btn.classList.add('weekend');
      if (day.date === today) btn.classList.add('today');
      if (state.selectedCalDate === day.date) {
        btn.classList.add('selected');
        selectedDayObj = day;
      }

      const num = document.createElement('span');
      num.className = 'cal-day-num';
      num.textContent = String(Number(day.date.slice(8, 10)));
      btn.appendChild(num);

      if (getNotesForDate(day.date).length > 0) {
        const dot = document.createElement('span');
        dot.className = 'cal-note-dot';
        dot.setAttribute('aria-label', 'Note');
        btn.appendChild(dot);
      }

      if (!day.is_weekend && day.status && day.status !== 'no_data') {
        const tag = document.createElement('span');
        tag.className = `cal-day-tag ${day.status}`;
        tag.textContent = day.worked_hours > 0 ? `${day.worked_hours}${tr('unitH')}` : ((tr('statusLabels') || {})[day.status] || day.status).slice(0, 4);
        btn.appendChild(tag);
      }
      if (day.extra_hours > 0) {
        const ex = document.createElement('span');
        ex.className = 'cal-day-extra';
        ex.textContent = `+${day.extra_hours}${tr('unitH')}`;
        btn.appendChild(ex);
      }

      btn.addEventListener('click', () => {
        state.selectedCalDate = day.date;
        grid.querySelectorAll('.cal-cell.selected').forEach((c) => c.classList.remove('selected'));
        btn.classList.add('selected');
        renderCalendarDayDetail(day);
      });
      grid.appendChild(btn);
    });

    if (!selectedDayObj && mData.days && mData.days.length) {
      selectedDayObj = mData.days.find((d) => d.date === today) || mData.days[0];
    }
    if (selectedDayObj) {
      state.selectedCalDate = selectedDayObj.date;
      const idx = mData.days.indexOf(selectedDayObj);
      const cellNodes = grid.querySelectorAll('.cal-cell:not(.empty)');
      if (cellNodes[idx]) cellNodes[idx].classList.add('selected');
      renderCalendarDayDetail(selectedDayObj);
    }
  }

  function renderHistory() {
    const d = state.data;
    const lvList = $('leavesHistoryList');
    lvList.textContent = '';
    const leaves = d.leaves || [];
    if (!leaves.length) {
      const p = document.createElement('p');
      p.className = 'empty-state';
      p.textContent = tr('noLeaves');
      lvList.appendChild(p);
    } else {
      leaves.forEach((lv) => {
        const row = document.createElement('div');
        row.className = 'record-row';
        const main = document.createElement('div');
        main.className = 'record-main';
        const title = document.createElement('div');
        title.className = 'record-title';
        const tLabel = (tr('leaveTitles') || {})[lv.event_type] || lv.event_type;
        const scopeSuffix = lv.day_scope === 'partial'
          ? ` (${lv.start_time || ''}–${lv.end_time || ''})`
          : (lv.day_scope === 'rest_of_day' ? ` (${tr('scopeRest')})` : '');
        const dates = lv.start_date === lv.end_date ? lv.start_date : `${lv.start_date} — ${lv.end_date}`;
        title.textContent = `${tLabel}${scopeSuffix} · ${dates}`;
        const sub = document.createElement('div');
        sub.className = 'record-sub';
        sub.textContent = lv.comment || '—';
        main.append(title, sub);

        const delBtn = document.createElement('button');
        delBtn.type = 'button';
        delBtn.className = 'btn btn-danger-text';
        delBtn.textContent = tr('deleteBtn');
        delBtn.addEventListener('click', async () => {
          try {
            state.data = await apiCall('/api/webapp/leave/cancel', { event_id: lv.id });
            renderAll();
            showToast(tr('savedToast'));
          } catch (err) { showToast(err.message, true); }
        });

        row.append(main, delBtn);
        lvList.appendChild(row);
      });
    }

    const exList = $('extraHistoryList');
    exList.textContent = '';
    const extras = d.extra_hours || [];
    if (!extras.length) {
      const p = document.createElement('p');
      p.className = 'empty-state';
      p.textContent = tr('noExtra');
      exList.appendChild(p);
    } else {
      extras.forEach((eh) => {
        const row = document.createElement('div');
        row.className = 'record-row';
        const main = document.createElement('div');
        main.className = 'record-main';
        const title = document.createElement('div');
        title.className = 'record-title mono';
        const timeRange = eh.start_time && eh.end_time ? ` (${eh.start_time}–${eh.end_time})` : '';
        title.textContent = `${eh.work_date} · +${eh.hours} ${tr('unitH')}${timeRange}`;
        const sub = document.createElement('div');
        sub.className = 'record-sub';
        sub.textContent = eh.comment || '—';
        main.append(title, sub);

        const delBtn = document.createElement('button');
        delBtn.type = 'button';
        delBtn.className = 'btn btn-danger-text';
        delBtn.textContent = tr('deleteBtn');
        delBtn.addEventListener('click', async () => {
          try {
            state.data = await apiCall('/api/webapp/extra/delete', { extra_id: eh.id });
            renderAll();
            showToast(tr('savedToast'));
          } catch (err) { showToast(err.message, true); }
        });

        row.append(main, delBtn);
        exList.appendChild(row);
      });
    }
  }

  async function sendAssistantMessage(rawText) {
    const msg = String(rawText || '').trim();
    if (!msg) return;
    try {
      const res = await apiCall('/api/webapp/assistant', { message: msg, language: state.lang });
      if (res.state) state.data = res.state;
      renderAll();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function renderAssistantQuickActions() {
    const grid = $('assistantQuickGrid');
    if (!grid) return;
    grid.textContent = '';
    const items = tr('assistantQuickItems') || [];
    items.forEach((item) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'aq-chip';
      const dot = document.createElement('span');
      dot.className = `aq-dot ${item.tone || 'navy'}`;
      const lbl = document.createElement('span');
      lbl.textContent = item.label;
      btn.append(dot, lbl);
      btn.addEventListener('click', () => sendAssistantMessage(item.prompt));
      grid.appendChild(btn);
    });
  }

  function renderAssistant() {
    renderAssistantQuickActions();
    const feed = $('assistantMessages');
    if (!feed) return;
    feed.textContent = '';
    const msgs = (state.data && state.data.assistant_history) || [];
    msgs.forEach((m) => {
      const div = document.createElement('div');
      div.className = `chat-bubble ${m.role === 'user' ? 'user' : 'bot'}`;
      div.textContent = m.text || '';
      feed.appendChild(div);
    });
    feed.scrollTop = feed.scrollHeight;
  }

  function resolveEmpBucket(emp) {
    if (emp && emp.bucket) return emp.bucket;
    if (!emp) return 'away';
    if (emp.open_exit_since || emp.open_exit) return 'out_now';
    if ((emp.status === 'present' || emp.status === 'remote') && emp.departure_time) return 'departed';
    if (emp.status === 'present') return 'in_office';
    if (emp.status === 'remote') return 'remote';
    return 'away';
  }

  function renderOfficeRoster() {
    const roster = state.data && state.data.office_roster;
    if (!roster) return;
    const allEmployees = Array.isArray(roster.employees) ? roster.employees : [];
    const c = roster.counts || {};
    const nInOffice = Number(c.in_office || 0);
    const nRemote = Number(c.remote || 0);
    const nOut = Number(c.out_now || 0);
    const nOther = Number(c.departed || 0) + Number(c.away || 0);
    const nTotal = Number(c.total != null ? c.total : allEmployees.length);

    const updPart = roster.now_hm ? ` · ${tr('rosterUpdatedAt')} ${roster.now_hm}` : '';
    const countsEl = $('officeRosterCounts');
    if (countsEl) {
      countsEl.textContent = `${tr('rosterStatusInOffice')}: ${nInOffice} · ${tr('rosterStatusRemote')}: ${nRemote} · ${tr('rosterFilterAll')}: ${nTotal}${updPart}`;
    }

    if ($('rfCountAll')) $('rfCountAll').textContent = String(nTotal);
    if ($('rfCountOffice')) $('rfCountOffice').textContent = String(nInOffice);
    if ($('rfCountRemote')) $('rfCountRemote').textContent = String(nRemote);
    if ($('rfCountOut')) $('rfCountOut').textContent = String(nOut);
    if ($('rfCountOther')) $('rfCountOther').textContent = String(nOther);

    document.querySelectorAll('#rosterFilterBar .roster-filter-pill').forEach((btn) => {
      const active = btn.dataset.rfilter === (state.rosterFilter || 'all');
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-selected', active ? 'true' : 'false');
    });

    const deptSel = $('rosterDeptFilter');
    if (deptSel) {
      const prevDept = state.rosterDept || 'all';
      deptSel.textContent = '';
      const optAll = document.createElement('option');
      optAll.value = 'all';
      optAll.textContent = tr('rosterAllDepts');
      deptSel.appendChild(optAll);
      getCatalog().forEach((d) => {
        const opt = document.createElement('option');
        opt.value = d.key;
        opt.textContent = labelFromObj(d);
        deptSel.appendChild(opt);
      });
      const hasPrev = Array.from(deptSel.options).some((o) => o.value === prevDept);
      deptSel.value = hasPrev ? prevDept : 'all';
      if (!hasPrev) state.rosterDept = 'all';
    }

    const q = String(state.rosterSearch || '').trim().toLowerCase();
    const f = state.rosterFilter || 'all';
    const dFilter = state.rosterDept || 'all';
    const myId = state.data && state.data.user ? state.data.user.id : null;
    const nowHm = String(roster.now_hm || '');

    const filtered = allEmployees.filter((emp) => {
      const b = resolveEmpBucket(emp);
      if (f === 'in_office' && b !== 'in_office') return false;
      if (f === 'remote' && b !== 'remote') return false;
      if (f === 'out_now' && b !== 'out_now') return false;
      if (f === 'other' && b !== 'departed' && b !== 'away') return false;
      if (dFilter !== 'all' && emp.department_key !== dFilter) return false;
      if (q) {
        const deptName = emp.department_key ? findDeptLabel(emp.department_key) : (emp.department_label || '');
        const posName = emp.position_key ? findPosLabel(emp.department_key, emp.position_key) : (emp.position_label || '');
        const hay = `${emp.full_name || ''} ${deptName} ${posName}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const mount = $('officeRosterList');
    if (!mount) return;
    mount.textContent = '';

    if (!filtered.length) {
      const empty = document.createElement('div');
      empty.className = 'roster-empty';
      empty.textContent = tr('rosterEmpty');
      mount.appendChild(empty);
      return;
    }

    filtered.forEach((emp) => {
      const b = resolveEmpBucket(emp);
      const row = document.createElement('div');
      row.className = 'record-row roster-row';

      const avatar = document.createElement('div');
      avatar.className = 'roster-avatar';
      avatar.setAttribute('data-bucket', b);
      avatar.textContent = initials(emp.full_name);

      const main = document.createElement('div');
      main.className = 'record-main roster-main';

      const titleLine = document.createElement('div');
      titleLine.className = 'roster-title-line';
      const title = document.createElement('div');
      title.className = 'record-title';
      title.textContent = emp.full_name || '—';
      titleLine.appendChild(title);
      if (myId != null && emp.id === myId) {
        const me = document.createElement('span');
        me.className = 'roster-me-tag';
        me.textContent = tr('rosterYouTag');
        titleLine.appendChild(me);
      }

      const sub = document.createElement('div');
      sub.className = 'record-sub';
      const dLbl = emp.department_key ? findDeptLabel(emp.department_key, true) : (emp.department_label || '');
      const pLbl = emp.position_key ? findPosLabel(emp.department_key, emp.position_key) : (emp.position_label || '');
      const orgTxt = [dLbl, pLbl].filter(Boolean).join(' · ');
      let timeTxt = '';
      if (b === 'in_office') {
        const parts = [];
        if (emp.checkin_status === 'late') {
          const etaVal = emp.expected_arrival_time || emp.arrival_time;
          if (etaVal) parts.push(`${tr('expectedArrivalLbl')} ~${etaVal}`);
        } else if (emp.arrival_time) {
          parts.push(`${tr('arrivalLbl')} ${emp.arrival_time}`);
        }
        if (emp.remote_rest_from && (!nowHm || nowHm < emp.remote_rest_from)) {
          parts.push(`${tr('rosterRemoteLater')} ${emp.remote_rest_from}`);
        }
        timeTxt = parts.join(' · ');
      } else if (b === 'remote') {
        if (emp.remote_rest_from && (!nowHm || nowHm >= emp.remote_rest_from)) {
          timeTxt = `${tr('rosterRemoteSince')} ${emp.remote_rest_from}`;
        } else if (emp.active_remote_window) {
          timeTxt = emp.active_remote_window;
        } else if (emp.arrival_time) {
          timeTxt = `${tr('arrivalLbl')} ${emp.arrival_time}`;
        }
      } else if (b === 'out_now' && emp.open_exit_since) {
        timeTxt = `${tr('rosterOutSince')} ${emp.open_exit_since}`;
      } else if (b === 'departed' && emp.departure_time) {
        timeTxt = `${tr('departureLbl')} ${emp.departure_time}`;
      }
      sub.textContent = [orgTxt, timeTxt].filter(Boolean).join(' · ') || '—';
      main.append(titleLine, sub);

      const badge = document.createElement('span');
      badge.className = 'status-badge';
      const isLateEmp = b === 'in_office' && emp.checkin_status === 'late';
      const csLabels = tr('checkinStatuses') || {};
      badge.setAttribute('data-bucket', isLateEmp ? 'late' : b);
      badge.setAttribute('data-status', isLateEmp ? 'late' : (b === 'remote' ? 'remote' : (b === 'in_office' ? 'present' : emp.status)));
      if (isLateEmp) badge.textContent = csLabels.late || emp.display_status_label || tr('rosterStatusInOffice');
      else if (b === 'in_office') badge.textContent = (emp.checkin_status === 'auto' && csLabels.auto) ? csLabels.auto : tr('rosterStatusInOffice');
      else if (b === 'remote') badge.textContent = tr('rosterStatusRemote');
      else if (b === 'out_now') badge.textContent = tr('rosterStatusOutNow');
      else if (b === 'departed') badge.textContent = tr('rosterStatusDeparted');
      else badge.textContent = (tr('statusLabels') || {})[emp.status] || emp.status_label || emp.status;

      row.append(avatar, main, badge);
      mount.appendChild(row);
    });
  }

  async function refreshOfficeRoster(silent = false) {
    if (!state.data || !state.data.registered) return;
    try {
      const res = await apiCall('/api/webapp/roster', {});
      if (res && res.office_roster) {
        state.data.office_roster = res.office_roster;
        renderOfficeRoster();
        if (!silent) showToast(tr('rosterUpdatedToast'));
      }
    } catch (err) {
      if (!silent) showToast(err.message, true);
    }
  }

  // ---- Navigation & Modals (Swipe + Bottom Bar + Topbar Assistant + Desktop Sidebar) ----
  function getVisibleTabs() {
    return ['tabHome', 'tabCalendar', 'tabHistory', 'tabOffice'];
  }

  function switchTab(tabId, swipeDir) {
    if (tabId !== 'tabAssistant') {
      state.prevTab = tabId;
    }
    state.activeTab = tabId;
    document.querySelectorAll('.tab-panel').forEach((p) => {
      p.classList.remove('swipe-in-left', 'swipe-in-right');
      const active = p.id === tabId;
      p.classList.toggle('active', active);
      if (active && swipeDir) {
        p.classList.add(swipeDir === 'left' ? 'swipe-in-left' : 'swipe-in-right');
      }
    });
    document.querySelectorAll('#sidebarNav .nav-item').forEach((b) => b.classList.toggle('active', b.dataset.tab === tabId));
    document.querySelectorAll('#bottomTabBar .btab-item').forEach((b) => b.classList.toggle('active', b.dataset.tab === tabId));
    $('btnTopbarAssistant')?.classList.toggle('active', tabId === 'tabAssistant');
    const activeBtn = document.querySelector(`#sidebarNav .nav-item[data-tab="${tabId}"] span`);
    if (activeBtn && $('topbarTitle')) $('topbarTitle').textContent = activeBtn.textContent;
    closeMobileSidebar();
    if (tabId === 'tabOffice' && state.data && state.data.registered && !DEMO_MODE) {
      refreshOfficeRoster(true);
    }
  }

  function openMobileSidebar() {
    $('portalSidebar')?.classList.add('open');
    $('sidebarBackdrop')?.classList.remove('hidden');
  }

  function closeMobileSidebar() {
    $('portalSidebar')?.classList.remove('open');
    $('sidebarBackdrop')?.classList.add('hidden');
  }

  function clearCommentError(inputId, errId) {
    const inp = $(inputId);
    const err = $(errId);
    if (inp) inp.classList.remove('input-error');
    if (err) {
      err.textContent = '';
      err.classList.add('hidden');
    }
  }

  function validateRequiredComment(inputId, errId) {
    const inp = $(inputId);
    const err = $(errId);
    const val = (inp ? inp.value : '').trim();
    if (val.length < 2) {
      const msg = tr('errCommentRequired');
      if (inp) {
        inp.classList.add('input-error');
        try { inp.focus({ preventScroll: true }); } catch (_) { inp.focus(); }
      }
      if (err) {
        err.textContent = msg;
        err.classList.remove('hidden');
      }
      showToast(msg, true);
      return null;
    }
    clearCommentError(inputId, errId);
    return val;
  }

  function openModal(id) {
    if (id === 'leaveModal') clearCommentError('leaveComment', 'leaveCommentErr');
    if (id === 'exitModal') clearCommentError('exitComment', 'exitCommentErr');
    if (id === 'extraModal') clearCommentError('extraComment', 'extraCommentErr');
    if (id === 'lateEtaModal') clearCommentError('lateTimeInput', 'lateTimeErr');
    $(id)?.classList.remove('hidden');
    resetDocumentScroll();
  }
  function closeModal(id) {
    $(id)?.classList.add('hidden');
    resetDocumentScroll();
  }

  function updateLeaveModalScope(scope) {
    state.leaveScope = scope;
    document.querySelectorAll('#leaveScopeSwitch .seg-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.scope === scope);
    });
    $('leaveEndDateWrap').classList.toggle('hidden', scope !== 'full');
    $('leavePartialTimeWrap').classList.toggle('hidden', scope !== 'partial');
    $('leaveRestHint').classList.toggle('hidden', scope !== 'rest_of_day');
  }

  function updateExitReturnBranch(willReturn) {
    state.exitWillReturn = willReturn;
    document.querySelectorAll('#exitReturnSwitch .seg-btn').forEach((b) => {
      b.classList.toggle('active', (b.dataset.ret === 'yes') === willReturn);
    });
    $('exitBranchYes').classList.toggle('hidden', !willReturn);
    $('exitBranchNo').classList.toggle('hidden', willReturn);
  }

  async function handleReturnFromExit(exitId) {
    try {
      state.data = await apiCall('/api/webapp/exit/return', { exit_id: exitId || null });
      renderAll();
      showToast(tr('returnedToast'));
    } catch (err) { showToast(err.message, true); }
  }

  // ---- Date & Time Helpers for Quick Presets & Duration Pills ----
  function addDaysIso(baseIso, deltaDays) {
    const dt = new Date(`${baseIso}T12:00:00`);
    dt.setDate(dt.getDate() + deltaDays);
    return dt.toISOString().slice(0, 10);
  }

  function formatDurationDiff(hmFrom, hmTo) {
    if (!hmFrom || !hmTo || !hmFrom.includes(':') || !hmTo.includes(':')) return '—';
    const [h1, m1] = hmFrom.split(':').map(Number);
    const [h2, m2] = hmTo.split(':').map(Number);
    const diff = (h2 * 60 + m2) - (h1 * 60 + m1);
    if (diff <= 0) return '—';
    const h = Math.floor(diff / 60);
    const m = diff % 60;
    if (h > 0 && m > 0) return `${h} ${tr('unitH')} ${m} ${tr('unitMin')}`;
    if (h > 0) return `${h} ${tr('unitH')}`;
    return `${m} ${tr('unitMin')}`;
  }

  function addMinutesHm(hm, addMins) {
    const [h, m] = (hm || '14:00').split(':').map(Number);
    const total = Math.min(23 * 60 + 55, h * 60 + m + addMins);
    return `${String(Math.floor(total / 60)).padStart(2, '0')}:${String(total % 60).padStart(2, '0')}`;
  }

  function roundUp5AddMinutesHm(hm, addMins) {
    const [h, m] = (hm || '09:00').split(':').map(Number);
    const rawTotal = h * 60 + m + addMins;
    const rounded = Math.ceil(rawTotal / 5) * 5;
    const total = Math.min(23 * 60 + 55, Math.max(0, rounded));
    return `${String(Math.floor(total / 60)).padStart(2, '0')}:${String(total % 60).padStart(2, '0')}`;
  }

  function currentLocalHm() {
    const now = new Date();
    return `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
  }

  function openLateEtaModal(mode) {
    state.lateModalMode = mode === 'adjust' ? 'adjust' : 'eta';
    const td = state.data?.today || {};
    const sch = state.data?.schedule || {};
    const nowHm = sch.now_hm || currentLocalHm();
    const startHm = sch.work_start || '09:00';

    const titleEl = $('lateEtaModalTitle');
    const labelEl = $('lateTimeInputLabel');
    const inputEl = $('lateTimeInput');
    const presetsEl = $('lateTimePresets');
    clearCommentError('lateTimeInput', 'lateTimeErr');

    if (titleEl) titleEl.textContent = tr(state.lateModalMode === 'adjust' ? 'adjustStartTitle' : 'lateEtaTitle');
    if (labelEl) labelEl.textContent = tr(state.lateModalMode === 'adjust' ? 'adjustStartLabel' : 'lateEtaLabel');

    let presets = [];
    let defaultVal = nowHm;
    if (state.lateModalMode === 'eta') {
      presets = [15, 30, 45, 60].map((mins) => {
        const hm = roundUp5AddMinutesHm(nowHm, mins);
        return { hm, label: `+${mins} ${tr('unitMin')} · ${hm}` };
      });
      defaultVal = td.expected_arrival_time || (presets[1] ? presets[1].hm : roundUp5AddMinutesHm(nowHm, 30));
    } else {
      const seen = new Set();
      [startHm, addMinutesHm(startHm, 15), addMinutesHm(startHm, 30), nowHm].forEach((hm) => {
        if (hm && !seen.has(hm)) {
          seen.add(hm);
          presets.push({ hm, label: hm });
        }
      });
      defaultVal = td.arrival_time || td.expected_arrival_time || nowHm;
    }

    if (inputEl) inputEl.value = defaultVal;
    if (presetsEl) {
      presetsEl.textContent = '';
      presets.forEach((p) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'dt-preset-btn mono';
        btn.textContent = p.label;
        btn.classList.toggle('active', p.hm === defaultVal);
        btn.addEventListener('click', () => {
          if (inputEl) inputEl.value = p.hm;
          clearCommentError('lateTimeInput', 'lateTimeErr');
          presetsEl.querySelectorAll('.dt-preset-btn').forEach((b) => b.classList.toggle('active', b === btn));
        });
        presetsEl.appendChild(btn);
      });
    }

    openModal('lateEtaModal');
  }

  function updateAllTimeCalcs() {
    if ($('leaveTimeCalc')) $('leaveTimeCalc').textContent = formatDurationDiff($('leaveStartTime')?.value, $('leaveEndTime')?.value);
    if ($('exitTimeCalc')) $('exitTimeCalc').textContent = formatDurationDiff($('exitStartHm')?.value, $('exitEndHm')?.value);
    if ($('extraRangeCalc')) $('extraRangeCalc').textContent = formatDurationDiff($('extraStartTime')?.value, $('extraEndTime')?.value);
  }

  // ---- Event Wiring ----
  function bindEvents() {
    $('btnOpenSidebar')?.addEventListener('click', openMobileSidebar);
    $('btnCloseSidebar')?.addEventListener('click', closeMobileSidebar);
    $('sidebarBackdrop')?.addEventListener('click', closeMobileSidebar);

    // Topbar Assistant button toggles chat smoothly
    $('btnTopbarAssistant')?.addEventListener('click', () => {
      if (state.activeTab === 'tabAssistant') {
        switchTab(state.prevTab || 'tabHome');
      } else {
        switchTab('tabAssistant');
        $('assistantInput')?.focus();
      }
    });
    $('btnBackFromAssistant')?.addEventListener('click', () => {
      switchTab(state.prevTab || 'tabHome');
    });

    document.querySelectorAll('#sidebarNav .nav-item').forEach((btn) => {
      btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });
    document.querySelectorAll('#bottomTabBar .btab-item').forEach((btn) => {
      btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    // Horizontal touch swipe left/right between tabs
    let touchStartX = 0;
    let touchStartY = 0;
    let touchTracking = false;
    const mainEl = $('mainView');
    if (mainEl) {
      mainEl.addEventListener('touchstart', (e) => {
        if (!e.touches || e.touches.length !== 1) return;
        const tag = (e.target && e.target.tagName) || '';
        if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
        touchStartX = e.touches[0].clientX;
        touchStartY = e.touches[0].clientY;
        touchTracking = true;
      }, { passive: true });
      mainEl.addEventListener('touchend', (e) => {
        if (!touchTracking || !e.changedTouches || !e.changedTouches.length) return;
        touchTracking = false;
        const hasOpenModal = Array.from(document.querySelectorAll('.modal-backdrop')).some((m) => !m.classList.contains('hidden'));
        if (hasOpenModal) return;
        const dx = e.changedTouches[0].clientX - touchStartX;
        const dy = e.changedTouches[0].clientY - touchStartY;
        if (Math.abs(dx) < 55 || Math.abs(dx) < Math.abs(dy) * 1.4) return;
        const tabs = getVisibleTabs();
        const curIdx = tabs.indexOf(state.activeTab);
        if (curIdx === -1) return;
        if (dx < 0 && curIdx < tabs.length - 1) {
          switchTab(tabs[curIdx + 1], 'left');
        } else if (dx > 0 && curIdx > 0) {
          switchTab(tabs[curIdx - 1], 'right');
        }
      }, { passive: true });
    }

    // Date & Time quick presets in Modals
    document.querySelectorAll('#leaveDatePresets .dt-preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const base = todayIso();
        const p = btn.dataset.dpreset;
        let s = base;
        let e = base;
        if (p === 'tomorrow') { s = addDaysIso(base, 1); e = s; }
        else if (p === '3days') { s = base; e = addDaysIso(base, 2); }
        else if (p === 'week') { s = base; e = addDaysIso(base, 4); }
        $('leaveStartDate').value = s;
        $('leaveEndDate').value = e;
        document.querySelectorAll('#leaveDatePresets .dt-preset-btn').forEach((b) => b.classList.toggle('active', b === btn));
      });
    });
    document.querySelectorAll('#leaveTimePresets .dt-preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        $('leaveStartTime').value = btn.dataset.tfrom;
        $('leaveEndTime').value = btn.dataset.tto;
        document.querySelectorAll('#leaveTimePresets .dt-preset-btn').forEach((b) => b.classList.toggle('active', b === btn));
        updateAllTimeCalcs();
      });
    });
    document.querySelectorAll('#exitTimePresets .dt-preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const mins = Number(btn.dataset.emins || 60);
        const start = $('exitStartHm').value || '14:00';
        $('exitEndHm').value = addMinutesHm(start, mins);
        document.querySelectorAll('#exitTimePresets .dt-preset-btn').forEach((b) => b.classList.toggle('active', b === btn));
        updateAllTimeCalcs();
      });
    });
    document.querySelectorAll('#extraDatePresets .dt-preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const base = todayIso();
        $('extraDate').value = btn.dataset.edpreset === 'yesterday' ? addDaysIso(base, -1) : base;
        document.querySelectorAll('#extraDatePresets .dt-preset-btn').forEach((b) => b.classList.toggle('active', b === btn));
      });
    });
    document.querySelectorAll('#extraHoursPresets .dt-preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        $('extraHoursInput').value = btn.dataset.ehours;
        document.querySelectorAll('#extraHoursPresets .dt-preset-btn').forEach((b) => b.classList.toggle('active', b === btn));
      });
    });
    document.querySelectorAll('#extraRangePresets .dt-preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        $('extraStartTime').value = btn.dataset.rfrom;
        $('extraEndTime').value = btn.dataset.rto;
        document.querySelectorAll('#extraRangePresets .dt-preset-btn').forEach((b) => b.classList.toggle('active', b === btn));
        updateAllTimeCalcs();
      });
    });
    ['leaveStartTime', 'leaveEndTime', 'exitStartHm', 'exitEndHm', 'extraStartTime', 'extraEndTime'].forEach((id) => {
      $(id)?.addEventListener('input', updateAllTimeCalcs);
      $(id)?.addEventListener('change', updateAllTimeCalcs);
    });

    // Calendar Day Notes
    $('calNoteForm')?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const inp = $('calNoteInput');
      const text = inp.value.trim();
      if (!text || !state.selectedCalDate) return;
      inp.value = '';
      try {
        state.data = await apiCall('/api/webapp/note', {
          note_date: state.selectedCalDate,
          text,
          month: state.data?.month?.ym,
        });
        renderCalendar();
        showToast(tr('noteAddedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    $('btnSidebarInfo')?.addEventListener('click', () => { closeMobileSidebar(); openModal('infoModal'); });
    $('btnTopbarInfo')?.addEventListener('click', () => openModal('infoModal'));

    document.querySelectorAll('[data-close-modal]').forEach((btn) => {
      btn.addEventListener('click', () => closeModal(btn.getAttribute('data-close-modal')));
    });

    document.querySelectorAll('.modal-backdrop').forEach((bd) => {
      bd.addEventListener('click', (e) => {
        if (e.target === bd) bd.classList.add('hidden');
      });
    });

    // Creative compact language capsule + popover
    const langTrigger = $('btnLangTrigger');
    const langMenu = $('langPopoverMenu');
    const closeLangMenu = () => {
      langMenu?.classList.add('hidden');
      langTrigger?.setAttribute('aria-expanded', 'false');
    };
    langTrigger?.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = langMenu?.classList.contains('hidden');
      if (willOpen) {
        langMenu?.classList.remove('hidden');
        langTrigger.setAttribute('aria-expanded', 'true');
      } else {
        closeLangMenu();
      }
    });
    document.addEventListener('click', (e) => {
      if (!$('headerLangSwitch')?.contains(e.target)) closeLangMenu();
    });
    document.querySelectorAll('#langPopoverMenu .lang-opt-btn').forEach((btn) => {
      btn.addEventListener('click', async () => {
        state.lang = btn.dataset.lang;
        localStorage.setItem('crowe_app_lang', state.lang);
        closeLangMenu();
        applyLanguageTexts();
        if (!DEMO_MODE && state.initData) {
          try {
            state.data = await apiCall('/api/webapp/language', { language: state.lang });
            renderAll();
          } catch (_) {}
        }
      });
    });

    $('btnToggleTheme').addEventListener('click', () => {
      applyTheme(state.theme === 'dark' ? 'light' : 'dark');
    });

    // Strict 3-step onboarding events (FIO only)
    $('onbFullNameInput').addEventListener('input', () => {
      $('onbError')?.classList.add('hidden');
      updateOnboardingStepsUI();
    });
    $('onbDeptSelect').addEventListener('change', (e) => {
      populateOnboardingPositions(e.target.value, '');
    });
    $('onbPosSelect').addEventListener('change', updateOnboardingStepsUI);

    $('onboardingForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const errEl = $('onbError');
      errEl.classList.add('hidden');
      const rawName = $('onbFullNameInput').value.trim();
      const fio = validateFioClient(rawName);
      const deptKey = $('onbDeptSelect').value;
      const posKey = $('onbPosSelect').value;

      if (!fio.ok) {
        errEl.textContent = tr('errNameFio');
        errEl.classList.remove('hidden');
        $('onbFullNameInput')?.focus();
        return;
      }
      const fullName = fio.value;
      $('onbFullNameInput').value = fullName;
      if (!deptKey || !posKey) {
        errEl.textContent = tr('errDeptPos');
        errEl.classList.remove('hidden');
        return;
      }

      try {
        const res = await apiCall('/api/webapp/register', {
          full_name: fullName,
          department_key: deptKey,
          position_key: posKey,
          language: state.lang,
        });
        if (res.needs_claim_confirm && Array.isArray(res.matches)) {
          $('onbClaimStep').classList.remove('hidden');
          $('onbClaimPrompt').textContent = `${fullName} — ${res.matches.map((m) => m.full_name).join(', ')}`;
          const mount = $('onbClaimMatches');
          mount.textContent = '';
          res.matches.forEach((m) => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'btn btn-primary btn-full';
            btn.textContent = `${m.full_name} (${m.registered_dmy || '—'})`;
            btn.addEventListener('click', async () => {
              state.data = await apiCall('/api/webapp/register', {
                claim_user_id: m.id,
                department_key: deptKey,
                position_key: posKey,
                language: state.lang,
              });
              $('onbClaimStep').classList.add('hidden');
              renderAll();
              showToast(tr('savedToast'));
            });
            mount.appendChild(btn);
          });
          $('onbClaimCreateNewBtn').onclick = async () => {
            state.data = await apiCall('/api/webapp/register', {
              full_name: fullName,
              department_key: deptKey,
              position_key: posKey,
              language: state.lang,
              force_create: true,
            });
            $('onbClaimStep').classList.add('hidden');
            renderAll();
            showToast(tr('savedToast'));
          };
          return;
        }
        state.data = res;
        renderAll();
        showToast(tr('savedToast'));
      } catch (err) {
        errEl.textContent = err.message;
        errEl.classList.remove('hidden');
      }
    });

    $('onbClaimBackBtn').addEventListener('click', () => $('onbClaimStep').classList.add('hidden'));

    // Quick presence buttons
    $('btnCheckIn').addEventListener('click', async () => {
      try { state.data = await apiCall('/api/webapp/checkin', {}); renderAll(); showToast(tr('checkedInToast')); }
      catch (err) { showToast(err.message, true); }
    });
    $('btnCheckOut').addEventListener('click', async () => {
      try { state.data = await apiCall('/api/webapp/checkout', {}); renderAll(); showToast(tr('checkedOutToast')); }
      catch (err) { showToast(err.message, true); }
    });
    $('btnUndoCheckOut').addEventListener('click', async () => {
      try { state.data = await apiCall('/api/webapp/checkout/undo', {}); renderAll(); showToast(tr('savedToast')); }
      catch (err) { showToast(err.message, true); }
    });
    $('btnReturnToWork').addEventListener('click', () => {
      handleReturnFromExit(state.data?.open_exit?.id);
    });
    $('btnReturnToWorkHero')?.addEventListener('click', () => {
      handleReturnFromExit(state.data?.open_exit?.id);
    });

    // Morning auto-start confirmation, late ETA & actual start adjustment
    $('btnMorningOnTime')?.addEventListener('click', async () => {
      try {
        state.data = await apiCall('/api/webapp/morning/confirm', {});
        renderAll();
        showToast(tr('morningConfirmedToast'));
      } catch (err) { showToast(err.message, true); }
    });
    $('btnMorningLate')?.addEventListener('click', () => openLateEtaModal('eta'));
    $('btnLateArrivedNow')?.addEventListener('click', async () => {
      try {
        state.data = await apiCall('/api/webapp/arrival/adjust', { arrival_time: 'now' });
        renderAll();
        showToast(tr('startAdjustedToast'));
      } catch (err) { showToast(err.message, true); }
    });
    $('btnAdjustStartTime')?.addEventListener('click', () => openLateEtaModal('adjust'));
    $('lateTimeInput')?.addEventListener('input', () => clearCommentError('lateTimeInput', 'lateTimeErr'));
    $('lateEtaForm')?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const inp = $('lateTimeInput');
      const errEl = $('lateTimeErr');
      const val = (inp ? inp.value : '').trim();
      if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(val)) {
        const msg = tr('invalidTimeErr');
        if (inp) {
          inp.classList.add('input-error');
          try { inp.focus({ preventScroll: true }); } catch (_) { inp.focus(); }
        }
        if (errEl) {
          errEl.textContent = msg;
          errEl.classList.remove('hidden');
        }
        showToast(msg, true);
        return;
      }
      clearCommentError('lateTimeInput', 'lateTimeErr');
      try {
        if (state.lateModalMode === 'adjust') {
          state.data = await apiCall('/api/webapp/arrival/adjust', { arrival_time: val });
          closeModal('lateEtaModal');
          renderAll();
          showToast(tr('startAdjustedToast'));
        } else {
          state.data = await apiCall('/api/webapp/morning/late', { expected_arrival_time: val });
          closeModal('lateEtaModal');
          renderAll();
          showToast(tr('lateSavedToast'));
        }
      } catch (err) { showToast(err.message, true); }
    });

    // Category tiles -> Leave modal & Extra modal
    document.querySelectorAll('.category-tile[data-leave]').forEach((tile) => {
      tile.addEventListener('click', () => {
        const lvType = tile.getAttribute('data-leave');
        $('leaveEventType').value = lvType;
        $('leaveModalTitle').textContent = (tr('leaveTitles') || {})[lvType] || lvType;
        $('leaveStartDate').value = todayIso();
        $('leaveEndDate').value = todayIso();
        $('leaveComment').value = '';
        updateLeaveModalScope('full');
        openModal('leaveModal');
      });
    });

    document.querySelectorAll('#leaveScopeSwitch .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => updateLeaveModalScope(btn.dataset.scope));
    });

    $('leaveComment')?.addEventListener('input', () => clearCommentError('leaveComment', 'leaveCommentErr'));
    $('exitComment')?.addEventListener('input', () => clearCommentError('exitComment', 'exitCommentErr'));
    $('extraComment')?.addEventListener('input', () => clearCommentError('extraComment', 'extraCommentErr'));
    ['leaveForm', 'exitForm', 'extraForm'].forEach((fid) => {
      const f = $(fid);
      if (f) f.noValidate = true;
    });

    $('leaveForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const comment = validateRequiredComment('leaveComment', 'leaveCommentErr');
      if (comment === null) return;
      const eventType = $('leaveEventType').value;
      const startDate = $('leaveStartDate').value || todayIso();
      const endDate = state.leaveScope === 'full' ? ($('leaveEndDate').value || startDate) : startDate;
      const payload = {
        event_type: eventType,
        start_date: startDate,
        end_date: endDate,
        day_scope: state.leaveScope,
        comment,
      };
      if (state.leaveScope === 'partial') {
        payload.start_time = $('leaveStartTime').value;
        payload.end_time = $('leaveEndTime').value;
      }
      try {
        state.data = await apiCall('/api/webapp/leave', payload);
        closeModal('leaveModal');
        renderAll();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // Office exit modal ("Will you return today?")
    $('btnOpenExitModal').addEventListener('click', () => {
      $('exitComment').value = '';
      clearCommentError('exitComment', 'exitCommentErr');
      updateExitReturnBranch(true);
      openModal('exitModal');
    });

    document.querySelectorAll('#exitReturnSwitch .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => updateExitReturnBranch(btn.dataset.ret === 'yes'));
    });

    document.querySelectorAll('input[name="exitReason"]').forEach((r) => {
      r.addEventListener('change', () => {
        $('exitPersonalModeWrap').classList.toggle('hidden', r.value !== 'personal' || !r.checked);
      });
    });

    document.querySelectorAll('#exitPersonalModeSwitch .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.exitPmode = btn.dataset.pmode;
        document.querySelectorAll('#exitPersonalModeSwitch .seg-btn').forEach((b) => {
          b.classList.toggle('active', b.dataset.pmode === state.exitPmode);
        });
        $('exitDurationRow').classList.toggle('hidden', state.exitPmode !== 'hours');
      });
    });

    $('exitForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const comment = validateRequiredComment('exitComment', 'exitCommentErr');
      if (comment === null) return;
      let payload;
      if (!state.exitWillReturn) {
        const modeEl = document.querySelector('input[name="exitNoReturnMode"]:checked');
        payload = {
          will_return: false,
          after_exit_mode: modeEl ? modeEl.value : 'remote_rest',
          work_date: todayIso(),
          comment,
        };
      } else {
        const reasonEl = document.querySelector('input[name="exitReason"]:checked');
        const reason = reasonEl ? reasonEl.value : 'business';
        payload = {
          will_return: true,
          after_exit_mode: 'return',
          reason_type: reason,
          mode: reason === 'business' ? 'log' : state.exitPmode,
          work_date: todayIso(),
          comment,
        };
        if (reason === 'personal' && state.exitPmode === 'hours') {
          payload.start_hm = $('exitStartHm').value;
          payload.end_hm = $('exitEndHm').value;
        }
      }
      try {
        state.data = await apiCall('/api/webapp/exit', payload);
        closeModal('exitModal');
        renderAll();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // Extra hours modal
    const openExtra = () => {
      $('extraDate').value = todayIso();
      $('extraComment').value = '';
      clearCommentError('extraComment', 'extraCommentErr');
      openModal('extraModal');
    };
    $('btnOpenExtraModal').addEventListener('click', openExtra);
    $('btnAddExtraFromHistory').addEventListener('click', openExtra);

    document.querySelectorAll('#extraModeSwitch .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.extraMode = btn.dataset.emode;
        document.querySelectorAll('#extraModeSwitch .seg-btn').forEach((b) => {
          b.classList.toggle('active', b.dataset.emode === state.extraMode);
        });
        $('extraHoursWrap').classList.toggle('hidden', state.extraMode !== 'hours');
        $('extraRangeWrap').classList.toggle('hidden', state.extraMode !== 'range');
      });
    });

    $('extraForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const comment = validateRequiredComment('extraComment', 'extraCommentErr');
      if (comment === null) return;
      const payload = {
        work_date: $('extraDate').value || todayIso(),
        comment,
      };
      if (state.extraMode === 'hours') {
        payload.hours = Number($('extraHoursInput').value || 1);
      } else {
        payload.start_time = $('extraStartTime').value;
        payload.end_time = $('extraEndTime').value;
      }
      try {
        state.data = await apiCall('/api/webapp/extra', payload);
        closeModal('extraModal');
        renderAll();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // Calendar month nav
    const loadMonth = async (delta) => {
      let y = state.calYear;
      let m = state.calMonth + delta;
      if (m < 1) { m = 12; y -= 1; }
      if (m > 12) { m = 1; y += 1; }
      const ym = `${y}-${String(m).padStart(2, '0')}`;
      if (DEMO_MODE) {
        state.calYear = y;
        state.calMonth = m;
        state.data.month.year = y;
        state.data.month.month = m;
        renderCalendar();
        return;
      }
      try {
        state.data = await apiCall('/api/webapp/state', { month: ym });
        renderAll();
      } catch (err) { showToast(err.message, true); }
    };
    $('btnCalPrev').addEventListener('click', () => loadMonth(-1));
    $('btnCalNext').addEventListener('click', () => loadMonth(1));

    // Text Assistant (zero voice input)
    $('assistantForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const inp = $('assistantInput');
      const msg = inp.value.trim();
      if (!msg) return;
      inp.value = '';
      await sendAssistantMessage(msg);
    });

    $('btnClearAssistant').addEventListener('click', async () => {
      try {
        await apiCall('/api/webapp/assistant/clear', {});
        if (state.data) state.data.assistant_history = [];
        renderAssistant();
      } catch (err) { showToast(err.message, true); }
    });

    $('btnRefreshRoster')?.addEventListener('click', () => refreshOfficeRoster(false));

    document.querySelectorAll('#rosterFilterBar .roster-filter-pill').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.rosterFilter = btn.dataset.rfilter || 'all';
        renderOfficeRoster();
      });
    });

    $('rosterSearchInput')?.addEventListener('input', (e) => {
      state.rosterSearch = e.target.value || '';
      renderOfficeRoster();
    });

    $('rosterDeptFilter')?.addEventListener('change', (e) => {
      state.rosterDept = e.target.value || 'all';
      renderOfficeRoster();
    });
  }

  function startClock() {
    const tick = () => {
      const now = new Date();
      const hm = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
      const el = $('liveClock');
      if (el) el.textContent = hm;
    };
    tick();
    setInterval(tick, 15000);
  }

  async function init() {
    applyTheme(state.theme);
    bindEvents();
    startClock();
    applyLanguageTexts();

    if (DEMO_MODE) {
      state.data = buildDemoState(!DEMO_ONBOARDING);
      renderAll();
      return;
    }

    if (!state.initData) {
      $('loadingView').classList.add('hidden');
      $('telegramOnlyView').classList.remove('hidden');
      return;
    }

    try {
      state.data = await apiCall('/api/webapp/state', {});
      if (state.data && state.data.language) {
        state.lang = state.data.language;
        localStorage.setItem('crowe_app_lang', state.lang);
        applyLanguageTexts();
      }
      renderAll();
    } catch (err) {
      $('loadingView').classList.add('hidden');
      $('telegramOnlyView').classList.remove('hidden');
      showToast(err.message, true);
    }
  }

  init();
})();
