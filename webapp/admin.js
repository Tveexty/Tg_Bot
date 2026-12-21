(() => {
  "use strict";

  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  const $ = (id) => document.getElementById(id);

  const ADMIN_I18N = {
    ru: {
      pageTitle: "TimeTrack Admin — Управление табелем и отчётами",
      headerSub: "Презумпция присутствия · ручное редактирование табеля и экспорт Excel / HTML (RO)",
      authTitle: "Требуется авторизация администратора",
      authDesc: "Откройте эту страницу по персональной ссылке из команды /admin в боте @CroweTime_bot или введите пароль панели.",
      authPlaceholder: "Пароль администратора...",
      authBtn: "Войти",
      authRequired: "Требуется авторизация администратора",
      serverErr: "Ошибка сервера",

      modeDay: "1 день",
      modeRange: "Диапазон дат",
      modeMonth: "Весь месяц",
      modeYear: "Весь год",
      btnRefresh: "Обновить",
      searchPlaceholder: "Поиск сотрудника по ФИО...",
      exportBrief: "Краткий табель (.xlsx)",
      exportDetailed: "Расширенный отчёт (.xlsx)",
      exportBriefHtml: "Краткий табель (.html)",
      exportDetailedHtml: "Расширенный отчёт (.html)",
      previewHtml: "Открыть HTML",
      roBadgeHint: "Все отчёты формируются на румынском языке (RO)",

      kpiEmp: "Сотрудников",
      kpiPresent: "Присутствуют (сегодня)",
      kpiRemote: "Удалёнка (сегодня)",
      kpiLeave: "Отпуск / Больничный",
      kpiDed: "Личные вычеты (период)",
      kpiEdits: "Ручных правок",

      tabMatrix: "Табель (Редактирование)",
      tabLogs: "Журнал выходов и заявок",
      tabUsers: "Сотрудники",

      tableHint: "Нажмите на любую ячейку, чтобы изменить статус сотрудника или скорректировать часы вручную перед выгрузкой отчёта.",
      pillEdited: "✎ — Правка админа",
      colEmployee: "Сотрудник",
      colTotalH: "Итого ч",
      noEmployees: "Сотрудники не найдены.",

      exitsLogTitle: "Выходы из офиса",
      leavesLogTitle: "Заявки (Отпуск / Больничный / Удалёнка)",
      usersTitle: "Зарегистрированные сотрудники",
      thDate: "Дата",
      thEmp: "Сотрудник",
      thType: "Тип",
      thTime: "Время",
      thDed: "Вычет",
      thComment: "Комментарий",
      thPeriod: "Период",
      thName: "ФИО",
      thTg: "Telegram ID",
      thRole: "Роль",
      thLang: "Язык",
      thActions: "Действия",

      emptyExits: "Выходов из офиса за период нет.",
      emptyLeaves: "Заявок за период нет.",
      exitBusiness: "По рабочим делам (0 ч)",
      exitPersonal: "По личным делам",
      exitOutTag: " (вышел)",
      roleAdmin: "Администратор",
      roleEmployee: "Сотрудник",
      btnRename: "Изменить ФИО",
      btnDelete: "Удалить",
      promptRename: "Новые Имя и Фамилия:",
      confirmDeleteUser: "Удалить сотрудника {name} и все его записи?",

      modalDateSub: "Дата: {dmy} ({iso})",
      lblModalStatus: "Статус дня",
      lblModalDeducted: "Личные вычеты (минуты)",
      lblModalWorkedOverride: "Точные часы вручную (опц.)",
      phWorkedOverride: "Авто ({h} − вычет)",
      modalNetPreview: "Итого к учёту: {net} ч",
      lblModalNote: "Комментарий администратора",
      phModalNote: "Причина правки или примечание...",
      lblModalArrival: "Время прихода на работу",
      lblModalDeparture: "Время ухода (опц.)",
      arrChoiceNone: "Не отмечен",
      arrChoiceExact: "Точное время",
      arrChoiceRange: "Период прихода",
      invalidArrivalRange: "Конец периода прихода должен быть позже начала",
      lblModalSessions: "Интервалы присутствия в офисе",
      sessionOngoing: "в офисе",
      lblModalExits: "Логи выходов за этот день",
      btnModalReset: "Сбросить к авто",
      btnModalCancel: "Отмена",
      btnModalSave: "Сохранить",

      toastSaved: "Изменения сохранены!",
      toastReset: "Сброшено к авто-расчёту",
      toastExitDeleted: "Запись выхода удалена",
      toastLeaveDeleted: "Заявка удалена",
      toastRenamed: "ФИО обновлено",
      toastUserDeleted: "Сотрудник удалён",
      toastUserCreated: "Сотрудник добавлен в базу!",
      toastStartDateUpdated: "Дата начала учёта обновлена!",
      toastExcelReady: "Excel-файл (RO) скачан!",
      toastHtmlReady: "HTML-отчёт (RO) скачан!",
      toastExcelErr: "Не удалось сформировать отчёт",

      btnAddEmployee: "+ Добавить сотрудника",
      thTgStatus: "Telegram / Статус",
      thRegDate: "В учёте с",
      unlinkedBadge: "⏳ Ожидает входа",
      promptStartDate: "Дата начала учёта (ГГГГ-ММ-ДД):",
      addUserModalTitle: "Добавить сотрудника",
      addUserModalSub: "Профиль будет создан в базе до входа сотрудника в Telegram.",
      lblNewUserName: "Имя и Фамилия",
      phNewUserName: "Иван Попеску",
      lblNewUserDate: "Дата начала учёта",
      lblNewUserLang: "Язык",
      lblAddUserHint: "Отчёт для сотрудника начнётся именно с указанной даты. Когда сотрудник зарегистрируется в боте и введёт это имя или фамилию, система спросит, его ли это профиль, и подключит его сюда.",
      btnSaveAddUser: "Добавить",
      errInvalidFullName: "Введите Имя и Фамилию (минимум два слова)",

      thToday: "Сегодня",
      presenceSummaryFmt: "🟢 Активных сейчас: {active} · 🏁 Ушли: {departed}",
      autoClearBadgeOn: "⏰ Авто-сброс: {time} ({scope})",
      autoClearBadgeOff: "⏰ Авто-сброс: выкл ({time})",
      autoClearScopeAllTag: "Все",
      autoClearScopeSelTag: "{n} сотр.",
      btnAutoClearSettings: "⏰ Настроить авто-сброс",
      btnClearAllPresence: "🧹 Убрать присутствие у всех",
      confirmClearAllPresence: "Убрать активное присутствие у всех ({count} сотр.) с временем ухода {hm}? Отработанные часы сохранятся, а уже отмеченные уходы не изменятся.",
      toastAllPresenceCleared: "Присутствие снято у {count} сотр.",
      toastNoneActive: "Сейчас нет активных сотрудников",
      btnClearOnePresence: "Убрать присутствие",
      btnRestoreOnePresence: "Вернуть в офис",
      promptClearOneTime: "Время ухода для {name} (ЧЧ:ММ):",
      toastOnePresenceCleared: "Присутствие снято: {name} ({hm})",
      toastOnePresenceRestored: "Присутствие восстановлено: {name}",
      todayInOffice: "🟢 В офисе",
      todayRemote: "🔵 Удалёнка",
      todayOutNow: "🚪 Вышел",
      todayDepartedFmt: "🏁 Ушёл {hm}",
      todayDepartedAutoFmt: "🏁 Ушёл {hm} (авто)",
      todayDepartedAdminFmt: "🏁 Ушёл {hm} (админ)",
      chipDepNow: "Сейчас",

      autoClearModalTitle: "Автоматическое снятие присутствия",
      autoClearModalSub: "Ежедневно очищает список присутствующих для тех, кто забыл отметить уход.",
      lblAutoClearToggle: "Автоматически убирать присутствие каждый день",
      lblAutoClearTime: "Время ежедневного авто-сброса",
      lblAutoClearScope: "Кому применять авто-сброс",
      btnAcScopeAll: "Все сотрудники",
      btnAcScopeSelected: "Определённые сотрудники",
      lblAcEmpCount: "Выбрано: {n}",
      btnAcEmpAll: "Выбрать всех",
      btnAcEmpNone: "Снять всех",
      errAcSelectEmployee: "Выберите хотя бы одного сотрудника",
      lblAutoClearHint: "Рекомендуется ставить время позже 18:00 (например, 22:00 или 23:00), чтобы сотрудники, работающие после 18:00, могли спокойно сами отметить свой точный уход. У остальных в выбранное время присутствие снимется автоматически.",
      toastAutoClearSaved: "Авто-сброс обновлён!",

      btnReportConfig: "⚙️ Настроить отчёт",
      tabComms: "📣 Связь и Пинги",
      btnQuickPing: "🔔 Пинг",
      rcModalTitle: "⚙️ Настройка HR-отчёта",
      rcModalSub: "Параметры применяются к выгрузкам Excel (.xlsx) и HTML (.html).",
      lblRcCompany: "Компания",
      lblRcDept: "Отдел / Филиал",
      lblRcHrSigner: "Составил (HR)",
      lblRcDirSigner: "Утвердил (Директор)",
      lblRcTheme: "Цветовая тема",
      lblRcHourFmt: "Формат часов",
      lblRcLateAfter: "Опоздание после",
      lblRcOrient: "Ориентация печати A4",
      lblRcHideWknd: "Скрыть выходные",
      lblRcSections: "Разделы расширенного Excel",
      lblRcSecDaily: "Detaliat pe Zile",
      lblRcSecEvents: "Jurnal evenimente / sosiri",
      lblRcEmployees: "Сотрудники в отчёте (пусто = все)",
      btnRcReset: "↺ Сброс",
      btnRcAll: "Все",
      btnRcNone: "Сброс",
      toastRcSaved: "Настройки отчёта сохранены!",
      commsTitle: "📣 Рассылка и пинги сотрудникам через бота",
      commsKind: "Тип обращения",
      commsAudience: "Получатели",
      commsMessage: "Текст сообщения",
      commsPlaceholder: "Введите сообщение для сотрудников...",
      commsSendBtn: "📨 Отправить через бота",
      commsHistoryTitle: "История рассылок и ответов",
      commsActivityTitle: "🖥 Журнал активности устройств",
      commsActivityFilter: "Фильтр...",
      commsKindMessage: "💬 Сообщение",
      commsKindCheckin: "🔔 Пинг: приход",
      commsKindCheckout: "🌙 Пинг: уход",
      commsKindAck: "✅ Подтверждение",
      commsAudAll: "👥 Всем",
      commsAudNotIn: "⏳ Не отметились",
      commsAudOffice: "🏢 В офисе",
      commsAudRemote: "🏠 Удалённо",
      commsAudOut: "🚪 Вышли сейчас",
      commsAudSelected: "☑️ Выбрать вручную",
      commsTplCheckin: "Доброе утро! Пожалуйста, отметьте свой приход в офис или работу удалённо.",
      commsTplCheckout: "Рабочий день подходит к концу. Вы ещё работаете или уже ушли из офиса?",
      commsTplAck: "Пожалуйста, подтвердите, что ознакомились с информацией ниже.",
      commsTargetFmt: "Выбрано: {n}",
      commsUnlinkedTag: "нет Telegram",
      commsSentFmt: "Отправлено: {sent} / {total} (без TG: {skip})",
      commsEmptyHistory: "Рассылок пока не было.",
      commsEmptyActivity: "Событий пока нет.",
      commsErrEmptyMsg: "Введите текст сообщения",
      commsErrSelectEmp: "Выберите хотя бы одного сотрудника",
      commsDelivDetails: "Доставка и ответы ({n})",
      commsStatusSent: "Отправлено",
      commsStatusFailed: "Ошибка",
      commsStatusAcked: "Подтверждено",
      commsStatusReplied: "Ответ",

      unitH: "ч",
      statusLabels: {
        present: "Присутствует",
        remote: "Удалёнка",
        concediu: "Отпуск",
        medical: "Больничный",
        absent: "Отсутствие",
        day_off: "Выходной",
        no_data: "Нет данных",
      },
      statusCodes: {
        present: "Я",
        remote: "У",
        concediu: "О",
        medical: "Б",
        absent: "Н",
        day_off: "В",
        no_data: "—",
      },
      weekdays: ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
      months: ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"],
      briefPrefix: "tabel_pontaj",
      detailedPrefix: "raport_pontaj_detaliat",
    },

    ro: {
      pageTitle: "TimeTrack Admin — Pontaj și Rapoarte",
      headerSub: "Prezumția prezenței · editare manuală pontaj și export Excel / HTML (RO)",
      authTitle: "Autentificare administrator necesară",
      authDesc: "Deschideți această pagină din linkul personal primit prin comanda /admin în botul @CroweTime_bot sau introduceți parola panoului.",
      authPlaceholder: "Parolă administrator...",
      authBtn: "Autentificare",
      authRequired: "Autentificare administrator necesară",
      serverErr: "Eroare de server",

      modeDay: "1 zi",
      modeRange: "Interval de date",
      modeMonth: "Toată luna",
      modeYear: "Tot anul",
      btnRefresh: "Actualizează",
      searchPlaceholder: "Caută angajat după nume...",
      exportBrief: "Tabel pontaj scurt (.xlsx)",
      exportDetailed: "Raport detaliat (.xlsx)",
      exportBriefHtml: "Tabel pontaj scurt (.html)",
      exportDetailedHtml: "Raport detaliat (.html)",
      previewHtml: "Deschide HTML",
      roBadgeHint: "Toate rapoartele sunt generate în limba română (RO)",

      kpiEmp: "Angajați",
      kpiPresent: "Prezent (azi)",
      kpiRemote: "La distanță (azi)",
      kpiLeave: "Concediu / Medical",
      kpiDed: "Deduceri pers. (perioadă)",
      kpiEdits: "Editări manuale",

      tabMatrix: "Tabel pontaj (Editare)",
      tabLogs: "Jurnal ieșiri și cereri",
      tabUsers: "Angajați",

      tableHint: "Apăsați pe orice celulă pentru a modifica statusul sau orele angajatului înainte de exportul raportului.",
      pillEdited: "✎ — Editare admin",
      colEmployee: "Angajat",
      colTotalH: "Total h",
      noEmployees: "Nu au fost găsiți angajați.",

      exitsLogTitle: "Ieșiri din oficiu",
      leavesLogTitle: "Cereri (Concediu / Medical / La distanță)",
      usersTitle: "Angajați înregistrați",
      thDate: "Dată",
      thEmp: "Angajat",
      thType: "Tip",
      thTime: "Interval",
      thDed: "Deducere",
      thComment: "Comentariu",
      thPeriod: "Perioadă",
      thName: "Nume și Prenume",
      thTg: "Telegram ID",
      thRole: "Rol",
      thLang: "Limbă",
      thActions: "Acțiuni",

      emptyExits: "Nu există ieșiri din oficiu în această perioadă.",
      emptyLeaves: "Nu există cereri în această perioadă.",
      exitBusiness: "În interes de serviciu (0 h)",
      exitPersonal: "Motive personale",
      exitOutTag: " (plecat)",
      roleAdmin: "Administrator",
      roleEmployee: "Angajat",
      btnRename: "Editează nume",
      btnDelete: "Șterge",
      promptRename: "Introduceți noul Nume și Prenume:",
      confirmDeleteUser: "Ștergeți angajatul {name} și toate înregistrările sale?",

      modalDateSub: "Data: {dmy} ({iso})",
      lblModalStatus: "Status zi",
      lblModalDeducted: "Deduceri personale (minute)",
      lblModalWorkedOverride: "Ore exacte manual (opț.)",
      phWorkedOverride: "Auto ({h} − deducere)",
      modalNetPreview: "Total calculat: {net} h",
      lblModalNote: "Comentariu administrator",
      phModalNote: "Motivul editării sau notă...",
      lblModalArrival: "Ora sosirii la oficiu",
      lblModalDeparture: "Ora plecării (opț.)",
      arrChoiceNone: "Nemarcat",
      arrChoiceExact: "Oră exactă",
      arrChoiceRange: "Interval sosire",
      invalidArrivalRange: "Sfârșitul intervalului trebuie să fie după început",
      lblModalSessions: "Intervale de prezență în oficiu",
      sessionOngoing: "în oficiu",
      lblModalExits: "Ieșiri înregistrate în această zi",
      btnModalReset: "Resetează la auto",
      btnModalCancel: "Anulează",
      btnModalSave: "Salvează",

      toastSaved: "Modificările au fost salvate!",
      toastReset: "Resetat la calcul automat",
      toastExitDeleted: "Ieșirea a fost ștearsă",
      toastLeaveDeleted: "Cererea a fost ștearsă",
      toastRenamed: "Numele a fost actualizat",
      toastUserDeleted: "Angajatul a fost șters",
      toastUserCreated: "Angajatul a fost adăugat în bază!",
      toastStartDateUpdated: "Data de început a fost actualizată!",
      toastExcelReady: "Fișierul Excel (RO) a fost descărcat!",
      toastHtmlReady: "Raportul HTML (RO) a fost descărcat!",
      toastExcelErr: "Nu s-a putut genera raportul",

      btnAddEmployee: "+ Adaugă angajat",
      thTgStatus: "Telegram / Status",
      thRegDate: "În evidență din",
      unlinkedBadge: "⏳ Așteaptă conectare",
      promptStartDate: "Data de început a evidenței (AAAA-LL-ZZ):",
      addUserModalTitle: "Adaugă angajat",
      addUserModalSub: "Profilul va fi creat în baza de date înainte ca angajatul să intre în Telegram.",
      lblNewUserName: "Nume și Prenume",
      phNewUserName: "Ion Popescu",
      lblNewUserDate: "Data de început a evidenței",
      lblNewUserLang: "Limbă",
      lblAddUserHint: "Raportul pentru acest angajat va începe exact din data selectată. Când angajatul se înregistrează în bot cu același nume sau prenume, sistemul îl va întreba dacă acesta este profilul lui.",
      btnSaveAddUser: "Adaugă",
      errInvalidFullName: "Introduceți Numele și Prenumele (minim două cuvinte)",

      thToday: "Astăzi",
      presenceSummaryFmt: "🟢 Activi acum: {active} · 🏁 Plecați: {departed}",
      autoClearBadgeOn: "⏰ Auto-eliminare: {time} ({scope})",
      autoClearBadgeOff: "⏰ Auto-eliminare: oprit ({time})",
      autoClearScopeAllTag: "Toți",
      autoClearScopeSelTag: "{n} ang.",
      btnAutoClearSettings: "⏰ Setări auto-eliminare",
      btnClearAllPresence: "🧹 Elimină prezența tuturor",
      confirmClearAllPresence: "Eliminați prezența activă pentru toți ({count} angajați) cu ora plecării {hm}? Orele lucrate rămân păstrate.",
      toastAllPresenceCleared: "Prezența eliminată pentru {count} angajați",
      toastNoneActive: "Nu există angajați activi acum",
      btnClearOnePresence: "Elimină prezența",
      btnRestoreOnePresence: "Restabilește",
      promptClearOneTime: "Ora plecării pentru {name} (HH:MM):",
      toastOnePresenceCleared: "Prezență eliminată: {name} ({hm})",
      toastOnePresenceRestored: "Prezență restabilită: {name}",
      todayInOffice: "🟢 În oficiu",
      todayRemote: "🔵 La distanță",
      todayOutNow: "🚪 Ieșit",
      todayDepartedFmt: "🏁 Plecat {hm}",
      todayDepartedAutoFmt: "🏁 Plecat {hm} (auto)",
      todayDepartedAdminFmt: "🏁 Plecat {hm} (admin)",
      chipDepNow: "Acum",

      autoClearModalTitle: "Eliminare automată zilnică",
      autoClearModalSub: "Curăță zilnic lista de prezență pentru cei care au uitat să marcheze plecarea.",
      lblAutoClearToggle: "Elimină automat prezența în fiecare zi",
      lblAutoClearTime: "Ora zilnică de auto-eliminare",
      lblAutoClearScope: "Pentru cine se aplică",
      btnAcScopeAll: "Toți angajații",
      btnAcScopeSelected: "Anumiți angajați",
      lblAcEmpCount: "Selectați: {n}",
      btnAcEmpAll: "Selectează toți",
      btnAcEmpNone: "Deselectează",
      errAcSelectEmployee: "Selectați cel puțin un angajat",
      lblAutoClearHint: "Recomandăm o oră după 18:00 (ex. 22:00 sau 23:00), astfel încât angajații care lucrează după 18:00 să poată marca singuri ora exactă a plecării.",
      toastAutoClearSaved: "Auto-eliminarea a fost actualizată!",

      btnReportConfig: "⚙️ Configurare raport",
      tabComms: "📣 Mesaje și Ping-uri",
      btnQuickPing: "🔔 Ping",
      rcModalTitle: "⚙️ Configurare raport HR",
      rcModalSub: "Parametrii se aplică exporturilor Excel (.xlsx) și HTML (.html).",
      lblRcCompany: "Companie",
      lblRcDept: "Departament / Filială",
      lblRcHrSigner: "Întocmit (HR)",
      lblRcDirSigner: "Aprobat (Director)",
      lblRcTheme: "Temă cromatică",
      lblRcHourFmt: "Format ore",
      lblRcLateAfter: "Întârziere după",
      lblRcOrient: "Orientare tipărire A4",
      lblRcHideWknd: "Ascunde weekend",
      lblRcSections: "Secțiuni Excel detaliat",
      lblRcSecDaily: "Detaliat pe Zile",
      lblRcSecEvents: "Jurnal evenimente / sosiri",
      lblRcEmployees: "Angajați incluși (gol = toți)",
      btnRcReset: "↺ Resetare",
      btnRcAll: "Toți",
      btnRcNone: "Golire",
      toastRcSaved: "Setările raportului au fost salvate!",
      commsTitle: "📣 Mesaje și ping-uri către angajați prin bot",
      commsKind: "Tip mesaj",
      commsAudience: "Destinatari",
      commsMessage: "Textul mesajului",
      commsPlaceholder: "Introduceți mesajul pentru angajați...",
      commsSendBtn: "📨 Trimite prin bot",
      commsHistoryTitle: "Istoric mesaje și răspunsuri",
      commsActivityTitle: "🖥 Jurnal activitate dispozitive",
      commsActivityFilter: "Filtru...",
      commsKindMessage: "💬 Mesaj",
      commsKindCheckin: "🔔 Ping: sosire",
      commsKindCheckout: "🌙 Ping: plecare",
      commsKindAck: "✅ Confirmare",
      commsAudAll: "👥 Toți",
      commsAudNotIn: "⏳ Nemarcați",
      commsAudOffice: "🏢 În oficiu",
      commsAudRemote: "🏠 La distanță",
      commsAudOut: "🚪 Ieșiți acum",
      commsAudSelected: "☑️ Selectează manual",
      commsTplCheckin: "Bună dimineața! Vă rugăm să marcați sosirea la oficiu sau munca la distanță.",
      commsTplCheckout: "Ziua de lucru se apropie de final. Mai lucrați sau ați plecat deja?",
      commsTplAck: "Vă rugăm să confirmați că ați luat cunoștință de informația de mai jos.",
      commsTargetFmt: "Selectați: {n}",
      commsUnlinkedTag: "fără Telegram",
      commsSentFmt: "Trimis: {sent} / {total} (fără TG: {skip})",
      commsEmptyHistory: "Nu există mesaje trimise încă.",
      commsEmptyActivity: "Nu există evenimente încă.",
      commsErrEmptyMsg: "Introduceți textul mesajului",
      commsErrSelectEmp: "Selectați cel puțin un angajat",
      commsDelivDetails: "Livrare și răspunsuri ({n})",
      commsStatusSent: "Trimis",
      commsStatusFailed: "Eroare",
      commsStatusAcked: "Confirmat",
      commsStatusReplied: "Răspuns",

      unitH: "h",
      statusLabels: {
        present: "Prezent",
        remote: "La distanță",
        concediu: "Concediu",
        medical: "Medical",
        absent: "Absent",
        day_off: "Liber",
        no_data: "Fără date",
      },
      statusCodes: {
        present: "P",
        remote: "D",
        concediu: "C",
        medical: "M",
        absent: "A",
        day_off: "L",
        no_data: "—",
      },
      weekdays: ["Lu", "Ma", "Mi", "Jo", "Vi", "Sâ", "Du"],
      months: ["Ianuarie", "Februarie", "Martie", "Aprilie", "Mai", "Iunie", "Iulie", "August", "Septembrie", "Octombrie", "Noiembrie", "Decembrie"],
      briefPrefix: "tabel_pontaj",
      detailedPrefix: "raport_pontaj_detaliat",
    },

    en: {
      pageTitle: "TimeTrack Admin — Timesheets & Reports",
      headerSub: "Presumption of presence · manual timesheet edits & Excel / HTML (RO) exports",
      authTitle: "Administrator Authorization Required",
      authDesc: "Open this page via your personal /admin link from @CroweTime_bot, or sign in with the admin password.",
      authPlaceholder: "Admin password...",
      authBtn: "Sign In",
      authRequired: "Administrator authorization required",
      serverErr: "Server error",

      modeDay: "1 Day",
      modeRange: "Date Range",
      modeMonth: "Full Month",
      modeYear: "Full Year",
      btnRefresh: "Refresh",
      searchPlaceholder: "Search employee by name...",
      exportBrief: "Brief Timesheet (.xlsx)",
      exportDetailed: "Detailed Report (.xlsx)",
      exportBriefHtml: "Brief Timesheet (.html)",
      exportDetailedHtml: "Detailed Report (.html)",
      previewHtml: "Open HTML",
      roBadgeHint: "All exported reports are generated in Romanian (RO)",

      kpiEmp: "Employees",
      kpiPresent: "Present (today)",
      kpiRemote: "Remote (today)",
      kpiLeave: "Vacation / Sick",
      kpiDed: "Personal Ded. (period)",
      kpiEdits: "Manual Edits",

      tabMatrix: "Timesheet (Edit)",
      tabLogs: "Exits & Requests Log",
      tabUsers: "Employees",

      tableHint: "Click any cell to adjust an employee's status or hours manually before exporting reports.",
      pillEdited: "✎ — Admin edit",
      colEmployee: "Employee",
      colTotalH: "Total h",
      noEmployees: "No employees found.",

      exitsLogTitle: "Office Exits",
      leavesLogTitle: "Requests (Vacation / Sick Leave / Remote)",
      usersTitle: "Registered Employees",
      thDate: "Date",
      thEmp: "Employee",
      thType: "Type",
      thTime: "Time",
      thDed: "Deducted",
      thComment: "Comment",
      thPeriod: "Period",
      thName: "Full Name",
      thTg: "Telegram ID",
      thRole: "Role",
      thLang: "Language",
      thActions: "Actions",

      emptyExits: "No office exits in this period.",
      emptyLeaves: "No leave requests in this period.",
      exitBusiness: "Work Business (0 h)",
      exitPersonal: "Personal Reasons",
      exitOutTag: " (out now)",
      roleAdmin: "Administrator",
      roleEmployee: "Employee",
      btnRename: "Rename",
      btnDelete: "Delete",
      promptRename: "Enter new Full Name:",
      confirmDeleteUser: "Delete employee {name} and all their records?",

      modalDateSub: "Date: {dmy} ({iso})",
      lblModalStatus: "Day Status",
      lblModalDeducted: "Personal Deductions (minutes)",
      lblModalWorkedOverride: "Exact Manual Hours (opt.)",
      phWorkedOverride: "Auto ({h} − ded.)",
      modalNetPreview: "Credited total: {net} h",
      lblModalNote: "Admin Note",
      phModalNote: "Reason for override or note...",
      lblModalArrival: "Workplace Arrival Time",
      lblModalDeparture: "Departure Time (opt.)",
      arrChoiceNone: "Not marked",
      arrChoiceExact: "Exact Time",
      arrChoiceRange: "Arrival Window",
      invalidArrivalRange: "Window end must be after start",
      lblModalSessions: "Office presence intervals",
      sessionOngoing: "in office",
      lblModalExits: "Exits logged on this day",
      btnModalReset: "Reset to Auto",
      btnModalCancel: "Cancel",
      btnModalSave: "Save",

      toastSaved: "Changes saved!",
      toastReset: "Reset to automatic calculation",
      toastExitDeleted: "Exit record deleted",
      toastLeaveDeleted: "Request deleted",
      toastRenamed: "Full name updated",
      toastUserDeleted: "Employee deleted",
      toastUserCreated: "Employee added to database!",
      toastStartDateUpdated: "Tracking start date updated!",
      toastExcelReady: "Excel file (RO) downloaded!",
      toastHtmlReady: "HTML report (RO) downloaded!",
      toastExcelErr: "Failed to generate report",

      btnAddEmployee: "+ Add Employee",
      thTgStatus: "Telegram / Status",
      thRegDate: "Tracked Since",
      unlinkedBadge: "⏳ Awaiting login",
      promptStartDate: "Tracking start date (YYYY-MM-DD):",
      addUserModalTitle: "Add Employee",
      addUserModalSub: "Profile will be pre-created before the employee opens Telegram.",
      lblNewUserName: "Full Name",
      phNewUserName: "John Smith",
      lblNewUserDate: "Tracking Start Date",
      lblNewUserLang: "Language",
      lblAddUserHint: "Reports for this employee will start from the chosen date. When they register in the bot using the same first or last name, the bot will ask if this profile is theirs.",
      btnSaveAddUser: "Add Employee",
      errInvalidFullName: "Enter First and Last Name (at least two words)",

      thToday: "Today",
      presenceSummaryFmt: "🟢 Active now: {active} · 🏁 Departed: {departed}",
      autoClearBadgeOn: "⏰ Auto-clear: {time} ({scope})",
      autoClearBadgeOff: "⏰ Auto-clear: OFF ({time})",
      autoClearScopeAllTag: "All",
      autoClearScopeSelTag: "{n} emp.",
      btnAutoClearSettings: "⏰ Auto-Clear Settings",
      btnClearAllPresence: "🧹 Clear All Presence",
      confirmClearAllPresence: "Clear active presence for all ({count} employee(s)) with departure at {hm}? Worked hours are preserved and already-recorded departures stay intact.",
      toastAllPresenceCleared: "Presence cleared for {count} employee(s)",
      toastNoneActive: "No employees are currently active",
      btnClearOnePresence: "Clear Presence",
      btnRestoreOnePresence: "Restore",
      promptClearOneTime: "Departure time for {name} (HH:MM):",
      toastOnePresenceCleared: "Presence cleared: {name} ({hm})",
      toastOnePresenceRestored: "Presence restored: {name}",
      todayInOffice: "🟢 In Office",
      todayRemote: "🔵 Remote",
      todayOutNow: "🚪 Stepped Out",
      todayDepartedFmt: "🏁 Left {hm}",
      todayDepartedAutoFmt: "🏁 Left {hm} (auto)",
      todayDepartedAdminFmt: "🏁 Left {hm} (admin)",
      chipDepNow: "Now",

      autoClearModalTitle: "Automated Daily Presence Clear",
      autoClearModalSub: "Automatically clears active presence every day for employees who forgot to check out.",
      lblAutoClearToggle: "Automatically clear presence every day",
      lblAutoClearTime: "Daily auto-clear time",
      lblAutoClearScope: "Applies to",
      btnAcScopeAll: "All Employees",
      btnAcScopeSelected: "Specific Employees",
      lblAcEmpCount: "Selected: {n}",
      btnAcEmpAll: "Select all",
      btnAcEmpNone: "Clear all",
      errAcSelectEmployee: "Select at least one employee",
      lblAutoClearHint: "We recommend setting a time after 18:00 (e.g. 22:00 or 23:00) so employees working overtime after 18:00 can record their own exact departure time.",
      toastAutoClearSaved: "Auto-clear schedule saved!",

      btnReportConfig: "⚙️ Customize report",
      tabComms: "📣 Messages & Pings",
      btnQuickPing: "🔔 Ping",
      rcModalTitle: "⚙️ HR Report Settings",
      rcModalSub: "Applied to both Excel (.xlsx) and HTML (.html) exports.",
      lblRcCompany: "Company",
      lblRcDept: "Department / Branch",
      lblRcHrSigner: "Prepared by (HR)",
      lblRcDirSigner: "Approved by (Director)",
      lblRcTheme: "Color theme",
      lblRcHourFmt: "Hour format",
      lblRcLateAfter: "Late after",
      lblRcOrient: "A4 print orientation",
      lblRcHideWknd: "Hide weekends",
      lblRcSections: "Detailed Excel sheets",
      lblRcSecDaily: "Detaliat pe Zile",
      lblRcSecEvents: "Jurnal evenimente / sosiri",
      lblRcEmployees: "Employees included (empty = all)",
      btnRcReset: "↺ Reset",
      btnRcAll: "All",
      btnRcNone: "Clear",
      toastRcSaved: "Report settings saved!",
      commsTitle: "📣 Broadcasts & pings via bot",
      commsKind: "Message type",
      commsAudience: "Recipients",
      commsMessage: "Message text",
      commsPlaceholder: "Enter message for employees...",
      commsSendBtn: "📨 Send via bot",
      commsHistoryTitle: "Broadcast & reply history",
      commsActivityTitle: "🖥 Device activity log",
      commsActivityFilter: "Filter...",
      commsKindMessage: "💬 Message",
      commsKindCheckin: "🔔 Ping: check-in",
      commsKindCheckout: "🌙 Ping: check-out",
      commsKindAck: "✅ Acknowledge",
      commsAudAll: "👥 All",
      commsAudNotIn: "⏳ Not checked in",
      commsAudOffice: "🏢 In office",
      commsAudRemote: "🏠 Remote",
      commsAudOut: "🚪 Out now",
      commsAudSelected: "☑️ Select manually",
      commsTplCheckin: "Good morning! Please mark your office check-in or remote work.",
      commsTplCheckout: "The workday is wrapping up. Are you still working or have you left?",
      commsTplAck: "Please confirm that you have read the notice below.",
      commsTargetFmt: "Selected: {n}",
      commsUnlinkedTag: "no Telegram",
      commsSentFmt: "Sent: {sent} / {total} (no TG: {skip})",
      commsEmptyHistory: "No broadcasts sent yet.",
      commsEmptyActivity: "No activity recorded yet.",
      commsErrEmptyMsg: "Enter message text",
      commsErrSelectEmp: "Select at least one employee",
      commsDelivDetails: "Deliveries & replies ({n})",
      commsStatusSent: "Sent",
      commsStatusFailed: "Failed",
      commsStatusAcked: "Acknowledged",
      commsStatusReplied: "Replied",

      unitH: "h",
      statusLabels: {
        present: "Present",
        remote: "Remote",
        concediu: "Vacation",
        medical: "Sick Leave",
        absent: "Absent",
        day_off: "Day Off",
        no_data: "No data",
      },
      statusCodes: {
        present: "P",
        remote: "R",
        concediu: "V",
        medical: "S",
        absent: "A",
        day_off: "L",
        no_data: "—",
      },
      weekdays: ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"],
      months: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
      briefPrefix: "tabel_pontaj",
      detailedPrefix: "raport_pontaj_detaliat",
    },
  };

  const REPORT_CFG_KEY = "crowe_admin_report_cfg_v1";
  const DEFAULT_REPORT_CFG = {
    company: "",
    department: "",
    hr_signer: "",
    director_signer: "",
    theme: "slate",
    hour_fmt: "dec",
    late_after: "09:10",
    orientation: "landscape",
    hide_weekends: false,
    sec_daily: true,
    sec_events: true,
    emp_ids: [],
  };
  function loadReportCfg() {
    try {
      const raw = localStorage.getItem(REPORT_CFG_KEY);
      if (!raw) return { ...DEFAULT_REPORT_CFG, emp_ids: [] };
      const parsed = JSON.parse(raw);
      return { ...DEFAULT_REPORT_CFG, ...parsed, emp_ids: Array.isArray(parsed.emp_ids) ? parsed.emp_ids : [] };
    } catch (_) {
      return { ...DEFAULT_REPORT_CFG, emp_ids: [] };
    }
  }
  function saveReportCfg() {
    try { localStorage.setItem(REPORT_CFG_KEY, JSON.stringify(state.reportCfg)); } catch (_) {}
  }

  function getClientDeviceHeader() {
    const w = window.innerWidth || screen.width || 0;
    const h = window.innerHeight || screen.height || 0;
    const tgPart = tg && tg.platform ? `TG ${tg.platform}` : "WebAdmin";
    return `${tgPart} | ${w}x${h}`;
  }

  const state = {
    token: "",
    password: "",
    initData: tg && typeof tg.initData === "string" ? tg.initData : "",
    lang: "ru",
    theme: "light",
    periodMode: "month",
    exportFileType: "xlsx",
    activeMatrixMonth: "",
    startDate: "",
    endDate: "",
    search: "",
    data: null,
    editing: null,
    autoClearScope: "all",
    autoClearUserIds: [],
    reportCfg: loadReportCfg(),
    commsKind: "message",
    commsAudience: "all",
    commsSelectedIds: [],
    activityLogs: [],
  };

  function dict() {
    return ADMIN_I18N[state.lang] || ADMIN_I18N.ru;
  }

  function tr(key, vars = {}) {
    const d = dict();
    let s = d[key];
    if (typeof s !== "string") s = ADMIN_I18N.ru[key] || key;
    for (const [k, v] of Object.entries(vars)) {
      s = s.replace(new RegExp(`\\{${k}\\}`, "g"), String(v));
    }
    return s;
  }

  function stLabel(status) {
    return dict().statusLabels[status] || status;
  }

  function stCode(status) {
    return dict().statusCodes[status] || status.slice(0, 1).toUpperCase();
  }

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

  function applyStaticTranslations() {
    const set = (id, key, vars) => { const el = $(id); if (el) el.textContent = tr(key, vars); };
    const stdH = state.data?.period?.standard_work_hours || 9;

    document.documentElement.lang = state.lang;
    document.title = tr("pageTitle");

    document.querySelectorAll("#adminLangSwitch .lang-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.lang === state.lang);
    });

    set("lblHeaderSub", "headerSub");
    set("authTitle", "authTitle");
    set("authDesc", "authDesc");
    if ($("adminPasswordInput")) $("adminPasswordInput").placeholder = tr("authPlaceholder");
    set("btnPasswordLogin", "authBtn");

    set("btnModeDay", "modeDay");
    set("btnModeRange", "modeRange");
    set("btnModeMonth", "modeMonth");
    set("btnModeYear", "modeYear");
    set("btnApplyPeriod", "btnRefresh");
    if ($("inpSearchEmployee")) $("inpSearchEmployee").placeholder = tr("searchPlaceholder");
    if ($("lblExportRoBadge")) $("lblExportRoBadge").title = tr("roBadgeHint");
    set("lblPreviewHtml", "previewHtml");
    set("btnReportConfig", "btnReportConfig");
    syncExportFormatUI();

    set("kpiLblEmp", "kpiEmp");
    set("kpiLblPresent", "kpiPresent");
    set("kpiLblRemote", "kpiRemote");
    set("kpiLblLeave", "kpiLeave");
    set("kpiLblDed", "kpiDed");
    set("kpiLblEdits", "kpiEdits");

    set("tabBtnMatrix", "tabMatrix");
    set("tabBtnLogs", "tabLogs");
    set("tabBtnUsers", "tabUsers");
    set("tabBtnComms", "tabComms");

    set("lblTableHint", "tableHint");
    $("pillPresent").textContent = `${stCode("present")} — ${stLabel("present")}`;
    $("pillRemote").textContent = `${stCode("remote")} — ${stLabel("remote")}`;
    $("pillConcediu").textContent = `${stCode("concediu")} — ${stLabel("concediu")}`;
    $("pillMedical").textContent = `${stCode("medical")} — ${stLabel("medical")}`;
    set("pillEdited", "pillEdited");

    set("lblExitsLogTitle", "exitsLogTitle");
    set("lblLeavesLogTitle", "leavesLogTitle");
    set("lblUsersTitle", "usersTitle");
    set("thExitDate", "thDate");
    set("thExitEmp", "thEmp");
    set("thExitType", "thType");
    set("thExitTime", "thTime");
    set("thExitDed", "thDed");
    set("thExitComment", "thComment");
    set("thLeavePeriod", "thPeriod");
    set("thLeaveEmp", "thEmp");
    set("thLeaveType", "thType");
    set("thLeaveComment", "thComment");
    set("thUserName", "thName");
    set("thUserToday", "thToday");
    set("thUserTg", "thTgStatus");
    set("thUserRegDate", "thRegDate");
    set("thUserRole", "thRole");
    set("thUserLang", "thLang");
    set("thUserActions", "thActions");
    set("btnAddEmployee", "btnAddEmployee");
    set("btnAutoClearSettings", "btnAutoClearSettings");
    set("btnClearAllPresence", "btnClearAllPresence");
    set("chipDepNow", "chipDepNow");

    set("addUserModalTitle", "addUserModalTitle");
    set("addUserModalSub", "addUserModalSub");
    set("lblNewUserName", "lblNewUserName");
    if ($("inpNewUserName")) $("inpNewUserName").placeholder = tr("phNewUserName");
    set("lblNewUserDate", "lblNewUserDate");
    set("lblNewUserLang", "lblNewUserLang");
    set("lblAddUserHint", "lblAddUserHint");
    set("btnCancelAddUser", "btnModalCancel");
    set("btnSaveAddUser", "btnSaveAddUser");

    set("autoClearModalTitle", "autoClearModalTitle");
    set("autoClearModalSub", "autoClearModalSub");
    set("lblAutoClearToggle", "lblAutoClearToggle");
    set("lblAutoClearTime", "lblAutoClearTime");
    set("lblAutoClearScope", "lblAutoClearScope");
    set("btnAcScopeAll", "btnAcScopeAll");
    set("btnAcScopeSelected", "btnAcScopeSelected");
    set("btnAcEmpAll", "btnAcEmpAll");
    set("btnAcEmpNone", "btnAcEmpNone");
    set("lblAutoClearHint", "lblAutoClearHint");
    set("btnCancelAutoClear", "btnModalCancel");
    set("btnSaveAutoClear", "btnModalSave");

    set("rcModalTitle", "rcModalTitle");
    set("rcModalSub", "rcModalSub");
    set("lblRcCompany", "lblRcCompany");
    set("lblRcDept", "lblRcDept");
    set("lblRcHrSigner", "lblRcHrSigner");
    set("lblRcDirSigner", "lblRcDirSigner");
    set("lblRcTheme", "lblRcTheme");
    set("lblRcHourFmt", "lblRcHourFmt");
    set("lblRcLateAfter", "lblRcLateAfter");
    set("lblRcOrient", "lblRcOrient");
    set("lblRcHideWknd", "lblRcHideWknd");
    set("lblRcSections", "lblRcSections");
    set("lblRcSecDaily", "lblRcSecDaily");
    set("lblRcSecEvents", "lblRcSecEvents");
    set("lblRcEmployees", "lblRcEmployees");
    set("btnRcReset", "btnRcReset");
    set("btnRcEmpAll", "btnRcAll");
    set("btnRcEmpNone", "btnRcNone");
    set("btnRcSave", "btnModalSave");

    set("lblCommsTitle", "commsTitle");
    set("lblCommsKind", "commsKind");
    set("lblCommsAudience", "commsAudience");
    set("lblCommsMessage", "commsMessage");
    if ($("commsMessageInput")) $("commsMessageInput").placeholder = tr("commsPlaceholder");
    set("btnCommsSend", "commsSendBtn");
    set("lblCommsHistoryTitle", "commsHistoryTitle");
    set("lblActivityTitle", "commsActivityTitle");
    if ($("activitySearchInput")) $("activitySearchInput").placeholder = tr("commsActivityFilter");
    set("btnKindMessage", "commsKindMessage");
    set("btnKindCheckin", "commsKindCheckin");
    set("btnKindCheckout", "commsKindCheckout");
    set("btnKindAck", "commsKindAck");
    set("btnAudAll", "commsAudAll");
    set("btnAudNotIn", "commsAudNotIn");
    set("btnAudOffice", "commsAudOffice");
    set("btnAudRemote", "commsAudRemote");
    set("btnAudOut", "commsAudOut");
    set("btnAudSelected", "commsAudSelected");
    set("btnCommsPickAll", "btnRcAll");
    set("btnCommsPickNone", "btnRcNone");
    if ($("commsEmpSearch")) $("commsEmpSearch").placeholder = tr("searchPlaceholder");

    set("lblModalStatus", "lblModalStatus");
    $("stChoicePresent").textContent = stLabel("present");
    $("stChoiceRemote").textContent = stLabel("remote");
    $("stChoiceConcediu").textContent = stLabel("concediu");
    $("stChoiceMedical").textContent = stLabel("medical");
    $("stChoiceAbsent").textContent = stLabel("absent");
    $("stChoiceDayOff").textContent = stLabel("day_off");

    set("lblModalDeducted", "lblModalDeducted");
    set("lblModalWorkedOverride", "lblModalWorkedOverride");
    if ($("modalWorkedOverride")) $("modalWorkedOverride").placeholder = tr("phWorkedOverride", { h: stdH });
    set("lblModalArrival", "lblModalArrival");
    set("lblModalDeparture", "lblModalDeparture");
    set("arrChoiceNone", "arrChoiceNone");
    set("arrChoiceExact", "arrChoiceExact");
    set("arrChoiceRange", "arrChoiceRange");
    set("lblModalNote", "lblModalNote");
    if ($("modalNote")) $("modalNote").placeholder = tr("phModalNote");
    set("lblModalSessions", "lblModalSessions");
    set("lblModalExits", "lblModalExits");
    set("btnModalReset", "btnModalReset");
    set("btnModalCancel", "btnModalCancel");
    set("btnModalSave", "btnModalSave");
  }

  function syncExportFormatUI() {
    const isHtml = state.exportFileType === "html";
    document.querySelectorAll("#exportFileTypeGroup .fmt-pill").forEach((b) => {
      b.classList.toggle("active", b.dataset.ftype === state.exportFileType);
    });
    if ($("lblExportBrief")) $("lblExportBrief").textContent = tr(isHtml ? "exportBriefHtml" : "exportBrief");
    if ($("lblExportDetailed")) $("lblExportDetailed").textContent = tr(isHtml ? "exportDetailedHtml" : "exportDetailed");
    $("btnPreviewHtml")?.classList.toggle("hidden", !isHtml);
  }

  function authHeaders() {
    const h = {
      "Content-Type": "application/json",
      "X-Client-Device": getClientDeviceHeader(),
    };
    if (state.token) {
      h["Authorization"] = `Bearer ${state.token}`;
      h["X-Admin-Token"] = state.token;
    }
    if (state.initData) h["X-Telegram-Init-Data"] = state.initData;
    if (state.password) h["X-Admin-Password"] = state.password;
    return h;
  }

  let activeDialogResolve = null;

  function closeAdminDialog(result) {
    const backdrop = $("adminDialogBackdrop");
    if (backdrop) backdrop.classList.add("hidden");
    const resolver = activeDialogResolve;
    activeDialogResolve = null;
    if (resolver) resolver(result);
  }

  function openConfirmDialog({ title, message, confirmLabel, danger = false }) {
    return new Promise((resolve) => {
      if (activeDialogResolve) closeAdminDialog(false);
      activeDialogResolve = resolve;
      $("adminDialogTitle").textContent = title || tr("btnModalSave");
      $("adminDialogMessage").textContent = message || "";
      $("adminDialogInputWrap").classList.add("hidden");
      $("btnAdminDialogCancel").textContent = tr("btnModalCancel");
      const btnOk = $("btnAdminDialogConfirm");
      btnOk.textContent = confirmLabel || tr("btnModalSave");
      btnOk.className = danger ? "btn btn-danger-outline" : "btn btn-gold";
      $("adminDialogBackdrop").classList.remove("hidden");
      setTimeout(() => btnOk.focus(), 30);
    });
  }

  function openPromptDialog({ title, message, initialValue = "", inputType = "text", placeholder = "", confirmLabel }) {
    return new Promise((resolve) => {
      if (activeDialogResolve) closeAdminDialog(null);
      activeDialogResolve = resolve;
      $("adminDialogTitle").textContent = title || tr("btnModalSave");
      $("adminDialogMessage").textContent = message || "";
      const wrap = $("adminDialogInputWrap");
      const inp = $("adminDialogInput");
      inp.type = inputType;
      inp.value = initialValue;
      inp.placeholder = placeholder;
      inp.className = inputType === "date" || inputType === "time" ? "input mono" : "input";
      wrap.classList.remove("hidden");
      $("btnAdminDialogCancel").textContent = tr("btnModalCancel");
      const btnOk = $("btnAdminDialogConfirm");
      btnOk.textContent = confirmLabel || tr("btnModalSave");
      btnOk.className = "btn btn-gold";
      $("adminDialogBackdrop").classList.remove("hidden");
      setTimeout(() => { inp.focus(); if (inputType === "text") inp.select(); }, 30);
    });
  }

  async function adminFetch(url, options = {}) {
    const res = await fetch(url, {
      ...options,
      headers: { ...authHeaders(), ...(options.headers || {}) },
    });
    let payload = null;
    try { payload = await res.json(); } catch (_) {}
    if (res.status === 401 || res.status === 403) {
      showAuthGate(payload?.error || tr("authRequired"));
      throw new Error(payload?.error || "Unauthorized");
    }
    if (!res.ok || !payload || payload.ok === false) {
      throw new Error(payload?.error || tr("serverErr"));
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

    const yrSel = $("inpYear");
    if (yrSel) {
      yrSel.textContent = "";
      for (let yr = y - 2; yr <= y + 1; yr++) {
        const opt = document.createElement("option");
        opt.value = String(yr);
        opt.textContent = String(yr);
        if (yr === y) opt.selected = true;
        yrSel.appendChild(opt);
      }
    }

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
    } else if (state.periodMode === "year") {
      const yr = Number($("inpYear")?.value) || new Date().getFullYear();
      state.startDate = `${yr}-01-01`;
      state.endDate = `${yr}-12-31`;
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
    $("inpYear")?.classList.toggle("hidden", mode !== "year");
  }

  async function loadTimesheet() {
    computeSelectedPeriod();
    const url = `/api/admin/timesheet?start=${encodeURIComponent(state.startDate)}&end=${encodeURIComponent(state.endDate)}&lang=${encodeURIComponent(state.lang)}`;
    const data = await adminFetch(url);
    state.data = data;
    $("authGate").classList.add("hidden");
    $("dashboardMain").classList.remove("hidden");
    applyStaticTranslations();
    renderDashboard();
  }

  function renderPresenceBar() {
    const data = state.data;
    if (!data) return;
    const active = data.kpi?.active_now ?? ((data.kpi?.present_today || 0) + (data.kpi?.remote_today || 0));
    const departed = data.kpi?.departed_today || 0;
    if ($("presenceLiveSummary")) {
      $("presenceLiveSummary").textContent = tr("presenceSummaryFmt", { active, departed });
    }
    const ac = data.auto_clear || { enabled: true, time: "22:00", scope: "all", user_ids: [] };
    const badge = $("presenceAutoBadge");
    if (badge) {
      const scopeTxt =
        ac.scope === "selected"
          ? tr("autoClearScopeSelTag", { n: Array.isArray(ac.user_ids) ? ac.user_ids.length : 0 })
          : tr("autoClearScopeAllTag");
      badge.textContent = tr(ac.enabled ? "autoClearBadgeOn" : "autoClearBadgeOff", {
        time: ac.time || "22:00",
        scope: scopeTxt,
      });
      badge.classList.toggle("is-on", Boolean(ac.enabled));
      badge.classList.toggle("is-off", !ac.enabled);
    }
    if ($("btnClearAllPresence")) {
      $("btnClearAllPresence").disabled = active === 0;
    }
  }

  function renderDashboard() {
    const data = state.data;
    if (!data) return;
    const unitH = tr("unitH");

    $("kpiValEmp").textContent = String(data.kpi.employees);
    $("kpiValPresent").textContent = String(data.kpi.present_today);
    $("kpiValRemote").textContent = String(data.kpi.remote_today);
    $("kpiValLeave").textContent = `${data.kpi.concediu_today} / ${data.kpi.medical_today}`;
    $("kpiValDed").textContent = `${data.kpi.deducted_hours_period} ${unitH}`;
    $("kpiValEdits").textContent = String(data.kpi.manual_edits);

    renderPresenceBar();
    renderMatrix();
    renderLogs();
    renderUsers();
  }

  function renderMatrix() {
    const data = state.data;
    const wdNames = dict().weekdays;
    const mNames = dict().months || [];
    const unitH = tr("unitH");
    const head = $("matrixHead");
    const body = $("matrixBody");
    const pager = $("matrixMonthPager");
    head.textContent = "";
    body.textContent = "";

    // Group dates by YYYY-MM so Full Year (12 months) renders cleanly page-by-page!
    const monthGroups = [];
    const monthMap = new Map();
    for (const d of data.dates) {
      const ym = d.iso.slice(0, 7);
      if (!monthMap.has(ym)) {
        const list = [];
        monthMap.set(ym, list);
        monthGroups.push({ ym, dates: list });
      }
      monthMap.get(ym).push(d);
    }

    let visibleDates = data.dates;
    if (monthGroups.length > 1) {
      const todayYm = (data.period?.today || "").slice(0, 7);
      if (!state.activeMatrixMonth || !monthMap.has(state.activeMatrixMonth)) {
        state.activeMatrixMonth = monthMap.has(todayYm) ? todayYm : monthGroups[0].ym;
      }
      visibleDates = monthMap.get(state.activeMatrixMonth) || monthGroups[0].dates;
      if (pager) {
        pager.textContent = "";
        pager.classList.remove("hidden");
        for (const grp of monthGroups) {
          const mIdx = Number(grp.ym.slice(5, 7)) - 1;
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = `month-pg-btn${grp.ym === state.activeMatrixMonth ? " active" : ""}`;
          btn.dataset.ym = grp.ym;
          btn.textContent = mNames[mIdx] || grp.ym;
          btn.addEventListener("click", () => {
            state.activeMatrixMonth = grp.ym;
            renderMatrix();
          });
          pager.appendChild(btn);
        }
      }
    } else if (pager) {
      state.activeMatrixMonth = monthGroups[0]?.ym || "";
      pager.textContent = "";
      pager.classList.add("hidden");
    }

    const trHead = document.createElement("tr");
    const thName = document.createElement("th");
    thName.className = "col-sticky";
    thName.textContent = tr("colEmployee");
    trHead.appendChild(thName);

    for (const d of visibleDates) {
      const th = document.createElement("th");
      if (d.is_weekend) th.className = "wknd-col";
      th.textContent = `${String(d.day).padStart(2, "0")} ${wdNames[d.weekday]}`;
      trHead.appendChild(th);
    }

    const thTotal = document.createElement("th");
    thTotal.textContent = tr("colTotalH");
    trHead.appendChild(thTotal);
    head.appendChild(trHead);

    const q = state.search.trim().toLowerCase();
    const rows = data.rows.filter((r) => !q || r.user.full_name.toLowerCase().includes(q));

    if (!rows.length) {
      const trEmpty = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = visibleDates.length + 2;
      td.style.padding = "26px";
      td.textContent = tr("noEmployees");
      trEmpty.appendChild(td);
      body.appendChild(trEmpty);
      return;
    }

    for (const r of rows) {
      const trRow = document.createElement("tr");

      const tdName = document.createElement("td");
      tdName.className = "col-sticky";
      tdName.textContent = r.user.full_name;
      trRow.appendChild(tdName);

      let pageWorkedMin = 0;
      for (const d of visibleDates) {
        const cell = r.cells[d.iso];
        pageWorkedMin += cell.worked_minutes || 0;
        const td = document.createElement("td");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `day-cell-btn ${cell.status}`;
        btn.dataset.userId = String(r.user.id);
        btn.dataset.date = d.iso;

        const codeSpan = document.createElement("span");
        codeSpan.className = "cell-code";
        codeSpan.textContent = stCode(cell.status);

        btn.appendChild(codeSpan);

        if (cell.status !== "no_data") {
          const hrsSpan = document.createElement("span");
          hrsSpan.className = "cell-hrs";
          hrsSpan.textContent =
            cell.worked_minutes > 0
              ? `${cell.worked_hours_str}${unitH}`
              : "—";
          btn.appendChild(hrsSpan);
        } else {
          btn.title = stLabel("no_data");
        }

        if (cell.sessions_display && Array.isArray(cell.sessions) && cell.sessions.length > 1) {
          const arrSpan = document.createElement("span");
          arrSpan.className = "cell-arr";
          const firstStart = cell.sessions[0].start_time || cell.arrival_display || "";
          const lastEnd = cell.sessions[cell.sessions.length - 1].end_time || "…";
          arrSpan.textContent = `${firstStart}..${lastEnd} (${cell.sessions.length}×)`;
          btn.title = `${stLabel(cell.status)} · ${cell.sessions_display}`;
          btn.appendChild(arrSpan);
        } else if (cell.arrival_display || cell.departure_time) {
          const arrSpan = document.createElement("span");
          arrSpan.className = "cell-arr";
          const txt =
            cell.arrival_display && cell.departure_time
              ? `${cell.arrival_display}→${cell.departure_time}`
              : cell.arrival_display || `→${cell.departure_time}`;
          arrSpan.textContent = txt;
          btn.title = `${stLabel(cell.status)} · ${cell.sessions_display || txt}`;
          btn.appendChild(arrSpan);
        }

        if (cell.is_manual_override || cell.deducted_minutes > 0) {
          const mark = document.createElement("span");
          mark.className = "cell-ded-dot";
          mark.textContent = cell.is_manual_override ? "✎" : "−";
          btn.appendChild(mark);
        }

        btn.addEventListener("click", () => openEditModal(r.user, d.iso, cell));
        td.appendChild(btn);
        trRow.appendChild(td);
      }

      const tdTot = document.createElement("td");
      tdTot.className = "total-col";
      const totH = monthGroups.length > 1 ? fmtHours(pageWorkedMin) : r.total_worked_hours;
      tdTot.textContent = `${totH}${unitH}`;
      if (monthGroups.length > 1) {
        tdTot.title = `${r.total_worked_hours}${unitH}`;
      }
      trRow.appendChild(tdTot);
      body.appendChild(trRow);
    }
  }

  function renderLogs() {
    const unitH = tr("unitH");
    const exitsBody = $("exitsLogBody");
    const leavesBody = $("leavesLogBody");
    exitsBody.textContent = "";
    leavesBody.textContent = "";

    const exits = state.data.exits || [];
    if (!exits.length) {
      const trRow = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 7;
      td.textContent = tr("emptyExits");
      trRow.appendChild(td);
      exitsBody.appendChild(trRow);
    } else {
      for (const ex of exits) {
        const trRow = document.createElement("tr");
        const cols = [
          dmy(ex.work_date),
          ex.full_name,
          ex.reason_type === "business" ? tr("exitBusiness") : tr("exitPersonal"),
          `${ex.start_hm}${ex.end_hm ? " – " + ex.end_hm : tr("exitOutTag")}`,
          ex.is_deductible ? `−${fmtHours(ex.duration_minutes || 0)} ${unitH}` : `0 ${unitH}`,
          ex.comment || "—",
        ];
        for (const val of cols) {
          const td = document.createElement("td");
          td.textContent = val;
          trRow.appendChild(td);
        }
        const tdAct = document.createElement("td");
        const del = document.createElement("button");
        del.type = "button";
        del.className = "btn btn-ghost-danger btn-sm";
        del.textContent = tr("btnDelete");
        del.addEventListener("click", async () => {
          await adminFetch("/api/admin/exit/delete", {
            method: "POST",
            body: JSON.stringify({ exit_id: ex.id }),
          });
          showToast(tr("toastExitDeleted"), "success");
          await loadTimesheet();
        });
        tdAct.appendChild(del);
        trRow.appendChild(tdAct);
        exitsBody.appendChild(trRow);
      }
    }

    const leaves = state.data.leaves || [];
    if (!leaves.length) {
      const trRow = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 5;
      td.textContent = tr("emptyLeaves");
      trRow.appendChild(td);
      leavesBody.appendChild(trRow);
    } else {
      for (const lv of leaves) {
        const trRow = document.createElement("tr");
        const per = lv.start_date === lv.end_date ? dmy(lv.start_date) : `${dmy(lv.start_date)} – ${dmy(lv.end_date)}`;
        const cols = [per, lv.full_name, stLabel(lv.event_type), lv.comment || "—"];
        for (const val of cols) {
          const td = document.createElement("td");
          td.textContent = val;
          trRow.appendChild(td);
        }
        const tdAct = document.createElement("td");
        const del = document.createElement("button");
        del.type = "button";
        del.className = "btn btn-ghost-danger btn-sm";
        del.textContent = tr("btnDelete");
        del.addEventListener("click", async () => {
          await adminFetch("/api/admin/leave/delete", {
            method: "POST",
            body: JSON.stringify({ leave_id: lv.id }),
          });
          showToast(tr("toastLeaveDeleted"), "success");
          await loadTimesheet();
        });
        tdAct.appendChild(del);
        trRow.appendChild(tdAct);
        leavesBody.appendChild(trRow);
      }
    }
  }

  function renderUsers() {
    const tbody = $("usersTableBody");
    tbody.textContent = "";
    const nowHm = state.data?.period?.now_hm || new Date().toTimeString().slice(0, 5);
    for (const r of state.data.rows) {
      const u = r.user;
      const trRow = document.createElement("tr");

      // 1. Name
      const tdName = document.createElement("td");
      tdName.style.fontWeight = "700";
      tdName.textContent = u.full_name;
      trRow.appendChild(tdName);

      // 2. Today live presence status
      const tdToday = document.createElement("td");
      const bkt = u.today_bucket || "away";
      const pill = document.createElement("span");
      pill.className = `today-pill ${bkt}`;
      if (bkt === "in_office") {
        pill.textContent = tr("todayInOffice");
      } else if (bkt === "remote") {
        pill.textContent = tr("todayRemote");
      } else if (bkt === "out_now") {
        pill.textContent = tr("todayOutNow");
      } else if (bkt === "departed") {
        const depKey =
          u.today_departure_by === "auto"
            ? "todayDepartedAutoFmt"
            : u.today_departure_by === "admin"
              ? "todayDepartedAdminFmt"
              : "todayDepartedFmt";
        pill.textContent = tr(depKey, { hm: u.today_departure || "—" });
      } else {
        pill.textContent = stLabel(u.today_status || "no_data");
      }
      tdToday.appendChild(pill);
      trRow.appendChild(tdToday);

      // 3. Telegram ID / Unlinked status
      const tdTg = document.createElement("td");
      if (u.is_linked && u.telegram_id != null) {
        const span = document.createElement("span");
        span.className = "badge-linked";
        span.textContent = String(u.telegram_id);
        tdTg.appendChild(span);
      } else {
        const badge = document.createElement("span");
        badge.className = "badge-unlinked";
        badge.textContent = tr("unlinkedBadge");
        tdTg.appendChild(badge);
      }
      trRow.appendChild(tdTg);

      // 4. Tracking Start Date (editable)
      const tdReg = document.createElement("td");
      const btnReg = document.createElement("button");
      btnReg.type = "button";
      btnReg.className = "reg-date-btn";
      btnReg.textContent = `${u.registered_dmy || dmy(u.registered_date)} ✎`;
      btnReg.addEventListener("click", async () => {
        const nextDate = await openPromptDialog({
          title: tr("thRegDate"),
          message: tr("promptStartDate"),
          initialValue: u.registered_date || state.data?.period?.today || "",
          inputType: "date",
        });
        if (!nextDate || nextDate.trim() === u.registered_date) return;
        try {
          await adminFetch("/api/admin/user/start-date", {
            method: "POST",
            body: JSON.stringify({ user_id: u.id, registered_date: nextDate.trim() }),
          });
          showToast(tr("toastStartDateUpdated"), "success");
          await loadTimesheet();
        } catch (err) {
          showToast(err.message, "error");
        }
      });
      tdReg.appendChild(btnReg);
      trRow.appendChild(tdReg);

      // 5. Role & 6. Language
      const tdRole = document.createElement("td");
      tdRole.textContent = u.is_admin ? tr("roleAdmin") : tr("roleEmployee");
      trRow.appendChild(tdRole);

      const tdLang = document.createElement("td");
      tdLang.textContent = (u.language || "ru").toUpperCase();
      trRow.appendChild(tdLang);

      // 7. Actions
      const tdAct = document.createElement("td");
      tdAct.style.display = "flex";
      tdAct.style.flexWrap = "wrap";
      tdAct.style.gap = "6px";

      if (bkt === "in_office" || bkt === "remote" || bkt === "out_now") {
        const btnClear = document.createElement("button");
        btnClear.type = "button";
        btnClear.className = "btn btn-danger-outline btn-sm";
        btnClear.dataset.clearUserId = String(u.id);
        btnClear.textContent = tr("btnClearOnePresence");
        btnClear.addEventListener("click", async () => {
          const picked = await openPromptDialog({
            title: tr("btnClearOnePresence"),
            message: tr("promptClearOneTime", { name: u.full_name }),
            initialValue: nowHm,
            inputType: "time",
            confirmLabel: tr("btnClearOnePresence"),
          });
          if (picked === null) return;
          const hm = picked.trim() || nowHm;
          try {
            await adminFetch("/api/admin/presence/clear-one", {
              method: "POST",
              body: JSON.stringify({ user_id: u.id, action: "clear", departure_time: hm }),
            });
            showToast(tr("toastOnePresenceCleared", { name: u.full_name, hm }), "success");
            await loadTimesheet();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
        tdAct.appendChild(btnClear);
      } else if (bkt === "departed") {
        const btnRestore = document.createElement("button");
        btnRestore.type = "button";
        btnRestore.className = "btn btn-outline btn-sm";
        btnRestore.dataset.restoreUserId = String(u.id);
        btnRestore.textContent = tr("btnRestoreOnePresence");
        btnRestore.addEventListener("click", async () => {
          try {
            await adminFetch("/api/admin/presence/clear-one", {
              method: "POST",
              body: JSON.stringify({ user_id: u.id, action: "restore" }),
            });
            showToast(tr("toastOnePresenceRestored", { name: u.full_name }), "success");
            await loadTimesheet();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
        tdAct.appendChild(btnRestore);
      }

      const btnRename = document.createElement("button");
      btnRename.type = "button";
      btnRename.className = "btn btn-secondary btn-sm";
      btnRename.textContent = tr("btnRename");
      btnRename.addEventListener("click", async () => {
        const nextName = await openPromptDialog({
          title: tr("btnRename"),
          message: tr("promptRename"),
          initialValue: u.full_name,
          inputType: "text",
        });
        if (!nextName || nextName.trim() === u.full_name) return;
        try {
          await adminFetch("/api/admin/user/rename", {
            method: "POST",
            body: JSON.stringify({ user_id: u.id, full_name: nextName.trim() }),
          });
          showToast(tr("toastRenamed"), "success");
          await loadTimesheet();
        } catch (err) {
          showToast(err.message, "error");
        }
      });

      if (u.is_linked && u.telegram_id != null) {
        const btnPing = document.createElement("button");
        btnPing.type = "button";
        btnPing.className = "btn btn-outline btn-sm";
        btnPing.textContent = tr("btnQuickPing");
        btnPing.addEventListener("click", () => openCommsForEmployee(u.id));
        tdAct.appendChild(btnPing);
      }

      tdAct.appendChild(btnRename);

      if (!u.is_admin) {
        const btnDel = document.createElement("button");
        btnDel.type = "button";
        btnDel.className = "btn btn-ghost-danger btn-sm";
        btnDel.textContent = tr("btnDelete");
        btnDel.addEventListener("click", async () => {
          const ok = await openConfirmDialog({
            title: tr("btnDelete"),
            message: tr("confirmDeleteUser", { name: u.full_name }),
            confirmLabel: tr("btnDelete"),
            danger: true,
          });
          if (!ok) return;
          try {
            await adminFetch("/api/admin/user/delete", {
              method: "POST",
              body: JSON.stringify({ user_id: u.id }),
            });
            showToast(tr("toastUserDeleted"), "success");
            await loadTimesheet();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
        tdAct.appendChild(btnDel);
      }

      trRow.appendChild(tdAct);
      tbody.appendChild(trRow);
    }
  }

  // =========================================================================
  // Clear All Presence & Auto-Clear Daily Schedule Modal
  // =========================================================================
  async function clearAllPresence() {
    const active = state.data?.kpi?.active_now || 0;
    if (active <= 0) {
      showToast(tr("toastNoneActive"));
      return;
    }
    const hm = state.data?.period?.now_hm || new Date().toTimeString().slice(0, 5);
    const ok = await openConfirmDialog({
      title: tr("btnClearAllPresence"),
      message: tr("confirmClearAllPresence", { count: active, hm }),
      confirmLabel: tr("btnClearAllPresence"),
      danger: true,
    });
    if (!ok) return;
    try {
      const res = await adminFetch("/api/admin/presence/clear-all", {
        method: "POST",
        body: JSON.stringify({ departure_time: hm }),
      });
      showToast(tr("toastAllPresenceCleared", { count: res.cleared_count ?? active }), "success");
      await loadTimesheet();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  function renderAutoClearEmpList() {
    const list = $("autoClearEmpList");
    if (!list) return;
    list.textContent = "";
    const rows = state.data?.rows || [];
    const selectedSet = new Set(state.autoClearUserIds);

    for (const r of rows) {
      const uid = Number(r.user.id);
      const item = document.createElement("label");
      item.className = "ac-emp-item";
      const chk = document.createElement("input");
      chk.type = "checkbox";
      chk.value = String(uid);
      chk.checked = selectedSet.has(uid);
      chk.addEventListener("change", () => {
        const nextSet = new Set(state.autoClearUserIds);
        if (chk.checked) nextSet.add(uid);
        else nextSet.delete(uid);
        state.autoClearUserIds = Array.from(nextSet);
        if ($("lblAutoClearEmpCount")) {
          $("lblAutoClearEmpCount").textContent = tr("lblAcEmpCount", { n: state.autoClearUserIds.length });
        }
      });
      const span = document.createElement("span");
      span.textContent = r.user.full_name;
      item.appendChild(chk);
      item.appendChild(span);
      list.appendChild(item);
    }

    if ($("lblAutoClearEmpCount")) {
      $("lblAutoClearEmpCount").textContent = tr("lblAcEmpCount", { n: state.autoClearUserIds.length });
    }
  }

  function syncAutoClearModalUI() {
    const isSel = state.autoClearScope === "selected";
    document.querySelectorAll("#autoClearScopeGroup .ac-scope-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.scope === state.autoClearScope);
    });
    $("autoClearEmpSection")?.classList.toggle("hidden", !isSel);
    if (isSel) {
      renderAutoClearEmpList();
    }
  }

  function openAutoClearModal() {
    const ac = state.data?.auto_clear || { enabled: true, time: "22:00", scope: "all", user_ids: [] };
    if ($("chkAutoClearEnabled")) $("chkAutoClearEnabled").checked = Boolean(ac.enabled);
    if ($("inpAutoClearTime")) $("inpAutoClearTime").value = ac.time || "22:00";
    state.autoClearScope = ac.scope === "selected" ? "selected" : "all";
    state.autoClearUserIds = Array.isArray(ac.user_ids)
      ? ac.user_ids.map((x) => Number(x)).filter((x) => Number.isFinite(x) && x > 0)
      : [];
    syncAutoClearModalUI();
    $("autoClearModalBackdrop")?.classList.remove("hidden");
  }

  function closeAutoClearModal() {
    $("autoClearModalBackdrop")?.classList.add("hidden");
  }

  async function saveAutoClear() {
    const enabled = Boolean($("chkAutoClearEnabled")?.checked);
    const timeVal = ($("inpAutoClearTime")?.value || "22:00").trim();
    const scope = state.autoClearScope === "selected" ? "selected" : "all";
    const userIds = scope === "selected" ? [...state.autoClearUserIds] : [];
    if (enabled && scope === "selected" && userIds.length === 0) {
      showToast(tr("errAcSelectEmployee"), "error");
      return;
    }
    try {
      await adminFetch("/api/admin/auto-clear", {
        method: "POST",
        body: JSON.stringify({ enabled, time: timeVal, scope, user_ids: userIds }),
      });
      closeAutoClearModal();
      showToast(tr("toastAutoClearSaved"), "success");
      await loadTimesheet();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // =========================================================================
  // Add Employee Modal
  // =========================================================================
  function openAddUserModal() {
    if ($("inpNewUserName")) $("inpNewUserName").value = "";
    const todayIso = state.data?.period?.today || isoDate(new Date());
    if ($("inpNewUserDate")) $("inpNewUserDate").value = todayIso;
    if ($("selNewUserLang")) $("selNewUserLang").value = state.lang || "ro";
    $("addUserModalBackdrop")?.classList.remove("hidden");
    setTimeout(() => $("inpNewUserName")?.focus(), 40);
  }

  function closeAddUserModal() {
    $("addUserModalBackdrop")?.classList.add("hidden");
  }

  async function saveAddUser() {
    const rawName = ($("inpNewUserName")?.value || "").trim().replace(/\s+/g, " ");
    const parts = rawName.split(" ").filter((p) => /\p{L}/u.test(p));
    if (rawName.length < 3 || parts.length < 2) {
      showToast(tr("errInvalidFullName"), "error");
      return;
    }
    const regDate = ($("inpNewUserDate")?.value || "").trim();
    const langVal = ($("selNewUserLang")?.value || "ro").trim();
    try {
      await adminFetch("/api/admin/user/create", {
        method: "POST",
        body: JSON.stringify({
          full_name: rawName,
          registered_date: regDate || undefined,
          language: langVal,
        }),
      });
      closeAddUserModal();
      showToast(tr("toastUserCreated"), "success");
      await loadTimesheet();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // =========================================================================
  // Edit Cell Modal
  // =========================================================================
  function parseHmToMin(hm) {
    if (!hm || !/^\d{2}:\d{2}$/.test(hm)) return null;
    const [h, m] = hm.split(":").map(Number);
    return h * 60 + m;
  }

  function updateModalPreview() {
    if (!state.editing) return;
    const stdMin = state.data?.period?.standard_work_minutes || 540;
    const st = state.editing.status;
    const ded = Math.max(0, Number($("modalDeductedMin").value) || 0);
    const ovRaw = $("modalWorkedOverride").value.trim();

    let netMin = 0;
    if (ovRaw !== "") {
      netMin = Math.max(0, Math.round(Number(ovRaw) * 60));
    } else if (st === "present" || st === "remote") {
      const arrMode = state.editing.arrivalMode || "none";
      const arrHm = arrMode === "exact" ? ($("modalArrExact")?.value || "").trim()
        : arrMode === "range" ? ($("modalArrStart")?.value || "").trim() : "";
      const depHm = ($("modalDepTime")?.value || "").trim();
      const arrM = parseHmToMin(arrHm);
      const depM = parseHmToMin(depHm);
      const cell = state.editing.cell || {};
      const sessions = Array.isArray(cell.sessions) ? cell.sessions : [];
      const arrUnchanged = arrHm === (cell.arrival_time || "");
      const depUnchanged = depHm === (cell.departure_time || "");

      let grossMin = stdMin;
      if (sessions.length > 1 && arrUnchanged && depUnchanged) {
        const workEndMin = 18 * 60;
        let sessSum = 0;
        for (const s of sessions) {
          const s1 = parseHmToMin(s.start_time);
          const s2 = parseHmToMin(s.end_time) ?? workEndMin;
          if (s1 != null && s2 > s1) sessSum += (s2 - s1);
        }
        if (sessSum > 0) grossMin = sessSum;
      } else if (arrM != null && depM != null && depM > arrM) {
        grossMin = depM - arrM;
      }
      netMin = Math.max(0, grossMin - ded);
    }
    $("modalNetPreview").textContent = tr("modalNetPreview", { net: fmtHours(netMin) });
  }

  function syncModalArrivalUI() {
    if (!state.editing) return;
    const m = state.editing.arrivalMode || "none";
    document.querySelectorAll("#modalArrivalModeGrid .arr-choice").forEach((b) => {
      b.classList.toggle("active", b.dataset.amode === m);
    });
    $("modalArrExactBox")?.classList.toggle("hidden", m !== "exact");
    $("modalArrRangeBox")?.classList.toggle("hidden", m !== "range");
  }

  function openEditModal(user, dateIso, cell) {
    const unitH = tr("unitH");
    const initArrMode =
      cell.arrival_mode === "range" && cell.arrival_time && cell.arrival_time_end
        ? "range"
        : cell.arrival_time
          ? "exact"
          : "none";
    const initStatus = cell.status === "no_data" ? "present" : cell.status;
    state.editing = {
      userId: user.id,
      fullName: user.full_name,
      dateIso,
      status: initStatus,
      arrivalMode: initArrMode,
      cell,
    };
    $("modalTitle").textContent = user.full_name;
    $("modalSubtitle").textContent = tr("modalDateSub", { dmy: dmy(dateIso), iso: dateIso });

    document.querySelectorAll("#modalStatusGrid .st-choice").forEach((b) => {
      b.classList.toggle("active", b.dataset.status === initStatus);
    });
    $("modalDeductedMin").value = String(cell.deducted_minutes || 0);
    $("modalWorkedOverride").value =
      cell.worked_minutes_override != null ? fmtHours(cell.worked_minutes_override) : "";
    $("modalArrExact").value = cell.arrival_time || "09:00";
    $("modalArrStart").value = cell.arrival_time || "09:00";
    $("modalArrEnd").value = cell.arrival_time_end || "10:00";
    if ($("modalDepTime")) $("modalDepTime").value = cell.departure_time || "";
    $("modalNote").value = cell.note || "";
    syncModalArrivalUI();

    const sessSec = $("modalSessionsSection");
    const sessList = $("modalSessionsList");
    if (sessSec && sessList) {
      sessList.textContent = "";
      const daySessions = Array.isArray(cell.sessions) ? cell.sessions : [];
      sessSec.classList.toggle("hidden", daySessions.length === 0);
      daySessions.forEach((s, idx) => {
        const chip = document.createElement("span");
        chip.className = "modal-session-chip";
        const endLbl = s.end_time || tr("sessionOngoing");
        chip.textContent = `#${idx + 1} · ${s.start_time} – ${endLbl}`;
        sessList.appendChild(chip);
      });
    }

    const exitsSec = $("modalExitsSection");
    const exitsList = $("modalExitsList");
    exitsList.textContent = "";
    const dayExits = cell.exits || [];
    exitsSec.classList.toggle("hidden", dayExits.length === 0);

    for (const ex of dayExits) {
      const row = document.createElement("div");
      row.className = "modal-exit-row";
      const txt = document.createElement("span");
      txt.textContent = `${ex.reason_type === "business" ? tr("exitBusiness") : tr("exitPersonal") + " (−" + fmtHours(ex.duration_minutes || 0) + " " + unitH + ")"} · ${ex.start_hm}${ex.comment ? " · " + ex.comment : ""}`;
      const del = document.createElement("button");
      del.type = "button";
      del.className = "btn btn-ghost-danger btn-sm";
      del.textContent = tr("btnDelete");
      del.addEventListener("click", async () => {
        await adminFetch("/api/admin/exit/delete", {
          method: "POST",
          body: JSON.stringify({ exit_id: ex.id }),
        });
        closeModal();
        showToast(tr("toastExitDeleted"), "success");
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
    const arrMode = state.editing.arrivalMode || "none";
    const depVal = ($("modalDepTime")?.value || "").trim() || null;

    let arrival_mode = null;
    let arrival_time = null;
    let arrival_time_end = null;
    if (arrMode === "exact") {
      arrival_mode = "exact";
      arrival_time = ($("modalArrExact")?.value || "09:00").trim();
    } else if (arrMode === "range") {
      arrival_mode = "range";
      arrival_time = ($("modalArrStart")?.value || "09:00").trim();
      arrival_time_end = ($("modalArrEnd")?.value || "10:00").trim();
      if (arrival_time_end <= arrival_time) {
        showToast(tr("invalidArrivalRange"), "error");
        return;
      }
    }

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
          update_arrival: true,
          arrival_mode,
          arrival_time,
          arrival_time_end,
          update_departure: true,
          departure_time: depVal,
        }),
      });
      closeModal();
      showToast(tr("toastSaved"), "success");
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
      showToast(tr("toastReset"), "success");
      await loadTimesheet();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  // =========================================================================
  // Report Downloads & HTML Preview (Excel .xlsx & Interactive HTML .html — RO)
  // =========================================================================
  function buildExportUrl(format, fileType, disposition = "attachment") {
    computeSelectedPeriod();
    const cfg = state.reportCfg || {};
    const params = new URLSearchParams({
      format,
      file_type: fileType,
      disposition,
      start: state.startDate,
      end: state.endDate,
      lang: "ro",
    });
    if (cfg.company) params.set("company", cfg.company);
    if (cfg.department) params.set("department", cfg.department);
    if (cfg.hr_signer) params.set("hr_signer", cfg.hr_signer);
    if (cfg.director_signer) params.set("director_signer", cfg.director_signer);
    if (cfg.theme) params.set("theme", cfg.theme);
    if (cfg.hour_fmt) params.set("hour_fmt", cfg.hour_fmt);
    if (cfg.late_after) params.set("late_after", cfg.late_after);
    if (cfg.orientation) params.set("orientation", cfg.orientation);
    if (cfg.hide_weekends) params.set("hide_weekends", "1");
    if (Array.isArray(cfg.emp_ids) && cfg.emp_ids.length > 0) {
      params.set("emp_ids", cfg.emp_ids.join(","));
    }
    const secs = [];
    if (cfg.sec_daily !== false) secs.push("daily");
    if (cfg.sec_events !== false) secs.push("events");
    if (secs.length && secs.length < 2) params.set("sections", secs.join(","));
    else if (secs.length === 0) params.set("sections", "summary_only");
    return `/api/admin/export?${params.toString()}`;
  }

  // =========================================================================
  // Report Config Modal
  // =========================================================================
  function renderRcEmployeeChecklist() {
    const list = $("rcEmpChecklist");
    if (!list) return;
    list.textContent = "";
    const rows = state.data?.rows || [];
    const selectedSet = new Set((state.reportCfg.emp_ids || []).map(Number));
    for (const r of rows) {
      const uid = Number(r.user.id);
      const lbl = document.createElement("label");
      lbl.className = "ac-emp-item";
      const chk = document.createElement("input");
      chk.type = "checkbox";
      chk.checked = selectedSet.has(uid);
      chk.addEventListener("change", () => {
        const next = new Set((state.reportCfg.emp_ids || []).map(Number));
        if (chk.checked) next.add(uid);
        else next.delete(uid);
        state.reportCfg.emp_ids = Array.from(next);
      });
      const span = document.createElement("span");
      span.textContent = r.user.full_name;
      lbl.appendChild(chk);
      lbl.appendChild(span);
      list.appendChild(lbl);
    }
  }

  function syncReportConfigModal() {
    const c = state.reportCfg;
    if ($("rcCompany")) $("rcCompany").value = c.company || "";
    if ($("rcDept")) $("rcDept").value = c.department || "";
    if ($("rcHrSigner")) $("rcHrSigner").value = c.hr_signer || "";
    if ($("rcDirSigner")) $("rcDirSigner").value = c.director_signer || "";
    if ($("rcHourFmt")) $("rcHourFmt").value = c.hour_fmt || "dec";
    if ($("rcLateAfter")) $("rcLateAfter").value = c.late_after || "09:10";
    if ($("rcOrient")) $("rcOrient").value = c.orientation || "landscape";
    if ($("rcHideWeekends")) $("rcHideWeekends").checked = Boolean(c.hide_weekends);
    if ($("rcSecDaily")) $("rcSecDaily").checked = c.sec_daily !== false;
    if ($("rcSecEvents")) $("rcSecEvents").checked = c.sec_events !== false;
    document.querySelectorAll("#rcThemeSwatches .rc-swatch").forEach((sw) => {
      sw.classList.toggle("active", sw.dataset.rcTheme === (c.theme || "slate"));
    });
    renderRcEmployeeChecklist();
  }

  function readReportConfigInputs() {
    state.reportCfg.company = ($("rcCompany")?.value || "").trim();
    state.reportCfg.department = ($("rcDept")?.value || "").trim();
    state.reportCfg.hr_signer = ($("rcHrSigner")?.value || "").trim();
    state.reportCfg.director_signer = ($("rcDirSigner")?.value || "").trim();
    state.reportCfg.hour_fmt = $("rcHourFmt")?.value || "dec";
    state.reportCfg.late_after = $("rcLateAfter")?.value || "09:10";
    state.reportCfg.orientation = $("rcOrient")?.value || "landscape";
    state.reportCfg.hide_weekends = Boolean($("rcHideWeekends")?.checked);
    state.reportCfg.sec_daily = Boolean($("rcSecDaily")?.checked);
    state.reportCfg.sec_events = Boolean($("rcSecEvents")?.checked);
  }

  function openReportConfigModal() {
    syncReportConfigModal();
    $("reportConfigModalBackdrop")?.classList.remove("hidden");
  }
  function closeReportConfigModal() {
    $("reportConfigModalBackdrop")?.classList.add("hidden");
  }

  // =========================================================================
  // HR Comms (Broadcast / Pings) & Live Device Activity Log
  // =========================================================================
  function getCommsTargetCount() {
    const rows = state.data?.rows || [];
    const aud = state.commsAudience || "all";
    if (aud === "selected") {
      const selSet = new Set(state.commsSelectedIds.map(Number));
      return rows.filter((r) => selSet.has(Number(r.user.id)) && r.user.is_linked).length;
    }
    if (aud === "all") return rows.filter((r) => r.user.is_linked).length;
    if (aud === "in_office") return rows.filter((r) => r.user.is_linked && r.user.today_bucket === "in_office").length;
    if (aud === "remote") return rows.filter((r) => r.user.is_linked && r.user.today_bucket === "remote").length;
    if (aud === "out_now") return rows.filter((r) => r.user.is_linked && r.user.today_bucket === "out_now").length;
    if (aud === "not_checked_in") {
      const todayIso = state.data?.period?.today || "";
      return rows.filter((r) => {
        if (!r.user.is_linked) return false;
        const c = r.cells?.[todayIso];
        return c && (c.status === "present" || c.status === "remote") && !c.is_checked_in && !c.is_departed;
      }).length;
    }
    return 0;
  }

  function syncCommsUI() {
    document.querySelectorAll("#commsKindGroup .comms-pill").forEach((b) => {
      b.classList.toggle("active", b.dataset.kind === state.commsKind);
    });
    document.querySelectorAll("#commsAudienceGroup .comms-pill").forEach((b) => {
      b.classList.toggle("active", b.dataset.aud === state.commsAudience);
    });
    $("commsEmpSelectBox")?.classList.toggle("hidden", state.commsAudience !== "selected");
    const cnt = getCommsTargetCount();
    if ($("lblCommsTargetCount")) $("lblCommsTargetCount").textContent = tr("commsTargetFmt", { n: cnt });
    if (state.commsAudience === "selected") renderCommsChecklist();
  }

  function renderCommsChecklist() {
    const list = $("commsEmpChecklist");
    if (!list) return;
    list.textContent = "";
    const q = ($("commsEmpSearch")?.value || "").trim().toLowerCase();
    const selSet = new Set(state.commsSelectedIds.map(Number));
    const rows = (state.data?.rows || []).filter((r) => !q || r.user.full_name.toLowerCase().includes(q));
    for (const r of rows) {
      const u = r.user;
      const uid = Number(u.id);
      const lbl = document.createElement("label");
      lbl.className = "ac-emp-item";
      const chk = document.createElement("input");
      chk.type = "checkbox";
      chk.checked = selSet.has(uid);
      chk.disabled = !u.is_linked;
      chk.addEventListener("change", () => {
        const next = new Set(state.commsSelectedIds.map(Number));
        if (chk.checked) next.add(uid);
        else next.delete(uid);
        state.commsSelectedIds = Array.from(next);
        if ($("lblCommsTargetCount")) $("lblCommsTargetCount").textContent = tr("commsTargetFmt", { n: getCommsTargetCount() });
      });
      const span = document.createElement("span");
      span.textContent = u.is_linked ? u.full_name : `${u.full_name} (${tr("commsUnlinkedTag")})`;
      if (!u.is_linked) lbl.style.opacity = "0.55";
      lbl.appendChild(chk);
      lbl.appendChild(span);
      list.appendChild(lbl);
    }
  }

  function openCommsForEmployee(userId) {
    state.commsAudience = "selected";
    state.commsSelectedIds = [Number(userId)];
    state.commsKind = "ping_checkin";
    const tabBtn = document.querySelector('#adminTabs .view-tab[data-view="viewComms"]');
    if (tabBtn) tabBtn.click();
    if ($("commsMessageInput") && !$("commsMessageInput").value.trim()) {
      $("commsMessageInput").value = tr("commsTplCheckin");
    }
    syncCommsUI();
    setTimeout(() => $("commsMessageInput")?.focus(), 80);
  }

  function renderCommsHistory(items) {
    const box = $("commsHistoryList");
    if (!box) return;
    box.textContent = "";
    if (!items || !items.length) {
      const empty = document.createElement("div");
      empty.className = "comms-empty";
      empty.textContent = tr("commsEmptyHistory");
      box.appendChild(empty);
      return;
    }
    for (const n of items) {
      const card = document.createElement("div");
      card.className = "comms-hist-item";
      const head = document.createElement("div");
      head.className = "comms-hist-head";
      const left = document.createElement("strong");
      left.textContent = `${n.sender_name || "HR"} · ${n.kind}`;
      const right = document.createElement("span");
      right.className = "act-time";
      right.textContent = n.time_display || "";
      head.appendChild(left);
      head.appendChild(right);

      const msg = document.createElement("div");
      msg.className = "comms-hist-msg";
      msg.textContent = n.message_text || "";

      const badges = document.createElement("div");
      badges.className = "comms-hist-badges";
      const mkPill = (cls, txt) => {
        const s = document.createElement("span");
        s.className = `comms-stat-pill ${cls}`;
        s.textContent = txt;
        return s;
      };
      badges.appendChild(mkPill("ok", `${tr("commsStatusSent")}: ${n.sent_count || 0}/${n.total_targets || 0}`));
      if ((n.failed_count || 0) > 0) badges.appendChild(mkPill("err", `${tr("commsStatusFailed")}: ${n.failed_count}`));
      if ((n.acked_count || 0) > 0) badges.appendChild(mkPill("ack", `${tr("commsStatusAcked")}: ${n.acked_count}`));
      if ((n.replied_count || 0) > 0) badges.appendChild(mkPill("ack", `${tr("commsStatusReplied")}: ${n.replied_count}`));

      card.appendChild(head);
      card.appendChild(msg);
      card.appendChild(badges);

      const deliveries = Array.isArray(n.deliveries) ? n.deliveries : [];
      if (deliveries.length) {
        const det = document.createElement("details");
        det.className = "comms-deliv-details";
        const sum = document.createElement("summary");
        sum.textContent = tr("commsDelivDetails", { n: deliveries.length });
        det.appendChild(sum);
        const list = document.createElement("div");
        list.className = "comms-deliv-list";
        for (const d of deliveries) {
          const row = document.createElement("div");
          row.className = "comms-deliv-row";
          const nm = document.createElement("strong");
          nm.textContent = d.full_name || `#${d.user_id}`;
          const info = document.createElement("span");
          const parts = [d.status];
          if (d.acked_at) parts.push("✓");
          if (d.response_action) parts.push(d.response_action);
          if (d.response_text) parts.push(`«${d.response_text}»`);
          if (d.error_text) parts.push(d.error_text);
          info.textContent = parts.join(" · ");
          row.appendChild(nm);
          row.appendChild(info);
          list.appendChild(row);
        }
        det.appendChild(list);
        card.appendChild(det);
      }
      box.appendChild(card);
    }
  }

  function renderActivityFeed() {
    const box = $("activityFeedList");
    if (!box) return;
    box.textContent = "";
    const q = ($("activitySearchInput")?.value || "").trim().toLowerCase();
    const logs = (state.activityLogs || []).filter((it) => {
      if (!q) return true;
      return `${it.device || ""} ${it.actor_name || ""} ${it.action || ""} ${it.status || ""}`.toLowerCase().includes(q);
    });
    if (!logs.length) {
      const empty = document.createElement("div");
      empty.className = "comms-empty";
      empty.textContent = tr("commsEmptyActivity");
      box.appendChild(empty);
      return;
    }
    for (const lg of logs) {
      const row = document.createElement("div");
      row.className = "act-row";
      const top = document.createElement("div");
      top.className = "act-row-top";
      const tm = document.createElement("span");
      tm.className = "act-time";
      tm.textContent = lg.time_display || "";
      const dev = document.createElement("span");
      dev.className = "act-device";
      dev.textContent = lg.device || "Unknown";
      top.appendChild(tm);
      top.appendChild(dev);
      const act = document.createElement("div");
      act.className = "act-action";
      act.textContent = lg.action || "";
      const actor = document.createElement("div");
      actor.className = "act-actor";
      actor.textContent = `${lg.actor_name || "Гость"} · ${lg.status || "OK"}${lg.duration_ms ? ` (${lg.duration_ms}ms)` : ""}`;
      row.appendChild(top);
      row.appendChild(act);
      row.appendChild(actor);
      box.appendChild(row);
    }
  }

  async function loadCommsHistory() {
    try {
      const res = await adminFetch("/api/admin/broadcast/history?limit=25");
      renderCommsHistory(res.notifications || []);
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  async function loadActivityFeed() {
    try {
      const res = await adminFetch("/api/admin/activity?limit=100");
      state.activityLogs = res.logs || [];
      renderActivityFeed();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  async function loadCommsData() {
    syncCommsUI();
    await Promise.all([loadCommsHistory(), loadActivityFeed()]);
  }

  async function sendCommsBroadcast() {
    const msg = ($("commsMessageInput")?.value || "").trim();
    if (state.commsKind === "message" && !msg) {
      showToast(tr("commsErrEmptyMsg"), "error");
      return;
    }
    if (state.commsAudience === "selected" && state.commsSelectedIds.length === 0) {
      showToast(tr("commsErrSelectEmp"), "error");
      return;
    }
    const btn = $("btnCommsSend");
    if (btn) btn.disabled = true;
    try {
      const res = await adminFetch("/api/admin/broadcast", {
        method: "POST",
        body: JSON.stringify({
          kind: state.commsKind,
          audience: state.commsAudience,
          message: msg,
          user_ids: state.commsAudience === "selected" ? state.commsSelectedIds : undefined,
        }),
      });
      const r = res.result || {};
      const statusTxt = tr("commsSentFmt", {
        sent: r.sent_count || 0,
        total: r.total_targets || 0,
        skip: r.unlinked_skipped || 0,
      });
      if ($("commsSendStatus")) $("commsSendStatus").textContent = statusTxt;
      showToast(statusTxt, (r.failed_count || 0) > 0 ? "default" : "success");
      await loadCommsData();
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  async function downloadReport(format) {
    const fileType = state.exportFileType === "html" ? "html" : "xlsx";
    const url = buildExportUrl(format, fileType, "attachment");

    try {
      const res = await fetch(url, { headers: authHeaders() });
      if (res.status === 401 || res.status === 403) {
        showAuthGate(tr("authRequired"));
        return;
      }
      if (!res.ok) throw new Error(tr("toastExcelErr"));
      const blob = await res.blob();
      const dlUrl = URL.createObjectURL(blob);
      const a = document.createElement("a");
      const prefix = format === "brief" ? "tabel_pontaj" : "raport_pontaj_detaliat";
      const isYear =
        state.startDate.endsWith("-01-01") &&
        state.endDate.endsWith("-12-31") &&
        state.startDate.slice(0, 4) === state.endDate.slice(0, 4);
      const suf = isYear
        ? `anual_${state.startDate.slice(0, 4)}`
        : state.startDate === state.endDate
          ? state.startDate
          : `${state.startDate}_${state.endDate}`;
      a.href = dlUrl;
      a.download = `${prefix}_${suf}.${fileType}`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(dlUrl), 3000);
      showToast(tr(fileType === "html" ? "toastHtmlReady" : "toastExcelReady"), "success");
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  async function previewHtmlReport() {
    const url = buildExportUrl("detailed", "html", "inline");
    try {
      const res = await fetch(url, { headers: authHeaders() });
      if (res.status === 401 || res.status === 403) {
        showAuthGate(tr("authRequired"));
        return;
      }
      if (!res.ok) throw new Error(tr("toastExcelErr"));
      const htmlText = await res.text();
      const frame = $("reportPreviewFrame");
      const title = $("reportPreviewTitle");
      if (title) title.textContent = `${tr("previewHtml")} · ${state.startDate} – ${state.endDate}`;
      if (frame) frame.srcdoc = htmlText;
      $("reportPreviewBackdrop")?.classList.remove("hidden");
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  function closeReportPreview() {
    $("reportPreviewBackdrop")?.classList.add("hidden");
    const frame = $("reportPreviewFrame");
    if (frame) frame.srcdoc = "";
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
        const nextLang = b.dataset.lang;
        if (!ADMIN_I18N[nextLang] || nextLang === state.lang) return;
        state.lang = nextLang;
        try { localStorage.setItem("tt_admin_lang", nextLang); } catch (_) {}
        applyStaticTranslations();
        if (state.data) renderDashboard();
        if (state.editing) {
          $("modalSubtitle").textContent = tr("modalDateSub", { dmy: dmy(state.editing.dateIso), iso: state.editing.dateIso });
          updateModalPreview();
        }
      });
    });

    $("btnToggleTheme")?.addEventListener("click", () => applyTheme(state.theme === "dark" ? "light" : "dark"));

    document.querySelectorAll("#periodModeGroup .mode-pill").forEach((b) => {
      b.addEventListener("click", () => {
        setPeriodMode(b.dataset.mode);
        loadTimesheet().catch(() => {});
      });
    });

    document.querySelectorAll("#exportFileTypeGroup .fmt-pill").forEach((b) => {
      b.addEventListener("click", () => {
        state.exportFileType = b.dataset.ftype === "html" ? "html" : "xlsx";
        syncExportFormatUI();
      });
    });

    $("btnApplyPeriod")?.addEventListener("click", () => loadTimesheet().catch((e) => showToast(e.message, "error")));
    $("inpSingleDay")?.addEventListener("change", () => loadTimesheet().catch(() => {}));
    $("inpMonth")?.addEventListener("change", () => loadTimesheet().catch(() => {}));
    $("inpYear")?.addEventListener("change", () => loadTimesheet().catch(() => {}));
    $("inpRangeStart")?.addEventListener("change", () => loadTimesheet().catch(() => {}));
    $("inpRangeEnd")?.addEventListener("change", () => loadTimesheet().catch(() => {}));

    $("inpSearchEmployee")?.addEventListener("input", (e) => {
      state.search = e.target.value || "";
      if (state.data) renderMatrix();
    });

    $("btnExportBrief")?.addEventListener("click", () => downloadReport("brief"));
    $("btnExportDetailed")?.addEventListener("click", () => downloadReport("detailed"));
    $("btnPreviewHtml")?.addEventListener("click", previewHtmlReport);

    document.querySelectorAll("#adminTabs .view-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.dataset.view;
        document.querySelectorAll("#adminTabs .view-tab").forEach((b) => b.classList.toggle("active", b === btn));
        document.querySelectorAll(".view-section").forEach((s) => s.classList.toggle("active", s.id === target));
        if (target === "viewComms") loadCommsData();
      });
    });

    // Report Config Modal controls
    $("btnReportConfig")?.addEventListener("click", openReportConfigModal);
    $("btnCloseReportConfig")?.addEventListener("click", closeReportConfigModal);
    $("reportConfigModalBackdrop")?.addEventListener("click", (e) => {
      if (e.target === $("reportConfigModalBackdrop")) closeReportConfigModal();
    });
    document.querySelectorAll("#rcThemeSwatches .rc-swatch").forEach((sw) => {
      sw.addEventListener("click", () => {
        state.reportCfg.theme = sw.dataset.rcTheme || "slate";
        document.querySelectorAll("#rcThemeSwatches .rc-swatch").forEach((x) => x.classList.toggle("active", x === sw));
      });
    });
    $("btnRcEmpAll")?.addEventListener("click", () => {
      state.reportCfg.emp_ids = (state.data?.rows || []).map((r) => Number(r.user.id));
      renderRcEmployeeChecklist();
    });
    $("btnRcEmpNone")?.addEventListener("click", () => {
      state.reportCfg.emp_ids = [];
      renderRcEmployeeChecklist();
    });
    $("btnRcReset")?.addEventListener("click", () => {
      state.reportCfg = { ...DEFAULT_REPORT_CFG, emp_ids: [] };
      saveReportCfg();
      syncReportConfigModal();
    });
    $("btnRcSave")?.addEventListener("click", () => {
      readReportConfigInputs();
      saveReportCfg();
      closeReportConfigModal();
      showToast(tr("toastRcSaved"), "success");
    });
    $("btnRcPreviewHtml")?.addEventListener("click", () => {
      readReportConfigInputs();
      saveReportCfg();
      closeReportConfigModal();
      previewHtmlReport();
    });
    $("btnRcDownloadXlsx")?.addEventListener("click", () => {
      readReportConfigInputs();
      saveReportCfg();
      const prev = state.exportFileType;
      state.exportFileType = "xlsx";
      downloadReport("detailed").finally(() => { state.exportFileType = prev; syncExportFormatUI(); });
    });

    // HR Comms & Live Activity controls
    document.querySelectorAll("#commsKindGroup .comms-pill").forEach((b) => {
      b.addEventListener("click", () => {
        const nextKind = b.dataset.kind || "message";
        state.commsKind = nextKind;
        const inp = $("commsMessageInput");
        if (inp) {
          const tplMap = {
            ping_checkin: tr("commsTplCheckin"),
            ping_checkout: tr("commsTplCheckout"),
            ack_request: tr("commsTplAck"),
          };
          const allTpls = Object.values(tplMap);
          if (!inp.value.trim() || allTpls.includes(inp.value.trim())) {
            inp.value = tplMap[nextKind] || "";
          }
        }
        syncCommsUI();
      });
    });
    document.querySelectorAll("#commsAudienceGroup .comms-pill").forEach((b) => {
      b.addEventListener("click", () => {
        state.commsAudience = b.dataset.aud || "all";
        syncCommsUI();
      });
    });
    $("commsEmpSearch")?.addEventListener("input", renderCommsChecklist);
    $("btnCommsPickAll")?.addEventListener("click", () => {
      state.commsSelectedIds = (state.data?.rows || []).filter((r) => r.user.is_linked).map((r) => Number(r.user.id));
      syncCommsUI();
    });
    $("btnCommsPickNone")?.addEventListener("click", () => {
      state.commsSelectedIds = [];
      syncCommsUI();
    });
    $("btnCommsSend")?.addEventListener("click", sendCommsBroadcast);
    $("btnRefreshCommsHistory")?.addEventListener("click", loadCommsHistory);
    $("btnRefreshActivity")?.addEventListener("click", loadActivityFeed);
    $("activitySearchInput")?.addEventListener("input", renderActivityFeed);

    // Modal controls
    document.querySelectorAll("#modalStatusGrid .st-choice").forEach((b) => {
      b.addEventListener("click", () => {
        if (!state.editing) return;
        state.editing.status = b.dataset.status;
        document.querySelectorAll("#modalStatusGrid .st-choice").forEach((x) => x.classList.toggle("active", x === b));
        updateModalPreview();
      });
    });
    document.querySelectorAll("#modalArrivalModeGrid .arr-choice").forEach((b) => {
      b.addEventListener("click", () => {
        if (!state.editing) return;
        state.editing.arrivalMode = b.dataset.amode || "none";
        syncModalArrivalUI();
        updateModalPreview();
      });
    });
    document.querySelectorAll("#modalArrExactChips .q-min").forEach((b) => {
      b.addEventListener("click", () => {
        if ($("modalArrExact")) $("modalArrExact").value = b.dataset.hm || "09:00";
        updateModalPreview();
      });
    });
    document.querySelectorAll("#modalArrRangeChips .q-min").forEach((b) => {
      b.addEventListener("click", () => {
        if ($("modalArrStart")) $("modalArrStart").value = b.dataset.start || "09:00";
        if ($("modalArrEnd")) $("modalArrEnd").value = b.dataset.end || "10:00";
        updateModalPreview();
      });
    });
    document.querySelectorAll("#modalDepChips .q-min").forEach((b) => {
      b.addEventListener("click", () => {
        if (!$("modalDepTime")) return;
        const val = b.dataset.dep || "";
        if (val === "now") {
          $("modalDepTime").value = state.data?.period?.now_hm || new Date().toTimeString().slice(0, 5);
        } else {
          $("modalDepTime").value = val;
        }
        updateModalPreview();
      });
    });
    document.querySelectorAll(".quick-mins .q-min[data-min]").forEach((b) => {
      b.addEventListener("click", () => {
        $("modalDeductedMin").value = b.dataset.min;
        updateModalPreview();
      });
    });
    $("modalDeductedMin")?.addEventListener("input", updateModalPreview);
    $("modalWorkedOverride")?.addEventListener("input", updateModalPreview);
    $("modalArrExact")?.addEventListener("input", updateModalPreview);
    $("modalArrStart")?.addEventListener("input", updateModalPreview);
    $("modalDepTime")?.addEventListener("input", updateModalPreview);
    $("btnCloseModal")?.addEventListener("click", closeModal);
    $("btnModalCancel")?.addEventListener("click", closeModal);
    $("btnModalSave")?.addEventListener("click", saveModalEdit);
    $("btnModalReset")?.addEventListener("click", resetModalDay);
    $("modalBackdrop")?.addEventListener("click", (e) => { if (e.target === $("modalBackdrop")) closeModal(); });

    // Custom Confirm / Prompt Dialog controls
    const cancelDialog = () => {
      const isPrompt = !$("adminDialogInputWrap")?.classList.contains("hidden");
      closeAdminDialog(isPrompt ? null : false);
    };
    const confirmDialog = () => {
      const isPrompt = !$("adminDialogInputWrap")?.classList.contains("hidden");
      closeAdminDialog(isPrompt ? ($("adminDialogInput")?.value ?? "") : true);
    };
    $("btnCloseAdminDialog")?.addEventListener("click", cancelDialog);
    $("btnAdminDialogCancel")?.addEventListener("click", cancelDialog);
    $("btnAdminDialogConfirm")?.addEventListener("click", confirmDialog);
    $("adminDialogBackdrop")?.addEventListener("click", (e) => {
      if (e.target === $("adminDialogBackdrop")) cancelDialog();
    });
    $("adminDialogInput")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") { e.preventDefault(); confirmDialog(); }
      else if (e.key === "Escape") { e.preventDefault(); cancelDialog(); }
    });

    // Inline HTML Report Preview Modal controls
    $("btnCloseReportPreview")?.addEventListener("click", closeReportPreview);
    $("reportPreviewBackdrop")?.addEventListener("click", (e) => {
      if (e.target === $("reportPreviewBackdrop")) closeReportPreview();
    });
    $("btnPrintPreviewFrame")?.addEventListener("click", () => {
      try { $("reportPreviewFrame")?.contentWindow?.print(); } catch (_) {}
    });

    // Presence clear-all & auto-clear schedule modal controls
    $("btnClearAllPresence")?.addEventListener("click", clearAllPresence);
    $("btnAutoClearSettings")?.addEventListener("click", openAutoClearModal);
    $("btnCloseAutoClear")?.addEventListener("click", closeAutoClearModal);
    $("btnCancelAutoClear")?.addEventListener("click", closeAutoClearModal);
    $("btnSaveAutoClear")?.addEventListener("click", saveAutoClear);
    $("autoClearModalBackdrop")?.addEventListener("click", (e) => {
      if (e.target === $("autoClearModalBackdrop")) closeAutoClearModal();
    });
    document.querySelectorAll("#autoClearTimeChips .q-min").forEach((b) => {
      b.addEventListener("click", () => {
        if ($("inpAutoClearTime")) $("inpAutoClearTime").value = b.dataset.actime || "22:00";
      });
    });
    document.querySelectorAll("#autoClearScopeGroup .ac-scope-btn").forEach((b) => {
      b.addEventListener("click", () => {
        state.autoClearScope = b.dataset.scope === "selected" ? "selected" : "all";
        syncAutoClearModalUI();
      });
    });
    $("btnAcEmpAll")?.addEventListener("click", () => {
      state.autoClearUserIds = (state.data?.rows || []).map((r) => Number(r.user.id));
      renderAutoClearEmpList();
    });
    $("btnAcEmpNone")?.addEventListener("click", () => {
      state.autoClearUserIds = [];
      renderAutoClearEmpList();
    });

    // Add Employee modal controls
    $("btnAddEmployee")?.addEventListener("click", openAddUserModal);
    $("btnCloseAddUser")?.addEventListener("click", closeAddUserModal);
    $("btnCancelAddUser")?.addEventListener("click", closeAddUserModal);
    $("btnSaveAddUser")?.addEventListener("click", saveAddUser);
    $("addUserModalBackdrop")?.addEventListener("click", (e) => {
      if (e.target === $("addUserModalBackdrop")) closeAddUserModal();
    });
    $("inpNewUserName")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") saveAddUser();
    });

    // Password login
    const doPasswordLogin = async () => {
      state.password = ($("adminPasswordInput")?.value || "").trim();
      if (!state.password) return;
      try {
        await loadTimesheet();
      } catch (_) {}
    };
    $("btnPasswordLogin")?.addEventListener("click", doPasswordLogin);
    $("adminPasswordInput")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") { e.preventDefault(); doPasswordLogin(); }
    });
  }

  async function bootstrap() {
    if (tg) { try { tg.ready(); tg.expand(); } catch (_) {} }
    try {
      const savedTheme = localStorage.getItem("tt_admin_theme");
      if (savedTheme === "dark") applyTheme("dark");
      const savedLang = localStorage.getItem("tt_admin_lang");
      if (savedLang && ADMIN_I18N[savedLang]) state.lang = savedLang;
    } catch (_) {}

    const params = new URLSearchParams(window.location.search);
    const urlToken = params.get("token");
    if (urlToken) {
      state.token = urlToken;
      // Remove token from address bar & browser history immediately
      try {
        params.delete("token");
        const cleanQs = params.toString();
        const cleanUrl = window.location.pathname + (cleanQs ? `?${cleanQs}` : "") + window.location.hash;
        window.history.replaceState(null, "", cleanUrl);
      } catch (_) {}
    }

    initPeriodInputs();
    bindEvents();
    applyStaticTranslations();

    try {
      await loadTimesheet();
    } catch (_) {
      // Auth gate already shown
    }
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
