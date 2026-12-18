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
      repHtmlTitle: 'Отчёт для печати / PDF',
      repHtmlDesc: 'Открывается прямо в браузере без Excel — удобно быстро просмотреть или сохранить в PDF (Ctrl+P).',
      btnDownloadExcel: 'Скачать Excel',
      btnOpenPrint: 'Открыть для печати',
      orgCardsTitle: 'Управление отделами и должностями',
      orgCardsSub: 'Добавляйте новые должности прямо в карточке отдела — все названия автоматически переводятся при смене языка',
      addPosPlaceholderRu: 'Новая должность (RU)',
      addPosPlaceholderRo: 'Funcție (RO, опц.)',
      addPosBtn: '+ Должность',
      positionsCountLbl: 'должн.',
      searchPlaceholder: 'Поиск по ФИО...',
      addDeptModalTitle: 'Добавить новый департамент',
      positionsListLbl: 'Должности в отделе',
      settingsTitle: 'Кастомизация админ-панели и график',
      settingsSub: 'Настройте оформление в стиле Crowe Portal, отображение колонок и рабочий график компании',
      custLookTitle: 'Внешний вид и таблица',
      custCompanyLabel: 'Название компании / портала',
      custSidebarColorLabel: 'Синяя левая панель (Crowe Portal)',
      custDensityLabel: 'Плотность строк таблицы',
      densityComf: 'Комфортная',
      densityCompact: 'Компактная',
      custColsLabel: 'Видимые колонки табеля',
      custShowExtraLbl: 'Показывать колонку «Extra-часы»',
      custShowPartialLbl: 'Показывать колонку «Часть дня»',
      custScheduleTitle: 'Рабочий график и авто-сброс',
      custWorkStartLbl: 'Начало смены',
      custWorkEndLbl: 'Конец смены',
      custNormLbl: 'Дневная норма часов',
      custAutoClearLbl: 'Включить ежедневный авто-сброс присутствия',
      custAutoClearTimeLbl: 'Время авто-сброса',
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
      statuses: { present: 'Присутствует', remote: 'Удалённо', concediu: 'Отпуск', medical: 'Больничный', absent: 'Отсутствует', weekend: 'Выходной', no_data: 'Нет данных' }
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
      repHtmlTitle: 'Raport pentru tipărire / PDF',
      repHtmlDesc: 'Se deschide direct în browser fără Excel — comod pentru verificare rapidă sau salvare PDF (Ctrl+P).',
      btnDownloadExcel: 'Descarcă Excel',
      btnOpenPrint: 'Deschide pentru tipărire',
      orgCardsTitle: 'Administrare departamente și funcții',
      orgCardsSub: 'Adăugați funcții noi direct în cardul departamentului — denumirile se traduc automat la schimbarea limbii',
      addPosPlaceholderRu: 'Funcție (RU)',
      addPosPlaceholderRo: 'Funcție (RO, opț.)',
      addPosBtn: '+ Funcție',
      positionsCountLbl: 'funcții',
      searchPlaceholder: 'Caută după nume...',
      addDeptModalTitle: 'Adaugă departament nou',
      positionsListLbl: 'Funcții în departament',
      settingsTitle: 'Personalizare panou HR și program',
      settingsSub: 'Configurați stilul Crowe Portal, coloanele vizibile și programul de lucru al companiei',
      custLookTitle: 'Aspect și tabel',
      custCompanyLabel: 'Denumire companie / portal',
      custSidebarColorLabel: 'Bară laterală albastră (Crowe Portal)',
      custDensityLabel: 'Densitatea rândurilor',
      densityComf: 'Confortabilă',
      densityCompact: 'Compactă',
      custColsLabel: 'Coloane vizibile în pontaj',
      custShowExtraLbl: 'Afișează coloana «Ore Extra»',
      custShowPartialLbl: 'Afișează coloana «Parte din zi»',
      custScheduleTitle: 'Program de lucru și auto-reset',
      custWorkStartLbl: 'Început program',
      custWorkEndLbl: 'Sfârșit program',
      custNormLbl: 'Normă zilnică (ore)',
      custAutoClearLbl: 'Activează auto-resetarea zilnică a prezenței',
      custAutoClearTimeLbl: 'Ora de auto-reset',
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
      statuses: { present: 'Prezent', remote: 'La distanță', concediu: 'Concediu', medical: 'Medical', absent: 'Absent', weekend: 'Weekend', no_data: 'Fără date' }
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
      repHtmlTitle: 'Print / PDF Report',
      repHtmlDesc: 'Opens directly in browser without Excel — easy to review or save as PDF (Ctrl+P).',
      btnDownloadExcel: 'Download Excel',
      btnOpenPrint: 'Open for Print',
      orgCardsTitle: 'Manage Departments & Positions',
      orgCardsSub: 'Add new positions directly on any department card — all names translate automatically by language',
      addPosPlaceholderRu: 'Position name (RU)',
      addPosPlaceholderRo: 'Position (RO, opt.)',
      addPosBtn: '+ Position',
      positionsCountLbl: 'roles',
      searchPlaceholder: 'Search by name...',
      addDeptModalTitle: 'Add New Department',
      positionsListLbl: 'Positions in department',
      settingsTitle: 'Admin Panel Customization & Schedule',
      settingsSub: 'Customize Crowe Portal styling, visible table columns, and company shift hours',
      custLookTitle: 'Appearance & Table',
      custCompanyLabel: 'Company / Portal Name',
      custSidebarColorLabel: 'Blue Left Sidebar (Crowe Portal)',
      custDensityLabel: 'Table Row Density',
      densityComf: 'Comfortable',
      densityCompact: 'Compact',
      custColsLabel: 'Visible Attendance Columns',
      custShowExtraLbl: 'Show "Extra Hours" column',
      custShowPartialLbl: 'Show "Partial Day" column',
      custScheduleTitle: 'Work Schedule & Auto-Clear',
      custWorkStartLbl: 'Shift Start',
      custWorkEndLbl: 'Shift End',
      custNormLbl: 'Daily Norm (hours)',
      custAutoClearLbl: 'Enable daily presence auto-clear',
      custAutoClearTimeLbl: 'Auto-clear time',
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
      statuses: { present: 'Present', remote: 'Remote', concediu: 'Vacation', medical: 'Sick Leave', absent: 'Absent', weekend: 'Weekend', no_data: 'No data' }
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
    sidebar_accent: 'navy',
    table_density: 'comfortable',
    show_extra_column: true,
    show_partial_column: true,
    work_start: '09:00',
    work_end: '18:00',
    standard_work_hours: 8,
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

  function applyCustomization(cfg) {
    const merged = { ...DEFAULT_CUSTOMIZATION, ...(cfg || {}) };
    state.customization = merged;
    const compName = merged.company_name || 'Crowe Portal';
    if ($('adminBrandName')) $('adminBrandName').textContent = compName;
    if ($('adminBrandMark')) $('adminBrandMark').textContent = compName.trim().charAt(0).toUpperCase() || 'C';
    document.documentElement.setAttribute('data-sidebar-accent', merged.sidebar_accent || 'navy');
    document.body.setAttribute('data-density', merged.table_density === 'compact' ? 'compact' : 'comfortable');
    document.body.classList.toggle('hide-extra-col', merged.show_extra_column === false);
    document.body.classList.toggle('hide-partial-col', merged.show_partial_column === false);

    // Sync settings form controls
    if ($('custCompanyName')) $('custCompanyName').value = compName;
    if ($('custShowExtra')) $('custShowExtra').checked = merged.show_extra_column !== false;
    if ($('custShowPartial')) $('custShowPartial').checked = merged.show_partial_column !== false;
    if ($('custWorkStart')) $('custWorkStart').value = merged.work_start || '09:00';
    if ($('custWorkEnd')) $('custWorkEnd').value = merged.work_end || '18:00';
    if ($('custNormHours')) $('custNormHours').value = String(merged.standard_work_hours || 8);
    document.querySelectorAll('#sidebarAccentSwatches .swatch-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.accent === (merged.sidebar_accent || 'navy'));
    });
    document.querySelectorAll('#custDensitySwitch .seg-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.density === (merged.table_density || 'comfortable'));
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
      { id: 1, full_name: 'Alina Degteva', department_key: 'legal', position_key: 'junior_lawyer', is_linked: true, registered_date: '2025-02-01', today_status: 'present', arr: '08:58', dep: null, partial: '', extra: 2.0 },
      { id: 2, full_name: 'Ana-Maria Revenco', department_key: 'legal', position_key: 'lawyer_assistant', is_linked: true, registered_date: '2025-03-10', today_status: 'present', arr: '09:04', dep: null, partial: '14:00–18:00 (Remote)', extra: 0 },
      { id: 3, full_name: 'Dumitru Cazac', department_key: 'legal', position_key: 'head_legal_senior_lawyer', is_linked: true, registered_date: '2024-09-01', today_status: 'present', arr: '08:50', dep: null, partial: '', extra: 1.5 },
      { id: 4, full_name: 'Denis Fullstack', department_key: 'it', position_key: 'it_specialist', is_linked: true, registered_date: '2025-01-15', today_status: 'remote', arr: '09:00', dep: null, partial: '', extra: 3.0 },
      { id: 5, full_name: 'Dina Statnii', department_key: 'accounting', position_key: 'accountant', is_linked: true, registered_date: '2024-05-01', today_status: 'present', arr: '08:45', dep: null, partial: '', extra: 0 },
      { id: 6, full_name: 'Irina Goncearuc', department_key: 'accounting', position_key: 'accountant_assistant', is_linked: true, registered_date: '2026-01-10', today_status: 'concediu', arr: null, dep: null, partial: '', extra: 0 },
      { id: 7, full_name: 'Gabriela HR', department_key: 'administrative', position_key: 'hr_manager', is_linked: true, registered_date: '2024-06-01', today_status: 'present', arr: '09:00', dep: null, partial: '', extra: 0 },
      { id: 8, full_name: 'Anna Devciolu', department_key: 'sales_marketing', position_key: 'key_account_director', is_linked: true, registered_date: '2025-06-01', today_status: 'medical', arr: null, dep: null, partial: '', extra: 0 },
      { id: 9, full_name: 'Andreea Popa', department_key: 'administrative', position_key: 'office_manager', is_linked: true, registered_date: '2024-11-01', today_status: 'present', arr: '08:55', dep: null, partial: '', extra: 0 },
      { id: 10, full_name: 'Catalina Gametchi', department_key: 'managing_partner', position_key: 'personal_assistant', is_linked: false, registered_date: '2025-09-01', today_status: 'present', arr: '09:05', dep: null, partial: '', extra: 0 }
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

  // ---- Filtering & Computed Metrics ----
  function getFilteredRows() {
    const rows = (state.data && state.data.rows) || [];
    const q = state.searchQuery.trim().toLowerCase();
    return rows.filter((r) => {
      const dk = r.user.department_key || '';
      if (state.deptFilter !== 'all') {
        if (state.deptFilter === '_unassigned' && dk) return false;
        if (state.deptFilter !== '_unassigned' && dk !== state.deptFilter) return false;
      }
      if (q && !r.user.full_name.toLowerCase().includes(q)) return false;
      return true;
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
      badge.className = `badge ${c.status || 'neutral'}`;
      badge.textContent = (tr('statuses') || {})[c.status] || c.status;
      tdSt.appendChild(badge);

      const tdArr = document.createElement('td');
      tdArr.className = 'mono';
      tdArr.textContent = c.arrival_time || '—';

      const tdDep = document.createElement('td');
      tdDep.className = 'mono';
      tdDep.textContent = c.departure_time || '—';

      const tdExits = document.createElement('td');
      tdExits.className = 'mono';
      tdExits.textContent = c.exits && c.exits.length ? String(c.exits.length) : '—';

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
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `m-cell-btn ${c.status || ''}`;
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

      const tdAct = document.createElement('td');
      const btnOrg = document.createElement('button');
      btnOrg.type = 'button';
      btnOrg.className = 'btn btn-outline btn-sm';
      btnOrg.textContent = `${tr('transferBtn')} ›`;
      btnOrg.addEventListener('click', () => openOrgEditModal(u));
      tdAct.appendChild(btnOrg);

      trEl.append(tdIdx, tdName, tdPos, tdDept, tdReg, tdState, tdAct);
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

  function exportReport(format, fileType, customStart, customEnd) {
    let start = customStart;
    let end = customEnd;
    if (!start || !end) {
      const [yr, mo] = state.activeMonth.split('-').map(Number);
      const lastDay = new Date(yr, mo, 0).getDate();
      start = `${yr}-${String(mo).padStart(2, '0')}-01`;
      end = `${yr}-${String(mo).padStart(2, '0')}-${String(lastDay).padStart(2, '0')}`;
    }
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
    $('btnGoReports')?.addEventListener('click', () => switchSection('secReports'));

    // Reports Hub presets & download buttons
    document.querySelectorAll('#reportPresetGroup .preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => applyReportPreset(btn.dataset.preset));
    });
    $('btnRepDownloadBrief')?.addEventListener('click', () => exportReport('brief', 'xlsx', $('repStart')?.value, $('repEnd')?.value));
    $('btnRepDownloadDetailed')?.addEventListener('click', () => exportReport('detailed', 'xlsx', $('repStart')?.value, $('repEnd')?.value));
    $('btnRepDownloadHtml')?.addEventListener('click', () => exportReport('detailed', 'html', $('repStart')?.value, $('repEnd')?.value));

    // Customization & Settings panel
    document.querySelectorAll('#sidebarAccentSwatches .swatch-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        applyCustomization({ ...state.customization, sidebar_accent: btn.dataset.accent });
      });
    });
    document.querySelectorAll('#custDensitySwitch .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        applyCustomization({ ...state.customization, table_density: btn.dataset.density });
      });
    });
    $('custShowExtra')?.addEventListener('change', (e) => {
      applyCustomization({ ...state.customization, show_extra_column: e.target.checked });
    });
    $('custShowPartial')?.addEventListener('change', (e) => {
      applyCustomization({ ...state.customization, show_partial_column: e.target.checked });
    });
    $('btnResetCust')?.addEventListener('click', () => {
      localStorage.removeItem('crowe_adm_cust');
      applyCustomization(DEFAULT_CUSTOMIZATION);
      showToast(tr('savedToast'));
    });
    $('customizationForm')?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        company_name: ($('custCompanyName')?.value || 'Crowe Portal').trim(),
        sidebar_accent: state.customization.sidebar_accent || 'navy',
        table_density: state.customization.table_density || 'comfortable',
        show_extra_column: $('custShowExtra')?.checked !== false,
        show_partial_column: $('custShowPartial')?.checked !== false,
        work_start: $('custWorkStart')?.value || '09:00',
        work_end: $('custWorkEnd')?.value || '18:00',
        standard_work_hours: Number($('custNormHours')?.value || 8),
      };
      const acEnabled = $('custAutoClearEnabled')?.checked !== false;
      const acTime = $('custAutoClearTime')?.value || '22:00';
      applyCustomization(payload);
      localStorage.setItem('crowe_adm_cust', JSON.stringify(payload));
      if (DEMO_MODE) {
        if (state.data) {
          state.data.customization = payload;
          state.data.auto_clear = { enabled: acEnabled, time: acTime };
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
      const ded = Number($('cellDeducted').value || 0);
      const ov = $('cellOverride').value !== '' ? Number($('cellOverride').value) : null;
      const arr = $('cellArrival').value || null;
      const dep = $('cellDeparture').value || null;
      const note = $('cellNote').value.trim();

      if (DEMO_MODE) {
        const row = state.data.rows.find((r) => r.user.id === uid);
        if (row && row.cells[workDate]) {
          row.cells[workDate].status = status;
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
      const fullName = $('newEmpName').value.trim();
      const deptKey = $('newEmpDept').value;
      const posKey = $('newEmpPos').value;
      const regDate = $('newEmpRegDate').value || state.activeDay;
      if (DEMO_MODE) {
        state.data.rows.push({
          user: { id: Date.now(), full_name: fullName, department_key: deptKey, position_key: posKey, is_linked: false, registered_date: regDate, registered_dmy: regDate.split('-').reverse().join('.'), today_status: 'present' },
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
