/* Crowe Portal · HR Admin Panel Client Controller
 * Features: Department count chips filter, Daily & Monthly attendance views,
 * HR Employee Transfer (Department -> Position), Add Custom Department (e.g. Stagiari),
 * Extra Hours management, Offline SVG QR Invite & Portal API docs, and ?demo=1 preview mode.
 */
(function () {
  'use strict';

  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  if (tg) {
    try { tg.ready(); tg.expand(); } catch (_) {}
  }

  const URL_PARAMS = new URLSearchParams(window.location.search);
  const DEMO_MODE = URL_PARAMS.get('demo') === '1';

  const I18N = {
    ru: {
      brandSub: 'HR · Учёт времени',
      headerTitle: 'HR · Учёт рабочего времени',
      headerSub: 'Присутствие, выходы, частичные дни, Extra-часы и ежемесячный табель',
      navAttendance: 'Учёт времени',
      navReports: 'Отчёты',
      navEmployees: 'Сотрудники',
      navLogs: 'Журнал и Extra',
      navOrg: 'Отделы и HR',
      navSettings: 'Настройки',
      navInvite: 'QR и Портал API',
      openInvitePage: 'Открыть страницу QR',
      allDepts: 'Все',
      unassignedDept: 'Без отдела',
      modeDaily: 'Ежедневно',
      modeMonthly: 'Помесячно',
      btnToday: 'Сегодня',
      btnRefresh: 'Обновить',
      btnExportQuick: 'Скачать Excel',
      btnAllReports: 'Все отчёты →',
      btnExportBrief: 'Табель Excel',
      btnExportDetailed: 'Экспорт Excel (Часы)',
      btnExportHtml: 'HTML (RO)',
      reportsTitle: 'Отчёты и выгрузка табеля',
      reportsSub: 'Выберите период в один клик и скачайте готовый файл для бухгалтерии или печати',
      presetToday: 'Сегодня',
      presetWeek: 'Эта неделя',
      presetMonth: 'Текущий месяц',
      presetPrevMonth: 'Прошлый месяц',
      repDateFrom: 'Дата с',
      repDateTo: 'Дата по',
      repBriefTitle: 'Простой табель для подписи',
      repBriefDesc: 'Компактная таблица Excel: сотрудники, отделы, статусы по дням и итоговые дни — ничего лишнего.',
      repDetailedTitle: 'Полный отчёт по часам и Extra',
      repDetailedDesc: 'Детальный расчёт для бухгалтерии: отработанные часы, вычеты, часть дня, удалёнка и переработки Extra.',
      repHtmlTitle: 'Готовый PDF и прямая печать',
      repHtmlDesc: 'Мгновенно скачайте фирменный A4 PDF-файл с подписями или отправьте табель сразу на принтер в один клик.',
      btnDownloadExcel: 'Скачать Excel',
      btnDownloadPdf: 'Скачать PDF',
      btnPdfShort: 'PDF',
      btnPrintNow: 'Печать',
      btnPrintImmediate: 'Распечатать сразу',
      btnOpenPrint: 'Открыть для печати',
      pdfDownloadedToast: 'PDF-отчёт сформирован и скачан',
      printReadyToast: 'Документ отправлен на печать',
      settingsExportedToast: 'Настройки экспортированы в JSON',
      settingsImportedToast: 'Настройки импортированы и применены',
      btnExportJson: 'Экспорт JSON',
      btnImportJson: 'Импорт JSON',
      orgCardsTitle: 'Управление отделами и должностями',
      orgCardsSub: 'Добавляйте новые должности прямо в карточке отдела — все названия автоматически переводятся при смене языка',
      addPosPlaceholderRu: 'Новая должность (RU)',
      addPosPlaceholderRo: 'Funcție (RO, опц.)',
      addPosBtn: '+ Должность',
      positionsCountLbl: 'должн.',
      searchPlaceholder: 'Поиск по ФИО...',
      addDeptModalTitle: 'Добавить новый департамент',
      positionsListLbl: 'Должности в отделе',
      settingsTitle: 'Центр настроек HR-портала',
      settingsSub: 'Гибкая настройка внешнего вида, колонок таблицы, рабочего графика, правил учёта, напоминаний и PDF-отчётов',
      custLookTitle: '1. Брендинг и оформление портала',
      custCompanyLabel: 'Название компании / портала',
      custSubLabel: 'Подзаголовок в шапке',
      custSidebarColorLabel: 'Синяя левая панель (Crowe Portal)',
      custBrandAccentLabel: 'Акцентный цвет значка и полосы',
      custDefaultThemeLbl: 'Тема по умолчанию',
      themeLight: 'Светлая',
      themeDark: 'Тёмная',
      custDefaultLangLbl: 'Язык по умолчанию',
      custTableTitle: '2. Таблица табеля и интерфейс',
      custDensityLabel: 'Плотность строк таблицы',
      densityComf: 'Комфортная',
      densityCompact: 'Компактная',
      densitySpacious: 'Просторная',
      custSortLabel: 'Сортировка сотрудников по умолчанию',
      sortByName: 'По ФИО (А → Я)',
      sortByDept: 'По департаменту',
      sortByStatus: 'По статусу присутствия',
      sortByHours: 'По часам (убывание)',
      custColsLabel: 'Видимые элементы и колонки табеля',
      custShowKpiLbl: 'Верхние KPI-карточки',
      custShowAvatarsLbl: 'Аватары инициалов',
      custShowDeptLbl: 'Отдел под именем',
      custShowExitsLbl: 'Колонка «Выходы»',
      custShowPartialLbl: 'Колонка «Часть дня»',
      custShowExtraLbl: 'Колонка «Extra-часы»',
      custHighlightLateLbl: 'Подсвечивать опоздания',
      custScheduleTitle: '3. Рабочий график и правила учёта',
      custWorkStartLbl: 'Начало смены',
      custWorkEndLbl: 'Конец смены',
      custNormLbl: 'Норма (ч)',
      custLunchLbl: 'Обед (мин)',
      custGraceLbl: 'Допуск опозд. (мин)',
      custRoundingLbl: 'Округление часов',
      roundExact: 'Точно (мин)',
      round15: 'До 15 мин',
      round30: 'До 30 мин',
      custWorkDaysLbl: 'Рабочие дни компании',
      custAutoClearLbl: 'Ежедневный авто-сброс присутствия',
      custAutoClearTimeLbl: 'Время авто-сброса',
      custPolicyTitle: '4. Политика заявок и напоминания',
      custAllowPartialLbl: 'Разрешить оформление части дня (по часам)',
      custAllowRemoteRestLbl: 'Разрешить «Остаток дня удалённо» при выходе',
      custAllowExtraLbl: 'Разрешить сотрудникам добавлять Extra-часы',
      custReqCommentLbl: 'Обязательный комментарий при личном выходе',
      custEnableNotesLbl: 'Включить заметки в календаре сотрудников',
      custMorningRemLbl: 'Утреннее напоминание о приходе',
      custEveningRemLbl: 'Вечерняя рассылка (конец дня / Extra каждый час)',
      custReportsTitle: '5. Настройки отчётов, PDF и печати',
      custRepFormatLbl: 'Формат отчёта по умолчанию',
      repDetailedOpt: 'Полный отчёт (часы + Extra)',
      repBriefOpt: 'Простой табель для подписи',
      custRepLangLbl: 'Язык PDF и печати',
      repLangAuto: 'Как в интерфейсе',
      custPdfOrientLbl: 'Ориентация листа PDF / печати',
      orientLandscape: 'Альбомная (A4 Landscape)',
      orientPortrait: 'Книжная (A4 Portrait)',
      custSignerHrLbl: 'Подписант 1 (HR / ответственный)',
      custSignerDirLbl: 'Подписант 2 (руководитель)',
      custRepExtraLbl: 'Включать Extra-часы в PDF и печать',
      custRepSigsLbl: 'Добавлять блок подписей внизу документа',
      weekdaysShort: ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'],
      saveSettingsBtn: 'Сохранить настройки',
      kpiPresent: 'Присутствуют',
      kpiRemote: 'Удалённо',
      kpiConcediu: 'В отпуске',
      kpiMedical: 'Больничный',
      kpiDeducted: 'Вычеты (период)',
      kpiExtra: 'Extra-часы',
      dailyTitle: 'Ежедневный учёт',
      monthlyTitle: 'Помесячный табель',
      matrixHint: 'Нажмите на ячейку для ручной правки',
      thEmployee: 'Сотрудник',
      thStatus: 'Статус',
      thArrival: 'Приход',
      thDeparture: 'Уход',
      thExits: 'Выходы',
      thPartial: 'Часть дня',
      thHours: 'Часы',
      thExtra: 'Extra',
      thEdit: 'Действие',
      thFullName: 'Имя и фамилия',
      thPosition: 'Должность',
      thDepartment: 'Департамент',
      thRegDate: 'В учёте с',
      thState: 'Статус',
      thActions: 'Действия',
      thDate: 'Дата',
      thTimeRange: 'Интервал',
      thComment: 'Комментарий',
      thType: 'Тип / Режим',
      thPeriod: 'Период',
      thEmpCount: 'Сотрудников',
      thPresentToday: 'Присутствуют сегодня',
      thRemoteToday: 'Удалённо сегодня',
      thWorkedPeriod: 'Часы (период)',
      empDirTitle: 'Справочник сотрудников',
      empDirSub: 'Перевод между отделами, должности и привязка к Telegram',
      btnAddEmployee: '+ Добавить сотрудника',
      logsTitle: 'Журнал выходов, заявок и Extra-часов',
      logsSub: 'Детальная история за выбранный период',
      extraLogTitle: 'Extra — Дополнительные часы (переработки)',
      exitsLogTitle: 'Выходы из офиса',
      leavesLogTitle: 'Отпуск / Больничный / Удалёнка',
      orgTitle: 'Департаменты и настройки HR',
      orgSub: 'Сводка численности по отделам и добавление новых подразделений (например, Stagiari)',
      btnAutoClear: 'Авто-сброс',
      btnAddDept: '+ Добавить отдел',
      qrCardTitle: 'Общая ссылка и QR-код для регистрации',
      qrCardSub: 'Распечатайте или отправьте новым сотрудникам. При переходе бот запустит пошаговую регистрацию.',
      copyLinkBtn: 'Скопировать ссылку',
      openPrintPoster: 'Страница печати QR',
      portalApiTitle: 'Интеграция с Crowe Portal (REST API)',
      portalApiSub: 'Read-only JSON-эндпоинты для прямой синхронизации сотрудников, часов, частичных дней и Extra-часов.',
      editBtn: 'Редактировать',
      transferBtn: 'Отдел',
      deleteBtn: 'Удалить',
      activeTag: 'Активен',
      unlinkedTag: 'Не привязан',
      ofWord: 'из',
      unitH: 'ч',
      savedToast: 'Изменения сохранены',
      copiedToast: 'Ссылка скопирована',
      cancelBtn: 'Отмена',
      saveBtn: 'Сохранить',
      resetBtn: 'Сбросить',
      deductedMinLbl: 'Вычет (мин)',
      overrideMinLbl: 'Ручные минуты (опц.)',
      thAutoClear: 'Авто-сброс',
      acDefaultShort: 'общ.',
      btnAutoClearUser: 'Сброс',
      uacModalTitle: 'Личное время авто-сброса',
      uacModalDesc: 'Установите более раннее или более позднее время авто-сброса присутствия для этого сотрудника либо верните общее время компании.',
      uacPresetsLbl: 'Быстрый выбор',
      uacDefaultBtn: 'По умолчанию',
      uacCustomTimeLbl: 'Точное время (пусто = общее по компании)',
      delUserModalTitle: 'Удалить учётную запись?',
      delUserWarn: 'Учётная запись и привязка Telegram будут удалены. Если сотрудник вернётся позже, ему нужно будет пройти регистрацию заново.',
      delUserConfirmBtn: 'Удалить аккаунт',
      userDeletedToast: 'Учётная запись сотрудника удалена',
      userAutoClearSavedToast: 'Время авто-сброса обновлено',
      fioOnlyHint: 'Только настоящее ФИО (имя и фамилия), без никнеймов и цифр.',
      fioInvalidErr: 'Укажите настоящее ФИО (минимум имя и фамилия, только буквы без цифр и никнеймов).',
      statuses: { present: 'Присутствует', remote: 'Удалённо', concediu: 'Отпуск', medical: 'Больничный', absent: 'Отсутствует', weekend: 'Выходной', no_data: 'Нет данных' },
      checkinStatuses: { auto: 'В работе (авто)', on_time: 'На месте', late: 'Немного опаздывает' },
      checkinStatusLbl: 'Утренний статус',
      checkinStatusNone: 'Обычный (без отметки)',
      autoTag: 'авто',
      expectedShort: 'ожид.',
      timelineCol: 'Хронология',
      exitOutShort: 'вне офиса'
    },
    ro: {
      brandSub: 'HR · Evidența timpului',
      headerTitle: 'Resurse umane · Evidența timpului',
      headerSub: 'Prezența, ieșirile, părți de zi, ore Extra și pontajul lunar al angajaților',
      navAttendance: 'Evidența timpului',
      navReports: 'Rapoarte',
      navEmployees: 'Angajați',
      navLogs: 'Jurnal & Extra',
      navOrg: 'Departamente HR',
      navSettings: 'Setări',
      navInvite: 'QR & Portal API',
      openInvitePage: 'Deschide pagina QR',
      allDepts: 'Toate',
      unassignedDept: 'Fără departament',
      modeDaily: 'Zilnic',
      modeMonthly: 'Lunar',
      btnToday: 'Azi',
      btnRefresh: 'Actualizează',
      btnExportQuick: 'Descarcă Excel',
      btnAllReports: 'Toate rapoartele →',
      btnExportBrief: 'Tabel Excel',
      btnExportDetailed: 'Exportă Excel',
      btnExportHtml: 'HTML (RO)',
      reportsTitle: 'Rapoarte și export pontaj',
      reportsSub: 'Alegeți perioada dintr-un clic și descărcați fișierul pregătit pentru contabilitate sau tipărire',
      presetToday: 'Azi',
      presetWeek: 'Săptămâna aceasta',
      presetMonth: 'Luna curentă',
      presetPrevMonth: 'Luna trecută',
      repDateFrom: 'De la data',
      repDateTo: 'Până la data',
      repBriefTitle: 'Tabel simplu pentru semnătură',
      repBriefDesc: 'Fișier Excel compact: angajați, departamente, prezența pe zile și totalul zilelor.',
      repDetailedTitle: 'Raport complet ore și Extra',
      repDetailedDesc: 'Calcul detaliat pentru contabilitate: ore lucrate, rețineri, parte din zi, distanță și ore Extra.',
      repHtmlTitle: 'PDF gata și tipărire directă',
      repHtmlDesc: 'Descărcați instant fișierul PDF A4 cu semnături sau trimiteți tabelul direct la imprimantă dintr-un clic.',
      btnDownloadExcel: 'Descarcă Excel',
      btnDownloadPdf: 'Descarcă PDF',
      btnPdfShort: 'PDF',
      btnPrintNow: 'Tipărește',
      btnPrintImmediate: 'Tipărește imediat',
      btnOpenPrint: 'Deschide pentru tipărire',
      pdfDownloadedToast: 'Raportul PDF a fost generat și descărcat',
      printReadyToast: 'Documentul a fost trimis la imprimantă',
      settingsExportedToast: 'Setările au fost exportate în JSON',
      settingsImportedToast: 'Setările au fost importate și aplicate',
      btnExportJson: 'Export JSON',
      btnImportJson: 'Import JSON',
      orgCardsTitle: 'Administrare departamente și funcții',
      orgCardsSub: 'Adăugați funcții noi direct în cardul departamentului — denumirile se traduc automat la schimbarea limbii',
      addPosPlaceholderRu: 'Funcție (RU)',
      addPosPlaceholderRo: 'Funcție (RO, opț.)',
      addPosBtn: '+ Funcție',
      positionsCountLbl: 'funcții',
      searchPlaceholder: 'Caută după nume...',
      addDeptModalTitle: 'Adaugă departament nou',
      positionsListLbl: 'Funcții în departament',
      settingsTitle: 'Centrul de configurare HR Portal',
      settingsSub: 'Personalizare completă pentru aspect, coloane, program de lucru, reguli, notificări și rapoarte PDF',
      custLookTitle: '1. Branding și aspect portal',
      custCompanyLabel: 'Denumire companie / portal',
      custSubLabel: 'Subtitlu în antet',
      custSidebarColorLabel: 'Bară laterală albastră (Crowe Portal)',
      custBrandAccentLabel: 'Culoare accent siglă și bandă',
      custDefaultThemeLbl: 'Temă implicită',
      themeLight: 'Luminoasă',
      themeDark: 'Întunecată',
      custDefaultLangLbl: 'Limbă implicită',
      custTableTitle: '2. Tabel pontaj și interfață',
      custDensityLabel: 'Densitatea rândurilor',
      densityComf: 'Confortabilă',
      densityCompact: 'Compactă',
      densitySpacious: 'Aerisită',
      custSortLabel: 'Sortare implicită angajați',
      sortByName: 'După nume (A → Z)',
      sortByDept: 'După departament',
      sortByStatus: 'După statut prezență',
      sortByHours: 'După ore (descrescător)',
      custColsLabel: 'Elemente și coloane vizibile',
      custShowKpiLbl: 'Carduri KPI de sus',
      custShowAvatarsLbl: 'Avatare inițiale',
      custShowDeptLbl: 'Departament sub nume',
      custShowExitsLbl: 'Coloana «Ieșiri»',
      custShowPartialLbl: 'Coloana «Parte din zi»',
      custShowExtraLbl: 'Coloana «Ore Extra»',
      custHighlightLateLbl: 'Evidențiază întârzierile',
      custScheduleTitle: '3. Program de lucru și reguli',
      custWorkStartLbl: 'Început program',
      custWorkEndLbl: 'Sfârșit program',
      custNormLbl: 'Normă (h)',
      custLunchLbl: 'Prânz (min)',
      custGraceLbl: 'Toleranță (min)',
      custRoundingLbl: 'Rotunjire ore',
      roundExact: 'Exact (min)',
      round15: 'La 15 min',
      round30: 'La 30 min',
      custWorkDaysLbl: 'Zile lucrătoare companie',
      custAutoClearLbl: 'Auto-resetare zilnică a prezenței',
      custAutoClearTimeLbl: 'Ora de auto-reset',
      custPolicyTitle: '4. Politici cereri și notificări',
      custAllowPartialLbl: 'Permite înregistrare parte din zi (pe ore)',
      custAllowRemoteRestLbl: 'Permite «Restul zilei la distanță» la ieșire',
      custAllowExtraLbl: 'Permite angajaților să adauge ore Extra',
      custReqCommentLbl: 'Comentariu obligatoriu la ieșire personală',
      custEnableNotesLbl: 'Activează notițele în calendarul angajaților',
      custMorningRemLbl: 'Reminder dimineață pentru prezență',
      custEveningRemLbl: 'Mesaj automat seară (sfârșit zi / Extra la fiecare oră)',
      custReportsTitle: '5. Setări rapoarte, PDF și tipărire',
      custRepFormatLbl: 'Format implicit raport',
      repDetailedOpt: 'Raport complet (ore + Extra)',
      repBriefOpt: 'Tabel simplu pentru semnătură',
      custRepLangLbl: 'Limbă PDF și tipărire',
      repLangAuto: 'Ca în interfață',
      custPdfOrientLbl: 'Orientare pagină PDF / tipărire',
      orientLandscape: 'Peisaj (A4 Landscape)',
      orientPortrait: 'Portret (A4 Portrait)',
      custSignerHrLbl: 'Semnatar 1 (HR / responsabil)',
      custSignerDirLbl: 'Semnatar 2 (conducător)',
      custRepExtraLbl: 'Include ore Extra în PDF și tipărire',
      custRepSigsLbl: 'Adaugă bloc de semnături jos',
      weekdaysShort: ['Lu', 'Ma', 'Mi', 'Jo', 'Vi', 'Sâ', 'Du'],
      saveSettingsBtn: 'Salvează setările',
      kpiPresent: 'Prezenți',
      kpiRemote: 'La distanță',
      kpiConcediu: 'În concediu',
      kpiMedical: 'Concediu medical',
      kpiDeducted: 'Rețineri (perioadă)',
      kpiExtra: 'Ore Extra',
      dailyTitle: 'Evidență zilnică',
      monthlyTitle: 'Pontaj lunar',
      matrixHint: 'Apăsați pe orice celulă pentru editare manuală',
      thEmployee: 'Angajat',
      thStatus: 'Prezent / Statut',
      thArrival: 'Ora sosirii',
      thDeparture: 'Ora plecării',
      thExits: 'Ieșiri',
      thPartial: 'Parte din zi',
      thHours: 'Ore lucrate',
      thExtra: 'Extra',
      thEdit: 'Editare',
      thFullName: 'Nume și prenume',
      thPosition: 'Funcție',
      thDepartment: 'Departament',
      thRegDate: 'Data angajării',
      thState: 'Statut',
      thActions: 'Cabinet',
      thDate: 'Data',
      thTimeRange: 'Interval',
      thComment: 'Comentariu',
      thType: 'Tip',
      thPeriod: 'Perioadă',
      thEmpCount: 'Angajați',
      thPresentToday: 'Prezenți azi',
      thRemoteToday: 'La distanță azi',
      thWorkedPeriod: 'Ore (perioadă)',
      empDirTitle: 'Lista angajaților',
      empDirSub: 'Transfer între departamente, funcții și conectare Telegram',
      btnAddEmployee: '+ Adaugă angajat',
      logsTitle: 'Jurnal ieșiri, concedii și ore Extra',
      logsSub: 'Istoric detaliat pentru perioada selectată',
      extraLogTitle: 'Extra — Ore suplimentare',
      exitsLogTitle: 'Ieșiri din oficiu',
      leavesLogTitle: 'Concediu / Medical / La distanță',
      orgTitle: 'Departamente și setări HR',
      orgSub: 'Structura pe departamente și adăugare departamente noi (ex. Stagiari)',
      btnAutoClear: 'Auto-reset',
      btnAddDept: '+ Adaugă departament',
      qrCardTitle: 'Link unic și cod QR de înregistrare',
      qrCardSub: 'Tipăriți sau trimiteți noilor angajați pentru înregistrare ghidată.',
      copyLinkBtn: 'Copiază linkul',
      openPrintPoster: 'Pagină tipărire QR',
      portalApiTitle: 'Integrare Crowe Portal (REST API)',
      portalApiSub: 'Endpoint-uri JSON read-only pentru sincronizare directă în portal.',
      editBtn: 'Editează',
      transferBtn: 'Departament',
      deleteBtn: 'Șterge',
      activeTag: 'Activ',
      unlinkedTag: 'Neconectat',
      ofWord: 'din',
      unitH: 'h',
      savedToast: 'Salvat cu succes',
      copiedToast: 'Linkul a fost copiat',
      cancelBtn: 'Anulare',
      saveBtn: 'Salvează',
      resetBtn: 'Resetează',
      deductedMinLbl: 'Reținut (min)',
      overrideMinLbl: 'Minute manuale (opț.)',
      thAutoClear: 'Auto-reset',
      acDefaultShort: 'implicit',
      btnAutoClearUser: 'Auto-reset',
      uacModalTitle: 'Ora personală de auto-reset',
      uacModalDesc: 'Setați o oră mai devreme sau mai târziu pentru resetarea prezenței acestui angajat, sau reveniți la ora generală.',
      uacPresetsLbl: 'Selecție rapidă',
      uacDefaultBtn: 'Implicit',
      uacCustomTimeLbl: 'Ora exactă (gol = ora generală)',
      delUserModalTitle: 'Ștergeți contul angajatului?',
      delUserWarn: 'Contul și conectarea Telegram vor fi șterse. Dacă angajatul revine ulterior, va trebui să se înregistreze din nou.',
      delUserConfirmBtn: 'Șterge contul',
      userDeletedToast: 'Contul angajatului a fost șters',
      userAutoClearSavedToast: 'Ora de auto-reset a fost actualizată',
      fioOnlyHint: 'Doar nume și prenume real, fără porecle sau cifre.',
      fioInvalidErr: 'Introduceți numele și prenumele real (minim 2 cuvinte, doar litere).',
      statuses: { present: 'Prezent', remote: 'La distanță', concediu: 'Concediu', medical: 'Medical', absent: 'Absent', weekend: 'Weekend', no_data: 'Fără date' },
      checkinStatuses: { auto: 'În lucru (auto)', on_time: 'La birou', late: 'Întârzie puțin' },
      checkinStatusLbl: 'Status dimineață',
      checkinStatusNone: 'Normal (fără marcaj)',
      autoTag: 'auto',
      expectedShort: 'est.',
      timelineCol: 'Cronologie',
      exitOutShort: 'în afara oficiului'
    },
    en: {
      brandSub: 'HR · Time Tracking',
      headerTitle: 'HR · Time & Attendance',
      headerSub: 'Presence, exits, partial days, Extra hours, and monthly timesheet',
      navAttendance: 'Attendance',
      navReports: 'Reports',
      navEmployees: 'Employees',
      navLogs: 'Logs & Extra',
      navOrg: 'Departments & HR',
      navSettings: 'Settings',
      navInvite: 'QR & Portal API',
      openInvitePage: 'Open QR Page',
      allDepts: 'All',
      unassignedDept: 'Unassigned',
      modeDaily: 'Daily',
      modeMonthly: 'Monthly',
      btnToday: 'Today',
      btnRefresh: 'Refresh',
      btnExportQuick: 'Download Excel',
      btnAllReports: 'All reports →',
      btnExportBrief: 'Brief Excel',
      btnExportDetailed: 'Export Excel',
      btnExportHtml: 'HTML (RO)',
      reportsTitle: 'Reports & Timesheet Export',
      reportsSub: 'Pick a period in one click and download a clean file for payroll or printing',
      presetToday: 'Today',
      presetWeek: 'This Week',
      presetMonth: 'Current Month',
      presetPrevMonth: 'Last Month',
      repDateFrom: 'From Date',
      repDateTo: 'To Date',
      repBriefTitle: 'Simple Sign-off Timesheet',
      repBriefDesc: 'Compact Excel table: employees, departments, daily statuses and total days — clean and ready to sign.',
      repDetailedTitle: 'Full Hours & Extra Report',
      repDetailedDesc: 'Detailed payroll breakdown: worked hours, deductions, partial days, remote and Extra overtime.',
      repHtmlTitle: 'Instant PDF & Direct Print',
      repHtmlDesc: 'Download a ready-to-sign A4 PDF file or send the timesheet straight to your printer in one click.',
      btnDownloadExcel: 'Download Excel',
      btnDownloadPdf: 'Download PDF',
      btnPdfShort: 'PDF',
      btnPrintNow: 'Print',
      btnPrintImmediate: 'Print Immediately',
      btnOpenPrint: 'Open for Print',
      pdfDownloadedToast: 'PDF report generated and downloaded',
      printReadyToast: 'Sent document to printer',
      settingsExportedToast: 'Settings exported to JSON',
      settingsImportedToast: 'Settings imported and applied',
      btnExportJson: 'Export JSON',
      btnImportJson: 'Import JSON',
      orgCardsTitle: 'Manage Departments & Positions',
      orgCardsSub: 'Add new positions directly on any department card — all names translate automatically by language',
      addPosPlaceholderRu: 'Position name (RU)',
      addPosPlaceholderRo: 'Position (RO, opt.)',
      addPosBtn: '+ Position',
      positionsCountLbl: 'roles',
      searchPlaceholder: 'Search by name...',
      addDeptModalTitle: 'Add New Department',
      positionsListLbl: 'Positions in department',
      settingsTitle: 'HR Portal Control Center',
      settingsSub: 'Customize portal branding, table layout, work schedule, attendance policies, reminders, and PDF defaults',
      custLookTitle: '1. Branding & Portal Look',
      custCompanyLabel: 'Company / Portal Name',
      custSubLabel: 'Header Subtitle',
      custSidebarColorLabel: 'Blue Left Sidebar (Crowe Portal)',
      custBrandAccentLabel: 'Brand Mark & Accent Stripe',
      custDefaultThemeLbl: 'Default Theme',
      themeLight: 'Light',
      themeDark: 'Dark',
      custDefaultLangLbl: 'Default Language',
      custTableTitle: '2. Timesheet Table & UI',
      custDensityLabel: 'Table Row Density',
      densityComf: 'Comfortable',
      densityCompact: 'Compact',
      densitySpacious: 'Spacious',
      custSortLabel: 'Default Employee Sort',
      sortByName: 'By Name (A → Z)',
      sortByDept: 'By Department',
      sortByStatus: 'By Attendance Status',
      sortByHours: 'By Hours (High → Low)',
      custColsLabel: 'Visible UI Elements & Columns',
      custShowKpiLbl: 'Top KPI Summary Strip',
      custShowAvatarsLbl: 'Initials Avatars',
      custShowDeptLbl: 'Department Under Name',
      custShowExitsLbl: '"Exits" Column',
      custShowPartialLbl: '"Partial Day" Column',
      custShowExtraLbl: '"Extra Hours" Column',
      custHighlightLateLbl: 'Highlight Late Arrivals',
      custScheduleTitle: '3. Work Schedule & Hours Rules',
      custWorkStartLbl: 'Shift Start',
      custWorkEndLbl: 'Shift End',
      custNormLbl: 'Norm (h)',
      custLunchLbl: 'Lunch (min)',
      custGraceLbl: 'Late Grace (min)',
      custRoundingLbl: 'Hours Rounding',
      roundExact: 'Exact (min)',
      round15: 'Nearest 15m',
      round30: 'Nearest 30m',
      custWorkDaysLbl: 'Company Workdays',
      custAutoClearLbl: 'Enable daily presence auto-clear',
      custAutoClearTimeLbl: 'Auto-clear time',
      custPolicyTitle: '4. Policies & Bot Reminders',
      custAllowPartialLbl: 'Allow partial-day leave / remote',
      custAllowRemoteRestLbl: 'Allow "Remote rest of day" on office exit',
      custAllowExtraLbl: 'Allow employees to log Extra hours',
      custReqCommentLbl: 'Require comment on personal office exits',
      custEnableNotesLbl: 'Enable calendar notes for employees',
      custMorningRemLbl: 'Morning arrival reminder',
      custEveningRemLbl: 'Evening auto-broadcast (end of day / hourly Extra)',
      custReportsTitle: '5. Reports, PDF & Print Defaults',
      custRepFormatLbl: 'Default Report Format',
      repDetailedOpt: 'Full Report (Hours + Extra)',
      repBriefOpt: 'Simple Sign-off Timesheet',
      custRepLangLbl: 'PDF & Print Language',
      repLangAuto: 'Match UI Language',
      custPdfOrientLbl: 'PDF / Print Page Orientation',
      orientLandscape: 'Landscape (A4 Landscape)',
      orientPortrait: 'Portrait (A4 Portrait)',
      custSignerHrLbl: 'Signer 1 (HR / Prepared by)',
      custSignerDirLbl: 'Signer 2 (Approving Manager)',
      custRepExtraLbl: 'Include Extra hours in PDF & Print',
      custRepSigsLbl: 'Include signature block at bottom',
      weekdaysShort: ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'],
      saveSettingsBtn: 'Save Settings',
      kpiPresent: 'Present',
      kpiRemote: 'Remote',
      kpiConcediu: 'On Vacation',
      kpiMedical: 'Sick Leave',
      kpiDeducted: 'Deducted',
      kpiExtra: 'Extra Hours',
      dailyTitle: 'Daily Attendance',
      monthlyTitle: 'Monthly Timesheet',
      matrixHint: 'Click any cell to edit manually',
      thEmployee: 'Employee',
      thStatus: 'Status',
      thArrival: 'Arrival',
      thDeparture: 'Departure',
      thExits: 'Exits',
      thPartial: 'Partial Day',
      thHours: 'Worked',
      thExtra: 'Extra',
      thEdit: 'Action',
      thFullName: 'Full Name',
      thPosition: 'Position',
      thDepartment: 'Department',
      thRegDate: 'Start Date',
      thState: 'Status',
      thActions: 'Actions',
      thDate: 'Date',
      thTimeRange: 'Range',
      thComment: 'Comment',
      thType: 'Type',
      thPeriod: 'Period',
      thEmpCount: 'Employees',
      thPresentToday: 'Present Today',
      thRemoteToday: 'Remote Today',
      thWorkedPeriod: 'Worked Hours',
      empDirTitle: 'Employee Directory',
      empDirSub: 'Department transfers, roles, and Telegram linkage',
      btnAddEmployee: '+ Add Employee',
      logsTitle: 'Exits, Requests & Extra Hours Log',
      logsSub: 'Detailed records for the selected period',
      extraLogTitle: 'Extra Hours (Overtime)',
      exitsLogTitle: 'Office Exits',
      leavesLogTitle: 'Vacation / Sick / Remote',
      orgTitle: 'Departments & HR Settings',
      orgSub: 'Department headcount breakdown and adding custom departments (e.g., Interns)',
      btnAutoClear: 'Auto-Clear',
      btnAddDept: '+ Add Department',
      qrCardTitle: 'Shared Registration Link & QR Code',
      qrCardSub: 'Share or print for new hires to launch guided onboarding.',
      copyLinkBtn: 'Copy Link',
      openPrintPoster: 'Open Printable QR',
      portalApiTitle: 'Crowe Portal Integration (REST API)',
      portalApiSub: 'Read-only JSON endpoints for direct portal sync.',
      editBtn: 'Edit',
      transferBtn: 'Department',
      deleteBtn: 'Delete',
      activeTag: 'Active',
      unlinkedTag: 'Unlinked',
      ofWord: 'of',
      unitH: 'h',
      savedToast: 'Changes saved',
      copiedToast: 'Link copied',
      cancelBtn: 'Cancel',
      saveBtn: 'Save',
      resetBtn: 'Reset',
      deductedMinLbl: 'Deducted (min)',
      overrideMinLbl: 'Override mins (opt.)',
      thAutoClear: 'Auto-Clear',
      acDefaultShort: 'default',
      btnAutoClearUser: 'Auto-clear',
      uacModalTitle: 'Custom Auto-Clear Time',
      uacModalDesc: 'Set an earlier or later presence auto-clear time for this employee, or revert to the company default.',
      uacPresetsLbl: 'Quick Presets',
      uacDefaultBtn: 'Company Default',
      uacCustomTimeLbl: 'Exact time (empty = company default)',
      delUserModalTitle: 'Delete employee account?',
      delUserWarn: 'The account and Telegram link will be removed. If the employee returns later, they will need to register again from scratch.',
      delUserConfirmBtn: 'Delete Account',
      userDeletedToast: 'Employee account deleted',
      userAutoClearSavedToast: 'Auto-clear time updated',
      fioOnlyHint: 'Real full name only (first and last name), no nicknames or digits.',
      fioInvalidErr: 'Enter a real full name (at least first and last name, letters only).',
      statuses: { present: 'Present', remote: 'Remote', concediu: 'Vacation', medical: 'Sick Leave', absent: 'Absent', weekend: 'Weekend', no_data: 'No data' },
      checkinStatuses: { auto: 'At work (auto)', on_time: 'At work', late: 'Running late' },
      checkinStatusLbl: 'Morning Status',
      checkinStatusNone: 'Default (unmarked)',
      autoTag: 'auto',
      expectedShort: 'ETA',
      timelineCol: 'Timeline',
      exitOutShort: 'out of office'
    }
  };

  const DEFAULT_ORG = [
    {
      key: 'managing_partner',
      names: { ru: 'Кабинет Управляющего партнёра', ro: 'Cabinetul Managing Partner', en: 'Managing Partner Office' },
      short_names: { ru: 'Упр. партнёр', ro: 'Managing Partner', en: 'Managing Partner' },
      is_custom: false,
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
      is_custom: false,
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
      is_custom: false,
      positions: [
        { key: 'accountant', names: { ru: 'Бухгалтер', ro: 'Contabil', en: 'Accountant' } },
        { key: 'accountant_assistant', names: { ru: 'Помощник бухгалтера', ro: 'Asistent contabil', en: 'Accountant Assistant' } }
      ]
    },
    {
      key: 'sales_marketing',
      names: { ru: 'Продажи и маркетинг', ro: 'Vânzări și Marketing', en: 'Sales & Marketing' },
      short_names: { ru: 'Продажи', ro: 'Vânzări', en: 'Sales' },
      is_custom: false,
      positions: [
        { key: 'key_account_director', names: { ru: 'Директор по работе с клиентами', ro: 'Director clienți cheie', en: 'Key Account Director' } },
        { key: 'project_manager', names: { ru: 'Менеджер проектов', ro: 'Manager de proiect', en: 'Project Manager' } }
      ]
    },
    {
      key: 'administrative',
      names: { ru: 'Администрация и HR', ro: 'Administrație și HR', en: 'Administration & HR' },
      short_names: { ru: 'Администрация', ro: 'Administrație', en: 'Administration' },
      is_custom: false,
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
      is_custom: false,
      positions: [
        { key: 'it_project_manager', names: { ru: 'IT-менеджер проектов', ro: 'Manager proiecte IT', en: 'IT Project Manager' } },
        { key: 'it_specialist', names: { ru: 'IT-специалист', ro: 'Specialist IT', en: 'IT Specialist' } }
      ]
    }
  ];

  const DEFAULT_CUSTOMIZATION = {
    company_name: 'Crowe Portal',
    portal_subtitle: 'HR · Учёт рабочего времени',
    sidebar_accent: 'navy',
    brand_accent: 'gold',
    default_theme: 'light',
    default_lang: 'ru',
    table_density: 'comfortable',
    default_sort: 'name',
    show_kpi_strip: true,
    show_avatars: true,
    show_dept_col: true,
    show_exits_col: true,
    show_partial_col: true,
    show_extra_col: true,
    highlight_late: true,
    work_start: '09:00',
    work_end: '18:00',
    work_hours: 8,
    lunch_free_minutes: 30,
    late_grace_minutes: 10,
    work_days: [1, 2, 3, 4, 5],
    hours_rounding: 'exact',
    allow_partial_day: true,
    allow_remote_rest: true,
    allow_extra_hours: true,
    require_exit_comment: false,
    enable_calendar_notes: true,
    morning_reminder_enabled: true,
    morning_reminder_time: '09:15',
    evening_reminder_enabled: false,
    evening_reminder_time: '18:10',
    report_default_format: 'detailed',
    report_lang: 'auto',
    pdf_orientation: 'landscape',
    report_include_extra: true,
    report_include_signatures: true,
    report_signer_hr: 'HR Manager',
    report_signer_director: 'Managing Partner',
  };

  function loadLocalCustomization() {
    try {
      const raw = localStorage.getItem('crowe_adm_cust');
      if (raw) return { ...DEFAULT_CUSTOMIZATION, ...JSON.parse(raw) };
    } catch (_) {}
    return { ...DEFAULT_CUSTOMIZATION };
  }

  const state = {
    lang: localStorage.getItem('crowe_adm_lang') || 'ru',
    theme: localStorage.getItem('crowe_adm_theme') || 'light',
    token: URL_PARAMS.get('token') || sessionStorage.getItem('crowe_adm_token') || '',
    password: '',
    initData: tg && tg.initData ? tg.initData : '',
    activeSection: 'secAttendance',
    attendanceView: 'daily', // daily | monthly
    deptFilter: 'all',
    searchQuery: '',
    activeDay: new Date().toISOString().slice(0, 10),
    activeMonth: new Date().toISOString().slice(0, 7),
    reportPreset: 'month',
    customization: loadLocalCustomization(),
    data: null,
    toastTimer: null,
  };

  if (URL_PARAMS.get('token')) {
    sessionStorage.setItem('crowe_adm_token', state.token);
  }

  function $(id) { return document.getElementById(id); }
  function tr(key) {
    const d = I18N[state.lang] || I18N.ru;
    return d[key] !== undefined ? d[key] : (I18N.ru[key] || key);
  }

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

  function getCatalog() {
    return (state.data && Array.isArray(state.data.org_catalog) && state.data.org_catalog.length)
      ? state.data.org_catalog
      : DEFAULT_ORG;
  }

  function labelFromObj(obj, useShort) {
    if (!obj) return '';
    const dict = (useShort && obj.short_names) ? obj.short_names : (obj.names || obj.labels);
    if (dict && typeof dict === 'object') {
      return dict[state.lang] || dict.ru || dict.ro || dict.en || obj.label || obj.key || '';
    }
    return obj.label || obj.key || '';
  }

  function deptLabel(deptKey, useShort) {
    if (!deptKey) return '—';
    const found = getCatalog().find((d) => d.key === deptKey);
    return found ? labelFromObj(found, useShort) : deptKey;
  }

  function posLabel(deptKey, posKey) {
    if (!posKey) return '—';
    const dept = getCatalog().find((d) => d.key === deptKey);
    let pos = dept ? (dept.positions || []).find((p) => p.key === posKey) : null;
    if (!pos) {
      for (const d of getCatalog()) {
        pos = (d.positions || []).find((p) => p.key === posKey);
        if (pos) break;
      }
    }
    return pos ? labelFromObj(pos) : posKey;
  }

  function normalizeCust(cfg) {
    const raw = { ...(cfg || {}) };
    if (raw.show_extra_column !== undefined && raw.show_extra_col === undefined) raw.show_extra_col = raw.show_extra_column;
    if (raw.show_partial_column !== undefined && raw.show_partial_col === undefined) raw.show_partial_col = raw.show_partial_column;
    if (raw.standard_work_hours !== undefined && raw.work_hours === undefined) raw.work_hours = raw.standard_work_hours;
    return { ...DEFAULT_CUSTOMIZATION, ...raw };
  }

  function applyCustomization(cfg) {
    const m = normalizeCust(cfg);
    state.customization = m;
    const compName = m.company_name || 'Crowe Portal';
    if ($('adminBrandName')) $('adminBrandName').textContent = compName;
    if ($('adminBrandMark')) $('adminBrandMark').textContent = compName.trim().charAt(0).toUpperCase() || 'C';
    const subEl = document.querySelector('.brand-sub');
    if (subEl && m.portal_subtitle) subEl.textContent = m.portal_subtitle;

    document.documentElement.setAttribute('data-sidebar-accent', m.sidebar_accent || 'navy');
    document.documentElement.setAttribute('data-brand-accent', m.brand_accent || 'gold');
    document.body.setAttribute('data-density', m.table_density || 'comfortable');
    document.body.classList.toggle('hide-kpi-strip', m.show_kpi_strip === false);
    document.body.classList.toggle('hide-avatars', m.show_avatars === false);
    document.body.classList.toggle('hide-dept-sub', m.show_dept_col === false);
    document.body.classList.toggle('hide-exits-col', m.show_exits_col === false);
    document.body.classList.toggle('hide-partial-col', m.show_partial_col === false);
    document.body.classList.toggle('hide-extra-col', m.show_extra_col === false);
    document.body.classList.toggle('no-late-highlight', m.highlight_late === false);

    // Sync settings form controls
    if ($('custCompanyName')) $('custCompanyName').value = compName;
    if ($('custPortalSub')) $('custPortalSub').value = m.portal_subtitle || 'HR · Учёт рабочего времени';
    if ($('custDefaultTheme')) $('custDefaultTheme').value = m.default_theme || 'light';
    if ($('custDefaultLang')) $('custDefaultLang').value = m.default_lang || 'ru';
    if ($('custDefaultSort')) $('custDefaultSort').value = m.default_sort || 'name';
    if ($('custShowKpi')) $('custShowKpi').checked = m.show_kpi_strip !== false;
    if ($('custShowAvatars')) $('custShowAvatars').checked = m.show_avatars !== false;
    if ($('custShowDept')) $('custShowDept').checked = m.show_dept_col !== false;
    if ($('custShowExits')) $('custShowExits').checked = m.show_exits_col !== false;
    if ($('custShowPartial')) $('custShowPartial').checked = m.show_partial_col !== false;
    if ($('custShowExtra')) $('custShowExtra').checked = m.show_extra_col !== false;
    if ($('custHighlightLate')) $('custHighlightLate').checked = m.highlight_late !== false;

    if ($('custWorkStart')) $('custWorkStart').value = m.work_start || '09:00';
    if ($('custWorkEnd')) $('custWorkEnd').value = m.work_end || '18:00';
    if ($('custNormHours')) $('custNormHours').value = String(m.work_hours || 8);
    if ($('custLunchMin')) $('custLunchMin').value = String(m.lunch_free_minutes ?? 30);
    if ($('custLateGrace')) $('custLateGrace').value = String(m.late_grace_minutes ?? 10);
    if ($('custRounding')) $('custRounding').value = m.hours_rounding || 'exact';

    const wdays = Array.isArray(m.work_days) ? m.work_days : [1, 2, 3, 4, 5];
    document.querySelectorAll('#custWorkDays .wd-chip').forEach((b) => {
      b.classList.toggle('active', wdays.includes(Number(b.dataset.wd)));
    });

    if ($('custAllowPartial')) $('custAllowPartial').checked = m.allow_partial_day !== false;
    if ($('custAllowRemoteRest')) $('custAllowRemoteRest').checked = m.allow_remote_rest !== false;
    if ($('custAllowExtra')) $('custAllowExtra').checked = m.allow_extra_hours !== false;
    if ($('custRequireExitComment')) $('custRequireExitComment').checked = m.require_exit_comment !== false;
    if ($('custEnableNotes')) $('custEnableNotes').checked = m.enable_calendar_notes !== false;
    if ($('custMorningRemEnabled')) $('custMorningRemEnabled').checked = m.morning_reminder_enabled !== false;
    if ($('custMorningRemTime')) $('custMorningRemTime').value = m.morning_reminder_time || '09:00';
    if ($('custEveningRemEnabled')) $('custEveningRemEnabled').checked = m.evening_reminder_enabled !== false;
    if ($('custEveningRemTime')) $('custEveningRemTime').value = m.evening_reminder_time || '18:00';

    if ($('custRepFormat')) $('custRepFormat').value = m.report_default_format || 'detailed';
    if ($('custRepLang')) $('custRepLang').value = m.report_lang || 'auto';
    if ($('custPdfOrientation')) $('custPdfOrientation').value = m.pdf_orientation || 'landscape';
    if ($('custSignerHr')) $('custSignerHr').value = m.report_signer_hr || 'HR Manager';
    if ($('custSignerDir')) $('custSignerDir').value = m.report_signer_director || 'Managing Partner';
    if ($('custRepIncludeExtra')) $('custRepIncludeExtra').checked = m.report_include_extra !== false;
    if ($('custRepIncludeSigs')) $('custRepIncludeSigs').checked = m.report_include_signatures !== false;

    document.querySelectorAll('#sidebarAccentSwatches .swatch-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.accent === (m.sidebar_accent || 'navy'));
    });
    document.querySelectorAll('#brandAccentSwatches .swatch-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.baccent === (m.brand_accent || 'gold'));
    });
    document.querySelectorAll('#custDensitySwitch .seg-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.density === (m.table_density || 'comfortable'));
    });
    if (state.data && state.data.auto_clear) {
      if ($('custAutoClearEnabled')) $('custAutoClearEnabled').checked = !!state.data.auto_clear.enabled;
      if ($('custAutoClearTime')) $('custAutoClearTime').value = state.data.auto_clear.time || '22:00';
    }
  }

  function applyTheme(theme) {
    state.theme = theme === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', state.theme);
    localStorage.setItem('crowe_adm_theme', state.theme);
    $('admIconMoon')?.classList.toggle('hidden', state.theme === 'dark');
    $('admIconSun')?.classList.toggle('hidden', state.theme !== 'dark');
  }

  function applyLanguage() {
    document.documentElement.lang = state.lang;
    $('adminHeaderTitle').textContent = tr('headerTitle');
    $('adminHeaderSub').textContent = tr('headerSub');
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const k = el.getAttribute('data-i18n');
      if (k && typeof tr(k) === 'string') el.textContent = tr(k);
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
      const k = el.getAttribute('data-i18n-placeholder');
      if (k && typeof tr(k) === 'string') el.setAttribute('placeholder', tr(k));
    });
    document.querySelectorAll('#adminLangSwitch .lang-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.lang === state.lang);
    });
    const wds = tr('weekdaysShort');
    if (Array.isArray(wds)) {
      document.querySelectorAll('#custWorkDays .wd-chip').forEach((btn) => {
        const idx = Number(btn.dataset.wd) - 1;
        if (wds[idx]) btn.textContent = wds[idx];
      });
    }
    if (state.data) renderAll();
  }

  // ---- Realistic Crowe Portal Demo Data (?demo=1) ----
  function buildDemoAdminData() {
    const today = state.activeDay;
    const ym = state.activeMonth;
    const [yr, mo] = ym.split('-').map(Number);
    const lastDay = new Date(yr, mo, 0).getDate();
    const dates = [];
    for (let d = 1; d <= lastDay; d++) {
      const iso = `${yr}-${String(mo).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
      const wd = (new Date(yr, mo - 1, d).getDay() + 6) % 7;
      dates.push({ iso, day: d, weekday: wd, is_weekend: wd >= 5 });
    }

    const roster = [
      { id: 1, full_name: 'Alina Degteva', department_key: 'legal', position_key: 'junior_lawyer', is_linked: true, registered_date: '2025-02-01', today_status: 'present', arr: '08:58', dep: null, partial: '', extra: 2.0, auto_clear_time: '19:30' },
      { id: 2, full_name: 'Ana-Maria Revenco', department_key: 'legal', position_key: 'lawyer_assistant', is_linked: true, registered_date: '2025-03-10', today_status: 'present', arr: '09:04', dep: null, partial: '14:00–18:00 (Remote)', extra: 0, auto_clear_time: null },
      { id: 3, full_name: 'Dumitru Cazac', department_key: 'legal', position_key: 'head_legal_senior_lawyer', is_linked: true, registered_date: '2024-09-01', today_status: 'present', arr: '08:50', dep: null, partial: '', extra: 1.5, auto_clear_time: null },
      { id: 4, full_name: 'Denis Fullstack', department_key: 'it', position_key: 'it_specialist', is_linked: true, registered_date: '2025-01-15', today_status: 'remote', arr: '09:00', dep: null, partial: '', extra: 3.0, auto_clear_time: '23:00' },
      { id: 5, full_name: 'Dina Statnii', department_key: 'accounting', position_key: 'accountant', is_linked: true, registered_date: '2024-05-01', today_status: 'present', arr: '08:45', dep: null, partial: '', extra: 0, auto_clear_time: null },
      { id: 6, full_name: 'Irina Goncearuc', department_key: 'accounting', position_key: 'accountant_assistant', is_linked: true, registered_date: '2026-01-10', today_status: 'concediu', arr: null, dep: null, partial: '', extra: 0, auto_clear_time: null },
      { id: 7, full_name: 'Gabriela HR', department_key: 'administrative', position_key: 'hr_manager', is_linked: true, registered_date: '2024-06-01', today_status: 'present', arr: '09:00', dep: null, partial: '', extra: 0, auto_clear_time: null },
      { id: 8, full_name: 'Anna Devciolu', department_key: 'sales_marketing', position_key: 'key_account_director', is_linked: true, registered_date: '2025-06-01', today_status: 'medical', arr: null, dep: null, partial: '', extra: 0, auto_clear_time: null },
      { id: 9, full_name: 'Andreea Popa', department_key: 'administrative', position_key: 'office_manager', is_linked: true, registered_date: '2024-11-01', today_status: 'present', arr: '08:55', dep: null, partial: '', extra: 0, auto_clear_time: null },
      { id: 10, full_name: 'Catalina Gametchi', department_key: 'managing_partner', position_key: 'personal_assistant', is_linked: false, registered_date: '2025-09-01', today_status: 'present', arr: '09:05', dep: null, partial: '', extra: 0, auto_clear_time: null }
    ];

    const rows = roster.map((emp) => {
      const cells = {};
      let totW = 0;
      let totDed = 0;
      let totEx = emp.extra;
      dates.forEach((dObj) => {
        let st = dObj.is_weekend ? 'weekend' : 'present';
        let wMin = dObj.is_weekend ? 0 : 480;
        let ded = 0;
        let exMin = 0;
        let pDisp = '';
        if (dObj.iso === today) {
          st = emp.today_status;
          wMin = (st === 'concediu' || st === 'medical') ? 0 : 480;
          exMin = Math.round(emp.extra * 60);
          pDisp = emp.partial;
        }
        totW += wMin;
        totDed += ded;
        cells[dObj.iso] = {
          status: st,
          is_weekend: dObj.is_weekend,
          worked_minutes: wMin,
          worked_hours: Math.round((wMin / 60) * 100) / 100,
          deducted_minutes: ded,
          extra_minutes: exMin,
          extra_hours: Math.round((exMin / 60) * 100) / 100,
          partial_leave_display: pDisp,
          arrival_time: dObj.is_weekend ? null : emp.arr,
          departure_time: emp.dep,
          exits: [],
          note: '',
        };
      });
      return {
        user: {
          id: emp.id,
          full_name: emp.full_name,
          department_key: emp.department_key,
          position_key: emp.position_key,
          is_linked: emp.is_linked,
          registered_date: emp.registered_date,
          registered_dmy: emp.registered_date.split('-').reverse().join('.'),
          today_status: emp.today_status,
          auto_clear_time: emp.auto_clear_time || null,
        },
        total_worked_hours: Math.round((totW / 60) * 100) / 100,
        total_deducted_hours: Math.round((totDed / 60) * 100) / 100,
        total_extra_hours: totEx,
        cells,
      };
    });

    return {
      ok: true,
      company_name: 'Crowe',
      bot_username: 'CroweTime_bot',
      bot_register_link: 'https://t.me/CroweTime_bot?start=register',
      invite_url: '/invite',
      org_catalog: JSON.parse(JSON.stringify(DEFAULT_ORG)),
      period: { start: dates[0].iso, end: dates[dates.length - 1].iso, today },
      auto_clear: { enabled: true, time: '22:00' },
      dates,
      rows,
      exits: [
        { id: 1, user_id: 2, full_name: 'Ana-Maria Revenco', work_date: today, reason_type: 'business', start_hm: '14:00', end_hm: '18:00', will_return: false, after_exit_mode: 'remote_rest', comment: 'Остаток дня удалённо' },
        { id: 2, user_id: 1, full_name: 'Alina Degteva', work_date: today, reason_type: 'business', start_hm: '11:00', end_hm: '12:15', will_return: true, after_exit_mode: 'return', comment: 'Встреча в суде' }
      ],
      leaves: [
        { id: 1, user_id: 6, full_name: 'Irina Goncearuc', event_type: 'concediu', start_date: today, end_date: today, day_scope: 'full', comment: 'Ежегодный отпуск' },
        { id: 2, user_id: 8, full_name: 'Anna Devciolu', event_type: 'medical', start_date: today, end_date: today, day_scope: 'full', comment: 'Больничный лист' }
      ],
      extra_entries: [
        { id: 1, user_id: 4, full_name: 'Denis Fullstack', work_date: today, hours: 3, start_time: '18:00', end_time: '21:00', comment: 'Интеграция Crowe Portal API' },
        { id: 2, user_id: 1, full_name: 'Alina Degteva', work_date: today, hours: 2, start_time: '18:00', end_time: '20:00', comment: 'Срочный контракт клиента' },
        { id: 3, user_id: 3, full_name: 'Dumitru Cazac', work_date: today, hours: 1.5, start_time: '18:00', end_time: '19:30', comment: 'Правовая экспертиза' }
      ],
    };
  }

  // ---- HTTP Helpers ----
  function authHeaders() {
    const h = { 'Content-Type': 'application/json' };
    if (state.token) h['Authorization'] = `Bearer ${state.token}`;
    if (state.initData) h['X-Telegram-Init-Data'] = state.initData;
    if (state.password) h['X-Admin-Password'] = state.password;
    return h;
  }

  async function apiGet(url) {
    const res = await fetch(url, { headers: authHeaders() });
    const data = await res.json().catch(() => ({ ok: false, error: 'Invalid response' }));
    if (!res.ok || data.ok === false) {
      const err = new Error(data.error || `HTTP ${res.status}`);
      err.status = res.status;
      throw err;
    }
    return data;
  }

  async function apiPost(url, body) {
    const res = await fetch(url, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify(body || {}),
    });
    const data = await res.json().catch(() => ({ ok: false, error: 'Invalid response' }));
    if (!res.ok || data.ok === false) {
      const err = new Error(data.error || `HTTP ${res.status}`);
      err.status = res.status;
      throw err;
    }
    return data;
  }

  async function loadDashboard() {
    if (DEMO_MODE) {
      if (!state.data) state.data = buildDemoAdminData();
      $('authGate').classList.add('hidden');
      $('dashboardMain').classList.remove('hidden');
      renderAll();
      return;
    }

    const [yr, mo] = state.activeMonth.split('-').map(Number);
    const lastDay = new Date(yr, mo, 0).getDate();
    const start = `${yr}-${String(mo).padStart(2, '0')}-01`;
    const end = `${yr}-${String(mo).padStart(2, '0')}-${String(lastDay).padStart(2, '0')}`;
    try {
      state.data = await apiGet(`/api/admin/timesheet?start=${start}&end=${end}&lang=${state.lang}`);
      if (state.data.period && state.data.period.today && !URL_PARAMS.get('day')) {
        if (state.activeDay < start || state.activeDay > end) {
          state.activeDay = state.data.period.today >= start && state.data.period.today <= end
            ? state.data.period.today
            : start;
        }
      }
      $('authGate').classList.add('hidden');
      $('dashboardMain').classList.remove('hidden');
      renderAll();
    } catch (err) {
      if (err.status === 401 || err.status === 403) {
        $('dashboardMain').classList.add('hidden');
        $('authGate').classList.remove('hidden');
        if (state.password) {
          $('authError').textContent = err.message;
          $('authError').classList.remove('hidden');
        }
      } else {
        showToast(err.message, true);
      }
    }
  }

  // ---- Filtering & Sorting ----
  function getFilteredRows(overrideDept) {
    const rows = (state.data && state.data.rows) || [];
    const q = state.searchQuery.trim().toLowerCase();
    const dept = overrideDept !== undefined ? overrideDept : state.deptFilter;
    const filtered = rows.filter((r) => {
      const dk = r.user.department_key || '';
      if (dept && dept !== 'all') {
        if (dept === '_unassigned' && dk) return false;
        if (dept !== '_unassigned' && dk !== dept) return false;
      }
      if (overrideDept === undefined && q && !r.user.full_name.toLowerCase().includes(q)) return false;
      return true;
    });
    const sortMode = (state.customization && state.customization.default_sort) || 'name';
    return filtered.slice().sort((a, b) => {
      if (sortMode === 'dept') {
        const dCmp = deptLabel(a.user.department_key).localeCompare(deptLabel(b.user.department_key));
        return dCmp !== 0 ? dCmp : a.user.full_name.localeCompare(b.user.full_name);
      }
      if (sortMode === 'status') {
        const sCmp = String(a.user.today_status || '').localeCompare(String(b.user.today_status || ''));
        return sCmp !== 0 ? sCmp : a.user.full_name.localeCompare(b.user.full_name);
      }
      if (sortMode === 'hours') {
        return (b.total_worked_hours || 0) - (a.total_worked_hours || 0);
      }
      return a.user.full_name.localeCompare(b.user.full_name);
    });
  }

  function renderAll() {
    if (!state.data) return;
    if (state.data.customization) {
      applyCustomization(state.data.customization);
    } else {
      applyCustomization(state.customization);
    }
    $('inpActiveDay').value = state.activeDay;
    $('inpActiveMonth').value = state.activeMonth;
    renderDeptChips();
    renderKpis();
    renderDailyTable();
    renderMonthlyMatrix();
    renderReportsSection();
    renderEmployeesDirectory();
    renderLogs();
    renderDeptSummary();
    renderOrgDeptCards();
    renderQrSection();
  }

  function renderDeptChips() {
    const bar = $('deptChipsBar');
    bar.textContent = '';
    const rows = state.data.rows || [];
    const counts = {};
    let unassigned = 0;
    rows.forEach((r) => {
      const dk = r.user.department_key || '';
      if (!dk) unassigned++;
      else counts[dk] = (counts[dk] || 0) + 1;
    });

    const addChip = (key, label, cnt) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `dept-chip${state.deptFilter === key ? ' active' : ''}`;
      const lblSpan = document.createElement('span');
      lblSpan.textContent = label;
      const cntSpan = document.createElement('span');
      cntSpan.className = 'dept-chip-count';
      cntSpan.textContent = String(cnt);
      btn.append(lblSpan, cntSpan);
      btn.addEventListener('click', () => {
        state.deptFilter = key;
        renderAll();
      });
      bar.appendChild(btn);
    };

    addChip('all', tr('allDepts'), rows.length);
    getCatalog().forEach((dept) => {
      addChip(dept.key, labelFromObj(dept, true), counts[dept.key] || 0);
    });
    if (unassigned > 0) addChip('_unassigned', tr('unassignedDept'), unassigned);
  }

  function renderKpis() {
    const rows = getFilteredRows();
    const dayKey = state.activeDay;
    let present = 0, remote = 0, concediu = 0, medical = 0, dedHours = 0, extraHours = 0;
    rows.forEach((r) => {
      const cell = (r.cells && r.cells[dayKey]) || null;
      const st = cell ? cell.status : r.user.today_status;
      if (st === 'present') present++;
      else if (st === 'remote') remote++;
      else if (st === 'concediu') concediu++;
      else if (st === 'medical') medical++;
      dedHours += Number(r.total_deducted_hours || 0);
      extraHours += Number(r.total_extra_hours || 0);
    });

    $('kpiPresentVal').textContent = `${present} ${tr('ofWord')} ${rows.length}`;
    $('kpiRemoteVal').textContent = String(remote);
    $('kpiConcediuVal').textContent = String(concediu);
    $('kpiMedicalVal').textContent = String(medical);
    $('kpiDedVal').textContent = `${Math.round(dedHours * 100) / 100} ${tr('unitH')}`;
    $('kpiExtraVal').textContent = `+${Math.round(extraHours * 100) / 100} ${tr('unitH')}`;
  }

  function renderDailyTable() {
    const rows = getFilteredRows();
    const dayKey = state.activeDay;
    $('dailyTableHeading').textContent = `${tr('dailyTitle')} · ${dayKey}`;
    $('dailyTableCount').textContent = `${rows.length}`;
    const tbody = $('dailyTableBody');
    tbody.textContent = '';

    rows.forEach((r, idx) => {
      const c = (r.cells && r.cells[dayKey]) || {
        status: r.user.today_status || 'no_data',
        worked_hours: 0,
        extra_hours: 0,
        exits: [],
        partial_leave_display: '',
      };
      const trEl = document.createElement('tr');

      const tdIdx = document.createElement('td');
      tdIdx.className = 'mono';
      tdIdx.textContent = String(idx + 1);

      const tdEmp = document.createElement('td');
      const empBox = document.createElement('div');
      empBox.className = 'emp-cell';
      const av = document.createElement('div');
      av.className = 'navy-avatar';
      av.textContent = initials(r.user.full_name);
      const meta = document.createElement('div');
      const nm = document.createElement('span');
      nm.className = 'emp-name';
      nm.textContent = r.user.full_name;
      const dp = document.createElement('span');
      dp.className = 'emp-sub';
      dp.textContent = deptLabel(r.user.department_key);
      meta.append(nm, dp);
      empBox.append(av, meta);
      tdEmp.appendChild(empBox);

      const tdSt = document.createElement('td');
      const badge = document.createElement('span');
      const isLateCs = c.status === 'present' && c.checkin_status === 'late';
      const isAutoCs = c.status === 'present' && c.checkin_status === 'auto';
      const csLabels = tr('checkinStatuses') || {};
      badge.className = `badge ${isLateCs ? 'late' : (isAutoCs ? 'auto' : (c.status || 'neutral'))}`;
      badge.textContent = (c.status === 'present' && c.checkin_status && csLabels[c.checkin_status])
        || c.display_status_label
        || (tr('statuses') || {})[c.status]
        || c.status;
      tdSt.appendChild(badge);

      const tdArr = document.createElement('td');
      tdArr.className = 'mono';
      const arrHm = c.arrival_time || '';
      const arrAutoSfx = c.arrival_marked_by === 'auto' ? ` (${tr('autoTag') || 'auto'})` : '';
      const etaSfx = (isLateCs && c.expected_arrival_time && c.expected_arrival_time !== arrHm)
        ? ` (${tr('expectedShort') || 'ETA'} ~${c.expected_arrival_time})`
        : '';
      if (c.has_exit_return && c.office_intervals_display) {
        tdArr.textContent = c.office_intervals_display;
        if (c.timeline_display) tdArr.title = c.timeline_display;
      } else if (arrHm && (isLateCs || isLateArrival(arrHm))) {
        const sp = document.createElement('span');
        sp.className = 'late-time-flag';
        sp.textContent = `${(isLateCs && c.expected_arrival_time === arrHm) ? '~' : ''}${arrHm}${etaSfx}${arrAutoSfx}`;
        tdArr.appendChild(sp);
      } else {
        tdArr.textContent = arrHm ? `${arrHm}${arrAutoSfx}` : '—';
      }

      const tdDep = document.createElement('td');
      tdDep.className = 'mono';
      tdDep.textContent = c.departure_time || '—';

      const tdExits = document.createElement('td');
      tdExits.className = 'mono col-exits';
      if (c.exits && c.exits.length) {
        tdExits.textContent = c.exits.map((ex) => {
          const s = ex.start_hm || '';
          const e = ex.end_hm || (ex.is_open ? '...' : '');
          return e ? `${s}–${e}` : s;
        }).join(', ');
        const tipParts = c.exits.map((ex) => {
          const s = ex.start_hm || '';
          const e = ex.end_hm || tr('exitOutShort') || 'out';
          return `${s}–${e}${ex.comment ? ' (' + ex.comment + ')' : ''}`;
        });
        if (c.timeline_display) tipParts.unshift(c.timeline_display);
        tdExits.title = tipParts.join('\n');
      } else {
        tdExits.textContent = '—';
      }

      const tdPartial = document.createElement('td');
      tdPartial.className = 'mono col-partial';
      tdPartial.textContent = c.partial_leave_display || (c.remote_rest_from ? `RM ${c.remote_rest_from}` : '—');

      const tdHours = document.createElement('td');
      tdHours.className = 'mono';
      tdHours.textContent = `${c.worked_hours || 0} ${tr('unitH')}`;

      const tdExtra = document.createElement('td');
      tdExtra.className = 'col-extra';
      if ((c.extra_hours || 0) > 0) {
        const eb = document.createElement('span');
        eb.className = 'badge extra mono';
        eb.textContent = `+${c.extra_hours}${tr('unitH')}`;
        tdExtra.appendChild(eb);
      } else {
        tdExtra.textContent = '—';
      }

      const tdAct = document.createElement('td');
      const editBtn = document.createElement('button');
      editBtn.type = 'button';
      editBtn.className = 'link-action';
      editBtn.textContent = tr('editBtn');
      editBtn.addEventListener('click', () => openCellModal(r.user, dayKey, c));
      tdAct.appendChild(editBtn);

      trEl.append(tdIdx, tdEmp, tdSt, tdArr, tdDep, tdExits, tdPartial, tdHours, tdExtra, tdAct);
      tbody.appendChild(trEl);
    });
  }

  function renderMonthlyMatrix() {
    const dates = state.data.dates || [];
    const rows = getFilteredRows();
    const thead = $('matrixHead');
    const tbody = $('matrixBody');
    thead.textContent = '';
    tbody.textContent = '';

    const hTr = document.createElement('tr');
    const thEmp = document.createElement('th');
    thEmp.textContent = tr('thEmployee');
    hTr.appendChild(thEmp);

    dates.forEach((dObj) => {
      const th = document.createElement('th');
      th.className = 'mono';
      th.textContent = String(dObj.day);
      hTr.appendChild(th);
    });

    const thTot = document.createElement('th');
    thTot.textContent = tr('thHours');
    const thEx = document.createElement('th');
    thEx.textContent = tr('thExtra');
    hTr.append(thTot, thEx);
    thead.appendChild(hTr);

    rows.forEach((r) => {
      const trEl = document.createElement('tr');
      const tdName = document.createElement('td');
      const nm = document.createElement('span');
      nm.className = 'emp-name';
      nm.textContent = r.user.full_name;
      const dp = document.createElement('span');
      dp.className = 'emp-sub';
      dp.textContent = deptLabel(r.user.department_key);
      tdName.append(nm, dp);
      trEl.appendChild(tdName);

      dates.forEach((dObj) => {
        const td = document.createElement('td');
        const c = (r.cells && r.cells[dObj.iso]) || { status: dObj.is_weekend ? 'weekend' : 'no_data', worked_hours: 0 };
        const isLateCell = c.status === 'present' && c.checkin_status === 'late';
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `m-cell-btn ${isLateCell ? 'concediu' : (c.status || '')}`;
        const csLabels = tr('checkinStatuses') || {};
        const stTitle = (c.status === 'present' && c.checkin_status && csLabels[c.checkin_status])
          || c.display_status_label
          || (tr('statuses') || {})[c.status]
          || c.status
          || '';
        btn.title = `${stTitle}${c.arrival_time ? ' · ' + c.arrival_time : ''}`;
        btn.textContent = c.is_weekend ? '·' : (c.worked_hours > 0 ? String(c.worked_hours) : (c.status || '').slice(0, 2).toUpperCase());
        btn.addEventListener('click', () => openCellModal(r.user, dObj.iso, c));
        td.appendChild(btn);
        trEl.appendChild(td);
      });

      const tdTot = document.createElement('td');
      tdTot.className = 'mono';
      tdTot.textContent = String(r.total_worked_hours || 0);
      const tdEx = document.createElement('td');
      tdEx.className = 'mono';
      tdEx.textContent = r.total_extra_hours > 0 ? `+${r.total_extra_hours}` : '0';
      trEl.append(tdTot, tdEx);
      tbody.appendChild(trEl);
    });
  }

  function renderEmployeesDirectory() {
    const rows = getFilteredRows();
    const tbody = $('employeesDirBody');
    tbody.textContent = '';

    rows.forEach((r, idx) => {
      const u = r.user;
      const trEl = document.createElement('tr');

      const tdIdx = document.createElement('td');
      tdIdx.className = 'mono';
      tdIdx.textContent = String(idx + 1);

      const tdName = document.createElement('td');
      const box = document.createElement('div');
      box.className = 'emp-cell';
      const av = document.createElement('div');
      av.className = 'navy-avatar';
      av.textContent = initials(u.full_name);
      const nm = document.createElement('span');
      nm.className = 'emp-name';
      nm.textContent = u.full_name;
      box.append(av, nm);
      tdName.appendChild(box);

      const tdPos = document.createElement('td');
      tdPos.textContent = posLabel(u.department_key, u.position_key);

      const tdDept = document.createElement('td');
      tdDept.textContent = deptLabel(u.department_key);

      const tdReg = document.createElement('td');
      tdReg.className = 'mono';
      tdReg.textContent = u.registered_dmy || '—';

      const tdState = document.createElement('td');
      const stBadge = document.createElement('span');
      stBadge.className = `badge ${u.is_linked ? 'present' : 'neutral'}`;
      stBadge.textContent = u.is_linked ? tr('activeTag') : tr('unlinkedTag');
      tdState.appendChild(stBadge);

      const globalAcTime = (state.data && state.data.auto_clear && state.data.auto_clear.time) || '22:00';
      const tdAc = document.createElement('td');
      const acBtn = document.createElement('button');
      acBtn.type = 'button';
      const isCustomAc = !!(u.auto_clear_time && String(u.auto_clear_time).trim());
      acBtn.className = `ac-badge${isCustomAc ? ' custom' : ''}`;
      acBtn.textContent = isCustomAc ? `${u.auto_clear_time}` : `${globalAcTime} (${tr('acDefaultShort')})`;
      acBtn.addEventListener('click', () => openUserAutoClearModal(u));
      tdAc.appendChild(acBtn);

      const tdAct = document.createElement('td');
      const actWrap = document.createElement('div');
      actWrap.className = 'emp-actions-cell';

      const btnOrg = document.createElement('button');
      btnOrg.type = 'button';
      btnOrg.className = 'btn btn-outline btn-sm';
      btnOrg.textContent = `${tr('transferBtn')} ›`;
      btnOrg.addEventListener('click', () => openOrgEditModal(u));

      const btnAc = document.createElement('button');
      btnAc.type = 'button';
      btnAc.className = 'btn btn-outline btn-sm';
      btnAc.textContent = tr('btnAutoClearUser');
      btnAc.addEventListener('click', () => openUserAutoClearModal(u));

      const btnDel = document.createElement('button');
      btnDel.type = 'button';
      btnDel.className = 'btn btn-danger-outline btn-sm';
      btnDel.textContent = tr('deleteBtn');
      btnDel.addEventListener('click', () => openDeleteUserModal(u));

      actWrap.append(btnOrg, btnAc, btnDel);
      tdAct.appendChild(actWrap);

      trEl.append(tdIdx, tdName, tdPos, tdDept, tdReg, tdState, tdAc, tdAct);
      tbody.appendChild(trEl);
    });
  }

  function renderLogs() {
    const extras = state.data.extra_entries || [];
    $('extraLogCount').textContent = String(extras.length);
    const exBody = $('extraLogBody');
    exBody.textContent = '';
    extras.forEach((eh) => {
      const trEl = document.createElement('tr');
      const tdD = document.createElement('td'); tdD.className = 'mono'; tdD.textContent = eh.work_date;
      const tdN = document.createElement('td'); tdN.textContent = eh.full_name;
      const tdH = document.createElement('td');
      const b = document.createElement('span'); b.className = 'badge extra mono'; b.textContent = `+${eh.hours} ${tr('unitH')}`;
      tdH.appendChild(b);
      const tdR = document.createElement('td'); tdR.className = 'mono'; tdR.textContent = eh.start_time && eh.end_time ? `${eh.start_time}–${eh.end_time}` : '—';
      const tdC = document.createElement('td'); tdC.textContent = eh.comment || '—';
      const tdA = document.createElement('td');
      const del = document.createElement('button'); del.type = 'button'; del.className = 'link-action danger'; del.textContent = tr('deleteBtn');
      del.addEventListener('click', async () => {
        if (DEMO_MODE) {
          state.data.extra_entries = state.data.extra_entries.filter((x) => x.id !== eh.id);
          renderAll(); showToast(tr('savedToast')); return;
        }
        try { await apiPost('/api/admin/extra/delete', { extra_id: eh.id }); await loadDashboard(); showToast(tr('savedToast')); }
        catch (err) { showToast(err.message, true); }
      });
      tdA.appendChild(del);
      trEl.append(tdD, tdN, tdH, tdR, tdC, tdA);
      exBody.appendChild(trEl);
    });

    const exits = state.data.exits || [];
    $('exitsLogCount').textContent = String(exits.length);
    const exitsBody = $('exitsLogBody');
    exitsBody.textContent = '';
    exits.forEach((ex) => {
      const trEl = document.createElement('tr');
      const tdD = document.createElement('td'); tdD.className = 'mono'; tdD.textContent = ex.work_date;
      const tdN = document.createElement('td'); tdN.textContent = ex.full_name;
      const tdT = document.createElement('td');
      tdT.textContent = ex.after_exit_mode === 'remote_rest' ? 'Remote rest' : (ex.after_exit_mode === 'absent_rest' ? 'Absent rest' : ex.reason_type);
      const tdR = document.createElement('td'); tdR.className = 'mono'; tdR.textContent = `${ex.start_hm || ''}${ex.end_hm ? '–' + ex.end_hm : ''}`;
      const tdA = document.createElement('td');
      const del = document.createElement('button'); del.type = 'button'; del.className = 'link-action danger'; del.textContent = tr('deleteBtn');
      del.addEventListener('click', async () => {
        if (DEMO_MODE) { state.data.exits = state.data.exits.filter((x) => x.id !== ex.id); renderAll(); return; }
        try { await apiPost('/api/admin/exit/delete', { exit_id: ex.id }); await loadDashboard(); }
        catch (err) { showToast(err.message, true); }
      });
      tdA.appendChild(del);
      trEl.append(tdD, tdN, tdT, tdR, tdA);
      exitsBody.appendChild(trEl);
    });

    const leaves = state.data.leaves || [];
    $('leavesLogCount').textContent = String(leaves.length);
    const lvBody = $('leavesLogBody');
    lvBody.textContent = '';
    leaves.forEach((lv) => {
      const trEl = document.createElement('tr');
      const tdP = document.createElement('td'); tdP.className = 'mono'; tdP.textContent = lv.start_date === lv.end_date ? lv.start_date : `${lv.start_date} – ${lv.end_date}`;
      const tdN = document.createElement('td'); tdN.textContent = lv.full_name;
      const tdT = document.createElement('td');
      const b = document.createElement('span'); b.className = `badge ${lv.event_type}`;
      const scopeTag = lv.day_scope && lv.day_scope !== 'full' ? ` (${lv.day_scope})` : '';
      b.textContent = `${(tr('statuses') || {})[lv.event_type] || lv.event_type}${scopeTag}`;
      tdT.appendChild(b);
      const tdA = document.createElement('td');
      const del = document.createElement('button'); del.type = 'button'; del.className = 'link-action danger'; del.textContent = tr('deleteBtn');
      del.addEventListener('click', async () => {
        if (DEMO_MODE) { state.data.leaves = state.data.leaves.filter((x) => x.id !== lv.id); renderAll(); return; }
        try { await apiPost('/api/admin/leave/delete', { leave_id: lv.id }); await loadDashboard(); }
        catch (err) { showToast(err.message, true); }
      });
      tdA.appendChild(del);
      trEl.append(tdP, tdN, tdT, tdA);
      lvBody.appendChild(trEl);
    });
  }

  function renderDeptSummary() {
    const tbody = $('deptSummaryBody');
    tbody.textContent = '';
    const rows = state.data.rows || [];
    const dayKey = state.activeDay;
    const byDept = {};

    getCatalog().forEach((d) => {
      byDept[d.key] = { label: labelFromObj(d), count: 0, present: 0, remote: 0, worked: 0, extra: 0 };
    });

    rows.forEach((r) => {
      const dk = r.user.department_key || '_unassigned';
      if (!byDept[dk]) byDept[dk] = { label: tr('unassignedDept'), count: 0, present: 0, remote: 0, worked: 0, extra: 0 };
      const st = (r.cells && r.cells[dayKey] && r.cells[dayKey].status) || r.user.today_status;
      byDept[dk].count++;
      if (st === 'present') byDept[dk].present++;
      if (st === 'remote') byDept[dk].remote++;
      byDept[dk].worked += Number(r.total_worked_hours || 0);
      byDept[dk].extra += Number(r.total_extra_hours || 0);
    });

    Object.values(byDept).forEach((item) => {
      const trEl = document.createElement('tr');
      const tdL = document.createElement('td'); tdL.style.fontWeight = '600'; tdL.textContent = item.label;
      const tdC = document.createElement('td'); tdC.className = 'mono'; tdC.textContent = String(item.count);
      const tdP = document.createElement('td'); tdP.className = 'mono'; tdP.textContent = String(item.present);
      const tdR = document.createElement('td'); tdR.className = 'mono'; tdR.textContent = String(item.remote);
      const tdW = document.createElement('td'); tdW.className = 'mono'; tdW.textContent = `${Math.round(item.worked * 100) / 100} ${tr('unitH')}`;
      const tdE = document.createElement('td'); tdE.className = 'mono'; tdE.textContent = `+${Math.round(item.extra * 100) / 100} ${tr('unitH')}`;
      trEl.append(tdL, tdC, tdP, tdR, tdW, tdE);
      tbody.appendChild(trEl);
    });
  }

  function applyReportPreset(preset) {
    state.reportPreset = preset;
    const now = new Date();
    const toIso = (dt) => `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, '0')}-${String(dt.getDate()).padStart(2, '0')}`;
    let startIso = toIso(now);
    let endIso = toIso(now);
    if (preset === 'week') {
      const wd = (now.getDay() + 6) % 7;
      const mon = new Date(now);
      mon.setDate(now.getDate() - wd);
      const sun = new Date(mon);
      sun.setDate(mon.getDate() + 6);
      startIso = toIso(mon);
      endIso = toIso(sun);
    } else if (preset === 'month') {
      const first = new Date(now.getFullYear(), now.getMonth(), 1);
      const last = new Date(now.getFullYear(), now.getMonth() + 1, 0);
      startIso = toIso(first);
      endIso = toIso(last);
    } else if (preset === 'prev_month') {
      const first = new Date(now.getFullYear(), now.getMonth() - 1, 1);
      const last = new Date(now.getFullYear(), now.getMonth(), 0);
      startIso = toIso(first);
      endIso = toIso(last);
    }
    if ($('repStart')) $('repStart').value = startIso;
    if ($('repEnd')) $('repEnd').value = endIso;
    document.querySelectorAll('#reportPresetGroup .preset-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.preset === preset);
    });
  }

  function renderReportsSection() {
    const sel = $('repDept');
    if (sel) {
      const prev = sel.value || 'all';
      sel.textContent = '';
      const optAll = document.createElement('option');
      optAll.value = 'all';
      optAll.textContent = tr('allDepts');
      sel.appendChild(optAll);
      getCatalog().forEach((d) => {
        const opt = document.createElement('option');
        opt.value = d.key;
        opt.textContent = labelFromObj(d);
        sel.appendChild(opt);
      });
      sel.value = prev;
    }
    if ($('repStart') && !$('repStart').value) {
      applyReportPreset(state.reportPreset || 'month');
    }
  }

  function renderOrgDeptCards() {
    const mount = $('orgDeptCards');
    if (!mount) return;
    mount.textContent = '';
    const rows = (state.data && state.data.rows) || [];

    getCatalog().forEach((dept) => {
      const card = document.createElement('article');
      card.className = 'card org-dept-card';

      const head = document.createElement('div');
      head.className = 'org-dept-head';
      const titleBox = document.createElement('div');
      const h4 = document.createElement('h4');
      h4.textContent = labelFromObj(dept);
      const empCount = rows.filter((r) => r.user.department_key === dept.key).length;
      const sub = document.createElement('div');
      sub.className = 'org-dept-sub mono';
      sub.textContent = `${empCount} ${tr('thEmpCount').toLowerCase()} · ${(dept.positions || []).length} ${tr('positionsCountLbl')}`;
      titleBox.append(h4, sub);
      head.appendChild(titleBox);

      if (dept.is_custom) {
        const delBtn = document.createElement('button');
        delBtn.type = 'button';
        delBtn.className = 'link-action danger';
        delBtn.textContent = tr('deleteBtn');
        delBtn.addEventListener('click', async () => {
          if (DEMO_MODE) {
            state.data.org_catalog = state.data.org_catalog.filter((x) => x.key !== dept.key);
            renderAll();
            showToast(tr('savedToast'));
            return;
          }
          try {
            await apiPost('/api/admin/org/department/delete', { department_key: dept.key });
            await loadDashboard();
            showToast(tr('savedToast'));
          } catch (err) { showToast(err.message, true); }
        });
        head.appendChild(delBtn);
      }

      const chips = document.createElement('div');
      chips.className = 'org-pos-chips';
      (dept.positions || []).forEach((pos) => {
        const chip = document.createElement('span');
        chip.className = 'org-pos-chip';
        chip.textContent = labelFromObj(pos);
        chips.appendChild(chip);
      });

      const quickForm = document.createElement('form');
      quickForm.className = 'org-quick-add';
      const inpRu = document.createElement('input');
      inpRu.type = 'text';
      inpRu.className = 'input';
      inpRu.placeholder = tr('addPosPlaceholderRu');
      inpRu.required = true;
      const inpRo = document.createElement('input');
      inpRo.type = 'text';
      inpRo.className = 'input';
      inpRo.placeholder = tr('addPosPlaceholderRo');
      const addBtn = document.createElement('button');
      addBtn.type = 'submit';
      addBtn.className = 'btn btn-outline btn-sm';
      addBtn.textContent = tr('addPosBtn');
      quickForm.append(inpRu, inpRo, addBtn);

      quickForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const ruVal = inpRu.value.trim();
        const roVal = inpRo.value.trim() || ruVal;
        if (!ruVal) return;
        const pKey = roVal.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '') || `pos_${Date.now()}`;
        if (DEMO_MODE) {
          dept.positions = dept.positions || [];
          dept.positions.push({ key: pKey, names: { ru: ruVal, ro: roVal, en: roVal } });
          renderAll();
          showToast(tr('savedToast'));
          return;
        }
        try {
          await apiPost('/api/admin/org/position', {
            department_key: dept.key,
            name_ru: ruVal,
            name_ro: roVal,
            name_en: roVal,
          });
          await loadDashboard();
          showToast(tr('savedToast'));
        } catch (err) { showToast(err.message, true); }
      });

      card.append(head, chips, quickForm);
      mount.appendChild(card);
    });
  }

  function renderQrSection() {
    const link = (state.data && state.data.bot_register_link) || 'https://t.me/CroweTime_bot?start=register';
    const inviteHref = (state.data && state.data.invite_url) || '/invite';
    $('adminInviteLink').textContent = link;
    $('btnOpenInviteBlank').href = inviteHref;
    $('sidebarInviteLink').href = inviteHref;
    const mount = $('adminQrMount');
    if (mount && window.CroweQR) {
      mount.innerHTML = window.CroweQR.renderSvg(link, { size: 170, margin: 4, fg: '#1B3258', bg: '#FFFFFF' });
    }
  }

  // ---- Modals Helpers ----
  function fillDeptPosSelects(deptSel, posSel, selectedDept, selectedPos) {
    deptSel.textContent = '';
    getCatalog().forEach((d) => {
      const opt = document.createElement('option');
      opt.value = d.key;
      opt.textContent = labelFromObj(d);
      deptSel.appendChild(opt);
    });
    if (selectedDept && getCatalog().some((d) => d.key === selectedDept)) {
      deptSel.value = selectedDept;
    }
    const updatePos = () => {
      posSel.textContent = '';
      const dObj = getCatalog().find((d) => d.key === deptSel.value);
      (dObj ? dObj.positions : []).forEach((p) => {
        const opt = document.createElement('option');
        opt.value = p.key;
        opt.textContent = labelFromObj(p);
        posSel.appendChild(opt);
      });
      if (selectedPos && dObj && (dObj.positions || []).some((p) => p.key === selectedPos)) {
        posSel.value = selectedPos;
      }
    };
    deptSel.onchange = updatePos;
    updatePos();
  }

  function openCellModal(user, workDate, cell) {
    $('cellUserId').value = String(user.id);
    $('cellWorkDate').value = workDate;
    $('cellModalSub').textContent = `${user.full_name} · ${workDate}`;
    $('cellStatus').value = ['present','remote','concediu','medical','absent'].includes(cell.status) ? cell.status : 'present';
    const csSel = $('cellCheckinStatus');
    if (csSel) {
      const csLabels = tr('checkinStatuses') || {};
      Array.from(csSel.options).forEach((opt) => {
        if (opt.value === '') opt.textContent = tr('checkinStatusNone');
        else if (csLabels[opt.value]) opt.textContent = csLabels[opt.value];
      });
      csSel.value = cell.checkin_status || '';
    }
    $('cellArrival').value = cell.arrival_time || '';
    $('cellDeparture').value = cell.departure_time || '';
    $('cellDeducted').value = String(cell.deducted_minutes || 0);
    $('cellOverride').value = cell.worked_minutes_override != null ? String(cell.worked_minutes_override) : '';
    $('cellNote').value = cell.note || '';
    $('cellModal').classList.remove('hidden');
  }

  function openOrgEditModal(user) {
    $('orgEditUserId').value = String(user.id);
    $('orgEditEmpName').textContent = user.full_name;
    fillDeptPosSelects($('orgEditDept'), $('orgEditPos'), user.department_key, user.position_key);
    $('orgEditModal').classList.remove('hidden');
  }

  function syncUacPresetActive(val) {
    const clean = String(val || '').trim();
    document.querySelectorAll('#uacPresetsRow .uac-preset-btn').forEach((btn) => {
      btn.classList.toggle('active', (btn.getAttribute('data-uac-time') || '') === clean);
    });
  }

  function openUserAutoClearModal(user) {
    $('uacUserId').value = String(user.id);
    const globalAc = (state.data && state.data.auto_clear && state.data.auto_clear.time) || '22:00';
    $('uacEmpName').textContent = `${user.full_name} · ${deptLabel(user.department_key)} (${tr('acDefaultShort')}: ${globalAc})`;
    const val = user.auto_clear_time || '';
    $('uacTimeInput').value = val;
    syncUacPresetActive(val);
    $('userAutoClearModal').classList.remove('hidden');
  }

  function openDeleteUserModal(user) {
    $('delUserId').value = String(user.id);
    $('delUserEmpName').textContent = user.full_name;
    $('delUserEmpMeta').textContent = `${deptLabel(user.department_key)} · ${posLabel(user.department_key, user.position_key)}`;
    $('deleteUserModal').classList.remove('hidden');
  }

  function isValidFioAdmin(raw) {
    const cleaned = String(raw || '').trim().replace(/\s+/g, ' ');
    if (cleaned.length < 5 || cleaned.length > 90) return false;
    if (/[0-9@_/:\\#!?*+=~<>$%^&()\[\]{}|;]/.test(cleaned)) return false;
    const parts = cleaned.split(' ');
    if (parts.length < 2 || parts.length > 4) return false;
    const forbidden = new Set(['test','tester','admin','user','bot','nick','nickname','guest','demo','anonymous','qwerty','asdf','noname','unknown','тест','тестер','админ','юзер','бот','ник','никнейм','гость','имя','фамилия','фио','пользователь']);
    const wordRe = /^[\p{L}][\p{L}'’\-]*[\p{L}]$/u;
    const lowered = [];
    for (const p of parts) {
      if (p.length < 2 || !wordRe.test(p)) return false;
      if (/(.)\1\1/iu.test(p)) return false;
      const lw = p.toLowerCase();
      if (forbidden.has(lw)) return false;
      lowered.push(lw);
    }
    if (new Set(lowered).size < 2) return false;
    return true;
  }

  function openAddExtraModal() {
    const sel = $('admExtraUser');
    sel.textContent = '';
    ((state.data && state.data.rows) || []).forEach((r) => {
      const opt = document.createElement('option');
      opt.value = String(r.user.id);
      opt.textContent = r.user.full_name;
      sel.appendChild(opt);
    });
    $('admExtraDate').value = state.activeDay;
    $('admExtraHours').value = '2';
    $('admExtraComment').value = '';
    $('addExtraModal').classList.remove('hidden');
  }

  function hmToMins(hm) {
    if (!hm || !String(hm).includes(':')) return -1;
    const [h, m] = String(hm).split(':').map(Number);
    return Number.isFinite(h) && Number.isFinite(m) ? h * 60 + m : -1;
  }

  function isLateArrival(arrHm) {
    const startMins = hmToMins((state.customization && state.customization.work_start) || '09:00');
    const grace = Number((state.customization && state.customization.late_grace_minutes) ?? 10);
    const arrMins = hmToMins(arrHm);
    return startMins >= 0 && arrMins > startMins + grace;
  }

  function resolveReportRange(customStart, customEnd) {
    if (customStart && customEnd) return { start: customStart, end: customEnd };
    const [yr, mo] = state.activeMonth.split('-').map(Number);
    const lastDay = new Date(yr, mo, 0).getDate();
    return {
      start: `${yr}-${String(mo).padStart(2, '0')}-01`,
      end: `${yr}-${String(mo).padStart(2, '0')}-${String(lastDay).padStart(2, '0')}`,
    };
  }

  function escapeHtml(s) {
    return String(s ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function buildReportSnapshot(format, customStart, customEnd, deptKey) {
    const { start, end } = resolveReportRange(customStart, customEnd);
    const cust = state.customization || DEFAULT_CUSTOMIZATION;
    const rows = getFilteredRows(deptKey || 'all');
    const dayKey = state.activeDay;
    const includeExtra = cust.report_include_extra !== false && format !== 'brief';
    const repLang = cust.report_lang && cust.report_lang !== 'auto' ? cust.report_lang : state.lang;
    const dict = I18N[repLang] || I18N.ru;
    const title = format === 'brief'
      ? (repLang === 'ro' ? 'Tabel de pontaj (pentru semnătură)' : (repLang === 'en' ? 'Attendance Sign-Off Timesheet' : 'Табель учёта рабочего времени (для подписи)'))
      : (repLang === 'ro' ? 'Raport detaliat evidența timpului și ore Extra' : (repLang === 'en' ? 'Detailed Hours & Extra Report' : 'Полный отчёт по рабочим часам и Extra'));

    const mapped = rows.map((r, idx) => {
      const c = (r.cells && r.cells[dayKey]) || {};
      const stKey = c.status || r.user.today_status || 'no_data';
      const csKey = c.checkin_status || (dayKey === (state.data && state.data.period && state.data.period.today) ? r.user.today_checkin_status : null);
      const etaVal = c.expected_arrival_time || (dayKey === (state.data && state.data.period && state.data.period.today) ? r.user.today_expected_arrival : null);
      const stLbl = (stKey === 'present' && csKey && dict.checkinStatuses && dict.checkinStatuses[csKey])
        || c.display_status_label
        || (dict.statuses && dict.statuses[stKey])
        || stKey;
      const rawArr = c.arrival_time || '';
      const arrAuto = c.arrival_marked_by === 'auto' ? ` (${dict.autoTag || 'auto'})` : '';
      const arrFormatted = (c.has_exit_return && c.office_intervals_display)
        ? c.office_intervals_display
        : (rawArr
          ? ((csKey === 'late' && etaVal && etaVal !== rawArr)
            ? `${rawArr} (${dict.expectedShort || 'ETA'} ~${etaVal})${arrAuto}`
            : `${csKey === 'late' && etaVal === rawArr ? '~' : ''}${rawArr}${arrAuto}`)
          : '—');
      return {
        num: idx + 1,
        name: r.user.full_name,
        dept: deptLabel(r.user.department_key),
        pos: posLabel(r.user.department_key, r.user.position_key),
        status: stLbl,
        arrival: arrFormatted,
        timeline: c.has_exit_return ? (c.timeline_display || '') : '',
        partial: c.partial_leave_display || (c.remote_rest_from ? `RM ${c.remote_rest_from}` : '—'),
        worked: Number(r.total_worked_hours ?? c.worked_hours ?? 0),
        extra: Number(r.total_extra_hours ?? c.extra_hours ?? 0),
        deducted: Number(r.total_deducted_hours ?? 0),
      };
    });

    const totalWorked = Math.round(mapped.reduce((a, b) => a + b.worked, 0) * 10) / 10;
    const totalExtra = Math.round(mapped.reduce((a, b) => a + b.extra, 0) * 10) / 10;
    const presentCount = rows.filter((r) => {
      const st = (r.cells && r.cells[dayKey] && r.cells[dayKey].status) || r.user.today_status;
      return st === 'present' || st === 'remote';
    }).length;

    return {
      company: cust.company_name || 'Crowe Portal',
      subtitle: cust.portal_subtitle || 'HR · Учёт рабочего времени',
      title,
      start,
      end,
      deptText: deptKey && deptKey !== 'all' ? deptLabel(deptKey) : (dict.deptAll || 'Все'),
      orientation: cust.pdf_orientation === 'portrait' ? 'portrait' : 'landscape',
      includeExtra,
      includeSignatures: cust.report_include_signatures !== false,
      signerHr: cust.report_signer_hr || 'HR Manager',
      signerDir: cust.report_signer_director || 'Managing Partner',
      unitH: dict.unitH || 'ч',
      dict,
      rows: mapped,
      totals: { count: mapped.length, present: presentCount, worked: totalWorked, extra: totalExtra },
      generatedAt: new Date().toLocaleString(),
    };
  }

  // Zero-dependency standards-compliant multi-page PDF 1.4 builder from JPEG canvas pages
  function buildPdfBlobFromJpegs(pages) {
    const encoder = new TextEncoder();
    const chunks = [];
    let offset = 0;
    const offsets = [0];

    const pushStr = (s) => {
      const b = encoder.encode(s);
      chunks.push(b);
      offset += b.length;
    };
    const pushBytes = (u8) => {
      chunks.push(u8);
      offset += u8.length;
    };

    pushStr('%PDF-1.4\n%\xE2\xE3\xCF\xD3\n');

    const pageCount = pages.length;
    // Object layout:
    // 1: Catalog, 2: Pages
    // For page i (0..N-1):
    //   imgObj = 3 + i*3
    //   contentObj = 4 + i*3
    //   pageObj = 5 + i*3
    const pageObjIds = [];
    for (let i = 0; i < pageCount; i++) pageObjIds.push(5 + i * 3);

    const startObj = (id) => {
      offsets[id] = offset;
      pushStr(`${id} 0 obj\n`);
    };

    startObj(1);
    pushStr('<< /Type /Catalog /Pages 2 0 R >>\nendobj\n');

    startObj(2);
    pushStr(`<< /Type /Pages /Kids [${pageObjIds.map((id) => `${id} 0 R`).join(' ')}] /Count ${pageCount} >>\nendobj\n`);

    pages.forEach((pg, i) => {
      const imgId = 3 + i * 3;
      const contentId = 4 + i * 3;
      const pageId = 5 + i * 3;

      startObj(imgId);
      pushStr(
        `<< /Type /XObject /Subtype /Image /Width ${pg.pxW} /Height ${pg.pxH} ` +
        `/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${pg.bytes.length} >>\nstream\n`
      );
      pushBytes(pg.bytes);
      pushStr('\nendstream\nendobj\n');

      const streamCmd = `q\n${pg.ptW} 0 0 ${pg.ptH} 0 0 cm\n/Im${i} Do\nQ\n`;
      startObj(contentId);
      pushStr(`<< /Length ${streamCmd.length} >>\nstream\n${streamCmd}endstream\nendobj\n`);

      startObj(pageId);
      pushStr(
        `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${pg.ptW} ${pg.ptH}] ` +
        `/Resources << /XObject << /Im${i} ${imgId} 0 R >> >> /Contents ${contentId} 0 R >>\nendobj\n`
      );
    });

    const totalObjs = 2 + pageCount * 3;
    const xrefOffset = offset;
    pushStr(`xref\n0 ${totalObjs + 1}\n`);
    pushStr('0000000000 65535 f \n');
    for (let id = 1; id <= totalObjs; id++) {
      pushStr(`${String(offsets[id]).padStart(10, '0')} 00000 n \n`);
    }
    pushStr(`trailer\n<< /Size ${totalObjs + 1} /Root 1 0 R >>\nstartxref\n${xrefOffset}\n%%EOF`);
    return new Blob(chunks, { type: 'application/pdf' });
  }

  function dataUrlToBytes(dataUrl) {
    const b64 = dataUrl.split(',')[1] || '';
    const bin = atob(b64);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  function downloadTimesheetPdf(format, customStart, customEnd, deptKey) {
    const snap = buildReportSnapshot(format, customStart, customEnd, deptKey);
    const isLandscape = snap.orientation === 'landscape';
    const pxW = isLandscape ? 1684 : 1190;
    const pxH = isLandscape ? 1190 : 1684;
    const ptW = isLandscape ? 842 : 595;
    const ptH = isLandscape ? 595 : 842;
    const pad = 56;
    const rowH = 44;
    const firstPageCap = Math.floor((pxH - 360) / rowH);
    const nextPageCap = Math.floor((pxH - 220) / rowH);

    const chunks = [];
    let cursor = 0;
    while (cursor < snap.rows.length || chunks.length === 0) {
      const cap = chunks.length === 0 ? firstPageCap : nextPageCap;
      chunks.push(snap.rows.slice(cursor, cursor + cap));
      cursor += cap;
    }

    const pdfPages = chunks.map((pageRows, pageIdx) => {
      const canvas = document.createElement('canvas');
      canvas.width = pxW;
      canvas.height = pxH;
      const ctx = canvas.getContext('2d');

      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(0, 0, pxW, pxH);

      // Crowe Navy top header band
      const headerH = pageIdx === 0 ? 116 : 74;
      ctx.fillStyle = '#1B3258';
      ctx.fillRect(0, 0, pxW, headerH);
      ctx.fillStyle = '#F59E0B';
      ctx.fillRect(0, headerH - 5, pxW, 5);

      ctx.fillStyle = '#FFFFFF';
      ctx.font = 'bold 28px "Plus Jakarta Sans", -apple-system, sans-serif';
      ctx.fillText(snap.company, pad, 46);
      ctx.font = '600 18px "Plus Jakarta Sans", -apple-system, sans-serif';
      ctx.fillStyle = '#CBD5E1';
      ctx.fillText(snap.title, pad, pageIdx === 0 ? 78 : 48);

      ctx.textAlign = 'right';
      ctx.fillStyle = '#F8FAFC';
      ctx.font = '600 16px "IBM Plex Mono", monospace';
      ctx.fillText(`${snap.start} — ${snap.end}`, pxW - pad, 44);
      ctx.fillStyle = '#94A3B8';
      ctx.font = '500 14px "Plus Jakarta Sans", -apple-system, sans-serif';
      ctx.fillText(`${snap.deptText} · ${pageIdx + 1}/${chunks.length}`, pxW - pad, 74);
      ctx.textAlign = 'left';

      let y = headerH + 28;

      if (pageIdx === 0) {
        // 4 KPI summary cards
        const kpis = [
          { lbl: snap.dict.thEmpCount || 'Сотрудников', val: String(snap.totals.count) },
          { lbl: snap.dict.kpiPresent || 'Присутствуют', val: `${snap.totals.present} / ${snap.totals.count}` },
          { lbl: snap.dict.thWorkedPeriod || 'Часы (период)', val: `${snap.totals.worked} ${snap.unitH}` },
          { lbl: snap.dict.kpiExtra || 'Extra', val: `+${snap.totals.extra} ${snap.unitH}` },
        ];
        const gap = 16;
        const boxW = (pxW - pad * 2 - gap * 3) / 4;
        kpis.forEach((k, i) => {
          const bx = pad + i * (boxW + gap);
          ctx.fillStyle = '#F8FAFC';
          ctx.strokeStyle = '#E2E8F0';
          ctx.lineWidth = 1.5;
          ctx.fillRect(bx, y, boxW, 68);
          ctx.strokeRect(bx, y, boxW, 68);
          ctx.fillStyle = '#64748B';
          ctx.font = '600 13px "Plus Jakarta Sans", sans-serif';
          ctx.fillText(k.lbl, bx + 16, y + 24);
          ctx.fillStyle = '#0F172A';
          ctx.font = 'bold 24px "IBM Plex Mono", monospace';
          ctx.fillText(k.val, bx + 16, y + 54);
        });
        y += 92;
      }

      // Table Columns
      const usableW = pxW - pad * 2;
      const cols = format === 'brief'
        ? [
            { label: '№', w: 0.05, key: 'num', mono: true },
            { label: snap.dict.thEmployee || 'Сотрудник', w: 0.30, key: 'name' },
            { label: snap.dict.thDepartment || 'Департамент', w: 0.25, key: 'dept' },
            { label: snap.dict.thStatus || 'Статус', w: 0.20, key: 'status' },
            { label: snap.dict.thHours || 'Часы', w: 0.20, key: 'workedFmt', mono: true },
          ]
        : [
            { label: '№', w: 0.04, key: 'num', mono: true },
            { label: snap.dict.thEmployee || 'Сотрудник', w: 0.21, key: 'name' },
            { label: snap.dict.thDepartment || 'Департамент', w: 0.16, key: 'dept' },
            { label: snap.dict.thStatus || 'Статус', w: 0.12, key: 'status' },
            { label: snap.dict.thArrival || 'Приход', w: 0.16, key: 'arrival', mono: true },
            { label: snap.dict.thPartial || 'Часть дня', w: 0.12, key: 'partial', mono: true },
            { label: snap.dict.thHours || 'Часы', w: 0.10, key: 'workedFmt', mono: true },
            ...(snap.includeExtra ? [{ label: 'Extra', w: 0.09, key: 'extraFmt', mono: true }] : []),
          ];

      // Table Header
      ctx.fillStyle = '#1B3258';
      ctx.fillRect(pad, y, usableW, 40);
      let cx = pad;
      ctx.fillStyle = '#FFFFFF';
      ctx.font = 'bold 14px "Plus Jakarta Sans", sans-serif';
      cols.forEach((col) => {
        ctx.fillText(col.label, cx + 10, y + 25);
        cx += usableW * col.w;
      });
      y += 40;

      // Table Rows
      pageRows.forEach((r, idx) => {
        if (idx % 2 === 1) {
          ctx.fillStyle = '#F8FAFC';
          ctx.fillRect(pad, y, usableW, rowH);
        }
        ctx.strokeStyle = '#E2E8F0';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(pad, y + rowH);
        ctx.lineTo(pad + usableW, y + rowH);
        ctx.stroke();

        const rowView = {
          ...r,
          workedFmt: `${r.worked} ${snap.unitH}`,
          extraFmt: r.extra > 0 ? `+${r.extra} ${snap.unitH}` : '—',
        };
        let rx = pad;
        cols.forEach((col) => {
          const maxW = usableW * col.w - 16;
          ctx.fillStyle = col.key === 'extraFmt' && r.extra > 0 ? '#6D28D9' : '#0F172A';
          ctx.font = col.mono
            ? '600 13.5px "IBM Plex Mono", monospace'
            : (col.key === 'name' ? '600 14px "Plus Jakarta Sans", sans-serif' : '500 13.5px "Plus Jakarta Sans", sans-serif');
          let txt = String(rowView[col.key] ?? '—');
          while (txt.length > 3 && ctx.measureText(txt).width > maxW) {
            txt = `${txt.slice(0, -2)}…`;
          }
          ctx.fillText(txt, rx + 10, y + 27);
          rx += usableW * col.w;
        });
        y += rowH;
      });

      // Signatures on last page
      if (pageIdx === chunks.length - 1 && snap.includeSignatures) {
        const sigY = Math.max(y + 42, pxH - 110);
        ctx.fillStyle = '#475569';
        ctx.font = '600 14px "Plus Jakarta Sans", sans-serif';
        ctx.fillText(`${snap.signerHr}: ___________________________`, pad, sigY);
        ctx.fillText(`${snap.signerDir}: ___________________________`, pxW / 2 + 20, sigY);
      }

      // Footer
      ctx.fillStyle = '#94A3B8';
      ctx.font = '500 12px "IBM Plex Mono", monospace';
      ctx.fillText(`${snap.company} · ${snap.generatedAt}`, pad, pxH - 28);

      const jpgDataUrl = canvas.toDataURL('image/jpeg', 0.94);
      return { pxW, pxH, ptW, ptH, bytes: dataUrlToBytes(jpgDataUrl) };
    });

    const blob = buildPdfBlobFromJpegs(pdfPages);
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Crowe_${format}_${snap.start}_${snap.end}.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
    showToast(tr('pdfDownloadedToast'));
  }

  function printTimesheetNow(format, customStart, customEnd, deptKey) {
    const snap = buildReportSnapshot(format, customStart, customEnd, deptKey);
    const rowsHtml = snap.rows.map((r) => `
      <tr>
        <td class="mono">${r.num}</td>
        <td><strong>${escapeHtml(r.name)}</strong><div class="sub">${escapeHtml(r.pos)}</div></td>
        <td>${escapeHtml(r.dept)}</td>
        <td>${escapeHtml(r.status)}</td>
        ${format === 'brief' ? '' : `<td class="mono">${escapeHtml(r.arrival)}${r.timeline ? `<div class="sub">${escapeHtml(r.timeline)}</div>` : ''}</td><td class="mono">${escapeHtml(r.partial)}</td>`}
        <td class="mono">${r.worked} ${escapeHtml(snap.unitH)}</td>
        ${snap.includeExtra ? `<td class="mono">${r.extra > 0 ? `+${r.extra} ${escapeHtml(snap.unitH)}` : '—'}</td>` : ''}
      </tr>`).join('');

    const html = `<!doctype html>
