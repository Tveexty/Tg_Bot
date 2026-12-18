/* Crowe Portal · Employee Mini App Client Controller
 * Features: Strict 3-step registration (Name -> Dept -> Position), Partial-day leave/remote,
 * Office exit "Will you return today?" (Yes/No -> Remote rest / Absent rest), Extra hours,
 * Bilingual Employee Guide modal (RU/RO/EN), Calendar, Text Assistant (no voice), and ?demo=1 preview mode.
 */
(function () {
  'use strict';

  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  if (tg) {
    try { tg.ready(); tg.expand(); } catch (_) {}
  }

  const URL_PARAMS = new URLSearchParams(window.location.search);
  const DEMO_MODE = URL_PARAMS.get('demo') === '1';
  const DEMO_ONBOARDING = DEMO_MODE && URL_PARAMS.get('onboarding') === '1';

  const I18N = {
    ru: {
      brandSub: 'Учёт рабочего времени',
      navHome: 'Сегодня',
      navCalendar: 'Календарь',
      navHistory: 'Заявки и Extra',
      navAssistant: 'Ассистент',
      navOffice: 'В офисе (HR)',
      navInfo: 'Инструкция',
      navInvite: 'QR-приглашение',
      navAdminPortal: 'HR Админ-панель',
      btnInfoShort: 'Инструкция',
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
      catVacationSub: 'Весь день, период или часть дня',
      catMedical: 'Больничный',
      catMedicalSub: '1+ день или часть дня',
      catRemote: 'Удалёнка',
      catRemoteSub: 'Весь день или остаток дня',
      catExtra: 'Extra (Доп. часы)',
      catExtraSub: 'Сверхурочно / выходной',
      kpiWorked: 'Часы за месяц',
      kpiDays: 'Офис / Удалёнка',
      kpiDeducted: 'Вычеты (ч)',
      kpiExtra: 'Extra-часы',
      todayExitsHeading: 'Выходы за сегодня',
      leavesHistoryTitle: 'Мои заявки (отпуск, удалёнка, больничный)',
      extraHistoryTitle: 'Мои Extra-часы (переработки)',
      assistantTitle: 'Текстовый ассистент',
      assistantSub: 'Напишите свободным текстом на RU / RO / EN: например «завтра удалёнка» или «вышел на 1 час по личным».',
      clearChat: 'Очистить',
      sendBtn: 'Отправить',
      officeRosterTitle: 'Кто сейчас в офисе',
      refreshBtn: 'Обновить',
      openAdminBtn: 'HR Портал',
      checkInBtn: 'Присутствую на работе',
      checkOutBtn: 'Я ушёл (завершить день)',
      undoCheckOutBtn: 'Я ещё на работе',
      exitBtn: 'Выход из офиса',
      returnBtn: 'Я вернулся на работу',
      hoursToday: 'Отработано сегодня',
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
      scopeFull: 'Весь день',
      scopePartial: 'Часть дня',
      scopeRest: 'Остаток дня',
      dateFrom: 'Дата с',
      dateTo: 'Дата по',
      timeFrom: 'Время с',
      timeTo: 'Время до',
      leaveRestHint: 'Будет зафиксирован остаток рабочего дня начиная с текущего времени до конца смены.',
      commentLabel: 'Комментарий (необязательно)',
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
      extraCommentLabel: 'Описание задачи / проект',
      infoModalTitle: 'Инструкция по учёту рабочего времени',
      savedToast: 'Сохранено',
      returnedToast: 'Возвращение на работу зафиксировано',
      checkedInToast: 'Присутствие отмечено',
      checkedOutToast: 'Уход зафиксирован',
      unitH: 'ч',
      weekdays: ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'],
      months: ['Январь','Февраль','Март','Апрель','Май','Июнь','Июль','Август','Сентябрь','Октябрь','Ноябрь','Декабрь'],
      statusLabels: { present: 'Присутствует', remote: 'Удалённо', concediu: 'Отпуск', medical: 'Больничный', absent: 'Отсутствует', weekend: 'Выходной', no_data: 'Нет данных' },
      leaveTitles: { concediu: 'Отпуск', medical: 'Больничный', remote: 'Удалёнка', absent: 'Отсутствие' },
      guide: [
        { title: '1. Выход по рабочим делам', text: 'Используйте при выезде к клиентам, в банк, налоговую или на деловую встречу. Рабочие часы не вычитаются. После возвращения нажмите «Я вернулся на работу».' },
        { title: '2. Выход по личным делам и вопрос «Вернёшься ли сегодня?»', text: 'При нажатии «Выход из офиса» выберите: если вернётесь — фиксируется временный выход и по возвращении нажмите «Я вернулся на работу». Если не вернётесь — выберите «Остаток дня работаю удалённо» (часы сохраняются) или «Отсутствую до конца дня» (вычитается остаток дня).' },
        { title: '3. Больничный (1 день и более)', text: 'Отмечается через плитку «Больничный» на 1 день, диапазон дат или часть дня (при визите к врачу). При оформлении более чем на 1 день укажите даты «с — по».' },
        { title: '4. Отпуск, удалёнка и часть дня', text: 'Для отпуска и удалёнки можно выбрать «Весь день» (или период дат), «Часть дня» с точным интервалом «с — до» либо «Остаток дня удалённо». Все часы пересчитываются автоматически.' },
        { title: '5. Extra — дополнительные часы (переработки)', text: 'Если вы работали сверхурочно после окончания смены или в выходной день, зафиксируйте часы в разделе «Extra (Доп. часы)» с датой и комментарием. Они отображаются отдельно в личной статистике и отчётах HR.' }
      ]
    },
    ro: {
      brandSub: 'Evidența timpului de lucru',
      navHome: 'Astăzi',
      navCalendar: 'Calendar',
      navHistory: 'Cereri & Extra',
      navAssistant: 'Asistent',
      navOffice: 'La birou (HR)',
      navInfo: 'Instrucțiune',
      navInvite: 'Invitație QR',
      navAdminPortal: 'Panou HR Admin',
      btnInfoShort: 'Instrucțiune',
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
      catVacationSub: 'Toată ziua, perioadă sau parte din zi',
      catMedical: 'Medical',
      catMedicalSub: '1+ zile sau parte din zi',
      catRemote: 'La distanță',
      catRemoteSub: 'Toată ziua sau restul zilei',
      catExtra: 'Extra (Ore supl.)',
      catExtraSub: 'Peste program / weekend',
      kpiWorked: 'Ore luna curentă',
      kpiDays: 'Birou / Distanță',
      kpiDeducted: 'Rețineri (h)',
      kpiExtra: 'Ore Extra',
      todayExitsHeading: 'Ieșiri astăzi',
      leavesHistoryTitle: 'Cererile mele (concediu, distanță, medical)',
      extraHistoryTitle: 'Orele mele Extra',
      assistantTitle: 'Asistent text',
      assistantSub: 'Scrieți liber în RO / RU / EN: de ex. «mâine lucrez la distanță» sau «ies 1 oră personal».',
      clearChat: 'Curăță',
      sendBtn: 'Trimite',
      officeRosterTitle: 'Cine este la birou acum',
      refreshBtn: 'Actualizează',
      openAdminBtn: 'Portal HR',
      checkInBtn: 'Sunt la lucru',
      checkOutBtn: 'Am plecat (încheie ziua)',
      undoCheckOutBtn: 'Încă sunt la lucru',
      exitBtn: 'Ieșire din oficiu',
      returnBtn: 'M-am întors la lucru',
      hoursToday: 'Ore lucrate astăzi',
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
      scopeFull: 'Toată ziua',
      scopePartial: 'O parte din zi',
      scopeRest: 'Restul zilei',
      dateFrom: 'Data de la',
      dateTo: 'Data până la',
      timeFrom: 'Ora de la',
      timeTo: 'Ora până la',
      leaveRestHint: 'Se înregistrează restul zilei de lucru începând cu ora curentă până la finalul programului.',
      commentLabel: 'Comentariu (opțional)',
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
      extraCommentLabel: 'Descriere / proiect',
      infoModalTitle: 'Instrucțiune privind evidența timpului',
      savedToast: 'Salvat',
      returnedToast: 'Revenirea la lucru a fost înregistrată',
      checkedInToast: 'Prezența a fost marcată',
      checkedOutToast: 'Plecarea a fost înregistrată',
      unitH: 'h',
      weekdays: ['Lu', 'Ma', 'Mi', 'Jo', 'Vi', 'Sâ', 'Du'],
      months: ['Ianuarie','Februarie','Martie','Aprilie','Mai','Iunie','Iulie','August','Septembrie','Octombrie','Noiembrie','Decembrie'],
      statusLabels: { present: 'Prezent', remote: 'La distanță', concediu: 'Concediu', medical: 'Medical', absent: 'Absent', weekend: 'Weekend', no_data: 'Fără date' },
      leaveTitles: { concediu: 'Concediu', medical: 'Medical', remote: 'La distanță', absent: 'Absență' },
      guide: [
        { title: '1. Ieșire în interes de serviciu', text: 'Selectați pentru întâlniri cu clienții, bancă sau instituții. Orele nu se rețin. La întoarcere apăsați «M-am întors la lucru».' },
        { title: '2. Ieșire personală și întrebarea «Te întorci astăzi?»', text: 'Dacă reveniți la birou, se pornește ieșirea temporară și la întoarcere apăsați «M-am întors la lucru». Dacă nu reveniți, alegeți «Restul zilei la distanță» (ore păstrate) sau «Absent până la finalul zilei» (reținere ore).' },
        { title: '3. Concediu medical (1+ zile)', text: 'Se marchează din «Medical» pentru 1 zi, un interval de date sau o parte din zi (vizită medicală).' },
        { title: '4. Concediu, lucru la distanță și o parte din zi', text: 'Puteți alege «Toată ziua», «O parte din zi» cu interval exact sau «Restul zilei la distanță». Orele se recalculează automat.' },
        { title: '5. Extra — ore suplimentare', text: 'Munca peste program sau în weekend se înregistrează la «Extra (Ore supl.)» cu data, orele și un comentariu scurt.' }
      ]
    },
    en: {
      brandSub: 'Time & Attendance',
      navHome: 'Today',
      navCalendar: 'Calendar',
      navHistory: 'Requests & Extra',
      navAssistant: 'Assistant',
      navOffice: 'In Office (HR)',
      navInfo: 'Guide',
      navInvite: 'QR Invite',
      navAdminPortal: 'HR Admin Panel',
      btnInfoShort: 'Guide',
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
      catVacationSub: 'Full day, range, or partial day',
      catMedical: 'Sick Leave',
      catMedicalSub: '1+ days or partial day',
      catRemote: 'Remote',
      catRemoteSub: 'Full day or rest of the day',
      catExtra: 'Extra Hours',
      catExtraSub: 'Overtime / weekend work',
      kpiWorked: 'Month Hours',
      kpiDays: 'Office / Remote',
      kpiDeducted: 'Deducted (h)',
      kpiExtra: 'Extra Hours',
      todayExitsHeading: 'Exits Today',
      leavesHistoryTitle: 'My Requests (Vacation, Remote, Sick)',
      extraHistoryTitle: 'My Extra Hours (Overtime)',
      assistantTitle: 'Text Assistant',
      assistantSub: 'Write naturally in EN / RO / RU, e.g. "remote tomorrow" or "personal exit 1h".',
      clearChat: 'Clear',
      sendBtn: 'Send',
      officeRosterTitle: 'Who is in the Office Now',
      refreshBtn: 'Refresh',
      openAdminBtn: 'HR Portal',
      checkInBtn: 'Check In (At Work)',
      checkOutBtn: 'Leave (Finish Day)',
      undoCheckOutBtn: 'Still at Work',
      exitBtn: 'Step Out of Office',
      returnBtn: 'I Returned to Work',
      hoursToday: 'Worked Today',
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
      scopeFull: 'Full Day',
      scopePartial: 'Partial Day',
      scopeRest: 'Rest of Day',
      dateFrom: 'From date',
      dateTo: 'To date',
      timeFrom: 'From time',
      timeTo: 'To time',
      leaveRestHint: 'Logs the rest of the workday from now until end of shift.',
      commentLabel: 'Comment (optional)',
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
      extraCommentLabel: 'Task / project note',
      infoModalTitle: 'Time Tracking Employee Guide',
      savedToast: 'Saved',
      returnedToast: 'Return to work logged',
      checkedInToast: 'Checked in at work',
      checkedOutToast: 'Departure logged',
      unitH: 'h',
      weekdays: ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'],
      months: ['January','February','March','April','May','June','July','August','September','October','November','December'],
      statusLabels: { present: 'Present', remote: 'Remote', concediu: 'Vacation', medical: 'Sick Leave', absent: 'Absent', weekend: 'Weekend', no_data: 'No Data' },
      leaveTitles: { concediu: 'Vacation', medical: 'Sick Leave', remote: 'Remote', absent: 'Absence' },
      guide: [
        { title: '1. Work Business Exit', text: 'Use for client meetings, bank visits, or official errands. Hours are not deducted. Tap "I Returned to Work" when back.' },
        { title: '2. Personal Exit & "Will you return today?"', text: 'If returning today, a temporary exit starts until you tap "I Returned to Work". If not returning, pick "Rest of the day remote" (full hours kept) or "Absent for the rest of the day" (remaining hours deducted).' },
        { title: '3. Sick Leave (1+ days)', text: 'Log via "Sick Leave" for a single day, multi-day range, or partial day (medical appointment).' },
        { title: '4. Vacation, Remote & Partial Day', text: 'Choose Full Day, Partial Day (exact from–to hours), or Rest of Day Remote. Working hours update automatically.' },
        { title: '5. Extra Hours (Overtime)', text: 'Log overtime or weekend work under "Extra Hours" with date, hours, and comment for HR payroll.' }
      ]
    }
  };

  const DEFAULT_ORG_CATALOG = [
    { key: 'administration', labels: { ru: 'Администрация / Office Manager', ro: 'Administrație', en: 'Administration / Office Manager' }, positions: [
      { key: 'office_manager', labels: { ru: 'Офис-менеджер', ro: 'Office Manager', en: 'Office Manager' } },
      { key: 'executive_assistant', labels: { ru: 'Ассистент руководителя', ro: 'Asistent director', en: 'Executive Assistant' } },
      { key: 'administrator', labels: { ru: 'Администратор', ro: 'Administrator', en: 'Administrator' } }
    ]},
    { key: 'accounting', labels: { ru: 'Бухгалтерия', ro: 'Contabilitate', en: 'Accounting' }, positions: [
      { key: 'chief_accountant', labels: { ru: 'Главный бухгалтер', ro: 'Contabil șef', en: 'Chief Accountant' } },
      { key: 'accountant', labels: { ru: 'Бухгалтер', ro: 'Contabil', en: 'Accountant' } },
      { key: 'auditor', labels: { ru: 'Аудитор / Консультант', ro: 'Auditor / Consultant', en: 'Auditor / Consultant' } },
      { key: 'accounting_intern', labels: { ru: 'Стажёр бухгалтерии', ro: 'Stagiar', en: 'Accounting Intern' } }
    ]},
    { key: 'it', labels: { ru: 'IT', ro: 'IT', en: 'IT' }, positions: [
      { key: 'developer', labels: { ru: 'Программист / Fullstack', ro: 'Programator', en: 'Software Developer' } },
      { key: 'sysadmin', labels: { ru: 'Системный администратор', ro: 'Administrator de sistem', en: 'System Administrator' } },
      { key: 'it_support', labels: { ru: 'IT-поддержка', ro: 'Suport IT', en: 'IT Support' } }
    ]},
    { key: 'legal', labels: { ru: 'Юридический отдел', ro: 'Juriști', en: 'Legal' }, positions: [
      { key: 'head_of_legal', labels: { ru: 'Руководитель юридического отдела', ro: 'Șef juriști', en: 'Head of Legal' } },
      { key: 'lawyer', labels: { ru: 'Юрист', ro: 'Jurist', en: 'Lawyer' } },
      { key: 'junior_lawyer', labels: { ru: 'Младший юрист', ro: 'Jurist junior', en: 'Junior Lawyer' } }
    ]},
    { key: 'hr', labels: { ru: 'HR (Кадры)', ro: 'Resurse umane', en: 'Human Resources' }, positions: [
      { key: 'hr_manager', labels: { ru: 'HR-менеджер', ro: 'HR manager', en: 'HR Manager' } },
      { key: 'recruiter', labels: { ru: 'Рекрутер', ro: 'Recrutor', en: 'Recruiter' } }
    ]},
    { key: 'sales_marketing', labels: { ru: 'Продажи / Маркетинг', ro: 'Vânzări / Marketing', en: 'Sales & Marketing' }, positions: [
      { key: 'sales_agent', labels: { ru: 'Менеджер по продажам', ro: 'Agent vânzări', en: 'Sales Specialist' } },
      { key: 'marketing_specialist', labels: { ru: 'Маркетолог', ro: 'Specialist marketing', en: 'Marketing Specialist' } },
      { key: 'project_manager', labels: { ru: 'Проект-менеджер', ro: 'Project manager', en: 'Project Manager' } }
    ]}
  ];

  const state = {
    lang: localStorage.getItem('crowe_app_lang') || 'ru',
    theme: localStorage.getItem('crowe_app_theme') || 'light',
    activeTab: 'tabHome',
    data: null,
    calYear: new Date().getFullYear(),
    calMonth: new Date().getMonth() + 1,
    leaveScope: 'full',
    exitWillReturn: true,
    exitPmode: 'now',
    extraMode: 'hours',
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

  function labelFromObj(obj) {
    if (!obj) return '';
    if (obj.label && !obj.labels) return obj.label;
    const labels = obj.labels || {};
    return labels[state.lang] || labels.ru || labels.ro || obj.label || obj.key || '';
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

  function applyLanguageTexts() {
    document.documentElement.lang = state.lang;
    $('sidebarBrandSub').textContent = tr('brandSub');
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const k = el.getAttribute('data-i18n');
      if (k && typeof tr(k) === 'string') el.textContent = tr(k);
    });
    document.querySelectorAll('#headerLangSwitch .lang-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.lang === state.lang);
    });
    $('onbKicker').textContent = tr('onbKicker');
    $('onbTitle').textContent = tr('onbTitle');
    $('onbSubtitle').textContent = tr('onbSubtitle');
    $('onbNameLabel').textContent = tr('onbNameLabel');
    $('onbDeptLabel').textContent = tr('onbDeptLabel');
    $('onbPosLabel').textContent = tr('onbPosLabel');
    $('onbSubmitBtn').textContent = tr('onbSubmit');
    $('btnCheckIn').textContent = tr('checkInBtn');
    $('btnCheckOut').textContent = tr('checkOutBtn');
    $('btnUndoCheckOut').textContent = tr('undoCheckOutBtn');
    $('btnOpenExitModal').textContent = tr('exitBtn');
    $('btnReturnToWork').textContent = tr('returnBtn');
    $('heroHoursLabel').textContent = tr('hoursToday');
    $('exitModalTitle').textContent = tr('exitModalTitle');
    $('extraModalTitle').textContent = tr('extraModalTitle');
    $('infoModalTitle').textContent = tr('infoModalTitle');

    // Guide modal body (safe DOM)
    const guideMount = $('infoGuideBody');
    if (guideMount) {
      guideMount.textContent = '';
      (tr('guide') || []).forEach((item) => {
        const box = document.createElement('div');
        box.className = 'guide-item';
        const h4 = document.createElement('h4');
        h4.textContent = item.title;
        const p = document.createElement('p');
        p.textContent = item.text;
        box.append(h4, p);
        guideMount.appendChild(box);
      });
    }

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

  function findDeptLabel(deptKey) {
    const d = getCatalog().find((x) => x.key === deptKey);
    return d ? labelFromObj(d) : '';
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

  function updateOnboardingStepsUI() {
    const nameVal = ($('onbFullNameInput')?.value || '').trim();
    const deptKey = $('onbDeptSelect')?.value || '';
    const posKey = $('onbPosSelect')?.value || '';
    const nameOk = nameVal.split(/\s+/).filter(Boolean).length >= 2;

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
      $('sumNameVal').textContent = nameVal;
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
        position_key: 'lawyer',
        department_label: findDeptLabel('legal'),
        position_label: findPosLabel('legal', 'lawyer'),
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
      leaves: registered ? [
        { id: 1, event_type: 'remote', start_date: `${y}-${String(m).padStart(2, '0')}-04`, end_date: `${y}-${String(m).padStart(2, '0')}-04`, day_scope: 'full', comment: 'Работа над договорами' },
        { id: 2, event_type: 'concediu', start_date: `${y}-${String(m).padStart(2, '0')}-09`, end_date: `${y}-${String(m).padStart(2, '0')}-09`, day_scope: 'partial', start_time: '14:00', end_time: '18:00', duration_minutes: 240, comment: 'Половина дня' }
      ] : [],
      extra_hours: registered ? [
        { id: 1, work_date: `${y}-${String(m).padStart(2, '0')}-11`, duration_minutes: 120, hours: 2, start_time: '18:00', end_time: '20:00', comment: 'Подготовка документов к аудиту' }
      ] : [],
      admin_link: '/admin?demo=1',
      office_roster: registered ? {
        counts: { in_office: 11, remote: 3, out_now: 1, departed: 0, away: 2, active_total: 15, total: 17 },
        employees: [
          { id: 101, full_name: 'Alina Degteva', department_key: 'legal', position_key: 'lawyer', status: 'present', arrival_time: '09:02', worked_hours: 8 },
          { id: 102, full_name: 'Denis Fullstack', department_key: 'it', position_key: 'developer', status: 'remote', arrival_time: '09:00', worked_hours: 8 },
          { id: 103, full_name: 'Dina Statnii', department_key: 'accounting', position_key: 'chief_accountant', status: 'present', arrival_time: '08:55', worked_hours: 8 },
          { id: 104, full_name: 'Gabriela HR', department_key: 'hr', position_key: 'hr_manager', status: 'present', arrival_time: '09:00', worked_hours: 8 }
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
      d.today.arrival_time = hmNow;
      d.today.departure_time = null;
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
        is_deductible: body.reason_type === 'personal',
        will_return: true,
        after_exit_mode: 'return',
        comment: body.comment || '',
      };
      d.today.exits.push(ex);
      if (ex.is_open) d.open_exit = ex;
      return d;
    }
    if (endpoint === '/api/webapp/exit/return') {
      if (d.open_exit) {
        d.open_exit.is_open = false;
        d.open_exit.end_hm = hmNow;
        d.open_exit.duration_minutes = 30;
        d.open_exit = null;
      }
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
    if (endpoint === '/api/webapp/assistant') {
      d.assistant_history.push({ role: 'user', text: body.message });
      d.assistant_history.push({ role: 'bot', text: `Принято (демо): «${body.message}». Используйте кнопки на главном экране или напишите детали.` });
      return { ok: true, reply: d.assistant_history[d.assistant_history.length - 1].text, state: d };
    }
    if (endpoint === '/api/webapp/assistant/clear') {
      d.assistant_history = [];
      return { ok: true };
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
      $('topbarDate').textContent = `${d.schedule.today_dmy} · ${d.schedule.work_start}–${d.schedule.work_end}`;
      const inviteHref = d.schedule.invite_url || '/invite';
      $('linkSidebarInvite').href = inviteHref;
    }

    if (!d.registered) {
      $('onboardingView').classList.remove('hidden');
      $('mainView').classList.add('hidden');
      $('sidebarUserCard').classList.add('hidden');
      populateOnboardingCatalog();
      return;
    }

    $('onboardingView').classList.add('hidden');
    $('mainView').classList.remove('hidden');
    $('sidebarUserCard').classList.remove('hidden');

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
    $('navItemOffice').classList.toggle('hidden', !isAdmin);
    $('linkSidebarAdmin').classList.toggle('hidden', !isAdmin);
    if (d.admin_link) {
      $('linkSidebarAdmin').href = d.admin_link;
      $('btnOpenFullAdmin').href = d.admin_link;
    }

    renderToday();
    renderCalendar();
    renderHistory();
    renderAssistant();
    if (isAdmin && d.office_roster) renderOfficeRoster();
  }

  function renderToday() {
    const d = state.data;
    const td = d.today;
    const sch = d.schedule || {};
    if (!td) return;

    const badge = $('heroStatusBadge');
    badge.setAttribute('data-status', td.status);
    badge.textContent = (tr('statusLabels') || {})[td.status] || td.status_label || td.status;

    $('heroHoursVal').textContent = `${td.worked_hours} ${tr('unitH')}`;
    $('heroHoursSub').textContent = tr('normSub')
      .replace('{h}', sch.standard_work_hours || 8)
      .replace('{start}', sch.work_start || '09:00')
      .replace('{end}', sch.work_end || '18:00');

    // Meta strip
    const meta = $('heroMetaStrip');
    meta.textContent = '';
    const items = [];
    if (td.arrival_time) items.push(`${tr('arrivalLbl')}: ${td.arrival_time}`);
    if (td.departure_time) items.push(`${tr('departureLbl')}: ${td.departure_time}`);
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

    // Quick presence buttons
    const canCheckIn = !td.is_checked_in && !td.is_departed && (td.status === 'present' || td.status === 'remote');
    const canCheckOut = !td.is_departed && (td.status === 'present' || td.status === 'remote');
    $('btnCheckIn').classList.toggle('hidden', !canCheckIn);
    $('btnCheckOut').classList.toggle('hidden', !canCheckOut);
    $('btnUndoCheckOut').classList.toggle('hidden', !td.is_departed);

    // Open exit banner
    const openEx = d.open_exit;
    if (openEx) {
      $('openExitBanner').classList.remove('hidden');
      $('openExitTitle').textContent = openEx.reason_type === 'business'
        ? `${tr('exitBusiness')} (${openEx.start_hm || ''})`
        : `${tr('exitPersonal')} (${openEx.start_hm || ''})`;
      $('openExitSub').textContent = openEx.comment || `${openEx.start_hm || ''} → ...`;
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

        if (ex.is_open) {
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
    (mData.days || []).forEach((day) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'cal-cell';
      if (day.is_weekend) btn.classList.add('weekend');
      if (day.date === today) btn.classList.add('today');

      const num = document.createElement('span');
      num.className = 'cal-day-num';
      num.textContent = String(Number(day.date.slice(8, 10)));
      btn.appendChild(num);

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
        const det = $('calDayDetail');
        det.classList.remove('hidden');
        const stLbl = (tr('statusLabels') || {})[day.status] || day.status;
        const parts = [`${day.date} · ${stLbl} · ${day.worked_hours} ${tr('unitH')}`];
        if (day.partial_leave_display) parts.push(`${tr('partialLbl')}: ${day.partial_leave_display}`);
        if (day.extra_hours > 0) parts.push(`Extra: +${day.extra_hours} ${tr('unitH')}`);
        det.textContent = parts.join(' | ');
      });
      grid.appendChild(btn);
    });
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

  function renderAssistant() {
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

  function renderOfficeRoster() {
    const roster = state.data && state.data.office_roster;
    if (!roster) return;
    const c = roster.counts || {};
    $('officeRosterCounts').textContent = `${tr('statusLabels').present}: ${c.in_office || 0} · ${tr('statusLabels').remote}: ${c.remote || 0} · Total: ${c.total || 0}`;
    const mount = $('officeRosterList');
    mount.textContent = '';
    (roster.employees || []).forEach((emp) => {
      const row = document.createElement('div');
      row.className = 'record-row';
      const main = document.createElement('div');
      main.className = 'record-main';
      const title = document.createElement('div');
      title.className = 'record-title';
      title.textContent = emp.full_name;
      const sub = document.createElement('div');
      sub.className = 'record-sub';
      const dLbl = emp.department_key ? findDeptLabel(emp.department_key) : (emp.department_label || '');
      sub.textContent = [dLbl, emp.arrival_time ? `${tr('arrivalLbl')} ${emp.arrival_time}` : ''].filter(Boolean).join(' · ') || '—';
      main.append(title, sub);

      const badge = document.createElement('span');
      badge.className = 'status-badge';
      badge.setAttribute('data-status', emp.status);
      badge.textContent = (tr('statusLabels') || {})[emp.status] || emp.status;
      row.append(main, badge);
      mount.appendChild(row);
    });
  }

  // ---- Navigation & Modals ----
  function switchTab(tabId) {
    state.activeTab = tabId;
    document.querySelectorAll('.tab-panel').forEach((p) => p.classList.toggle('active', p.id === tabId));
    document.querySelectorAll('#sidebarNav .nav-item').forEach((b) => b.classList.toggle('active', b.dataset.tab === tabId));
    const activeBtn = document.querySelector(`#sidebarNav .nav-item[data-tab="${tabId}"] span`);
    if (activeBtn) $('topbarTitle').textContent = activeBtn.textContent;
    closeMobileSidebar();
  }

  function openMobileSidebar() {
    $('portalSidebar').classList.add('open');
    $('sidebarBackdrop').classList.remove('hidden');
  }

  function closeMobileSidebar() {
    $('portalSidebar').classList.remove('open');
    $('sidebarBackdrop').classList.add('hidden');
  }

  function openModal(id) { $(id)?.classList.remove('hidden'); }
  function closeModal(id) { $(id)?.classList.add('hidden'); }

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

  // ---- Event Wiring ----
  function bindEvents() {
    $('btnOpenSidebar').addEventListener('click', openMobileSidebar);
    $('btnCloseSidebar').addEventListener('click', closeMobileSidebar);
    $('sidebarBackdrop').addEventListener('click', closeMobileSidebar);

    document.querySelectorAll('#sidebarNav .nav-item').forEach((btn) => {
      btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    $('btnSidebarInfo').addEventListener('click', () => { closeMobileSidebar(); openModal('infoModal'); });
    $('btnTopbarInfo').addEventListener('click', () => openModal('infoModal'));

    document.querySelectorAll('[data-close-modal]').forEach((btn) => {
      btn.addEventListener('click', () => closeModal(btn.getAttribute('data-close-modal')));
    });

    document.querySelectorAll('.modal-backdrop').forEach((bd) => {
      bd.addEventListener('click', (e) => {
        if (e.target === bd) bd.classList.add('hidden');
      });
    });

    document.querySelectorAll('#headerLangSwitch .lang-btn').forEach((btn) => {
      btn.addEventListener('click', async () => {
        state.lang = btn.dataset.lang;
        localStorage.setItem('crowe_app_lang', state.lang);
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

    // Strict 3-step onboarding events
    $('onbFullNameInput').addEventListener('input', updateOnboardingStepsUI);
    $('onbDeptSelect').addEventListener('change', (e) => {
      populateOnboardingPositions(e.target.value, '');
    });
    $('onbPosSelect').addEventListener('change', updateOnboardingStepsUI);

    $('onboardingForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const errEl = $('onbError');
      errEl.classList.add('hidden');
      const fullName = $('onbFullNameInput').value.trim();
      const deptKey = $('onbDeptSelect').value;
      const posKey = $('onbPosSelect').value;

      if (fullName.split(/\s+/).filter(Boolean).length < 2) {
        errEl.textContent = tr('errName');
        errEl.classList.remove('hidden');
        return;
      }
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

    $('leaveForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const eventType = $('leaveEventType').value;
      const startDate = $('leaveStartDate').value || todayIso();
      const endDate = state.leaveScope === 'full' ? ($('leaveEndDate').value || startDate) : startDate;
      const payload = {
        event_type: eventType,
        start_date: startDate,
        end_date: endDate,
        day_scope: state.leaveScope,
        comment: $('leaveComment').value.trim(),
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
      const comment = $('exitComment').value.trim();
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
      const payload = {
        work_date: $('extraDate').value || todayIso(),
        comment: $('extraComment').value.trim(),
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
      try {
        const res = await apiCall('/api/webapp/assistant', { message: msg, language: state.lang });
        if (res.state) state.data = res.state;
        renderAll();
      } catch (err) { showToast(err.message, true); }
    });

    $('btnClearAssistant').addEventListener('click', async () => {
      try {
        await apiCall('/api/webapp/assistant/clear', {});
        if (state.data) state.data.assistant_history = [];
        renderAssistant();
      } catch (err) { showToast(err.message, true); }
    });

    $('btnRefreshRoster').addEventListener('click', async () => {
      try {
        state.data = await apiCall('/api/webapp/state', {});
        renderAll();
      } catch (err) { showToast(err.message, true); }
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