<html lang="${escapeHtml(state.lang)}"><head><meta charset="utf-8" />
<title>${escapeHtml(snap.company)} — ${escapeHtml(snap.title)}</title>
<style>
  @page { size: A4 ${snap.orientation}; margin: 12mm; }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #0F172A; margin: 0; font-size: 12px; }
  .head { background: #1B3258; color: #FFF; padding: 14px 18px; border-bottom: 4px solid #F59E0B; display: flex; justify-content: space-between; align-items: center; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .head h1 { margin: 0 0 3px; font-size: 18px; }
  .head p { margin: 0; font-size: 12px; opacity: 0.85; }
  .meta { text-align: right; font-family: monospace; font-size: 12px; }
  .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 14px 0; }
  .kpi { border: 1px solid #CBD5E1; border-radius: 6px; padding: 8px 10px; background: #F8FAFC; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .kpi span { display: block; font-size: 10px; color: #64748B; text-transform: uppercase; }
  .kpi strong { font-size: 16px; font-family: monospace; }
  table { width: 100%; border-collapse: collapse; margin-top: 8px; }
  th { background: #1B3258; color: #FFF; text-align: left; padding: 7px 8px; font-size: 11px; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  td { border-bottom: 1px solid #E2E8F0; padding: 6px 8px; vertical-align: middle; }
  tr:nth-child(even) td { background: #F8FAFC; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .sub { font-size: 10px; color: #64748B; }
  .mono { font-family: monospace; }
  .sigs { display: flex; justify-content: space-between; margin-top: 28px; padding-top: 10px; font-size: 12px; }
</style></head><body>
  <div class="head">
    <div><h1>${escapeHtml(snap.company)}</h1><p>${escapeHtml(snap.title)}</p></div>
    <div class="meta"><div>${escapeHtml(snap.start)} — ${escapeHtml(snap.end)}</div><div>${escapeHtml(snap.deptText)}</div></div>
  </div>
  <div class="kpis">
    <div class="kpi"><span>${escapeHtml(snap.dict.thEmpCount || 'Сотрудников')}</span><strong>${snap.totals.count}</strong></div>
    <div class="kpi"><span>${escapeHtml(snap.dict.kpiPresent || 'Присутствуют')}</span><strong>${snap.totals.present} / ${snap.totals.count}</strong></div>
    <div class="kpi"><span>${escapeHtml(snap.dict.thWorkedPeriod || 'Часы')}</span><strong>${snap.totals.worked} ${escapeHtml(snap.unitH)}</strong></div>
    <div class="kpi"><span>Extra</span><strong>+${snap.totals.extra} ${escapeHtml(snap.unitH)}</strong></div>
  </div>
  <table>
    <thead><tr>
      <th>№</th>
      <th>${escapeHtml(snap.dict.thEmployee || 'Сотрудник')}</th>
      <th>${escapeHtml(snap.dict.thDepartment || 'Департамент')}</th>
      <th>${escapeHtml(snap.dict.thStatus || 'Статус')}</th>
      ${format === 'brief' ? '' : `<th>${escapeHtml(snap.dict.thArrival || 'Приход')}</th><th>${escapeHtml(snap.dict.thPartial || 'Часть дня')}</th>`}
      <th>${escapeHtml(snap.dict.thHours || 'Часы')}</th>
      ${snap.includeExtra ? '<th>Extra</th>' : ''}
    </tr></thead>
    <tbody>${rowsHtml}</tbody>
  </table>
  ${snap.includeSignatures ? `<div class="sigs"><div>${escapeHtml(snap.signerHr)}: _________________________</div><div>${escapeHtml(snap.signerDir)}: _________________________</div></div>` : ''}
</body></html>`;

    let iframe = document.getElementById('crowePrintFrame');
    if (!iframe) {
      iframe = document.createElement('iframe');
      iframe.id = 'crowePrintFrame';
      iframe.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0;visibility:hidden;';
      document.body.appendChild(iframe);
    }
    const doc = iframe.contentWindow.document;
    doc.open();
    doc.write(html);
    doc.close();
    setTimeout(() => {
      try {
        iframe.contentWindow.focus();
        iframe.contentWindow.print();
        showToast(tr('printReadyToast'));
      } catch (err) {
        showToast(String(err.message || err), true);
      }
    }, 180);
  }

  function exportReport(format, fileType, customStart, customEnd, deptKey) {
    if (fileType === 'pdf') {
      downloadTimesheetPdf(format, customStart, customEnd, deptKey);
      return;
    }
    if (fileType === 'print') {
      printTimesheetNow(format, customStart, customEnd, deptKey);
      return;
    }
    const { start, end } = resolveReportRange(customStart, customEnd);
    if (DEMO_MODE) {
      showToast(`Demo export: ${format}.${fileType} (${start} — ${end})`);
      return;
    }
    const qs = new URLSearchParams({ format, file_type: fileType, start, end, lang: state.lang });
    if (state.token) qs.set('token', state.token);
    window.location.href = `/api/admin/export?${qs.toString()}`;
  }

  function switchSection(sectionId) {
    state.activeSection = sectionId;
    document.querySelectorAll('.admin-section').forEach((s) => s.classList.toggle('active', s.id === sectionId));
    document.querySelectorAll('#adminSidebarNav .nav-item').forEach((b) => b.classList.toggle('active', b.dataset.section === sectionId));
  }

  function addPositionBuilderRow(ruDef, roDef) {
    const mount = $('newDeptPosList');
    if (!mount) return;
    const row = document.createElement('div');
    row.className = 'pos-builder-row';
    const inpRu = document.createElement('input');
    inpRu.type = 'text';
    inpRu.className = 'input pos-ru';
    inpRu.placeholder = 'Должность (RU)';
    inpRu.value = ruDef || '';
    inpRu.required = true;
    const inpRo = document.createElement('input');
    inpRo.type = 'text';
    inpRo.className = 'input pos-ro';
    inpRo.placeholder = 'Funcție (RO, опц.)';
    inpRo.value = roDef || '';
    const rmBtn = document.createElement('button');
    rmBtn.type = 'button';
    rmBtn.className = 'icon-btn';
    rmBtn.textContent = '✕';
    rmBtn.addEventListener('click', () => {
      if (mount.children.length > 1) row.remove();
    });
    row.append(inpRu, inpRo, rmBtn);
    mount.appendChild(row);
  }

  // ---- Event Wiring ----
  function bindEvents() {
    $('btnOpenAdminSidebar').addEventListener('click', () => {
      $('adminSidebar').classList.add('open');
      $('adminSidebarBackdrop').classList.remove('hidden');
    });
    const closeDrawer = () => {
      $('adminSidebar').classList.remove('open');
      $('adminSidebarBackdrop').classList.add('hidden');
    };
    $('btnCloseAdminSidebar').addEventListener('click', closeDrawer);
    $('adminSidebarBackdrop').addEventListener('click', closeDrawer);

    document.querySelectorAll('#adminSidebarNav .nav-item').forEach((btn) => {
      btn.addEventListener('click', () => {
        switchSection(btn.dataset.section);
        closeDrawer();
      });
    });

    document.querySelectorAll('#adminLangSwitch .lang-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.lang = btn.dataset.lang;
        localStorage.setItem('crowe_adm_lang', state.lang);
        applyLanguage();
      });
    });

    $('btnAdminTheme').addEventListener('click', () => applyTheme(state.theme === 'dark' ? 'light' : 'dark'));

    $('btnPasswordLogin').addEventListener('click', async () => {
      state.password = $('adminPasswordInput').value;
      $('authError').classList.add('hidden');
      await loadDashboard();
    });

    document.querySelectorAll('#attendanceViewSwitch .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.attendanceView = btn.dataset.view;
        document.querySelectorAll('#attendanceViewSwitch .seg-btn').forEach((b) => b.classList.toggle('active', b === btn));
        const isDaily = state.attendanceView === 'daily';
        $('dailyDateControls').classList.toggle('hidden', !isDaily);
        $('monthlyDateControls').classList.toggle('hidden', isDaily);
        $('dailyTableCard').classList.toggle('hidden', !isDaily);
        $('monthlyTableCard').classList.toggle('hidden', isDaily);
      });
    });

    const shiftDay = (delta) => {
      const dt = new Date(`${state.activeDay}T12:00:00`);
      dt.setDate(dt.getDate() + delta);
      state.activeDay = dt.toISOString().slice(0, 10);
      const nextYm = state.activeDay.slice(0, 7);
      if (nextYm !== state.activeMonth) {
        state.activeMonth = nextYm;
        loadDashboard();
      } else {
        renderAll();
      }
    };
    $('btnPrevDay').addEventListener('click', () => shiftDay(-1));
    $('btnNextDay').addEventListener('click', () => shiftDay(1));
    $('btnTodayDay').addEventListener('click', () => {
      state.activeDay = new Date().toISOString().slice(0, 10);
      state.activeMonth = state.activeDay.slice(0, 7);
      loadDashboard();
    });
    $('inpActiveDay').addEventListener('change', (e) => {
      if (!e.target.value) return;
      state.activeDay = e.target.value;
      const nextYm = state.activeDay.slice(0, 7);
      if (nextYm !== state.activeMonth) { state.activeMonth = nextYm; loadDashboard(); }
      else renderAll();
    });
    $('inpActiveMonth').addEventListener('change', (e) => {
      if (!e.target.value) return;
      state.activeMonth = e.target.value;
      state.activeDay = `${state.activeMonth}-01`;
      loadDashboard();
    });
    $('btnRefreshPeriod').addEventListener('click', loadDashboard);
    $('inpSearch').addEventListener('input', (e) => { state.searchQuery = e.target.value; renderAll(); });

    $('btnExportDetailed')?.addEventListener('click', () => exportReport('detailed', 'xlsx'));
    $('btnQuickPdf')?.addEventListener('click', () => exportReport(state.customization.report_default_format || 'detailed', 'pdf', null, null, state.deptFilter));
    $('btnQuickPrint')?.addEventListener('click', () => exportReport(state.customization.report_default_format || 'detailed', 'print', null, null, state.deptFilter));
    $('btnGoReports')?.addEventListener('click', () => switchSection('secReports'));

    // Reports Hub presets & Excel / PDF / Direct Print buttons
    document.querySelectorAll('#reportPresetGroup .preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => applyReportPreset(btn.dataset.preset));
    });
    const repArgs = () => [$('repStart')?.value, $('repEnd')?.value, $('repDept')?.value || 'all'];
    $('btnRepDownloadBrief')?.addEventListener('click', () => exportReport('brief', 'xlsx', ...repArgs()));
    $('btnRepPdfBrief')?.addEventListener('click', () => exportReport('brief', 'pdf', ...repArgs()));
    $('btnRepPrintBrief')?.addEventListener('click', () => exportReport('brief', 'print', ...repArgs()));
    $('btnRepDownloadDetailed')?.addEventListener('click', () => exportReport('detailed', 'xlsx', ...repArgs()));
    $('btnRepPdfDetailed')?.addEventListener('click', () => exportReport('detailed', 'pdf', ...repArgs()));
    $('btnRepPrintDetailed')?.addEventListener('click', () => exportReport('detailed', 'print', ...repArgs()));
    $('btnRepDownloadPdfMain')?.addEventListener('click', () => exportReport(state.customization.report_default_format || 'detailed', 'pdf', ...repArgs()));
    $('btnRepPrintDirect')?.addEventListener('click', () => exportReport(state.customization.report_default_format || 'detailed', 'print', ...repArgs()));

    // Comprehensive HR Customization Center live controls
    const collectCustPayload = () => {
      const workDays = Array.from(document.querySelectorAll('#custWorkDays .wd-chip.active')).map((b) => Number(b.dataset.wd));
      return {
        company_name: ($('custCompanyName')?.value || 'Crowe Portal').trim(),
        portal_subtitle: ($('custPortalSub')?.value || 'HR · Учёт рабочего времени').trim(),
        sidebar_accent: state.customization.sidebar_accent || 'navy',
        brand_accent: state.customization.brand_accent || 'gold',
        default_theme: $('custDefaultTheme')?.value || 'light',
        default_lang: $('custDefaultLang')?.value || 'ru',
        table_density: state.customization.table_density || 'comfortable',
        default_sort: $('custDefaultSort')?.value || 'name',
        show_kpi_strip: $('custShowKpi')?.checked !== false,
        show_avatars: $('custShowAvatars')?.checked !== false,
        show_dept_col: $('custShowDept')?.checked !== false,
        show_exits_col: $('custShowExits')?.checked !== false,
        show_partial_col: $('custShowPartial')?.checked !== false,
        show_extra_col: $('custShowExtra')?.checked !== false,
        highlight_late: $('custHighlightLate')?.checked !== false,
        work_start: $('custWorkStart')?.value || '09:00',
        work_end: $('custWorkEnd')?.value || '18:00',
        work_hours: Number($('custNormHours')?.value || 8),
        lunch_free_minutes: Number($('custLunchMin')?.value ?? 30),
        late_grace_minutes: Number($('custLateGrace')?.value ?? 10),
        work_days: workDays.length ? workDays : [1, 2, 3, 4, 5],
        hours_rounding: $('custRounding')?.value || 'exact',
        allow_partial_day: $('custAllowPartial')?.checked !== false,
        allow_remote_rest: $('custAllowRemoteRest')?.checked !== false,
        allow_extra_hours: $('custAllowExtra')?.checked !== false,
        require_exit_comment: !!$('custRequireExitComment')?.checked,
        enable_calendar_notes: $('custEnableNotes')?.checked !== false,
        morning_reminder_enabled: $('custMorningRemEnabled')?.checked !== false,
        morning_reminder_time: $('custMorningRemTime')?.value || '09:00',
        evening_reminder_enabled: !!$('custEveningRemEnabled')?.checked,
        evening_reminder_time: $('custEveningRemTime')?.value || '18:00',
        report_default_format: $('custRepFormat')?.value || 'detailed',
        report_lang: $('custRepLang')?.value || 'auto',
        pdf_orientation: $('custPdfOrientation')?.value || 'landscape',
        report_include_extra: $('custRepIncludeExtra')?.checked !== false,
        report_include_signatures: $('custRepIncludeSigs')?.checked !== false,
        report_signer_hr: ($('custSignerHr')?.value || 'HR Manager').trim(),
        report_signer_director: ($('custSignerDir')?.value || 'Managing Partner').trim(),
      };
    };

    document.querySelectorAll('#sidebarAccentSwatches .swatch-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        applyCustomization({ ...state.customization, sidebar_accent: btn.dataset.accent });
      });
    });
    document.querySelectorAll('#brandAccentSwatches .swatch-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        applyCustomization({ ...state.customization, brand_accent: btn.dataset.baccent });
      });
    });
    document.querySelectorAll('#custDensitySwitch .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        applyCustomization({ ...state.customization, table_density: btn.dataset.density });
      });
    });
    document.querySelectorAll('#custWorkDays .wd-chip').forEach((btn) => {
      btn.addEventListener('click', () => {
        btn.classList.toggle('active');
        if (!document.querySelectorAll('#custWorkDays .wd-chip.active').length) {
          btn.classList.add('active');
        }
        const selectedDays = Array.from(document.querySelectorAll('#custWorkDays .wd-chip.active'))
          .map((b) => Number(b.dataset.wd))
          .filter((n) => n >= 1 && n <= 7);
        state.customization = { ...state.customization, work_days: selectedDays };
      });
    });
    [
      ['custShowKpi', 'show_kpi_strip'],
      ['custShowAvatars', 'show_avatars'],
      ['custShowDept', 'show_dept_col'],
      ['custShowExits', 'show_exits_col'],
      ['custShowPartial', 'show_partial_col'],
      ['custShowExtra', 'show_extra_col'],
      ['custHighlightLate', 'highlight_late'],
    ].forEach(([id, key]) => {
      $(id)?.addEventListener('change', (e) => {
        applyCustomization({ ...state.customization, [key]: e.target.checked });
      });
    });
    $('custDefaultSort')?.addEventListener('change', (e) => {
      applyCustomization({ ...state.customization, default_sort: e.target.value });
      if (state.data) renderDailyTable();
    });
    $('custDefaultTheme')?.addEventListener('change', (e) => {
      applyTheme(e.target.value);
    });
    $('btnExportSettingsJson')?.addEventListener('click', () => {
      const payload = collectCustPayload();
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'crowe_hr_settings.json';
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 3000);
      showToast(tr('settingsExportedToast'));
    });
    $('inpImportSettingsJson')?.addEventListener('change', async (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      try {
        const parsed = JSON.parse(await file.text());
        applyCustomization(parsed);
        localStorage.setItem('crowe_adm_cust', JSON.stringify(state.customization));
        if (state.data) renderAll();
        showToast(tr('settingsImportedToast'));
      } catch (err) {
        showToast(err.message, true);
      } finally {
        e.target.value = '';
      }
    });
    $('btnResetCust')?.addEventListener('click', () => {
      localStorage.removeItem('crowe_adm_cust');
      applyCustomization(DEFAULT_CUSTOMIZATION);
      if (state.data) renderAll();
      showToast(tr('savedToast'));
    });
    $('customizationForm')?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = collectCustPayload();
      const acEnabled = $('custAutoClearEnabled')?.checked !== false;
      const acTime = $('custAutoClearTime')?.value || '22:00';
      applyCustomization(payload);
      localStorage.setItem('crowe_adm_cust', JSON.stringify(payload));
      if (DEMO_MODE) {
        if (state.data) {
          state.data.customization = payload;
          state.data.auto_clear = { enabled: acEnabled, time: acTime };
          renderAll();
        }
        showToast(tr('savedToast'));
        return;
      }
      try {
        await apiPost('/api/admin/customization', payload);
        await apiPost('/api/admin/auto-clear', { enabled: acEnabled, time: acTime });
        await loadDashboard();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    document.querySelectorAll('[data-close-modal]').forEach((btn) => {
      btn.addEventListener('click', () => $(btn.getAttribute('data-close-modal'))?.classList.add('hidden'));
    });

    // Save cell modal
    $('cellForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const uid = Number($('cellUserId').value);
      const workDate = $('cellWorkDate').value;
      const status = $('cellStatus').value;
      const checkinStatus = $('cellCheckinStatus') ? ($('cellCheckinStatus').value || null) : null;
      const ded = Number($('cellDeducted').value || 0);
      const ov = $('cellOverride').value !== '' ? Number($('cellOverride').value) : null;
      const arr = $('cellArrival').value || null;
      const dep = $('cellDeparture').value || null;
      const note = $('cellNote').value.trim();

      if (DEMO_MODE) {
        const row = state.data.rows.find((r) => r.user.id === uid);
        if (row && row.cells[workDate]) {
          row.cells[workDate].status = status;
          row.cells[workDate].checkin_status = status === 'present' ? checkinStatus : null;
          row.cells[workDate].deducted_minutes = ded;
          row.cells[workDate].arrival_time = arr;
          row.cells[workDate].departure_time = dep;
          row.cells[workDate].worked_hours = ov != null ? Math.round((ov / 60) * 100) / 100 : (status === 'concediu' || status === 'medical' ? 0 : Math.max(0, 8 - ded / 60));
          row.cells[workDate].note = note;
        }
        $('cellModal').classList.add('hidden');
        renderAll();
        showToast(tr('savedToast'));
        return;
      }

      try {
        await apiPost('/api/admin/timesheet/update', {
          user_id: uid, work_date: workDate, status,
          deducted_minutes: ded, worked_minutes_override: ov, note,
          update_arrival: true, arrival_mode: arr ? 'exact' : null, arrival_time: arr,
          update_departure: true, departure_time: dep,
          update_checkin_status: true, checkin_status: status === 'present' ? checkinStatus : null,
        });
        $('cellModal').classList.add('hidden');
        await loadDashboard();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    $('btnResetCell').addEventListener('click', async () => {
      const uid = Number($('cellUserId').value);
      const workDate = $('cellWorkDate').value;
      if (DEMO_MODE) { $('cellModal').classList.add('hidden'); showToast(tr('savedToast')); return; }
      try {
        await apiPost('/api/admin/timesheet/reset', { user_id: uid, work_date: workDate });
        $('cellModal').classList.add('hidden');
        await loadDashboard();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // HR Transfer department/position
    $('orgEditForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const uid = Number($('orgEditUserId').value);
      const deptKey = $('orgEditDept').value;
      const posKey = $('orgEditPos').value;
      if (DEMO_MODE) {
        const row = state.data.rows.find((r) => r.user.id === uid);
        if (row) { row.user.department_key = deptKey; row.user.position_key = posKey; }
        $('orgEditModal').classList.add('hidden');
        renderAll();
        showToast(tr('savedToast'));
        return;
      }
      try {
        await apiPost('/api/admin/user/org', { user_id: uid, department_key: deptKey, position_key: posKey });
        $('orgEditModal').classList.add('hidden');
        await loadDashboard();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // Add Custom Department (Multi-row Positions Builder)
    $('btnOpenAddDept').addEventListener('click', () => {
      $('newDeptRu').value = '';
      $('newDeptRo').value = '';
      if ($('newDeptEn')) $('newDeptEn').value = '';
      const list = $('newDeptPosList');
      if (list) {
        list.textContent = '';
        addPositionBuilderRow('', '');
      }
      $('addDeptModal').classList.remove('hidden');
    });

    $('btnAddPosRow')?.addEventListener('click', () => addPositionBuilderRow('', ''));

    $('addDeptForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const ru = $('newDeptRu').value.trim();
      const ro = ($('newDeptRo').value.trim()) || ru;
      const en = ($('newDeptEn')?.value.trim()) || ro;
      if (!ru) return;
      const posRows = Array.from(document.querySelectorAll('#newDeptPosList .pos-builder-row'));
      const positions = posRows
        .map((r) => {
          const pRu = r.querySelector('.pos-ru')?.value.trim() || '';
          const pRo = r.querySelector('.pos-ro')?.value.trim() || pRu;
          if (!pRu) return null;
          return { ru: pRu, ro: pRo, en: pRo };
        })
        .filter(Boolean);
      if (!positions.length) {
        positions.push({ ru: 'Специалист', ro: 'Specialist', en: 'Specialist' });
      }
      const key = (ro || ru).toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '') || `dept_${Date.now()}`;
      if (DEMO_MODE) {
        state.data.org_catalog.push({
          key,
          is_custom: true,
          names: { ru, ro, en },
          short_names: { ru, ro, en },
          positions: positions.map((p, idx) => ({
            key: `${key}_pos_${idx + 1}`,
            names: { ru: p.ru, ro: p.ro, en: p.en },
          })),
        });
        $('addDeptModal').classList.add('hidden');
        renderAll();
        showToast(tr('savedToast'));
        return;
      }
      try {
        await apiPost('/api/admin/org/department', {
          label_ru: ru, label_ro: ro, label_en: en,
          positions,
        });
        $('addDeptModal').classList.add('hidden');
        await loadDashboard();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // Add Employee
    $('btnOpenAddEmployee').addEventListener('click', () => {
      $('newEmpName').value = '';
      $('newEmpRegDate').value = state.activeDay;
      fillDeptPosSelects($('newEmpDept'), $('newEmpPos'), '', '');
      $('addEmpModal').classList.remove('hidden');
    });

    $('addEmpForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const fullName = $('newEmpName').value.trim().replace(/\s+/g, ' ');
      if (!isValidFioAdmin(fullName)) {
        showToast(tr('fioInvalidErr'), true);
        $('newEmpName').focus();
        return;
      }
      const deptKey = $('newEmpDept').value;
      const posKey = $('newEmpPos').value;
      const regDate = $('newEmpRegDate').value || state.activeDay;
      if (DEMO_MODE) {
        state.data.rows.push({
          user: { id: Date.now(), full_name: fullName, department_key: deptKey, position_key: posKey, is_linked: false, registered_date: regDate, registered_dmy: regDate.split('-').reverse().join('.'), today_status: 'present', auto_clear_time: null },
          total_worked_hours: 0, total_deducted_hours: 0, total_extra_hours: 0, cells: {}
        });
        $('addEmpModal').classList.add('hidden');
        renderAll();
        showToast(tr('savedToast'));
        return;
      }
      try {
        await apiPost('/api/admin/user/create', {
          full_name: fullName, department_key: deptKey, position_key: posKey, registered_date: regDate, language: state.lang
        });
        $('addEmpModal').classList.add('hidden');
        await loadDashboard();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // Per-Employee Custom Auto-Clear Time Modal
    document.querySelectorAll('#uacPresetsRow .uac-preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const val = btn.getAttribute('data-uac-time') || '';
        $('uacTimeInput').value = val;
        syncUacPresetActive(val);
      });
    });
    $('uacTimeInput')?.addEventListener('input', (e) => {
      syncUacPresetActive(e.target.value);
    });
    $('btnUacResetDefault')?.addEventListener('click', () => {
      $('uacTimeInput').value = '';
      syncUacPresetActive('');
    });
    $('userAutoClearForm')?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const uid = Number($('uacUserId').value);
      const customTime = ($('uacTimeInput').value || '').trim();
      if (DEMO_MODE) {
        const row = state.data.rows.find((r) => r.user.id === uid);
        if (row) row.user.auto_clear_time = customTime || null;
        $('userAutoClearModal').classList.add('hidden');
        renderAll();
        showToast(tr('userAutoClearSavedToast'));
        return;
      }
      try {
        await apiPost('/api/admin/user/auto-clear', { user_id: uid, auto_clear_time: customTime });
        $('userAutoClearModal').classList.add('hidden');
        await loadDashboard();
        showToast(tr('userAutoClearSavedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // Delete Employee Account Confirmation
    $('btnConfirmDeleteUser')?.addEventListener('click', async () => {
      const uid = Number($('delUserId').value);
      if (!uid) return;
      if (DEMO_MODE) {
        state.data.rows = state.data.rows.filter((r) => r.user.id !== uid);
        state.data.exits = (state.data.exits || []).filter((x) => x.user_id !== uid);
        state.data.leaves = (state.data.leaves || []).filter((x) => x.user_id !== uid);
        state.data.extra_entries = (state.data.extra_entries || []).filter((x) => x.user_id !== uid);
        $('deleteUserModal').classList.add('hidden');
        renderAll();
        showToast(tr('userDeletedToast'));
        return;
      }
      try {
        await apiPost('/api/admin/user/delete', { user_id: uid });
        $('deleteUserModal').classList.add('hidden');
        await loadDashboard();
        showToast(tr('userDeletedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // Add Extra Hours
    $('btnOpenAddExtra').addEventListener('click', openAddExtraModal);
    $('btnAddExtraFromLogs').addEventListener('click', openAddExtraModal);
    $('addExtraForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const uid = Number($('admExtraUser').value);
      const workDate = $('admExtraDate').value;
      const hours = Number($('admExtraHours').value || 1);
      const comment = $('admExtraComment').value.trim();
      if (DEMO_MODE) {
        const row = state.data.rows.find((r) => r.user.id === uid);
        state.data.extra_entries.unshift({
          id: Date.now(), user_id: uid, full_name: row ? row.user.full_name : '—',
          work_date: workDate, hours, start_time: null, end_time: null, comment
        });
        if (row) row.total_extra_hours = Math.round((row.total_extra_hours + hours) * 100) / 100;
        $('addExtraModal').classList.add('hidden');
        renderAll();
        showToast(tr('savedToast'));
        return;
      }
      try {
        await apiPost('/api/admin/extra', { user_id: uid, work_date: workDate, hours, comment });
        $('addExtraModal').classList.add('hidden');
        await loadDashboard();
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    // Auto-clear modal
    $('btnOpenAutoClear').addEventListener('click', () => {
      const cfg = (state.data && state.data.auto_clear) || { enabled: true, time: '22:00' };
      $('acEnabled').checked = !!cfg.enabled;
      $('acTime').value = cfg.time || '22:00';
      $('autoClearModal').classList.remove('hidden');
    });

    $('autoClearForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const enabled = $('acEnabled').checked;
      const time = $('acTime').value || '22:00';
      if (DEMO_MODE) {
        state.data.auto_clear = { enabled, time };
        $('autoClearModal').classList.add('hidden');
        showToast(tr('savedToast'));
        return;
      }
      try {
        await apiPost('/api/admin/auto-clear', { enabled, time });
        $('autoClearModal').classList.add('hidden');
        showToast(tr('savedToast'));
      } catch (err) { showToast(err.message, true); }
    });

    $('btnCopyInviteLink').addEventListener('click', async () => {
      const link = $('adminInviteLink').textContent;
      try { await navigator.clipboard.writeText(link); } catch (_) {}
      showToast(tr('copiedToast'));
    });
  }

  function init() {
    applyTheme(state.theme);
    applyCustomization(state.customization);
    bindEvents();
    applyLanguage();
    loadDashboard();
  }

  init();
})();
