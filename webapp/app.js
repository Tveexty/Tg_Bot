(() => {
  "use strict";

  const I18N = {
    ru: {
      pageTitle: "TimeTrack — Учёт рабочего времени",
      brandSub: "Учёт рабочего времени",
      tgOnlyTitle: "Откройте через Telegram",
      tgOnlyDesc: "TimeTrack Mini App работает внутри Telegram-бота @CroweTime_bot. Откройте бота и нажмите кнопку запуска приложения для синхронизации рабочего времени.",
      tgOnlyBotBtn: "Открыть @CroweTime_bot",
      greetPrefix: "Привет,",
      roleAdmin: "Администратор",
      roleEmployee: "Сотрудник",
      navHome: "Главная",
      navCal: "Календарь",
      navOffice: "В офисе",
      navProfile: "Профиль",

      onbTitle: "Добро пожаловать!",
      onbSubtitle: "Выберите язык и представьтесь, чтобы отмечать отпуск, больничный, удалёнку и выходы.",
      onbNameLabel: "Имя и Фамилия",
      onbNamePlaceholder: "Максим Кистол",
      onbNameError: "Введите Имя и Фамилию через пробел (минимум 2 слова).",
      onbContinue: "Продолжить",
      onbVerifyLabel: "Проверьте введённое ФИО",
      onbVerifyHint: "Если допустили опечатку — нажмите «Изменить».",
      onbEdit: "Изменить",
      onbConfirm: "Подтвердить",
      onbClaimLabel: "Вы уже есть в базе данных?",
      onbClaimPromptSingle: "В базе данных уже есть профиль {name} (с {date}). Это вы?",
      onbClaimPromptMulti: "В базе данных найдены похожие профили. Выберите свой, если это вы, или создайте новый:",
      onbClaimYesBtn: "Да, это я — {name}",
      onbClaimSince: "с {date}",
      onbClaimCreateNew: "Нет, создать новый профиль",
      onbClaimBack: "← Изменить ФИО",

      todayKicker: "Статус на сегодня:",
      statusDefaultSub: "Полный рабочий день ({h} ч) засчитывается автоматически",
      statusDeductedSub: "Вычет личных выходов: −{ded} ч · из нормы {h} ч",
      statusRemoteSub: "Удалённая работа · полный рабочий день ({h} ч)",
      statusBeforeStartSub: "Начало рабочего дня в {start} · норма {h} ч",
      statusLiveAutoSub: "С {start} (авто) · норма дня {h} ч",
      statusLiveArrSub: "На месте с {time} · норма дня {h} ч",
      statusLiveDedSub: "С {start} · вычет −{ded} ч · план {plan} ч",
      statusLivePausedSub: "На паузе (личный выход) · норма {h} ч",
      statusCompletedSub: "Рабочий день завершён · засчитано {worked} ч",
      statusRemoteLiveSub: "Удалённо с {start} · норма дня {h} ч",
      statusConcediuSub: "Отпуск · нерабочий день (0 ч)",
      statusMedicalSub: "Больничный лист · нерабочий день (0 ч)",
      statusDayOffSub: "Выходной день",
      statusAbsentSub: "Отсутствие",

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

      openExitKicker: "Вы сейчас вне офиса",
      openExitPersonal: "По личным делам",
      openExitBusiness: "По рабочим делам",
      openExitMeta: "С {hm} · прошло {dur}",
      openExitHint: "Нажмите «Вернуться», когда придёте обратно — фактическое время отсутствия сохранится.",
      btnReturnOffice: "Вернулся в офис",

      todayStatusHint: "Отмечайте приход и уход здесь — рабочее время дня считается автоматически.",
      lblActionsKicker: "Отметить отсутствие или режим",
      lblActionsDesc: "Выберите нужный пункт, чтобы быстро отметить даты или выход в табеле.",
      titleConcediu: "Отпуск",
      subConcediu: "Выберите день или период отдыха",
      titleMedical: "Больничный",
      subMedical: "Отметьте дни болезни в табеле",
      titleRemote: "Удалёнка",
      subRemote: "Работа из дома — полный день",
      titleExit: "Выход из офиса",
      subExit: "Отметьте уход и возврат в офис",
      lblTodayExits: "Выходы из офиса сегодня",
      todayExitsDesc: "Когда вернётесь — нажмите «Вернуться», чтобы сохранить фактическое время отсутствия.",
      lblMyLeavesTitle: "Мои записи и отпуска",
      myLeavesDesc: "Запланированные отпуска, больничные и удалёнка. Любую запись можно удалить.",
      calGridHint: "Нажмите на любой день, чтобы увидеть часы или быстро отметить статус.",
      officeRosterDesc: "Переключайте статусы ниже, чтобы отметить приход или завершить день.",
      profNormDesc: "В рабочие дни норма засчитывается автоматически, а личные выходы вычитаются.",
      emptyLeaves: "Запланированных записей пока нет.",
      deleteBtn: "Удалить",
      returnBtn: "Вернуться",
      returnedPillFmt: "✓ {hm}",
      exitAwayInProgress: "в процессе",

      btnHeaderAssistant: "Помощник",
      assistantSheetTitle: "Помощник",
      assistantSheetSub: "Напишите или продиктуйте — помощник сам оформит отпуск, удалёнку или выход",
      assistantInputPh: "Например: ухожу в отпуск с завтрашнего дня до следующего понедельника",
      assistantWelcome: "Привет! Напишите или продиктуйте голосом, что нужно отметить — отпуск, удалёнку, выход из офиса или возврат.",
      assistantThinking: "Выполняю запрос...",
      assistantClearAria: "Очистить историю",
      assistantCleared: "Память помощника очищена",
      voiceStartAria: "Голосовой ввод",
      voiceStopAria: "Остановить запись",
      voiceCancelAria: "Отменить запись",
      voiceStarting: "Подключаю микрофон…",
      voiceListening: "Слушаю… нажмите для отправки",
      voiceTranscribing: "Распознаю голос…",
      voicePreviewLabel: "Вы говорите",
      voicePreviewPlaceholder: "Говорите команду — переведу в текст и отправлю…",
      voicePermDenied: "Нет доступа к микрофону в Mini App — разрешите микрофон или отправьте голосовое прямо в чат @CroweTime_bot.",
      voiceNoSpeech: "Речь не распознана — попробуйте сказать чуть громче",
      voiceNotSupported: "Микрофон недоступен в этом окне — отправьте голосовое сообщение прямо в чат @CroweTime_bot.",
      voiceNeedApiKey: "Для голосового ввода на сервере не настроен GEMINI_API_KEY. Добавьте его в переменные окружения хостинга.",
      voiceError: "Не удалось распознать голос — попробуйте ещё раз или отправьте голосовое в чат @CroweTime_bot",
      assistantExamples: [
        "Ухожу в отпуск с завтрашнего дня до следующего понедельника",
        "Завтра работаю на удалёнке",
        "Вышел из офиса по мед. причинам",
        "Я вернулся в офис",
      ],

      kpiHours: "Часы",
      kpiConcediu: "Отпуск",
      kpiMedical: "Больн.",
      kpiRemote: "Удалёнка",
      legPresent: "Офис",
      legRemote: "Удалёнка",
      legConcediu: "Отпуск",
      legMedical: "Больничный",
      attendedKicker: "Пришёл в офис",
      attendedDaysVal: "{n} дн.",
      attendedOfPill: "из {total} раб. дн.",
      attendedSubCurrent: "Пройдено: {factH} ч · За весь месяц: {planD} дн. ({planH} ч)",
      attendedSubPast: "Итого за месяц: {factH} ч · Рабочих дней: {total}",
      monthSummaryFmt: "{attended} / {total} дн. · {planH} ч",
      dayDetailHoursFmt: "Засчитано: {worked} ч из {std} ч",
      dayDetailDedFmt: " · вычет −{ded} ч",

      officeTitle: "Кто сейчас в офисе",
      officeMetaFmt: "{dmy} · {hm} · В офисе {inOffice} из {total}",
      filterInOffice: "В офисе",
      filterRemote: "Удалёнка",
      filterOut: "Вышли",
      filterAway: "Отсутствуют",
      officeSearchPh: "Поиск по ФИО...",
      officeEmptyBucket: "В этой категории сейчас никого нет.",
      officeEmptySearch: "По запросу никого не найдено.",
      rosterBadgeInOffice: "В офисе",
      rosterBadgeOut: "Вышел",
      rosterSubInOffice: "В офисе · {h} ч",
      rosterSubDeducted: "В офисе · {h} ч (вычет −{ded} ч)",
      rosterSubRemote: "Удалённо · {h} ч",
      rosterSubOutPersonal: "С {hm} · личное ({dur})",
      rosterSubOutBusiness: "С {hm} · по работе",
      rosterAdminTag: "Админ",
      toastRosterRefreshed: "Список обновлён",

      btnCheckInOffice: "Присутствую на рабочем месте",
      arrivalSelfPill: "Приход зафиксирован: {time}",
      arrivalAdminPill: "Приход отмечен админом: {time}",
      dayDetailArrivalFmt: "Приход на работу: {time}",
      dayDetailArrivalAdminFmt: "Приход на работу: {time} (админ)",
      rosterMarkArrival: "Отметить",
      rosterNotMarked: "Приход не отмечен",
      rosterArrTag: "Приход: {time}",
      rosterArrAdminTag: "Приход: {time} (админ)",
      admArrSheetSub: "Укажите точное время прихода или период",
      lblAdmArrDate: "Дата",
      btnAdmArrExact: "Точное время",
      btnAdmArrRange: "Период прихода",
      lblAdmArrExactTime: "Во сколько пришёл сотрудник",
      btnAdmArrNowChip: "Сейчас",
      lblAdmArrFrom: "С",
      lblAdmArrTo: "По",
      lblAdmArrComment: "Комментарий (необязательно)",
      phAdmArrComment: "Например: пришёл в 9, заметили в 10...",
      btnSubmitAdminArrival: "Сохранить приход",
      btnClearAdminArrival: "Сбросить отметку прихода",
      invalidArrivalRange: "Конец периода должен быть позже начала",
      celebCheckIn: "Вы на рабочем месте!",
      celebAdminArrival: "Приход сотрудника отмечен!",
      toastArrivalCleared: "Отметка прихода сброшена",

      btnCheckOutOffice: "Я ушёл (завершить день)",
      btnUndoCheckOut: "Я вернулся в офис (продолжить)",
      departureSelfPill: "Уход зафиксирован: {time}",
      departureAdminPill: "Уход отмечен админом: {time}",
      departureAutoPill: "Авто-завершение: {time}",
      todaySessionsLabel: "Интервалы: {intervals}",
      dayDetailSessionsFmt: "Интервалы в офисе: {intervals}",
      statusDepartedSub: "Рабочий день завершён в {time} · засчитано {worked} ч",
      statusOvertimeSub: "Сверх нормы ({h} ч) · работает с {start}",
      celebCheckOut: "Хорошего отдыха! Уход зафиксирован",
      toastPresenceRestored: "Возврат в офис зафиксирован",

      filterDeparted: "Ушли",
      rosterBadgeDeparted: "Ушёл",
      rosterDepTag: "Ушёл: {time}",
      rosterDepAdminTag: "Ушёл: {time} (админ)",
      rosterDepAutoTag: "Ушёл: {time} (авто)",
      rosterClearBtn: "Убрать ✕",
      rosterRestoreBtn: "Вернуть",
      btnRosterClearAll: "🧹 Убрать у всех",
      btnRosterAutoClearOn: "⏰ Авто-сброс: {time} ({scope})",
      btnRosterAutoClearOff: "⏰ Авто-сброс: выкл",
      acScopeAllShort: "Все",
      acScopeSelShort: "{n} сотр.",
      confirmRosterClearAll: "Убрать присутствие у всех ({count} сотр.)? Отработанные часы дня сохранятся.",
      toastAllCleared: "Присутствие снято у {count} сотр.",
      toastNoneActive: "Сейчас в офисе никого нет",
      admClearOneSub: "Если сотрудник ушёл и забыл отметиться — укажите время ухода",
      lblAdmClearOneTime: "Во сколько ушёл сотрудник",
      admClearOneHint: "Сотрудник исчезнет из списка «В офисе», при этом его отработанные часы за день сохранятся в отчёте.",
      btnSubmitAdminClearOne: "Убрать присутствие",
      toastOneCleared: "Присутствие снято: {name}",
      toastOneRestored: "Сотрудник возвращён: {name}",
      admAutoClearTitle: "Авто-сброс присутствия",
      admAutoClearSub: "Ежедневное снятие присутствия для тех, кто забыл отметить уход",
      lblAdmAutoClearEnabled: "Автоматически каждый день",
      lblAdmAutoClearTime: "Во сколько запускать авто-сброс",
      lblAdmAutoClearScope: "Кому применять авто-сброс",
      btnAdmAutoClearAll: "Все сотрудники",
      btnAdmAutoClearSelected: "Определённые",
      admAcEmpCountFmt: "Выбрано: {n}",
      btnAdmAcSelectAll: "Всех",
      btnAdmAcClearAll: "Снять",
      errAcSelectEmployee: "Выберите хотя бы одного сотрудника",
      admAutoClearHint: "Те, кто работает после 18:00 и сам нажмёт «Я ушёл», сохранят своё точное время. В выбранное время авто-сброс уберёт только тех, кто забыл отметиться.",
      btnSubmitAdminAutoClear: "Сохранить расписание",
      toastAutoClearSaved: "Расписание авто-сброса сохранено!",

      profMemberSince: "С {date}",
      profTodayKicker: "Сегодня",
      profGoHome: "На главную ›",
      profTodayHoursFmt: "{worked} / {norm} ч",
      profTodayDetailArrival: "Приход: {time}",
      profTodayDetailDeparted: "Завершён в {time}",
      profTodayDetailOut: "Вне офиса с {time}",
      profTodayDetailAuto: "По графику с {start}",
      profTodayDetailWeekend: "Выходной день",
      profStatsTitle: "Моя статистика",
      profProgressLabel: "Отработано за месяц",
      profProgressValFmt: "{worked} ч / {total} ч ({pct}%)",
      profBalanceOnTrack: "По норме",
      profBalanceFmt: "{sign}{val} к норме",
      profKpiOfficeLbl: "В офисе",
      profKpiRemoteLbl: "Удалёнка",
      profKpiRemoteSub: "за этот месяц",
      profKpiLeaveLbl: "Отпуск / Больн.",
      profKpiLeaveSub: "дн. в месяце",
      profKpiAvgArrLbl: "Средний приход",
      profKpiAvgArrSub: "по {n} отм.",
      profKpiAvgArrEmpty: "нет отметок",
      profLblExitsMonth: "Выходы из офиса (месяц)",
      profExitsBreakdown: "{total} ({personal} личн. · {business} раб.)",
      profLblDeductedMonth: "Вычеты за месяц",
      profLblYearTotals: "За {year} год",
      profYearTotalsFmt: "Отп. {vac} · Бол. {med} · Уд. {rem}",
      profUpcomingTitle: "Ближайшие записи",
      profUpcomingSub: "Отпуск, больничный и запланированная удалёнка",
      profUpcomingEmpty: "На ближайшее время отсутствий не запланировано",
      btnProfOpenCalendar: "Открыть календарь и записи",
      profLangTitle: "Язык и оформление",
      profLangSub: "Мгновенно синхронизируется с Telegram-ботом",
      profThemeLabel: "Тема приложения",
      profThemeDark: "Тёмная",
      profThemeLight: "Светлая",
      profNormTitle: "График и правила учёта",
      profLblNorm: "Норма по умолчанию",
      profLblHours: "Рабочий график",
      profLblLunch: "Обеденный перерыв",
      profLunchFmt: "{min} мин",
      profLblTz: "Часовой пояс",
      profLblBot: "Telegram-бот",
      adminPromoTitle: "Веб-Админка табеля",
      adminPromoSub: "Ручное редактирование дней/часов и выгрузка 2 форматов Excel",
      btnOpenAdmin: "Открыть Веб-Админку",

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

      exitSheetTitle: "Выход из офиса",
      exitSheetSub: "Выберите причину выхода из офиса",
      badgeExitBusiness: "{h}ч сохраняется",
      titleExitBusiness: "По рабочим делам",
      descExitBusiness: "Фиксируется в логах, часы не вычитаются",
      badgeExitPersonal: "Вычет часов",
      titleExitPersonal: "По личным делам",
      descExitPersonal: "Время отсутствия вычитается из дня",
      pmodeHours: "Часы",
      pmodeInterval: "Интервал",
      pmodeNow: "Сейчас",
      lblExitFrom: "Выход",
      lblExitTo: "Возврат",
      invalidInterval: "Время возврата должно быть позже выхода",
      netPreview: "Итого за день: {net} ч",
      personalNowHint: "Зафиксируем время выхода сейчас. Когда вернётесь — нажмите «Вернулся в офис», и время вычтется автоматически.",
      lblExitComment: "Комментарий (необязательно)",
      phExitComment: "Встреча с клиентом, банк, поликлиника...",
      btnSubmitExit: "Зафиксировать выход",

      exitBusinessTag: "0ч вычет",
      exitPersonalTag: "вычет",

      homeKpiHoursLbl: "Часы",
      homeKpiDaysLbl: "Офис / Уд.",
      homeKpiDaysSub: "дней",
      homeKpiDeductLbl: "Вычеты",
      homeKpiDeductSub: "личные",
      homeKpiExtraLbl: "Extra",
      homeKpiExtraSub: "сверх нормы",
      homeKpiTodayFmt: "сегодня: {v}",
      todayExitsEmpty: "Выходов сегодня не было",
      assistantExamplesAria: "Быстрые команды",
      btnRosterBroadcast: "📣 Написать / Пинг",
      rosterPingBtn: "🔔",
      admBcTitle: "📣 Сообщение / Пинг",
      admBcSub: "Отправится сотрудникам через Telegram-бота",
      lblAdmBcKind: "Тип",
      lblAdmBcAudience: "Кому",
      lblAdmBcMessage: "Текст",
      admBcMessagePh: "Введите текст сообщения...",
      admBcKindMsg: "💬 Сообщение",
      admBcKindIn: "🔔 Приход",
      admBcKindOut: "🌙 Уход",
      admBcKindAck: "✅ Подтв.",
      admBcAudAll: "Все",
      admBcAudNotIn: "Не отметились",
      admBcAudOffice: "В офисе",
      admBcAudRemote: "Удалённо",
      admBcAudOut: "Вышли",
      btnSubmitAdmBc: "📨 Отправить",
      admBcTplIn: "Доброе утро! Пожалуйста, отметьте приход в офис или работу удалённо.",
      admBcTplOut: "Рабочий день завершается. Вы ещё работаете или уже ушли?",
      admBcTplAck: "Пожалуйста, подтвердите ознакомление с сообщением.",
      admBcErrEmpty: "Введите текст сообщения",
      admBcSentToast: "Отправлено: {sent}/{total}",
      unitH: "ч",
      unitMin: "мин",
      presets: ["30м", "1ч", "1.5ч", "2ч", "3ч"],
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
      pageTitle: "TimeTrack — Evidența timpului de lucru",
      brandSub: "Evidența timpului de lucru",
      tgOnlyTitle: "Deschideți prin Telegram",
      tgOnlyDesc: "Aplicația TimeTrack Mini App funcționează în interiorul botului @CroweTime_bot. Deschideți botul și apăsați butonul aplicației pentru sincronizare.",
      tgOnlyBotBtn: "Deschide @CroweTime_bot",
      greetPrefix: "Salut,",
      roleAdmin: "Administrator",
      roleEmployee: "Angajat",
      navHome: "Acasă",
      navCal: "Calendar",
      navOffice: "La oficiu",
      navProfile: "Profil",

      onbTitle: "Bine ați venit!",
      onbSubtitle: "Alegeți limba și introduceți numele pentru a marca concedii, distanță și ieșiri.",
      onbNameLabel: "Nume și Prenume",
      onbNamePlaceholder: "Ion Popescu",
      onbNameError: "Introduceți Numele și Prenumele separate prin spațiu.",
      onbContinue: "Continuă",
      onbVerifyLabel: "Verificați numele introdus",
      onbVerifyHint: "Ați găsit o greșeală? Apăsați «Modifică».",
      onbEdit: "Modifică",
      onbConfirm: "Confirmă",
      onbClaimLabel: "Sunteți deja în baza de date?",
      onbClaimPromptSingle: "În baza de date există deja profilul {name} (din {date}). Sunteți dvs.?",
      onbClaimPromptMulti: "În baza de date au fost găsite profiluri similare. Selectați-l pe al dvs. sau creați unul nou:",
      onbClaimYesBtn: "Da, sunt eu — {name}",
      onbClaimSince: "din {date}",
      onbClaimCreateNew: "Nu, creează profil nou",
      onbClaimBack: "← Modifică numele",

      todayKicker: "Statusul pentru azi:",
      statusDefaultSub: "Ziua completă ({h} h) se calculează automat",
      statusDeductedSub: "Deducere ieșiri personale: −{ded} h · din {h} h",
      statusRemoteSub: "Lucru la distanță · zi completă ({h} h)",
      statusBeforeStartSub: "Începutul zilei la {start} · normă {h} h",
      statusLiveAutoSub: "De la {start} (auto) · normă {h} h",
      statusLiveArrSub: "La locul de muncă de la {time} · normă {h} h",
      statusLiveDedSub: "De la {start} · deducere −{ded} h · plan {plan} h",
      statusLivePausedSub: "Pe pauză (ieșire personală) · normă {h} h",
      statusCompletedSub: "Ziua de lucru s-a încheiat · calculat {worked} h",
      statusRemoteLiveSub: "La distanță de la {start} · normă {h} h",
      statusConcediuSub: "Concediu · zi nelucrătoare (0 h)",
      statusMedicalSub: "Concediu medical · zi nelucrătoare (0 h)",
      statusDayOffSub: "Zi liberă (weekend)",
      statusAbsentSub: "Absență",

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

      openExitKicker: "Sunteți plecat din oficiu",
      openExitPersonal: "Motive personale",
      openExitBusiness: "În interes de serviciu",
      openExitMeta: "De la {hm} · au trecut {dur}",
      openExitHint: "Apăsați «Revin» când vă întoarceți — durata reală a absenței se va salva.",
      btnReturnOffice: "Am revenit la oficiu",

      todayStatusHint: "Marcați sosirea și plecarea aici — orele zilei se calculează automat.",
      lblActionsKicker: "Marchează absență sau regim",
      lblActionsDesc: "Alegeți opțiunea dorită pentru a înregistra datele sau o ieșire din oficiu.",
      titleConcediu: "Concediu",
      subConcediu: "Alegeți o zi sau o perioadă",
      titleMedical: "Concediu medical",
      subMedical: "Marcați zilele de boală în pontaj",
      titleRemote: "Lucru la distanță",
      subRemote: "Lucru de acasă — zi completă",
      titleExit: "Ies din oficiu",
      subExit: "Marcați plecarea și revenirea",
      lblTodayExits: "Ieșiri din oficiu azi",
      todayExitsDesc: "Când reveniți, apăsați «Revin» pentru a păstra durata reală a absenței.",
      lblMyLeavesTitle: "Înregistrările mele",
      myLeavesDesc: "Concedii, medicale și zile la distanță planificate. Orice intrare poate fi ștearsă.",
      calGridHint: "Apăsați pe orice zi pentru detalii sau pentru a seta rapid statusul.",
      officeRosterDesc: "Schimbați filtrele de mai jos pentru a marca sosirea sau a încheia ziua.",
      profNormDesc: "În zilele lucrătoare norma se calculează automat, iar ieșirile personale se scad.",
      emptyLeaves: "Nu aveți înregistrări planificate.",
      deleteBtn: "Șterge",
      returnBtn: "Revin",
      returnedPillFmt: "✓ {hm}",
      exitAwayInProgress: "în curs",

      btnHeaderAssistant: "Asistent",
      assistantSheetTitle: "Asistent",
      assistantSheetSub: "Scrieți sau dictați vocal — asistentul setează concediul, distanța sau ieșirea",
      assistantInputPh: "De ex.: merg în concediu de mâine până lunea viitoare",
      assistantWelcome: "Salut! Scrieți sau dictați vocal ce trebuie marcat — concediu, lucru la distanță, ieșire din oficiu sau revenire.",
      assistantThinking: "Procesez cererea...",
      assistantClearAria: "Șterge istoricul",
      assistantCleared: "Memoria asistentului a fost ștearsă",
      voiceStartAria: "Comandă vocală",
      voiceStopAria: "Oprește înregistrarea",
      voiceCancelAria: "Anulează înregistrarea",
      voiceStarting: "Conectez microfonul…",
      voiceListening: "Ascult… apăsați pentru trimitere",
      voiceTranscribing: "Recunosc vocea…",
      voicePreviewLabel: "Spuneți",
      voicePreviewPlaceholder: "Spuneți comanda — o transform în text și o trimit…",
      voicePermDenied: "Accesul la microfon a fost refuzat — permiteți microfonul sau trimiteți mesaj vocal direct în chat @CroweTime_bot.",
      voiceNoSpeech: "Nu s-a auzit nimic — încercați din nou",
      voiceNotSupported: "Microfonul nu este disponibil aici — trimiteți mesaj vocal direct în chat @CroweTime_bot.",
      voiceNeedApiKey: "GEMINI_API_KEY nu este configurat pe server pentru comanda vocală. Adăugați-l în variabilele de mediu.",
      voiceError: "Nu am putut recunoaște vocea — încercați din nou sau trimiteți mesaj vocal în chat @CroweTime_bot",
      assistantExamples: [
        "Merg în concediu de mâine până lunea viitoare",
        "Mâine lucrez la distanță",
        "Ies din oficiu la medic",
        "Am revenit la oficiu",
      ],

      kpiHours: "Ore",
      kpiConcediu: "Concediu",
      kpiMedical: "Medical",
      kpiRemote: "Distanță",
      legPresent: "Prezent",
      legRemote: "La distanță",
      legConcediu: "Concediu",
      legMedical: "Medical",
      attendedKicker: "Prezență la oficiu",
      attendedDaysVal: "{n} zile",
      attendedOfPill: "din {total} zile lucr.",
      attendedSubCurrent: "Până azi: {factH} h · Toată luna: {planD} zile ({planH} h)",
      attendedSubPast: "Total lună: {factH} h · Zile lucrătoare: {total}",
      monthSummaryFmt: "{attended} / {total} zile · {planH} h",
      dayDetailHoursFmt: "Calculat: {worked} h din {std} h",
      dayDetailDedFmt: " · deducere −{ded} h",

      officeTitle: "Cine este la oficiu azi",
      officeMetaFmt: "{dmy} · {hm} · La oficiu {inOffice} din {total}",
      filterInOffice: "La oficiu",
      filterRemote: "Distanță",
      filterOut: "Plecați",
      filterAway: "Absenți",
      officeSearchPh: "Caută angajat...",
      officeEmptyBucket: "Nu există angajați în această categorie.",
      officeEmptySearch: "Niciun angajat găsit.",
      rosterBadgeInOffice: "La oficiu",
      rosterBadgeOut: "Plecat",
      rosterSubInOffice: "La oficiu · {h} h",
      rosterSubDeducted: "La oficiu · {h} h (deducere −{ded} h)",
      rosterSubRemote: "La distanță · {h} h",
      rosterSubOutPersonal: "De la {hm} · personal ({dur})",
      rosterSubOutBusiness: "De la {hm} · serviciu",
      rosterAdminTag: "Admin",
      toastRosterRefreshed: "Lista a fost actualizată",

      btnCheckInOffice: "Sunt prezent la locul de muncă",
      arrivalSelfPill: "Sosire înregistrată: {time}",
      arrivalAdminPill: "Sosire marcată de admin: {time}",
      dayDetailArrivalFmt: "Sosire la oficiu: {time}",
      dayDetailArrivalAdminFmt: "Sosire la oficiu: {time} (admin)",
      rosterMarkArrival: "Marchează",
      rosterNotMarked: "Sosire nemarcată",
      rosterArrTag: "Sosire: {time}",
      rosterArrAdminTag: "Sosire: {time} (admin)",
      admArrSheetSub: "Alegeți ora exactă sau intervalul sosirii",
      lblAdmArrDate: "Data",
      btnAdmArrExact: "Oră exactă",
      btnAdmArrRange: "Interval sosire",
      lblAdmArrExactTime: "La ce oră a venit angajatul",
      btnAdmArrNowChip: "Acum",
      lblAdmArrFrom: "De la",
      lblAdmArrTo: "Până la",
      lblAdmArrComment: "Comentariu (opțional)",
      phAdmArrComment: "De ex.: a venit la 9, observat la 10...",
      btnSubmitAdminArrival: "Salvează sosirea",
      btnClearAdminArrival: "Șterge marcarea sosirii",
      invalidArrivalRange: "Sfârșitul intervalului trebuie să fie după început",
      celebCheckIn: "Prezență confirmată!",
      celebAdminArrival: "Sosirea angajatului a fost salvată!",
      toastArrivalCleared: "Marcarea sosirii a fost ștearsă",

      btnCheckOutOffice: "Am plecat (încheie ziua)",
      btnUndoCheckOut: "Am revenit la oficiu (continuă)",
      departureSelfPill: "Plecare înregistrată: {time}",
      departureAdminPill: "Plecare marcată de admin: {time}",
      departureAutoPill: "Auto-încheiere: {time}",
      todaySessionsLabel: "Intervale: {intervals}",
      dayDetailSessionsFmt: "Intervale în oficiu: {intervals}",
      statusDepartedSub: "Ziua încheiată la {time} · calculat {worked} h",
      statusOvertimeSub: "Peste program ({h} h) · lucrează de la {start}",
      celebCheckOut: "Seară frumoasă! Plecare înregistrată",
      toastPresenceRestored: "Revenirea la oficiu a fost înregistrată",

      filterDeparted: "Plecați",
      rosterBadgeDeparted: "Plecat",
      rosterDepTag: "Plecat: {time}",
      rosterDepAdminTag: "Plecat: {time} (admin)",
      rosterDepAutoTag: "Plecat: {time} (auto)",
      rosterClearBtn: "Elimină ✕",
      rosterRestoreBtn: "Revino",
      btnRosterClearAll: "🧹 Elimină toți",
      btnRosterAutoClearOn: "⏰ Auto-reset: {time} ({scope})",
      btnRosterAutoClearOff: "⏰ Auto-reset: oprit",
      acScopeAllShort: "Toți",
      acScopeSelShort: "{n} ang.",
      confirmRosterClearAll: "Eliminați prezența pentru toți ({count} angajați)? Orele lucrate se păstrează.",
      toastAllCleared: "Prezența eliminată pentru {count} angajați",
      toastNoneActive: "Nimeni nu este activ acum",
      admClearOneSub: "Dacă angajatul a plecat și a uitat să marcheze — alegeți ora plecării",
      lblAdmClearOneTime: "La ce oră a plecat angajatul",
      admClearOneHint: "Angajatul va fi scos din lista «În oficiu», iar orele lucrate ale zilei rămân în raport.",
      btnSubmitAdminClearOne: "Elimină prezența",
      toastOneCleared: "Prezență eliminată: {name}",
      toastOneRestored: "Prezență restabilită: {name}",
      admAutoClearTitle: "Auto-eliminare prezență",
      admAutoClearSub: "Curățare zilnică pentru cei care au uitat să marcheze plecarea",
      lblAdmAutoClearEnabled: "Automat în fiecare zi",
      lblAdmAutoClearTime: "Ora zilnică de resetare",
      lblAdmAutoClearScope: "Pentru cine se aplică",
      btnAdmAutoClearAll: "Toți angajații",
      btnAdmAutoClearSelected: "Anumiți angajați",
      admAcEmpCountFmt: "Selectați: {n}",
      btnAdmAcSelectAll: "Toți",
      btnAdmAcClearAll: "Nimeni",
      errAcSelectEmployee: "Selectați cel puțin un angajat",
      admAutoClearHint: "Cei care lucrează după 18:00 și apasă singuri «Am plecat» își păstrează ora exactă. La ora setată vor fi curățați doar cei care au uitat.",
      btnSubmitAdminAutoClear: "Salvează programul",
      toastAutoClearSaved: "Programul auto-reset a fost salvat!",

      profMemberSince: "Din {date}",
      profTodayKicker: "Astăzi",
      profGoHome: "Acasă ›",
      profTodayHoursFmt: "{worked} / {norm} h",
      profTodayDetailArrival: "Sosire: {time}",
      profTodayDetailDeparted: "Plecat la {time}",
      profTodayDetailOut: "Ieșit din oficiu de la {time}",
      profTodayDetailAuto: "Conform programului de la {start}",
      profTodayDetailWeekend: "Zi liberă",
      profStatsTitle: "Statistica mea",
      profProgressLabel: "Lucrat în această lună",
      profProgressValFmt: "{worked} h / {total} h ({pct}%)",
      profBalanceOnTrack: "Conform normei",
      profBalanceFmt: "{sign}{val} față de normă",
      profKpiOfficeLbl: "În oficiu",
      profKpiRemoteLbl: "De acasă",
      profKpiRemoteSub: "în această lună",
      profKpiLeaveLbl: "Concediu / Med.",
      profKpiLeaveSub: "zile în lună",
      profKpiAvgArrLbl: "Sosire medie",
      profKpiAvgArrSub: "din {n} marcaje",
      profKpiAvgArrEmpty: "fără marcaje",
      profLblExitsMonth: "Ieșiri din oficiu (lună)",
      profExitsBreakdown: "{total} ({personal} pers. · {business} serv.)",
      profLblDeductedMonth: "Deduceri în lună",
      profLblYearTotals: "Total {year}",
      profYearTotalsFmt: "Conc. {vac} · Med. {med} · Rem. {rem}",
      profUpcomingTitle: "Înregistrări viitoare",
      profUpcomingSub: "Concediu, medical și lucru de acasă planificat",
      profUpcomingEmpty: "Nu aveți absențe planificate în perioada următoare",
      btnProfOpenCalendar: "Deschide calendarul și înregistrările",
      profLangTitle: "Limbă și aspect",
      profLangSub: "Se sincronizează instant cu botul Telegram",
      profThemeLabel: "Tema aplicației",
      profThemeDark: "Întunecată",
      profThemeLight: "Luminoasă",
      profNormTitle: "Program și reguli de evidență",
      profLblNorm: "Normă implicită",
      profLblHours: "Program",
      profLblLunch: "Pauză de masă",
      profLunchFmt: "{min} min",
      profLblTz: "Fus orar",
      profLblBot: "Bot Telegram",
      adminPromoTitle: "Web Admin Pontaj",
      adminPromoSub: "Editare manuală zile/ore și descărcare 2 rapoarte Excel",
      btnOpenAdmin: "Deschide Web Admin",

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

      exitSheetTitle: "Ies din oficiu",
      exitSheetSub: "Alegeți motivul ieșirii din oficiu",
      badgeExitBusiness: "{h}h se păstrează",
      titleExitBusiness: "În interes de serviciu",
      descExitBusiness: "Informativ în jurnal, orele nu se scad",
      badgeExitPersonal: "Se scad orele",
      titleExitPersonal: "Motive personale",
      descExitPersonal: "Orele lipsă se scad din ziua de lucru",
      pmodeHours: "Ore",
      pmodeInterval: "Interval",
      pmodeNow: "Acum",
      lblExitFrom: "Plecare",
      lblExitTo: "Revenire",
      invalidInterval: "Ora revenirii trebuie să fie după plecare",
      netPreview: "Total azi: {net} h",
      personalNowHint: "Înregistrăm ora ieșirii acum. Când reveniți, apăsați «Am revenit la oficiu» și orele se vor calcula automat.",
      lblExitComment: "Comentariu (opțional)",
      phExitComment: "Client, bancă, medic...",
      btnSubmitExit: "Înregistrează ieșirea",

      exitBusinessTag: "0h deducere",
      exitPersonalTag: "deducere",

      homeKpiHoursLbl: "Ore",
      homeKpiDaysLbl: "Oficiu / Dist.",
      homeKpiDaysSub: "zile",
      homeKpiDeductLbl: "Deduceri",
      homeKpiDeductSub: "personale",
      homeKpiExtraLbl: "Extra",
      homeKpiExtraSub: "peste normă",
      homeKpiTodayFmt: "azi: {v}",
      todayExitsEmpty: "Nu au fost ieșiri astăzi",
      assistantExamplesAria: "Comenzi rapide",
      btnRosterBroadcast: "📣 Mesaj / Ping",
      rosterPingBtn: "🔔",
      admBcTitle: "📣 Mesaj / Ping",
      admBcSub: "Se trimite angajaților prin botul Telegram",
      lblAdmBcKind: "Tip",
      lblAdmBcAudience: "Către",
      lblAdmBcMessage: "Text",
      admBcMessagePh: "Introduceți textul mesajului...",
      admBcKindMsg: "💬 Mesaj",
      admBcKindIn: "🔔 Sosire",
      admBcKindOut: "🌙 Plecare",
      admBcKindAck: "✅ Confirm.",
      admBcAudAll: "Toți",
      admBcAudNotIn: "Nemarcați",
      admBcAudOffice: "În oficiu",
      admBcAudRemote: "Distanță",
      admBcAudOut: "Ieșiți",
      btnSubmitAdmBc: "📨 Trimite",
      admBcTplIn: "Bună dimineața! Vă rugăm să marcați sosirea la oficiu sau munca la distanță.",
      admBcTplOut: "Ziua de lucru se încheie. Mai lucrați sau ați plecat deja?",
      admBcTplAck: "Vă rugăm să confirmați citirea mesajului.",
      admBcErrEmpty: "Introduceți textul mesajului",
      admBcSentToast: "Trimis: {sent}/{total}",
      unitH: "h",
      unitMin: "min",
      presets: ["30m", "1h", "1.5h", "2h", "3h"],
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
      pageTitle: "TimeTrack — Work Time Tracking",
      brandSub: "Work Time Tracking",
      tgOnlyTitle: "Open via Telegram",
      tgOnlyDesc: "TimeTrack Mini App runs inside @CroweTime_bot on Telegram. Open the bot and tap the app button to sync your work hours.",
      tgOnlyBotBtn: "Open @CroweTime_bot",
      greetPrefix: "Hi,",
      roleAdmin: "Administrator",
      roleEmployee: "Employee",
      navHome: "Home",
      navCal: "Calendar",
      navOffice: "In Office",
      navProfile: "Profile",

      onbTitle: "Welcome!",
      onbSubtitle: "Pick your language and enter your name to log vacation, sick leave, remote days, and exits.",
      onbNameLabel: "First and Last Name",
      onbNamePlaceholder: "John Smith",
      onbNameError: "Enter First and Last Name separated by a space.",
      onbContinue: "Continue",
      onbVerifyLabel: "Verify your full name",
      onbVerifyHint: "Found a typo? Tap «Edit».",
      onbEdit: "Edit",
      onbConfirm: "Confirm",
      onbClaimLabel: "Are you already in the database?",
      onbClaimPromptSingle: "Profile {name} (since {date}) already exists in the database. Is this you?",
      onbClaimPromptMulti: "Matching profiles were found in the database. Select yours to sign in, or create a new one:",
      onbClaimYesBtn: "Yes, that's me — {name}",
      onbClaimSince: "since {date}",
      onbClaimCreateNew: "No, create a new profile",
      onbClaimBack: "← Edit full name",

      todayKicker: "Status for today:",
      statusDefaultSub: "Full workday ({h} h) is credited automatically",
      statusDeductedSub: "Personal exit deduction: −{ded} h · of {h} h",
      statusRemoteSub: "Working remotely · full workday ({h} h)",
      statusBeforeStartSub: "Workday starts at {start} · norm {h} h",
      statusLiveAutoSub: "Since {start} (auto) · norm {h} h",
      statusLiveArrSub: "On site since {time} · norm {h} h",
      statusLiveDedSub: "Since {start} · −{ded} h ded. · plan {plan} h",
      statusLivePausedSub: "Paused (personal exit) · norm {h} h",
      statusCompletedSub: "Workday completed · credited {worked} h",
      statusRemoteLiveSub: "Remote since {start} · norm {h} h",
      statusConcediuSub: "Vacation · non-working day (0 h)",
      statusMedicalSub: "Sick leave · non-working day (0 h)",
      statusDayOffSub: "Weekend / Day off",
      statusAbsentSub: "Absent",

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

      openExitKicker: "Currently out of office",
      openExitPersonal: "Personal reasons",
      openExitBusiness: "Work business",
      openExitMeta: "Since {hm} · {dur} elapsed",
      openExitHint: "Tap «Return» when you're back — your actual time away will be saved.",
      btnReturnOffice: "Back in Office",

      todayStatusHint: "Check in and end your day here — daily work hours are tracked automatically.",
      lblActionsKicker: "Log leave, remote or exit",
      lblActionsDesc: "Pick an option below to schedule dates or log an office exit.",
      titleConcediu: "Vacation",
      subConcediu: "Pick a day or vacation range",
      titleMedical: "Sick Leave",
      subMedical: "Log sick days on your timesheet",
      titleRemote: "Remote Work",
      subRemote: "Work from home — full workday",
      titleExit: "Step Out",
      subExit: "Log stepping out & returning",
      lblTodayExits: "Office exits today",
      todayExitsDesc: "Tap «Return» when you get back so your actual time away is preserved.",
      lblMyLeavesTitle: "My leaves & remote entries",
      myLeavesDesc: "Scheduled vacation, sick leave, and remote days. You can remove any entry.",
      calGridHint: "Tap any day to see hours or quickly log a leave/remote status.",
      officeRosterDesc: "Switch status tabs below to mark arrivals or end someone's day.",
      profNormDesc: "Workdays credit the standard norm automatically; personal exits are deducted.",
      emptyLeaves: "No entries scheduled yet.",
      deleteBtn: "Remove",
      returnBtn: "Return",
      returnedPillFmt: "✓ {hm}",
      exitAwayInProgress: "away now",

      btnHeaderAssistant: "Assistant",
      assistantSheetTitle: "Assistant",
      assistantSheetSub: "Type or speak naturally — the assistant schedules vacation, remote days, or exits",
      assistantInputPh: "e.g., I'm taking vacation from tomorrow until next Monday",
      assistantWelcome: "Hi! Type or use the mic to tell me what to log — vacation, remote work, stepping out, or returning to the office.",
      assistantThinking: "Working on it...",
      assistantClearAria: "Clear history",
      assistantCleared: "Assistant memory cleared",
      voiceStartAria: "Voice command",
      voiceStopAria: "Stop recording",
      voiceCancelAria: "Cancel recording",
      voiceStarting: "Connecting microphone…",
      voiceListening: "Listening… tap mic to send",
      voiceTranscribing: "Transcribing voice…",
      voicePreviewLabel: "You're saying",
      voicePreviewPlaceholder: "Speak your command — I'll transcribe and send it…",
      voicePermDenied: "Mic access denied in Mini App — allow microphone or send a voice message directly to @CroweTime_bot.",
      voiceNoSpeech: "No speech detected — please try again",
      voiceNotSupported: "Microphone unavailable here — send a voice message directly to @CroweTime_bot.",
      voiceNeedApiKey: "GEMINI_API_KEY is not configured on the server for voice input. Add it to hosting environment variables.",
      voiceError: "Could not transcribe voice — try again or send a voice message to @CroweTime_bot",
      assistantExamples: [
        "I'm taking vacation from tomorrow until next Monday",
        "Working remote tomorrow",
        "Stepping out for a medical appointment",
        "I'm back in the office",
      ],

      kpiHours: "Hours",
      kpiConcediu: "Vacation",
      kpiMedical: "Sick",
      kpiRemote: "Remote",
      legPresent: "Present",
      legRemote: "Remote",
      legConcediu: "Vacation",
      legMedical: "Sick Leave",
      attendedKicker: "Office Attendance",
      attendedDaysVal: "{n} d.",
      attendedOfPill: "of {total} work days",
      attendedSubCurrent: "So far: {factH} h · Full month: {planD} d. ({planH} h)",
      attendedSubPast: "Month total: {factH} h · Work days: {total}",
      monthSummaryFmt: "{attended} / {total} d. · {planH} h",
      dayDetailHoursFmt: "Credited: {worked} h of {std} h",
      dayDetailDedFmt: " · deducted −{ded} h",

      officeTitle: "Who's in the Office",
      officeMetaFmt: "{dmy} · {hm} · {inOffice} of {total} in office",
      filterInOffice: "In Office",
      filterRemote: "Remote",
      filterOut: "Stepped Out",
      filterAway: "Away",
      officeSearchPh: "Search employee...",
      officeEmptyBucket: "No employees in this category right now.",
      officeEmptySearch: "No matching employees found.",
      rosterBadgeInOffice: "In Office",
      rosterBadgeOut: "Out",
      rosterSubInOffice: "In office · {h} h",
      rosterSubDeducted: "In office · {h} h (−{ded} h ded.)",
      rosterSubRemote: "Remote · {h} h",
      rosterSubOutPersonal: "Since {hm} · personal ({dur})",
      rosterSubOutBusiness: "Since {hm} · work business",
      rosterAdminTag: "Admin",
      toastRosterRefreshed: "Roster refreshed",

      btnCheckInOffice: "I'm Present at Workplace",
      arrivalSelfPill: "Checked in: {time}",
      arrivalAdminPill: "Arrival marked by admin: {time}",
      dayDetailArrivalFmt: "Workplace arrival: {time}",
      dayDetailArrivalAdminFmt: "Workplace arrival: {time} (admin)",
      rosterMarkArrival: "Mark",
      rosterNotMarked: "Not checked in",
      rosterArrTag: "Arrived: {time}",
      rosterArrAdminTag: "Arrived: {time} (admin)",
      admArrSheetSub: "Set exact arrival time or arrival window",
      lblAdmArrDate: "Date",
      btnAdmArrExact: "Exact Time",
      btnAdmArrRange: "Arrival Window",
      lblAdmArrExactTime: "When did the employee arrive?",
      btnAdmArrNowChip: "Now",
      lblAdmArrFrom: "From",
      lblAdmArrTo: "To",
      lblAdmArrComment: "Comment (optional)",
      phAdmArrComment: "e.g., arrived at 9, noticed at 10...",
      btnSubmitAdminArrival: "Save Arrival",
      btnClearAdminArrival: "Clear Arrival Mark",
      invalidArrivalRange: "Window end must be after start",
      celebCheckIn: "Checked in at workplace!",
      celebAdminArrival: "Employee arrival saved!",
      toastArrivalCleared: "Arrival mark cleared",

      btnCheckOutOffice: "I'm Leaving (End Day)",
      btnUndoCheckOut: "Back in Office (Resume)",
      departureSelfPill: "Departure logged: {time}",
      departureAdminPill: "Departure marked by admin: {time}",
      departureAutoPill: "Auto-cleared: {time}",
      todaySessionsLabel: "Intervals: {intervals}",
      dayDetailSessionsFmt: "Office intervals: {intervals}",
      statusDepartedSub: "Workday finished at {time} · credited {worked} h",
      statusOvertimeSub: "Overtime (norm {h} h) · working since {start}",
      celebCheckOut: "Have a great evening! Departure logged",
      toastPresenceRestored: "Return to office logged",

      filterDeparted: "Left",
      rosterBadgeDeparted: "Left",
      rosterDepTag: "Left: {time}",
      rosterDepAdminTag: "Left: {time} (admin)",
      rosterDepAutoTag: "Left: {time} (auto)",
      rosterClearBtn: "Remove ✕",
      rosterRestoreBtn: "Restore",
      btnRosterClearAll: "🧹 Clear Everyone",
      btnRosterAutoClearOn: "⏰ Auto-clear: {time} ({scope})",
      btnRosterAutoClearOff: "⏰ Auto-clear: off",
      acScopeAllShort: "All",
      acScopeSelShort: "{n} emp.",
      confirmRosterClearAll: "Remove presence for everyone ({count} employees)? Worked hours remain saved.",
      toastAllCleared: "Presence cleared for {count} employees",
      toastNoneActive: "No one is currently active in the office",
      admClearOneSub: "If an employee left and forgot to check out — pick departure time",
      lblAdmClearOneTime: "When did the employee leave?",
      admClearOneHint: "The employee is removed from the active «In Office» list while their worked hours for the day stay preserved in reports.",
      btnSubmitAdminClearOne: "Remove Presence",
      toastOneCleared: "Presence removed: {name}",
      toastOneRestored: "Presence restored: {name}",
      admAutoClearTitle: "Auto-Clear Presence",
      admAutoClearSub: "Daily cleanup for employees who forgot to check out",
      lblAdmAutoClearEnabled: "Run automatically every day",
      lblAdmAutoClearTime: "Daily reset time",
      lblAdmAutoClearScope: "Applies to",
      btnAdmAutoClearAll: "All Employees",
      btnAdmAutoClearSelected: "Specific",
      admAcEmpCountFmt: "Selected: {n}",
      btnAdmAcSelectAll: "All",
      btnAdmAcClearAll: "Clear",
      errAcSelectEmployee: "Select at least one employee",
      admAutoClearHint: "Employees working past 18:00 who tap «I'm Leaving» themselves keep their exact departure time. At the scheduled hour, only those who forgot are cleared.",
      btnSubmitAdminAutoClear: "Save Schedule",
      toastAutoClearSaved: "Auto-clear schedule saved!",

      profMemberSince: "Since {date}",
      profTodayKicker: "Today",
      profGoHome: "Home ›",
      profTodayHoursFmt: "{worked} / {norm} h",
      profTodayDetailArrival: "Arrived: {time}",
      profTodayDetailDeparted: "Left at {time}",
      profTodayDetailOut: "Out of office since {time}",
      profTodayDetailAuto: "Scheduled from {start}",
      profTodayDetailWeekend: "Day off",
      profStatsTitle: "My Statistics",
      profProgressLabel: "Worked this month",
      profProgressValFmt: "{worked} h / {total} h ({pct}%)",
      profBalanceOnTrack: "On target",
      profBalanceFmt: "{sign}{val} vs norm",
      profKpiOfficeLbl: "In office",
      profKpiRemoteLbl: "Remote",
      profKpiRemoteSub: "this month",
      profKpiLeaveLbl: "Vacation / Sick",
      profKpiLeaveSub: "days this month",
      profKpiAvgArrLbl: "Avg arrival",
      profKpiAvgArrSub: "from {n} check-ins",
      profKpiAvgArrEmpty: "no check-ins yet",
      profLblExitsMonth: "Office exits (month)",
      profExitsBreakdown: "{total} ({personal} pers. · {business} work)",
      profLblDeductedMonth: "Month deductions",
      profLblYearTotals: "{year} total",
      profYearTotalsFmt: "Vac. {vac} · Sick {med} · Rem. {rem}",
      profUpcomingTitle: "Upcoming records",
      profUpcomingSub: "Planned vacation, sick leave, and remote days",
      profUpcomingEmpty: "No upcoming absences scheduled",
      btnProfOpenCalendar: "Open calendar & records",
      profLangTitle: "Language & Appearance",
      profLangSub: "Synced immediately with Telegram bot",
      profThemeLabel: "App theme",
      profThemeDark: "Dark",
      profThemeLight: "Light",
      profNormTitle: "Schedule & tracking rules",
      profLblNorm: "Default daily norm",
      profLblHours: "Work schedule",
      profLblLunch: "Lunch allowance",
      profLunchFmt: "{min} min",
      profLblTz: "Time zone",
      profLblBot: "Telegram bot",
      adminPromoTitle: "Web Admin Panel",
      adminPromoSub: "Manual day/hour overrides & 2 Excel report formats",
      btnOpenAdmin: "Open Web Admin",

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

      exitSheetTitle: "Step Out of Office",
      exitSheetSub: "Choose reason for stepping out",
      badgeExitBusiness: "{h}h kept",
      titleExitBusiness: "Work Business",
      descExitBusiness: "Logged for visibility, 0h deducted",
      badgeExitPersonal: "Hours deducted",
      titleExitPersonal: "Personal Reasons",
      descExitPersonal: "Absence time deducted from workday",
      pmodeHours: "Hours",
      pmodeInterval: "Interval",
      pmodeNow: "Now",
      lblExitFrom: "From",
      lblExitTo: "Until",
      invalidInterval: "Return time must be after exit time",
      netPreview: "Net day total: {net} h",
      personalNowHint: "We'll record exit time now. Tap «Back in Office» when you return to auto-deduct.",
      lblExitComment: "Comment (optional)",
      phExitComment: "Client visit, bank, clinic...",
      btnSubmitExit: "Log Office Exit",

      exitBusinessTag: "0h ded.",
      exitPersonalTag: "deducted",

      homeKpiHoursLbl: "Hours",
      homeKpiDaysLbl: "Office / Rem.",
      homeKpiDaysSub: "days",
      homeKpiDeductLbl: "Deducted",
      homeKpiDeductSub: "personal",
      homeKpiExtraLbl: "Extra",
      homeKpiExtraSub: "over norm",
      homeKpiTodayFmt: "today: {v}",
      todayExitsEmpty: "No exits today",
      assistantExamplesAria: "Quick commands",
      btnRosterBroadcast: "📣 Message / Ping",
      rosterPingBtn: "🔔",
      admBcTitle: "📣 Message / Ping",
      admBcSub: "Sent to employees via the Telegram bot",
      lblAdmBcKind: "Type",
      lblAdmBcAudience: "To",
      lblAdmBcMessage: "Text",
      admBcMessagePh: "Enter message text...",
      admBcKindMsg: "💬 Message",
      admBcKindIn: "🔔 Check-in",
      admBcKindOut: "🌙 Check-out",
      admBcKindAck: "✅ Confirm",
      admBcAudAll: "All",
      admBcAudNotIn: "Not checked in",
      admBcAudOffice: "In office",
      admBcAudRemote: "Remote",
      admBcAudOut: "Out now",
      btnSubmitAdmBc: "📨 Send",
      admBcTplIn: "Good morning! Please mark your office check-in or remote work.",
      admBcTplOut: "The workday is ending. Are you still working or have you left?",
      admBcTplAck: "Please confirm you read this message.",
      admBcErrEmpty: "Enter message text",
      admBcSentToast: "Sent: {sent}/{total}",
      unitH: "h",
      unitMin: "min",
      presets: ["30m", "1h", "1.5h", "2h", "3h"],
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

  const STATUS_SVGS = {
    present: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="M8.2 12.4l2.5 2.6 5.2-5.4"/></svg>',
    remote: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V19a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 19 19V9.5"/></svg>',
    concediu: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a9 9 0 0 1 9 9H3a9 9 0 0 1 9-9z"/><path d="M12 12v8a2 2 0 0 1-4 0"/></svg>',
    medical: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M12 8v8M8 12h8"/></svg>',
    absent: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>',
    day_off: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="3"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
  };

  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  const INIT_DATA = tg && typeof tg.initData === "string" ? tg.initData : "";
  const $ = (id) => document.getElementById(id);

  const nowInit = new Date();
  const state = {
    lang: "ru",
    theme: "dark",
    activeTab: "tabHome",
    openSheetId: null,
    data: null,
    fetchedAtMs: Date.now(),
    busy: false,
    pendingName: "",

    // Personal calendar month & selected day
    calYear: nowInit.getFullYear(),
    calMonth: nowInit.getMonth() + 1,
    selectedCalDate: null,

    // Admin office roster tab
    officeFilter: "in_office",
    officeSearch: "",
    rosterRefreshing: false,

    // Admin mark arrival sheet
    admArrUser: null,
    admArrDate: "",
    admArrMode: "exact", // exact | range
    admArrExact: "09:00",
    admArrStart: "09:00",
    admArrEnd: "10:00",
    admArrHasExisting: false,

    // Admin clear presence (single) & auto-clear schedule sheets
    admClearUser: null,
    admClearTime: "18:00",
    assistantExamplesOpen: null,
    admBcKind: "message",
    admBcAudience: "all",
    admBcTargetUser: null,
    admAutoClearEnabled: true,
    admAutoClearTime: "22:00",
    admAutoClearScope: "all", // all | selected
    admAutoClearUserIds: [],

    // Leave/Remote sheet picker
    leaveType: "concediu",
    leaveScope: "one",
    pickerYear: nowInit.getFullYear(),
    pickerMonth: nowInit.getMonth() + 1,
    pickStart: null,
    pickEnd: null,

    // Exit sheet
    exitReason: "business", // business | personal
    personalMode: "hours",  // hours | interval | now
    exitDurationMin: 60,
    exitStartHm: "14:00",
    exitEndHm: "15:30",

    // Assistant sheet
    assistantHistory: [],
    assistantSending: false,
    voiceState: "idle", // idle | starting | recording | transcribing
    voiceMode: null, // speech | recorder | wav
    voiceSessionId: 0,
    voiceSpeechBroken: false,
    voiceRecorderBroken: false,
    voiceRecognition: null,
    voiceLiveSpeechRec: null,
    voiceLiveGotBrowserWords: false,
    voiceLiveServerActive: false,
    voiceLiveText: "",
    voicePreviewTimerId: null,
    voicePreviewInFlight: false,
    voicePreviewLastByteSize: 0,
    voiceRecorder: null,
    voiceStream: null,
    voiceChunks: [],
    voiceAudioCtx: null,
    voiceAnalyser: null,
    voiceMeterRafId: null,
    voiceWavProcessor: null,
    voiceWavSource: null,
    voiceWavGain: null,
    voiceWavBuffers: [],
    voiceWavSampleRate: 44100,
    voiceTranscript: "",
    voiceBaseInput: "",
    voiceStopping: false,
    voiceStartedAtMs: 0,
    voiceTimerId: null,
    voiceMaxStopId: null,
    voiceStartWatchdogId: null,
    voiceStopWatchdogId: null,
    voiceHideCancelId: null,
  };

  function dict() {
    return I18N[state.lang] || I18N.ru;
  }

  function tr(key, vars = {}) {
    const d = dict();
    let s = d[key];
    if (typeof s !== "string") s = I18N.ru[key] || key;
    for (const [k, v] of Object.entries(vars)) {
      s = s.replace(new RegExp(`\\{${k}\\}`, "g"), String(v));
    }
    return s;
  }

  function statusLabel(st) {
    return dict().statusLabels[st] || st;
  }

  function statusCode(st) {
    return dict().statusCodes[st] || st.slice(0, 1).toUpperCase();
  }

  function leaveTitle(eventType) {
    if (eventType === "concediu") return tr("titleConcediu");
    if (eventType === "medical") return tr("titleMedical");
    if (eventType === "remote") return tr("titleRemote");
    return statusLabel(eventType);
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

  function dayHoursStr(d) {
    if (!d) return "0";
    if (d.worked_hours_str != null && d.worked_hours_str !== "") return String(d.worked_hours_str);
    if (d.worked_minutes != null) return fmtHours(d.worked_minutes);
    if (d.worked_hours != null) {
      const n = Math.round(Number(d.worked_hours) * 100) / 100;
      return Number.isFinite(n) ? String(n) : "0";
    }
    return "0";
  }

  function fmtDur(minutes) {
    const m = Math.max(0, Math.floor(Number(minutes) || 0));
    const h = Math.floor(m / 60);
    const rem = m % 60;
    if (h > 0 && rem > 0) return `${h} ${tr("unitH")} ${rem} ${tr("unitMin")}`;
    if (h > 0) return `${h} ${tr("unitH")} 00 ${tr("unitMin")}`;
    return `${rem} ${tr("unitMin")}`;
  }

  function parseHmMinutes(hm) {
    if (!hm || !/^\d{2}:\d{2}$/.test(hm)) return null;
    const [h, m] = hm.split(":").map(Number);
    if (h < 0 || h > 23 || m < 0 || m > 59) return null;
    return h * 60 + m;
  }

  function parseHmSeconds(hm) {
    const mins = parseHmMinutes(hm);
    return mins == null ? null : mins * 60;
  }

  function getCompanyNowSeconds() {
    const sch = state.data?.schedule;
    if (sch && typeof sch.now_seconds_of_day === "number") {
      const deltaSec = Math.max(0, Math.floor((Date.now() - state.fetchedAtMs) / 1000));
      return (sch.now_seconds_of_day + deltaSec) % 86400;
    }
    const d = new Date();
    return d.getHours() * 3600 + d.getMinutes() * 60 + d.getSeconds();
  }

  function fmtHms(totalSec) {
    const safe = Math.max(0, Math.floor(Number(totalSec) || 0));
    const hh = Math.floor(safe / 3600);
    const mm = Math.floor((safe % 3600) / 60);
    const ss = safe % 60;
    return `${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}:${String(ss).padStart(2, "0")}`;
  }

  function computeWorkLiveState(dayObj, openExitObj) {
    const sch = state.data?.schedule || {};
    const nowSec = getCompanyNowSeconds();
    const workStartLabel = sch.work_start || "09:00";
    const workStartSec =
      typeof sch.work_start_seconds === "number"
        ? sch.work_start_seconds
        : (parseHmSeconds(workStartLabel) ?? 9 * 3600);
    const stdMin = Number(sch.standard_work_minutes || 540);
    const targetMin = dayObj && dayObj.worked_minutes != null ? Number(dayObj.worked_minutes) : stdMin;
    const targetSec = Math.max(0, Math.round(targetMin * 60));
    const completedDedSec = Math.max(0, Math.round((Number(dayObj?.deducted_minutes) || 0) * 60));

    const hasArrival = Boolean(dayObj?.arrival_time);
    let startSec = workStartSec;
    if (hasArrival) {
      if (typeof dayObj.arrival_start_seconds === "number") {
        startSec = dayObj.arrival_start_seconds;
      } else {
        const parsedArr = parseHmSeconds(dayObj.arrival_time);
        if (parsedArr != null) startSec = parsedArr;
      }
    }

    const startLabel = hasArrival ? (dayObj.arrival_display || dayObj.arrival_time) : workStartLabel;
    const sessions = Array.isArray(dayObj?.sessions) ? dayObj.sessions : [];

    // Если уход уже зафиксирован — замораживаем таймер на точном времени в офисе (сумме интервалов)
    if (dayObj?.departure_time) {
      let elapsedSec = targetSec;
      if (sessions.length > 0 && dayObj.worked_minutes != null) {
        elapsedSec = Math.max(0, Math.round(Number(dayObj.worked_minutes) * 60));
      } else {
        const depSec = parseHmSeconds(dayObj.departure_time);
        elapsedSec = depSec != null ? Math.max(0, depSec - startSec - completedDedSec) : targetSec;
      }
      return {
        elapsedSec,
        targetSec,
        phase: "departed",
        startLabel,
        departureTime: dayObj.departure_time,
        hasArrival,
        isPaused: false,
      };
    }

    const isPaused = Boolean(openExitObj && openExitObj.is_deductible);
    let openPersonalSec = 0;
    if (isPaused) {
      const baseOpenSec =
        typeof openExitObj.elapsed_seconds === "number"
          ? openExitObj.elapsed_seconds
          : (Number(openExitObj.elapsed_minutes) || 0) * 60;
      const deltaSinceFetch = Math.max(0, Math.floor((Date.now() - state.fetchedAtMs) / 1000));
      openPersonalSec = baseOpenSec + deltaSinceFetch;
    }

    if (!hasArrival && sessions.length === 0 && nowSec < startSec) {
      return {
        elapsedSec: 0,
        targetSec,
        phase: "before_start",
        startLabel,
        hasArrival: false,
        isPaused: false,
      };
    }

    // При нескольких интервалах (например 09:00–12:00, вернулся в 15:00) суммируем закрытые + текущий открытый интервал
    let rawElapsed = 0;
    if (sessions.length > 1 || (sessions.length === 1 && sessions[0].end_time)) {
      let sumSec = 0;
      for (const s of sessions) {
        const sStart = parseHmSeconds(s.start_time);
        if (sStart == null) continue;
        if (s.end_time) {
          const sEnd = parseHmSeconds(s.end_time);
          if (sEnd != null && sEnd > sStart) sumSec += (sEnd - sStart);
        } else if (nowSec > sStart) {
          sumSec += (nowSec - sStart);
        }
      }
      rawElapsed = Math.max(0, sumSec - completedDedSec - openPersonalSec);
    } else {
      rawElapsed = Math.max(0, nowSec - startSec - completedDedSec - openPersonalSec);
    }

    const stdNormSec = Math.max(0, Math.round(stdMin * 60));
    let phase = "running";
    if (isPaused) {
      phase = "paused";
    } else if (stdNormSec > 0 && rawElapsed > stdNormSec) {
      phase = "overtime";
    }
    return {
      elapsedSec: rawElapsed,
      targetSec,
      phase,
      startLabel,
      hasArrival,
      isPaused,
    };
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
  // Theme
  // =========================================================================
  function applyTheme(theme, persist = false) {
    const resolved = theme === "light" ? "light" : "dark";
    state.theme = resolved;
    if (resolved === "dark") document.documentElement.setAttribute("data-theme", "dark");
    else document.documentElement.removeAttribute("data-theme");
    $("themeIconSun")?.classList.toggle("hidden", resolved !== "dark");
    $("themeIconMoon")?.classList.toggle("hidden", resolved === "dark");
    const themeSwitch = $("profThemeSwitch");
    if (themeSwitch) {
      themeSwitch.dataset.pos = resolved === "dark" ? "0" : "1";
      $("btnProfThemeDark")?.classList.toggle("active", resolved === "dark");
      $("btnProfThemeLight")?.classList.toggle("active", resolved === "light");
    }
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

  function getClientDeviceHeader() {
    const w = window.innerWidth || screen.width || 0;
    const h = window.innerHeight || screen.height || 0;
    const tgPlat = tg && tg.platform && tg.platform !== "unknown" ? `TG ${tg.platform}` : "Web";
    const tgVer = tg && tg.version ? ` ${tg.version}` : "";
    return `${tgPlat}${tgVer} | ${w}x${h}`;
  }

  function syncViewportMetrics() {
    const root = document.documentElement;
    const vh = (window.visualViewport && window.visualViewport.height) || window.innerHeight || 0;
    if (vh > 0) root.style.setProperty("--app-vh", `${Math.round(vh)}px`);
    const safeTop =
      ((tg && tg.safeAreaInset && Number(tg.safeAreaInset.top)) || 0) +
      ((tg && tg.contentSafeAreaInset && Number(tg.contentSafeAreaInset.top)) || 0);
    const safeBottom =
      ((tg && tg.safeAreaInset && Number(tg.safeAreaInset.bottom)) || 0) +
      ((tg && tg.contentSafeAreaInset && Number(tg.contentSafeAreaInset.bottom)) || 0);
    if (safeTop > 0) root.style.setProperty("--tg-safe-top", `${Math.round(safeTop)}px`);
    if (safeBottom > 0) root.style.setProperty("--tg-safe-bottom", `${Math.round(safeBottom)}px`);
  }

  async function apiCall(endpoint, body = {}, timeoutMs = 20000) {
    if (!INIT_DATA) {
      throw new Error(tr("tgOnlyTitle"));
    }
    const controller = typeof AbortController === "function" ? new AbortController() : null;
    const timer = controller ? setTimeout(() => controller.abort(), timeoutMs) : null;
    let res;
    try {
      res = await fetch(`/api/webapp/${endpoint}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Telegram-Init-Data": INIT_DATA,
          "X-Client-Device": getClientDeviceHeader(),
        },
        body: JSON.stringify(body),
        signal: controller ? controller.signal : undefined,
      });
    } catch (err) {
      if (err && err.name === "AbortError") {
        throw new Error(tr("toastNetError"));
      }
      throw new Error(tr("toastNetError"));
    } finally {
      if (timer) clearTimeout(timer);
    }
    let data = null;
    try { data = await res.json(); } catch (_) { throw new Error(tr("toastNetError")); }
    if (!res.ok || !data || data.ok === false) {
      throw new Error((data && data.error) || tr("toastNetError"));
    }
    return data;
  }

  function assistantCacheKey(payload = state.data) {
    const uid = payload?.user?.telegram_id || payload?.user?.id || "anon";
    return `timetrack_assist_hist_${uid}`;
  }

  function saveAssistantHistoryCache(items, payload = state.data) {
    try {
      const clean = (items || [])
        .filter((m) => m && (m.role === "user" || m.role === "bot") && m.text)
        .slice(-30)
        .map((m) => ({
          role: m.role,
          text: String(m.text),
          summary: String(m.summary || ""),
        }));
      localStorage.setItem(assistantCacheKey(payload), JSON.stringify(clean));
    } catch (_) {}
  }

  function loadAssistantHistoryCache(payload = state.data) {
    try {
      const raw = localStorage.getItem(assistantCacheKey(payload));
      if (!raw) return [];
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) return [];
      return parsed
        .filter((m) => m && (m.role === "user" || m.role === "bot") && typeof m.text === "string" && m.text.trim())
        .slice(-30)
        .map((m) => ({
          role: m.role,
          text: m.text,
          summary: String(m.summary || ""),
        }));
    } catch (_) {
      return [];
    }
  }

  function ingestState(payload) {
    state.data = payload;
    state.fetchedAtMs = Date.now();
    if (payload.language && I18N[payload.language]) state.lang = payload.language;
    if (payload.month) {
      state.calYear = payload.month.year;
      state.calMonth = payload.month.month;
    }
    if (Array.isArray(payload.assistant_history)) {
      if (!state.assistantSending) {
        state.assistantHistory = payload.assistant_history.map((m) => ({
          role: m.role === "bot" ? "bot" : "user",
          text: String(m.text || ""),
          summary: String(m.summary || ""),
        }));
        saveAssistantHistoryCache(state.assistantHistory, payload);
      }
    } else if (state.assistantHistory.length === 0 && payload.registered) {
      const cached = loadAssistantHistoryCache(payload);
      if (cached.length > 0) state.assistantHistory = cached;
    }
    renderAll();
    if ($("assistantSheet")?.classList.contains("open")) {
      renderAssistantMessages();
    }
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
    document.title = tr("pageTitle");
  }

  function formatHeroDatePill(isoStr = null) {
    const targetIso = isoStr || state.data?.schedule?.today_date || isoDate(new Date());
    const d = new Date(targetIso + "T12:00:00");
    const wdIdx = (d.getDay() + 6) % 7;
    const dObj = dict();
    const wdName = dObj.weekdaysFull[wdIdx];
    const dayNum = d.getDate();
    const monGen = dObj.monthsGen[d.getMonth()];
    return state.lang === "en" ? `${wdName}, ${monGen} ${dayNum}` : `${wdName}, ${dayNum} ${monGen}`;
  }

  function applyStaticTranslations() {
    const stdH = state.data?.schedule?.standard_work_hours || 9;
    const set = (id, key, vars) => { const el = $(id); if (el) el.textContent = tr(key, vars); };

    set("heroBrandSub", "brandSub");
    set("tgOnlyTitle", "tgOnlyTitle");
    set("tgOnlyDesc", "tgOnlyDesc");
    set("tgOnlyBotBtnText", "tgOnlyBotBtn");
    set("greetingPrefix", "greetPrefix");
    set("navHomeLabel", "navHome");
    set("navCalLabel", "navCal");
    set("navOfficeLabel", "navOffice");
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
    set("onbClaimLabel", "onbClaimLabel");
    set("onbClaimCreateNewText", "onbClaimCreateNew");
    set("onbClaimBackText", "onbClaimBack");

    set("btnHeaderAssistantText", "btnHeaderAssistant");
    set("assistantSheetTitle", "assistantSheetTitle");
    set("assistantSheetSub", "assistantSheetSub");
    if ($("assistantInput")) $("assistantInput").placeholder = tr("assistantInputPh");
    updateAssistantVoiceUI();

    set("todayStatusKicker", "todayKicker");
    set("todayStatusHint", "todayStatusHint");
    set("btnCheckInOfficeText", "btnCheckInOffice");
    set("btnCheckOutOfficeText", "btnCheckOutOffice");
    set("btnUndoCheckOutText", "btnUndoCheckOut");
    set("openExitKicker", "openExitKicker");
    set("openExitHint", "openExitHint");
    set("btnReturnOfficeText", "btnReturnOffice");
    set("lblActionsKicker", "lblActionsKicker");
    set("lblActionsDesc", "lblActionsDesc");
    set("titleConcediu", "titleConcediu");
    set("subConcediu", "subConcediu");
    set("titleMedical", "titleMedical");
    set("subMedical", "subMedical");
    set("titleRemote", "titleRemote");
    set("subRemote", "subRemote");
    set("titleExit", "titleExit");
    set("subExit", "subExit");
    set("lblTodayExits", "lblTodayExits");
    set("todayExitsDesc", "todayExitsDesc");
    set("homeKpiHoursLbl", "homeKpiHoursLbl");
    set("homeKpiDaysLbl", "homeKpiDaysLbl");
    set("homeKpiDaysSub", "homeKpiDaysSub");
    set("homeKpiDeductLbl", "homeKpiDeductLbl");
    set("homeKpiDeductSub", "homeKpiDeductSub");
    set("homeKpiExtraLbl", "homeKpiExtraLbl");
    set("homeKpiExtraSub", "homeKpiExtraSub");
    if ($("btnToggleExamples")) {
      $("btnToggleExamples").setAttribute("aria-label", tr("assistantExamplesAria"));
      $("btnToggleExamples").title = tr("assistantExamplesAria");
    }
    set("btnRosterBroadcastText", "btnRosterBroadcast");
    set("admBcTitle", "admBcTitle");
    set("admBcSub", "admBcSub");
    set("lblAdmBcKind", "lblAdmBcKind");
    set("lblAdmBcAudience", "lblAdmBcAudience");
    set("lblAdmBcMessage", "lblAdmBcMessage");
    if ($("admBcMessage")) $("admBcMessage").placeholder = tr("admBcMessagePh");
    set("admBcKindMsg", "admBcKindMsg");
    set("admBcKindIn", "admBcKindIn");
    set("admBcKindOut", "admBcKindOut");
    set("admBcKindAck", "admBcKindAck");
    set("admBcAudAll", "admBcAudAll");
    set("admBcAudNotIn", "admBcAudNotIn");
    set("admBcAudOffice", "admBcAudOffice");
    set("admBcAudRemote", "admBcAudRemote");
    set("admBcAudOut", "admBcAudOut");
    set("btnSubmitAdminBroadcastText", "btnSubmitAdmBc");
    set("lblMyLeavesTitle", "lblMyLeavesTitle");
    set("myLeavesDesc", "myLeavesDesc");
    set("calGridHint", "calGridHint");
    set("officeRosterDesc", "officeRosterDesc");
    set("profNormDesc", "profNormDesc");

    set("lblAttendedKicker", "attendedKicker");
    set("kpiLblHours", "kpiHours");
    set("kpiLblConcediu", "kpiConcediu");
    set("kpiLblMedical", "kpiMedical");
    set("kpiLblRemote", "kpiRemote");
    set("legPresent", "legPresent");
    set("legRemote", "legRemote");
    set("legConcediu", "legConcediu");
    set("legMedical", "legMedical");
    set("btnDayQuickConcediu", "titleConcediu");
    set("btnDayQuickMedical", "titleMedical");
    set("btnDayQuickRemote", "titleRemote");

    set("lblOfficeRosterTitle", "officeTitle");
    set("lblFilterInOffice", "filterInOffice");
    set("lblFilterRemote", "filterRemote");
    set("lblFilterOut", "filterOut");
    set("lblFilterDeparted", "filterDeparted");
    set("lblFilterAway", "filterAway");
    if ($("officeSearchInput")) $("officeSearchInput").placeholder = tr("officeSearchPh");
    set("btnRosterClearAllText", "btnRosterClearAll");
    set("btnOfficeOpenAdminText", "btnOpenAdmin");

    set("admArrSheetSub", "admArrSheetSub");
    set("lblAdmArrDate", "lblAdmArrDate");
    set("btnAdmArrExact", "btnAdmArrExact");
    set("btnAdmArrRange", "btnAdmArrRange");
    set("lblAdmArrExactTime", "lblAdmArrExactTime");
    set("btnAdmArrNowChip", "btnAdmArrNowChip");
    set("lblAdmArrFrom", "lblAdmArrFrom");
    set("lblAdmArrTo", "lblAdmArrTo");
    set("lblAdmArrComment", "lblAdmArrComment");
    if ($("admArrCommentInput")) $("admArrCommentInput").placeholder = tr("phAdmArrComment");
    set("btnSubmitAdminArrivalText", "btnSubmitAdminArrival");
    set("btnClearAdminArrivalText", "btnClearAdminArrival");

    set("admClearOneSub", "admClearOneSub");
    set("lblAdmClearOneTime", "lblAdmClearOneTime");
    set("btnAdmClearNowChip", "btnAdmArrNowChip");
    set("admClearOneHint", "admClearOneHint");
    set("btnSubmitAdminClearOneText", "btnSubmitAdminClearOne");

    set("admAutoClearTitle", "admAutoClearTitle");
    set("admAutoClearSub", "admAutoClearSub");
    set("lblAdmAutoClearEnabled", "lblAdmAutoClearEnabled");
    set("lblAdmAutoClearTime", "lblAdmAutoClearTime");
    set("lblAdmAutoClearScope", "lblAdmAutoClearScope");
    set("btnAdmAutoClearAll", "btnAdmAutoClearAll");
    set("btnAdmAutoClearSelected", "btnAdmAutoClearSelected");
    set("btnAdmAcSelectAll", "btnAdmAcSelectAll");
    set("btnAdmAcClearAll", "btnAdmAcClearAll");
    set("admAutoClearHint", "admAutoClearHint");
    set("btnSubmitAdminAutoClearText", "btnSubmitAdminAutoClear");

    set("profTodayKicker", "profTodayKicker");
    set("btnProfGoHome", "profGoHome");
    set("profStatsTitle", "profStatsTitle");
    set("profProgressLabel", "profProgressLabel");
    set("profKpiOfficeLbl", "profKpiOfficeLbl");
    set("profKpiRemoteLbl", "profKpiRemoteLbl");
    set("profKpiRemoteSub", "profKpiRemoteSub");
    set("profKpiLeaveLbl", "profKpiLeaveLbl");
    set("profKpiLeaveSub", "profKpiLeaveSub");
    set("profKpiAvgArrLbl", "profKpiAvgArrLbl");
    set("profLblExitsMonth", "profLblExitsMonth");
    set("profLblDeductedMonth", "profLblDeductedMonth");
    set("profUpcomingTitle", "profUpcomingTitle");
    set("profUpcomingSub", "profUpcomingSub");
    set("btnProfOpenCalendarText", "btnProfOpenCalendar");
    set("profLangTitle", "profLangTitle");
    set("profLangSub", "profLangSub");
    set("profThemeLabel", "profThemeLabel");
    set("btnProfThemeDark", "profThemeDark");
    set("btnProfThemeLight", "profThemeLight");
    set("profNormTitle", "profNormTitle");
    set("profLblNorm", "profLblNorm");
    set("profLblHours", "profLblHours");
    set("profLblLunch", "profLblLunch");
    set("profLblTz", "profLblTz");
    set("profLblBot", "profLblBot");
    set("adminPromoTitle", "adminPromoTitle");
    set("adminPromoSub", "adminPromoSub");
    set("btnOpenAdminPanelText", "btnOpenAdmin");

    set("leaveSheetSub", "leaveSheetSub");
    set("btnScopeOne", "scopeOne");
    set("btnScopePeriod", "scopePeriod");
    set("lblLeaveComment", "lblLeaveComment");
    if ($("leaveCommentInput")) $("leaveCommentInput").placeholder = tr("phLeaveComment");
    set("btnSubmitLeaveText", "btnSaveEntry");

    set("exitSheetTitle", "exitSheetTitle");
    set("exitSheetSub", "exitSheetSub");
    set("badgeExitBusiness", "badgeExitBusiness", { h: stdH });
    set("titleExitBusiness", "titleExitBusiness");
    set("descExitBusiness", "descExitBusiness");
    set("badgeExitPersonal", "badgeExitPersonal");
    set("titleExitPersonal", "titleExitPersonal");
    set("descExitPersonal", "descExitPersonal");
    set("btnPmodeHours", "pmodeHours");
    set("btnPmodeInterval", "pmodeInterval");
    set("btnPmodeNow", "pmodeNow");
    set("lblExitFrom", "lblExitFrom");
    set("lblExitTo", "lblExitTo");
    set("personalNowHint", "personalNowHint");
    set("lblExitComment", "lblExitComment");
    if ($("exitCommentInput")) $("exitCommentInput").placeholder = tr("phExitComment");
    set("btnSubmitExitText", "btnSubmitExit");

    const presets = dict().presets || ["30m", "1h", "1.5h", "2h", "3h"];
    document.querySelectorAll("#exitPresetRow .preset-btn").forEach((b, i) => {
      if (presets[i]) b.textContent = presets[i];
    });

    $("heroDatePillText").textContent = formatHeroDatePill();
    syncLangSwitchers();
    renderAssistantExamples();
  }

  function renderHome() {
    const user = state.data.user;
    const today = state.data.today;
    const openExit = state.data.open_exit;
    const stdH = state.data.schedule.standard_work_hours || 9;

    $("userAvatar").textContent = initials(user.full_name);
    $("userDisplayName").textContent = user.full_name.split(" ")[0] || user.full_name;

    const card = $("todayStatusCard");
    card.dataset.status = today.status;

    const iconEl = $("todayStatusIcon");
    if (iconEl) iconEl.innerHTML = STATUS_SVGS[today.status] || STATUS_SVGS.present;

    const stLabel = statusLabel(today.status);
    const titleEl = $("todayStatusTitle");
    if (today.status === "present" || today.status === "remote") {
      const live = computeWorkLiveState(today, openExit);
      titleEl.textContent = "";
      titleEl.appendChild(document.createTextNode(`${stLabel} — `));
      const clockSpan = document.createElement("span");
      clockSpan.id = "todayLiveClockSpan";
      clockSpan.className = `status-live-clock mono${live.isPaused ? " is-paused" : ""}`;
      clockSpan.textContent = fmtHms(live.elapsedSec);
      titleEl.appendChild(clockSpan);
      updateHomeLiveStatus();
    } else {
      titleEl.textContent = stLabel;
      if (today.status === "concediu") {
        $("todayStatusSub").textContent = tr("statusConcediuSub");
      } else if (today.status === "medical") {
        $("todayStatusSub").textContent = tr("statusMedicalSub");
      } else if (today.status === "day_off") {
        $("todayStatusSub").textContent = tr("statusDayOffSub");
      } else {
        $("todayStatusSub").textContent = tr("statusAbsentSub");
      }
    }

    // Workplace Check-in / Check-out pills & buttons inside #todayStatusCard
    const arrPill = $("todayArrivalPill");
    const depPill = $("todayDeparturePill");
    const checkInBtn = $("btnCheckInOffice");
    const checkOutBtn = $("btnCheckOutOffice");
    const undoOutBtn = $("btnUndoCheckOut");
    const hasArrival = Boolean(today.arrival_display);
    const isDeparted = Boolean(today.is_departed || today.departure_time);
    const isWorkStatus = today.status === "present" || today.status === "remote";

    if (arrPill) {
      if (hasArrival) {
        const key = today.arrival_marked_by === "admin" ? "arrivalAdminPill" : "arrivalSelfPill";
        $("todayArrivalPillText").textContent = tr(key, { time: today.arrival_display });
        arrPill.classList.remove("hidden");
      } else {
        arrPill.classList.add("hidden");
      }
    }
    if (depPill) {
      if (isDeparted && today.departure_time) {
        const depKey =
          today.departure_marked_by === "admin"
            ? "departureAdminPill"
            : today.departure_marked_by === "auto"
              ? "departureAutoPill"
              : "departureSelfPill";
        $("todayDeparturePillText").textContent = tr(depKey, { time: today.departure_time });
        depPill.classList.remove("hidden");
      } else {
        depPill.classList.add("hidden");
      }
    }
    const sessPill = $("todaySessionsPill");
    if (sessPill) {
      const hasMultiOrClosed =
        Boolean(today.sessions_display) &&
        ((Array.isArray(today.sessions) && today.sessions.length > 1) ||
          (Array.isArray(today.sessions) && today.sessions.length === 1 && Boolean(today.sessions[0].end_time)));
      if (hasMultiOrClosed) {
        $("todaySessionsPillText").textContent = tr("todaySessionsLabel", {
          intervals: today.sessions_display,
        });
        sessPill.classList.remove("hidden");
      } else {
        sessPill.classList.add("hidden");
      }
    }
    if (checkInBtn) {
      const hideCheckIn = isDeparted || (today.status === "present" && hasArrival);
      checkInBtn.classList.toggle("hidden", hideCheckIn);
    }
    if (checkOutBtn) {
      checkOutBtn.classList.toggle("hidden", !(isWorkStatus && !isDeparted));
    }
    if (undoOutBtn) {
      undoOutBtn.classList.toggle("hidden", !(isWorkStatus && isDeparted));
    }

    // Open Exit Banner
    const openCard = $("openExitCard");
    if (openExit) {
      openCard.classList.remove("hidden");
      $("openExitTitle").textContent = openExit.comment || (openExit.reason_type === "business" ? tr("openExitBusiness") : tr("openExitPersonal"));
      const extraMin = Math.floor((Date.now() - state.fetchedAtMs) / 60000);
      $("openExitSub").textContent = tr("openExitMeta", { hm: openExit.start_hm, dur: fmtDur((openExit.elapsed_minutes || 0) + extraMin) });
    } else {
      openCard.classList.add("hidden");
    }

    // Compact exact KPI summary strip (#homeCompactStats)
    const mSum = state.data?.month?.summary || {};
    const hVal = $("homeKpiHours");
    const hSub = $("homeKpiTodaySub");
    const dVal = $("homeKpiDays");
    const dedVal = $("homeKpiDeduct");
    const exVal = $("homeKpiExtra");
    if (hVal) {
      hVal.textContent = mSum.exact_worked_hm || `${mSum.attended_hours_str ?? 0} ${tr("unitH")}`;
    }
    if (hSub) {
      const tdStr = today.exact_worked_hm || `${today.worked_hours_str ?? 0} ${tr("unitH")}`;
      hSub.textContent = tr("homeKpiTodayFmt", { v: tdStr });
    }
    if (dVal) {
      dVal.textContent = `${mSum.attended_office_days ?? 0} / ${mSum.attended_remote_days ?? 0}`;
    }
    if (dedVal) {
      dedVal.textContent = mSum.deducted_hm || `${mSum.deducted_hours ?? 0} ${tr("unitH")}`;
    }
    if (exVal) {
      exVal.textContent = mSum.extra_hm || `+0 ${tr("unitH")}`;
    }

    // Today exits list (always compact structured header with count pill)
    const exitsCard = $("todayExitsCard");
    const exitsList = $("todayExitsList");
    const exitsCnt = $("todayExitsCount");
    const exitsDesc = $("todayExitsDesc");
    exitsList.textContent = "";
    const exits = today.exits || [];
    if (exitsCard) exitsCard.classList.remove("hidden");
    if (exitsCnt) exitsCnt.textContent = String(exits.length);
    if (exitsDesc) exitsDesc.classList.toggle("hidden", exits.length === 0);
    if (exits.length === 0) {
      const emptyLine = document.createElement("p");
      emptyLine.className = "today-exits-empty";
      emptyLine.textContent = tr("todayExitsEmpty");
      exitsList.appendChild(emptyLine);
    }

    for (const ex of exits) {
      const row = document.createElement("div");
      row.className = "record-item exit-record-item";
      const left = document.createElement("div");
      left.className = "record-left";
      const badge = document.createElement("span");
      badge.className = `reason-opt-icon ${ex.reason_type === "business" ? "ok" : "warn"}`;
      badge.innerHTML = ex.reason_type === "business"
        ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/></svg>'
        : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg>';

      const info = document.createElement("div");
      const title = document.createElement("strong");
      title.className = "record-title";
      const extraMinNow = ex.is_open ? Math.floor((Date.now() - state.fetchedAtMs) / 60000) : 0;
      const savedMin = ex.duration_minutes != null ? ex.duration_minutes : ((ex.elapsed_minutes || 0) + extraMinNow);
      if (ex.is_open) {
        title.dataset.liveExitReason = ex.reason_type;
        title.dataset.liveExitBaseMin = String(ex.elapsed_minutes || 0);
      }
      if (ex.reason_type === "business") {
        title.textContent = savedMin > 0
          ? `${tr("titleExitBusiness")} (${fmtDur(savedMin)} · ${tr("exitBusinessTag")})`
          : `${tr("titleExitBusiness")} (${tr("exitBusinessTag")})`;
      } else {
        title.textContent = ex.is_open && savedMin === 0
          ? `${tr("titleExitPersonal")} (${tr("exitAwayInProgress")})`
          : `${tr("titleExitPersonal")} (−${fmtDur(savedMin)})`;
      }
      const sub = document.createElement("span");
      sub.className = "record-sub";
      const timeRange = ex.end_hm
        ? `${ex.start_hm} – ${ex.end_hm}`
        : `${ex.start_hm} – ${tr("exitAwayInProgress")}`;
      sub.textContent = `${timeRange}${ex.comment ? " · " + ex.comment : ""}`;
      info.appendChild(title);
      info.appendChild(sub);
      left.appendChild(badge);
      left.appendChild(info);

      const actions = document.createElement("div");
      actions.className = "record-actions";

      const isReturned = Boolean(ex.is_returned || ex.returned_at);
      if (!isReturned && ex.can_return !== false) {
        const retBtn = document.createElement("button");
        retBtn.type = "button";
        retBtn.className = "record-return-btn";
        retBtn.textContent = tr("returnBtn");
        retBtn.addEventListener("click", () => handleReturnOffice(ex.id));
        actions.appendChild(retBtn);
      } else if (isReturned) {
        const retPill = document.createElement("span");
        retPill.className = "record-returned-pill mono";
        retPill.textContent = tr("returnedPillFmt", { hm: ex.returned_hm || ex.end_hm || "" });
        actions.appendChild(retPill);
      }

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "record-del-btn";
      delBtn.textContent = tr("deleteBtn");
      delBtn.addEventListener("click", () => handleDeleteExit(ex.id));
      actions.appendChild(delBtn);

      row.appendChild(left);
      row.appendChild(actions);
      exitsList.appendChild(row);
    }
  }

  function renderSelectedDayDetail() {
    const card = $("calDayDetailCard");
    const month = state.data?.month;
    if (!card || !month || !state.selectedCalDate) {
      card?.classList.add("hidden");
      return;
    }
    const dayObj = (month.days || []).find((x) => x.date === state.selectedCalDate);
    if (!dayObj) {
      card.classList.add("hidden");
      return;
    }

    const stdH = state.data?.schedule?.standard_work_hours || 9;
    $("dayDetailDate").textContent = formatHeroDatePill(dayObj.date);
    let hrsText = tr("dayDetailHoursFmt", { worked: dayHoursStr(dayObj), std: stdH });
    if (dayObj.deducted_minutes > 0) {
      hrsText += tr("dayDetailDedFmt", { ded: fmtHours(dayObj.deducted_minutes) });
    }
    $("dayDetailHours").textContent = hrsText;

    const badge = $("dayDetailBadge");
    badge.textContent = statusLabel(dayObj.status);
    badge.dataset.status = dayObj.status;

    const arrEl = $("dayDetailArrival");
    if (arrEl) {
      if (dayObj.sessions_display && Array.isArray(dayObj.sessions) && dayObj.sessions.length > 1) {
        arrEl.textContent = tr("dayDetailSessionsFmt", { intervals: dayObj.sessions_display });
        arrEl.classList.remove("hidden");
      } else if (dayObj.arrival_display) {
        const key = dayObj.arrival_marked_by === "admin" ? "dayDetailArrivalAdminFmt" : "dayDetailArrivalFmt";
        arrEl.textContent = tr(key, { time: dayObj.arrival_display });
        arrEl.classList.remove("hidden");
      } else {
        arrEl.classList.add("hidden");
      }
    }

    const noteEl = $("dayDetailNote");
    if (dayObj.note) {
      noteEl.textContent = dayObj.note;
      noteEl.classList.remove("hidden");
    } else {
      noteEl.classList.add("hidden");
    }

    card.classList.remove("hidden");
  }

  function renderPersonalCalendar() {
    const month = state.data.month;
    if (!month) return;
    const dObj = dict();
    const todayIso = state.data.schedule.today_date;
    const sum = month.summary || {};

    // Compute fallbacks cleanly if any older backend payload is ever received
    const totalWorkdays =
      sum.total_workdays ?? month.days.filter((d) => !d.is_weekend).length;
    const attendedOffice =
      sum.attended_office_days ??
      month.days.filter((d) => d.status === "present" && d.date <= todayIso).length;
    const planOfficeDays = sum.present_days ?? 0;
    const factHoursStr =
      sum.attended_hours_str ??
      fmtHours(
        month.days
          .filter((d) => d.date <= todayIso)
          .reduce((acc, d) => acc + (d.worked_minutes || 0), 0)
      );
    const planHoursStr = sum.worked_hours_str ?? String(sum.worked_hours ?? 0);
    const isPastMonth = Boolean(sum.is_past_month);

    $("calMonthTitle").textContent = `${dObj.months[month.month - 1]} ${month.year}`;
    $("calMonthSummary").textContent = tr("monthSummaryFmt", {
      attended: attendedOffice,
      total: totalWorkdays,
      planH: planHoursStr,
    });

    // Monthly Office Attendance Progress Card
    $("valAttendedDays").textContent = tr("attendedDaysVal", { n: attendedOffice });
    $("valAttendedOf").textContent = tr("attendedOfPill", { total: totalWorkdays });
    const pct = totalWorkdays > 0 ? Math.min(100, Math.round((attendedOffice / totalWorkdays) * 100)) : 0;
    const barFill = $("attendanceBarFill");
    if (barFill) barFill.style.width = `${pct}%`;
    $("valAttendedSub").textContent = isPastMonth
      ? tr("attendedSubPast", { factH: factHoursStr, total: totalWorkdays })
      : tr("attendedSubCurrent", { factH: factHoursStr, planD: planOfficeDays, planH: planHoursStr });

    $("kpiValHours").textContent = sum.exact_worked_hm || `${planHoursStr}${tr("unitH")}`;
    $("kpiValConcediu").textContent = String(sum.concediu_days ?? 0);
    $("kpiValMedical").textContent = String(sum.medical_days ?? 0);
    $("kpiValRemote").textContent = String(sum.remote_days ?? 0);

    const wdRow = $("personalCalWeekdays");
    wdRow.textContent = "";
    for (const wd of dObj.weekdaysShort) {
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

    const unitH = tr("unitH");
    if (!state.selectedCalDate && month.days.some((d) => d.date === todayIso)) {
      state.selectedCalDate = todayIso;
    }

    for (const d of month.days) {
      const isFutureDefault = (d.is_future ?? (d.date > todayIso)) && d.is_default && d.status === "present";
      const cell = document.createElement("button");
      cell.type = "button";
      cell.className =
        `cal-cell interactive ${d.status}` +
        (isFutureDefault ? " future-day" : "") +
        (d.date === todayIso ? " today-ring" : "") +
        (d.date === state.selectedCalDate ? " selected-day" : "");
      cell.dataset.date = d.date;

      const num = document.createElement("span");
      num.textContent = String(Number(d.date.slice(8, 10)));
      const sub = document.createElement("span");
      sub.className = "cal-cell-sub";
      sub.textContent =
        d.status === "no_data"
          ? "—"
          : (d.status === "present" || d.status === "remote") && (d.worked_minutes || 0) > 0
            ? `${dayHoursStr(d)}${unitH}`
            : statusCode(d.status);
      cell.appendChild(num);
      cell.appendChild(sub);

      cell.addEventListener("click", () => {
        state.selectedCalDate = d.date;
        haptic("selection");
        grid.querySelectorAll(".cal-cell.selected-day").forEach((x) => x.classList.remove("selected-day"));
        cell.classList.add("selected-day");
        renderSelectedDayDetail();
      });

      grid.appendChild(cell);
    }

    renderSelectedDayDetail();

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
      title.textContent = leaveTitle(lv.event_type);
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

  function getVisibleTabs() {
    return Array.from(document.querySelectorAll("#bottomNav .nav-item:not(.hidden)"))
      .map((btn) => btn.dataset.tab)
      .filter(Boolean);
  }

  function resolveSwipeTargetTab(tabs, currentTab, dx, dy, durationMs) {
    if (!Array.isArray(tabs) || tabs.length < 2) return null;
    const idx = tabs.indexOf(currentTab);
    if (idx === -1) return null;
    if (Math.abs(dx) <= Math.abs(dy) * 1.2) return null;
    const absX = Math.abs(dx);
    const velocity = durationMs > 0 ? absX / durationMs : 0;
    const triggered = absX >= 52 || (absX >= 32 && velocity >= 0.35);
    if (!triggered) return null;
    if (dx < 0 && idx < tabs.length - 1) {
      return { tab: tabs[idx + 1], direction: "left" };
    }
    if (dx > 0 && idx > 0) {
      return { tab: tabs[idx - 1], direction: "right" };
    }
    return null;
  }

  function syncBottomNav(slideDirection = null) {
    const isAdmin = Boolean(state.data?.user?.is_admin);
    const nav = $("bottomNav");
    const officeBtn = $("navOfficeBtn");
    if (nav) nav.classList.toggle("has-admin", isAdmin);
    if (officeBtn) officeBtn.classList.toggle("hidden", !isAdmin);

    if (!isAdmin && state.activeTab === "tabOffice") {
      state.activeTab = "tabHome";
    }

    document.querySelectorAll(".tab-panel").forEach((p) => {
      const isActive = p.id === state.activeTab;
      p.classList.remove("slide-from-left", "slide-from-right", "is-swiping", "swipe-snap-back");
      p.style.transform = "";
      p.classList.toggle("active", isActive);
      if (isActive && slideDirection) {
        void p.offsetWidth;
        p.classList.add(slideDirection === "left" ? "slide-from-right" : "slide-from-left");
      }
    });

    const visibleBtns = Array.from(document.querySelectorAll("#bottomNav .nav-item:not(.hidden)"));
    let activeIdx = 0;
    visibleBtns.forEach((b, i) => {
      const isAct = b.dataset.tab === state.activeTab;
      b.classList.toggle("active", isAct);
      if (isAct) activeIdx = i;
    });

    const ind = $("bottomNavIndicator");
    if (ind) ind.style.transform = `translateX(${activeIdx * 100}%)`;
  }

  function switchTab(tab, explicitDirection = null) {
    if (!tab) return;
    if (tab === "tabOffice" && !state.data?.user?.is_admin) return;
    if (tab === state.activeTab) return;
    const tabs = getVisibleTabs();
    const prevIdx = tabs.indexOf(state.activeTab);
    const nextIdx = tabs.indexOf(tab);
    let direction = explicitDirection;
    if (!direction && prevIdx !== -1 && nextIdx !== -1 && prevIdx !== nextIdx) {
      direction = nextIdx > prevIdx ? "left" : "right";
    }
    state.activeTab = tab;
    syncBottomNav(direction);
    haptic("selection");
    if (tab === "tabOffice") {
      refreshOfficeRoster(false);
    }
    if (tab === "tabProfile" && state.data?.registered) {
      renderProfile();
    }
  }

  function isInsideHorizontalScrollOrControl(target, boundaryEl) {
    let el = target && target.nodeType === 1 ? target : target?.parentElement;
    while (el && el !== boundaryEl && el !== document.body) {
      const tag = el.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || el.dataset?.noSwipe === "true") {
        return true;
      }
      if (el.scrollWidth > el.clientWidth + 4) {
        const ovX = window.getComputedStyle(el).overflowX;
        if (ovX === "auto" || ovX === "scroll") return true;
      }
      el = el.parentElement;
    }
    return false;
  }

  function bindTabSwipeNavigation() {
    const mainView = $("mainView");
    if (!mainView) return;

    let tracking = false;
    let lockedAxis = null; // "x" | "y" | null
    let startX = 0;
    let startY = 0;
    let lastX = 0;
    let startTime = 0;
    let activePanel = null;

    const resetSwipe = (snapBack = false) => {
      if (activePanel) {
        activePanel.classList.remove("is-swiping");
        if (snapBack) {
          activePanel.classList.add("swipe-snap-back");
          activePanel.style.transform = "translateX(0px)";
          const panelRef = activePanel;
          setTimeout(() => {
            panelRef.classList.remove("swipe-snap-back");
            panelRef.style.transform = "";
          }, 230);
        } else {
          activePanel.classList.remove("swipe-snap-back");
          activePanel.style.transform = "";
        }
      }
      tracking = false;
      lockedAxis = null;
      activePanel = null;
    };

    mainView.addEventListener(
      "touchstart",
      (e) => {
        if (!state.data?.registered || state.openSheetId || mainView.classList.contains("hidden")) return;
        if (!e.touches || e.touches.length !== 1) return;
        if (isInsideHorizontalScrollOrControl(e.target, mainView)) return;
        const touch = e.touches[0];
        tracking = true;
        lockedAxis = null;
        startX = touch.clientX;
        startY = touch.clientY;
        lastX = startX;
        startTime = Date.now();
        activePanel = mainView.querySelector(".tab-panel.active");
      },
      { passive: true }
    );

    mainView.addEventListener(
      "touchmove",
      (e) => {
        if (!tracking || !e.touches || e.touches.length !== 1) return;
        const touch = e.touches[0];
        const dx = touch.clientX - startX;
        const dy = touch.clientY - startY;
        lastX = touch.clientX;

        if (!lockedAxis) {
          if (Math.hypot(dx, dy) < 10) return;
          if (Math.abs(dx) > Math.abs(dy) * 1.25) {
            lockedAxis = "x";
            activePanel?.classList.remove("swipe-snap-back");
            activePanel?.classList.add("is-swiping");
          } else {
            lockedAxis = "y";
            tracking = false;
            return;
          }
        }

        if (lockedAxis === "x") {
          if (e.cancelable) e.preventDefault();
          if (activePanel) {
            const tabs = getVisibleTabs();
            const idx = tabs.indexOf(state.activeTab);
            const atLeftEdge = idx <= 0 && dx > 0;
            const atRightEdge = idx >= tabs.length - 1 && dx < 0;
            const damped = (atLeftEdge || atRightEdge ? dx * 0.22 : dx * 0.55);
            const clamped = Math.max(-110, Math.min(110, damped));
            activePanel.style.transform = `translateX(${clamped.toFixed(1)}px)`;
          }
        }
      },
      { passive: false }
    );

    mainView.addEventListener(
      "touchend",
      (e) => {
        if (!tracking) return;
        if (lockedAxis !== "x") {
          resetSwipe(false);
          return;
        }
        const touch = (e.changedTouches && e.changedTouches[0]) || null;
        const endX = touch ? touch.clientX : lastX;
        const endY = touch ? touch.clientY : startY;
        const dx = endX - startX;
        const dy = endY - startY;
        const duration = Math.max(1, Date.now() - startTime);
        const tabs = getVisibleTabs();
        const target = resolveSwipeTargetTab(tabs, state.activeTab, dx, dy, duration);
        if (target) {
          resetSwipe(false);
          switchTab(target.tab, target.direction);
        } else {
          resetSwipe(true);
        }
      },
      { passive: true }
    );

    mainView.addEventListener(
      "touchcancel",
      () => {
        if (tracking) resetSwipe(true);
      },
      { passive: true }
    );

    document.addEventListener("keydown", (e) => {
      if (!state.data?.registered || state.openSheetId || mainView.classList.contains("hidden")) return;
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      const activeTag = document.activeElement?.tagName;
      if (activeTag === "INPUT" || activeTag === "TEXTAREA" || activeTag === "SELECT") return;
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      const tabs = getVisibleTabs();
      const idx = tabs.indexOf(state.activeTab);
      if (idx === -1) return;
      if (e.key === "ArrowRight" && idx < tabs.length - 1) {
        switchTab(tabs[idx + 1], "left");
      } else if (e.key === "ArrowLeft" && idx > 0) {
        switchTab(tabs[idx - 1], "right");
      }
    });
  }

  window.__TimeTrackSwipe = { resolveSwipeTargetTab };

  function getCompanyNowHm() {
    const sec = getCompanyNowSeconds();
    const hh = Math.floor(sec / 3600) % 24;
    const mm = Math.floor((sec % 3600) / 60);
    return `${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;
  }

  function renderOfficeRoster() {
    const isAdmin = Boolean(state.data?.user?.is_admin);
    const badge = $("navOfficeBadge");
    if (!isAdmin) {
      badge?.classList.add("hidden");
      return;
    }

    const roster = state.data?.office_roster;
    const counts = roster?.counts || {
      in_office: 0,
      remote: 0,
      out_now: 0,
      departed: 0,
      away: 0,
      active_total: 0,
      total: 0,
    };
    const activeTotal =
      counts.active_total ??
      ((counts.in_office || 0) + (counts.remote || 0) + (counts.out_now || 0));

    if (badge) {
      badge.textContent = String(counts.in_office ?? 0);
      badge.classList.toggle("hidden", !roster);
    }

    const metaEl = $("officeRosterMeta");
    if (metaEl) {
      if (roster) {
        metaEl.textContent = tr("officeMetaFmt", {
          dmy: roster.date_dmy || dmy(roster.date),
          hm: roster.now_hm || "",
          inOffice: counts.in_office ?? 0,
          total: counts.total ?? 0,
        });
      } else {
        metaEl.textContent = "—";
      }
    }

    if ($("cntOfficeIn")) $("cntOfficeIn").textContent = String(counts.in_office ?? 0);
    if ($("cntOfficeRemote")) $("cntOfficeRemote").textContent = String(counts.remote ?? 0);
    if ($("cntOfficeOut")) $("cntOfficeOut").textContent = String(counts.out_now ?? 0);
    if ($("cntOfficeDeparted")) $("cntOfficeDeparted").textContent = String(counts.departed ?? 0);
    if ($("cntOfficeAway")) $("cntOfficeAway").textContent = String(counts.away ?? 0);

    const clearAllBtn = $("btnRosterClearAll");
    if (clearAllBtn) {
      clearAllBtn.disabled = activeTotal === 0;
    }
    const autoCfg = roster?.auto_clear || { enabled: true, time: "22:00", scope: "all", user_ids: [] };
    if ($("btnRosterAutoClearText")) {
      const scopeTxt =
        autoCfg.scope === "selected"
          ? tr("acScopeSelShort", { n: Array.isArray(autoCfg.user_ids) ? autoCfg.user_ids.length : 0 })
          : tr("acScopeAllShort");
      $("btnRosterAutoClearText").textContent = autoCfg.enabled
        ? tr("btnRosterAutoClearOn", { time: autoCfg.time || "22:00", scope: scopeTxt })
        : tr("btnRosterAutoClearOff");
    }

    document.querySelectorAll("#officeFilterBar .roster-chip").forEach((chip) => {
      chip.classList.toggle("active", chip.dataset.bucket === state.officeFilter);
    });

    const listEl = $("officeRosterList");
    if (!listEl) return;
    listEl.textContent = "";

    const employees = roster?.employees || [];
    const q = (state.officeSearch || "").trim().toLowerCase();

    const filtered = employees.filter((emp) => {
      if (q) {
        return (emp.full_name || "").toLowerCase().includes(q);
      }
      return emp.bucket === state.officeFilter;
    });

    if (!filtered.length) {
      const card = document.createElement("div");
      card.className = "card";
      const empty = document.createElement("p");
      empty.className = "empty-note";
      empty.textContent = q ? tr("officeEmptySearch") : tr("officeEmptyBucket");
      card.appendChild(empty);
      listEl.appendChild(card);
      return;
    }

    for (const emp of filtered) {
      const card = document.createElement("div");
      card.className = "roster-emp-card";

      const left = document.createElement("div");
      left.className = "roster-emp-left";

      const av = document.createElement("div");
      av.className = `roster-avatar bucket-${emp.bucket}`;
      av.textContent = initials(emp.full_name);

      const info = document.createElement("div");
      info.className = "roster-emp-info";

      const nameRow = document.createElement("div");
      nameRow.className = "roster-emp-name-row";
      const nameEl = document.createElement("strong");
      nameEl.className = "roster-emp-name";
      nameEl.textContent = emp.full_name;
      nameRow.appendChild(nameEl);

      if (emp.is_admin) {
        const tag = document.createElement("span");
        tag.className = "roster-admin-tag";
        tag.textContent = tr("rosterAdminTag");
        nameRow.appendChild(tag);
      }

      const subEl = document.createElement("span");
      subEl.className = "roster-emp-sub";
      const arrText = emp.arrival_display
        ? tr(emp.arrival_marked_by === "admin" ? "rosterArrAdminTag" : "rosterArrTag", {
            time: emp.arrival_display,
          })
        : "";
      const sessMulti = emp.sessions_display && Array.isArray(emp.sessions) && emp.sessions.length > 1
        ? emp.sessions_display
        : "";
      if (emp.bucket === "departed") {
        const depKey =
          emp.departure_marked_by === "admin"
            ? "rosterDepAdminTag"
            : emp.departure_marked_by === "auto"
              ? "rosterDepAutoTag"
              : "rosterDepTag";
        const depText = emp.departure_time
          ? tr(depKey, { time: emp.departure_time })
          : tr("rosterBadgeDeparted");
        subEl.textContent =
          (sessMulti ? `${sessMulti} · ` : (arrText ? `${arrText} · ` : "")) +
          depText +
          (emp.note ? ` · ${emp.note}` : "");
      } else if (emp.bucket === "out_now" && emp.open_exit) {
        const ex = emp.open_exit;
        const extraMin = Math.floor((Date.now() - state.fetchedAtMs) / 60000);
        const durStr = fmtDur((ex.elapsed_minutes || 0) + extraMin);
        subEl.textContent =
          ex.reason_type === "business"
            ? tr("rosterSubOutBusiness", { hm: ex.start_hm || "" })
            : tr("rosterSubOutPersonal", { hm: ex.start_hm || "", dur: durStr });
        if (ex.comment) subEl.textContent += ` · ${ex.comment}`;
      } else if (emp.bucket === "in_office") {
        const empLive = computeWorkLiveState(emp, null);
        const liveStr = fmtDur(Math.floor(empLive.elapsedSec / 60));
        const dedTail = emp.deducted_minutes > 0 ? ` (−${fmtHours(emp.deducted_minutes)} ${tr("unitH")})` : "";
        subEl.textContent = sessMulti
          ? `${sessMulti} · ${liveStr}${dedTail}`
          : arrText
            ? `${arrText} · ${liveStr}${dedTail}`
            : `${tr("rosterNotMarked")} · ${liveStr}${dedTail}`;
        if (emp.note) subEl.textContent += ` · ${emp.note}`;
      } else if (emp.bucket === "remote") {
        const empLive = computeWorkLiveState(emp, null);
        const liveStr = fmtDur(Math.floor(empLive.elapsedSec / 60));
        subEl.textContent =
          (arrText ? `${arrText} · ` : "") +
          `${statusLabel("remote")} · ${liveStr}` +
          (emp.note ? ` · ${emp.note}` : "");
      } else {
        subEl.textContent =
          (sessMulti ? `${sessMulti} · ` : (arrText ? `${arrText} · ` : "")) +
          statusLabel(emp.status) +
          (emp.note ? ` · ${emp.note}` : "");
      }

      info.appendChild(nameRow);
      info.appendChild(subEl);
      left.appendChild(av);
      left.appendChild(info);

      const rightCol = document.createElement("div");
      rightCol.className = "roster-emp-right";

      const stBadge = document.createElement("span");
      stBadge.className = `roster-badge bucket-${emp.bucket}`;
      if (emp.bucket === "in_office") stBadge.textContent = tr("rosterBadgeInOffice");
      else if (emp.bucket === "out_now") stBadge.textContent = tr("rosterBadgeOut");
      else if (emp.bucket === "departed") stBadge.textContent = tr("rosterBadgeDeparted");
      else stBadge.textContent = statusLabel(emp.status);

      const btnRow = document.createElement("div");
      btnRow.className = "roster-btn-row";

      const markBtn = document.createElement("button");
      markBtn.type = "button";
      markBtn.className = `roster-mark-btn${emp.arrival_display ? " marked" : ""}`;
      markBtn.dataset.empId = String(emp.id);
      markBtn.textContent = emp.arrival_display
        ? `${emp.arrival_display} ✎`
        : tr("rosterMarkArrival");
      markBtn.addEventListener("click", () => openAdminArrivalSheet(emp));
      btnRow.appendChild(markBtn);

      if (emp.bucket === "in_office" || emp.bucket === "remote" || emp.bucket === "out_now") {
        const clearBtn = document.createElement("button");
        clearBtn.type = "button";
        clearBtn.className = "roster-clear-btn";
        clearBtn.dataset.empId = String(emp.id);
        clearBtn.textContent = tr("rosterClearBtn");
        clearBtn.addEventListener("click", () => openAdminClearOneSheet(emp));
        btnRow.appendChild(clearBtn);
      } else if (emp.bucket === "departed") {
        const restoreBtn = document.createElement("button");
        restoreBtn.type = "button";
        restoreBtn.className = "roster-restore-btn";
        restoreBtn.dataset.empId = String(emp.id);
        restoreBtn.textContent = tr("rosterRestoreBtn");
        restoreBtn.addEventListener("click", () => handleRosterRestoreOne(emp));
        btnRow.appendChild(restoreBtn);
      }

      if (emp.is_linked && emp.telegram_id != null) {
        const pingBtn = document.createElement("button");
        pingBtn.type = "button";
        pingBtn.className = "roster-ping-btn";
        pingBtn.dataset.empId = String(emp.id);
        pingBtn.title = tr("admBcTitle");
        pingBtn.setAttribute("aria-label", tr("admBcTitle"));
        pingBtn.textContent = tr("rosterPingBtn");
        pingBtn.addEventListener("click", () => openAdminBroadcastSheet(emp));
        btnRow.appendChild(pingBtn);
      }

      rightCol.appendChild(stBadge);
      rightCol.appendChild(btnRow);

      card.appendChild(left);
      card.appendChild(rightCol);
      listEl.appendChild(card);
    }
  }

  function openAdminArrivalSheet(emp) {
    if (!emp || !state.data?.user?.is_admin) return;
    const todayIso = state.data?.schedule?.today_date || isoDate(new Date());
    state.admArrUser = { id: emp.id, full_name: emp.full_name };
    state.admArrDate = todayIso;
    state.admArrHasExisting = Boolean(emp.arrival_display);

    if (emp.arrival_mode === "range" && emp.arrival_time && emp.arrival_time_end) {
      state.admArrMode = "range";
      state.admArrStart = emp.arrival_time;
      state.admArrEnd = emp.arrival_time_end;
      state.admArrExact = emp.arrival_time;
    } else if (emp.arrival_time) {
      state.admArrMode = "exact";
      state.admArrExact = emp.arrival_time;
      state.admArrStart = "09:00";
      state.admArrEnd = "10:00";
    } else {
      state.admArrMode = "exact";
      state.admArrExact = "09:00";
      state.admArrStart = "09:00";
      state.admArrEnd = "10:00";
    }

    $("admArrSheetTitle").textContent = emp.full_name;
    $("admArrDate").value = state.admArrDate;
    $("admArrExactTime").value = state.admArrExact;
    $("admArrRangeStart").value = state.admArrStart;
    $("admArrRangeEnd").value = state.admArrEnd;
    $("admArrCommentInput").value = emp.note || "";
    $("btnClearAdminArrival").classList.toggle("hidden", !state.admArrHasExisting);

    updateAdminArrivalUI();
    openSheet("adminArrivalSheet");
  }

  function updateAdminArrivalUI() {
    const isRange = state.admArrMode === "range";
    $("admArrModeToggle").dataset.pos = isRange ? "1" : "0";
    $("btnAdmArrExact").classList.toggle("active", !isRange);
    $("btnAdmArrRange").classList.toggle("active", isRange);
    $("admArrExactBlock").classList.toggle("hidden", isRange);
    $("admArrRangeBlock").classList.toggle("hidden", !isRange);

    document.querySelectorAll("#admArrExactPresets .preset-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.hm === state.admArrExact);
    });
    document.querySelectorAll("#admArrRangePresets .preset-btn").forEach((b) => {
      b.classList.toggle(
        "active",
        b.dataset.start === state.admArrStart && b.dataset.end === state.admArrEnd
      );
    });
  }

  function openAdminClearOneSheet(emp) {
    if (!emp || !state.data?.user?.is_admin) return;
    state.admClearUser = { id: emp.id, full_name: emp.full_name };
    state.admClearTime = getCompanyNowHm();
    $("admClearOneTitle").textContent = emp.full_name;
    if ($("admClearOneTime")) $("admClearOneTime").value = state.admClearTime;
    updateAdminClearOneUI("now");
    openSheet("adminClearOneSheet");
  }

  function updateAdminClearOneUI(activeChip = null) {
    document.querySelectorAll("#admClearOnePresets .preset-btn").forEach((b) => {
      const dep = b.dataset.dep;
      const isAct = activeChip ? dep === activeChip : dep === state.admClearTime;
      b.classList.toggle("active", isAct);
    });
  }

  function openAdminAutoClearSheet() {
    if (!state.data?.user?.is_admin) return;
    const cfg = state.data?.office_roster?.auto_clear || { enabled: true, time: "22:00", scope: "all", user_ids: [] };
    state.admAutoClearEnabled = Boolean(cfg.enabled);
    state.admAutoClearTime = cfg.time || "22:00";
    state.admAutoClearScope = cfg.scope === "selected" ? "selected" : "all";
    state.admAutoClearUserIds = Array.isArray(cfg.user_ids)
      ? cfg.user_ids.map((x) => Number(x)).filter((x) => Number.isFinite(x) && x > 0)
      : [];
    if ($("admAutoClearEnabled")) $("admAutoClearEnabled").checked = state.admAutoClearEnabled;
    if ($("admAutoClearTime")) $("admAutoClearTime").value = state.admAutoClearTime;
    updateAdminAutoClearUI();
    openSheet("adminAutoClearSheet");
  }

  function renderAdminAutoClearEmployees() {
    const listEl = $("admAutoClearEmpList");
    if (!listEl) return;
    listEl.textContent = "";
    const employees = state.data?.office_roster?.employees || [];
    const selectedSet = new Set(state.admAutoClearUserIds);

    for (const emp of employees) {
      const row = document.createElement("label");
      row.className = "ac-emp-row";
      const chk = document.createElement("input");
      chk.type = "checkbox";
      chk.value = String(emp.id);
      chk.checked = selectedSet.has(Number(emp.id));
      chk.addEventListener("change", () => {
        const uid = Number(emp.id);
        const nextSet = new Set(state.admAutoClearUserIds);
        if (chk.checked) nextSet.add(uid);
        else nextSet.delete(uid);
        state.admAutoClearUserIds = Array.from(nextSet);
        if ($("admAutoClearEmpCount")) {
          $("admAutoClearEmpCount").textContent = tr("admAcEmpCountFmt", { n: state.admAutoClearUserIds.length });
        }
      });
      const nameSpan = document.createElement("span");
      nameSpan.textContent = emp.full_name;
      row.appendChild(chk);
      row.appendChild(nameSpan);
      listEl.appendChild(row);
    }

    if ($("admAutoClearEmpCount")) {
      $("admAutoClearEmpCount").textContent = tr("admAcEmpCountFmt", { n: state.admAutoClearUserIds.length });
    }
  }

  function updateAdminAutoClearUI() {
    document.querySelectorAll("#admAutoClearPresets .preset-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.ac === state.admAutoClearTime);
    });
    const isSel = state.admAutoClearScope === "selected";
    const scopeToggle = $("admAutoClearScopeToggle");
    if (scopeToggle) scopeToggle.dataset.pos = isSel ? "1" : "0";
    $("btnAdmAutoClearAll")?.classList.toggle("active", !isSel);
    $("btnAdmAutoClearSelected")?.classList.toggle("active", isSel);
    $("admAutoClearEmpBox")?.classList.toggle("hidden", !isSel);
    if (isSel) {
      renderAdminAutoClearEmployees();
    }
  }

  async function refreshOfficeRoster(showSuccessToast = false) {
    if (!state.data?.user?.is_admin || state.rosterRefreshing) return;
    state.rosterRefreshing = true;
    const btn = $("btnRefreshRoster");
    btn?.classList.add("spinning");
    try {
      const res = await apiCall("admin/roster", {});
      if (res && res.office_roster) {
        state.data.office_roster = res.office_roster;
        if (state.data.schedule && typeof res.office_roster.now_seconds_of_day === "number") {
          state.data.schedule.now_seconds_of_day = res.office_roster.now_seconds_of_day;
        }
        state.fetchedAtMs = Date.now();
        renderOfficeRoster();
        if (showSuccessToast) showToast(tr("toastRosterRefreshed"), "success");
      }
    } catch (err) {
      if (showSuccessToast) showToast(err.message || tr("toastNetError"), "error");
    } finally {
      state.rosterRefreshing = false;
      btn?.classList.remove("spinning");
    }
  }

  function formatSignedMinutes(minVal) {
    const absMin = Math.abs(Math.round(Number(minVal) || 0));
    if (absMin === 0) return null;
    const sign = minVal > 0 ? "+" : "−";
    const h = Math.floor(absMin / 60);
    const m = absMin % 60;
    const val = h > 0 ? (m > 0 ? `${h} ${tr("unitH")} ${m} ${tr("unitMin")}` : `${h} ${tr("unitH")}`) : `${m} ${tr("unitMin")}`;
    return { sign, val };
  }

  function renderProfile() {
    if (!state.data?.user) return;
    const user = state.data.user;
    const tgUser = state.data.telegram_user || {};
    const sched = state.data.schedule || {};
    const today = state.data.today || {};
    const openExit = state.data.open_exit || null;
    const monthData = state.data.month || {};
    const summary = monthData.summary || {};
    const pstats = state.data.profile_stats || {};
    const leaves = Array.isArray(state.data.leaves) ? state.data.leaves : [];
    const stdH = sched.standard_work_hours || 9;
    const botUsername = (sched.bot_username || "CroweTime_bot").replace(/^@/, "");

    // Identity block
    $("profAvatar").textContent = initials(user.full_name);
    $("profName").textContent = user.full_name;
    $("profRole").textContent = user.is_admin ? tr("roleAdmin") : tr("roleEmployee");
    if ($("profMemberSince")) {
      $("profMemberSince").textContent = user.registered_dmy && user.registered_dmy !== "—"
        ? tr("profMemberSince", { date: user.registered_dmy })
        : "—";
    }
    if ($("profHandle")) {
      const parts = [];
      if (tgUser.username) parts.push(`@${tgUser.username}`);
      if (user.telegram_id) parts.push(`ID ${user.telegram_id}`);
      $("profHandle").textContent = parts.join(" · ") || "—";
    }

    // Today snapshot inside Profile
    const todayStatusEl = $("profTodayStatus");
    if (todayStatusEl) {
      todayStatusEl.textContent = today.status_label || "—";
      todayStatusEl.dataset.status = today.status || "present";
    }
    if ($("profTodayDetail")) {
      let detail = "—";
      if (openExit) {
        detail = tr("profTodayDetailOut", { time: openExit.start_hm || "" });
      } else if (today.departure_time) {
        detail = tr("profTodayDetailDeparted", { time: today.departure_time });
      } else if (today.arrival_display || today.arrival_time) {
        detail = tr("profTodayDetailArrival", { time: today.arrival_display || today.arrival_time });
      } else if (today.is_weekend || today.status === "day_off") {
        detail = tr("profTodayDetailWeekend");
      } else if (today.status === "present" || today.status === "remote") {
        detail = tr("profTodayDetailAuto", { start: sched.work_start || "09:00" });
      } else if (today.note) {
        detail = today.note;
      }
      $("profTodayDetail").textContent = detail;
    }
    if ($("profTodayHours")) {
      $("profTodayHours").textContent = tr("profTodayHoursFmt", {
        worked: dayHoursStr(today),
        norm: stdH,
      });
    }

    // Monthly performance & attendance summary
    const mIdx = Math.max(0, (monthData.month || 1) - 1);
    const mName = (dict().months || [])[mIdx] || "";
    if ($("profStatsPeriod")) {
      $("profStatsPeriod").textContent = mName && monthData.year ? `${mName} ${monthData.year}` : "—";
    }

    const totalWorkdays = summary.total_workdays || 0;
    const totalExpectedH = Math.round(totalWorkdays * stdH * 10) / 10;
    const attendedH = Number(summary.attended_hours || 0);
    const pct = totalExpectedH > 0 ? Math.min(100, Math.round((attendedH / totalExpectedH) * 100)) : 0;
    if ($("profProgressValue")) {
      $("profProgressValue").textContent = tr("profProgressValFmt", {
        worked: summary.attended_hours_str || String(attendedH),
        total: totalExpectedH,
        pct,
      });
    }
    if ($("profProgressFill")) {
      $("profProgressFill").style.width = `${pct}%`;
    }

    const balEl = $("profHoursBalance");
    if (balEl) {
      const balMin = Number(pstats.balance_minutes || 0);
      balEl.classList.remove("pos", "neg");
      const formattedBal = formatSignedMinutes(balMin);
      if (!formattedBal) {
        balEl.textContent = tr("profBalanceOnTrack");
      } else {
        balEl.textContent = tr("profBalanceFmt", formattedBal);
        balEl.classList.add(balMin > 0 ? "pos" : "neg");
      }
    }

    if ($("profKpiOfficeVal")) {
      $("profKpiOfficeVal").textContent = tr("attendedDaysVal", { n: summary.attended_office_days ?? summary.present_days ?? 0 });
    }
    if ($("profKpiOfficeSub")) {
      $("profKpiOfficeSub").textContent = tr("attendedOfPill", { total: totalWorkdays });
    }
    if ($("profKpiRemoteVal")) {
      $("profKpiRemoteVal").textContent = tr("attendedDaysVal", { n: summary.remote_days ?? 0 });
    }
    if ($("profKpiLeaveVal")) {
      $("profKpiLeaveVal").textContent = `${summary.concediu_days ?? 0} / ${summary.medical_days ?? 0}`;
    }
    if ($("profKpiAvgArrVal")) {
      $("profKpiAvgArrVal").textContent = pstats.avg_arrival_hm || "—";
    }
    if ($("profKpiAvgArrSub")) {
      const samples = Number(pstats.arrival_samples_count || 0);
      $("profKpiAvgArrSub").textContent = samples > 0
        ? tr("profKpiAvgArrSub", { n: samples })
        : tr("profKpiAvgArrEmpty");
    }

    if ($("profValExitsMonth")) {
      const totEx = Number(pstats.month_exits_count || 0);
      $("profValExitsMonth").textContent = totEx > 0
        ? tr("profExitsBreakdown", {
            total: totEx,
            personal: Number(pstats.month_personal_exits_count || 0),
            business: Number(pstats.month_business_exits_count || 0),
          })
        : "0";
    }
    if ($("profValDeductedMonth")) {
      const mSum = state.data?.month?.summary || {};
      const dedMin = Number(pstats.month_deducted_minutes ?? mSum.deducted_minutes ?? 0);
      $("profValDeductedMonth").textContent = mSum.deducted_hm || (dedMin > 0 ? fmtDur(dedMin) : `0 ${tr("unitH")}`);
    }
    const yearNum = pstats.year || new Date().getFullYear();
    if ($("profLblYearTotals")) {
      $("profLblYearTotals").textContent = tr("profLblYearTotals", { year: yearNum });
    }
    if ($("profValYearTotals")) {
      $("profValYearTotals").textContent = tr("profYearTotalsFmt", {
        vac: Number(pstats.year_concediu_days || 0),
        med: Number(pstats.year_medical_days || 0),
        rem: Number(pstats.year_remote_days || 0),
      });
    }

    // Upcoming leaves card
    const todayIso = sched.today_date || "";
    const upcoming = leaves
      .filter((lv) => !todayIso || lv.end_date >= todayIso)
      .sort((a, b) => String(a.start_date).localeCompare(String(b.start_date)));
    if ($("profUpcomingCount")) {
      $("profUpcomingCount").textContent = String(upcoming.length);
    }
    const upList = $("profUpcomingList");
    if (upList) {
      upList.textContent = "";
      if (!upcoming.length) {
        const empty = document.createElement("p");
        empty.className = "empty-note";
        empty.textContent = tr("profUpcomingEmpty");
        upList.appendChild(empty);
      } else {
        for (const lv of upcoming.slice(0, 3)) {
          const row = document.createElement("div");
          row.className = "record-item";

          const left = document.createElement("div");
          left.className = "record-left";

          const icon = document.createElement("span");
          icon.className = "record-emoji";
          icon.textContent = lv.event_type === "concediu" ? "🏖" : lv.event_type === "medical" ? "🏥" : "🏠";

          const meta = document.createElement("div");
          const titleEl = document.createElement("strong");
          titleEl.className = "record-title";
          titleEl.textContent = lv.title || lv.event_type;

          const subEl = document.createElement("span");
          subEl.className = "record-sub mono";
          const period = lv.start_date === lv.end_date ? lv.start_dmy : `${lv.start_dmy} – ${lv.end_dmy}`;
          const daysCnt = countWorkingDays(lv.start_date, lv.end_date);
          subEl.textContent = `${period} · ${tr("attendedDaysVal", { n: daysCnt })}`;

          meta.appendChild(titleEl);
          meta.appendChild(subEl);
          left.appendChild(icon);
          left.appendChild(meta);
          row.appendChild(left);
          upList.appendChild(row);
        }
      }
    }

    // Rules & Bot link
    $("profValNorm").textContent = tr("normDayFmt", { h: stdH });
    $("profValHours").textContent = `${sched.work_start || "09:00"} – ${sched.work_end || "18:00"}`;
    if ($("profValLunch")) {
      $("profValLunch").textContent = tr("profLunchFmt", { min: sched.lunch_free_minutes ?? 30 });
    }
    $("profValTz").textContent = sched.timezone || "Europe/Chisinau";
    const botLink = $("profValBot");
    if (botLink) {
      botLink.textContent = `@${botUsername}`;
      botLink.href = `https://t.me/${botUsername}`;
    }
    $("adminPromoCard").classList.toggle("hidden", !user.is_admin);
  }

  function renderAll() {
    applyStaticTranslations();
    $("telegramOnlyView")?.classList.add("hidden");
    $("loadingView").classList.add("hidden");
    $("btnHeaderAssistant")?.classList.remove("hidden");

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

    syncBottomNav();
    renderHome();
    renderPersonalCalendar();
    renderOfficeRoster();
    renderProfile();
    tickLiveTimers();
  }

  function updateHomeLiveStatus() {
    if (!state.data?.registered || !state.data?.today) return;
    const today = state.data.today;
    if (today.status !== "present" && today.status !== "remote") return;
    const openExit = state.data.open_exit;
    const stdH = state.data.schedule?.standard_work_hours || 9;
    const subEl = $("todayStatusSub");
    const clockSpan = $("todayLiveClockSpan");
    const live = computeWorkLiveState(today, openExit);
    const hms = fmtHms(live.elapsedSec);

    if (clockSpan) {
      if (clockSpan.textContent !== hms) clockSpan.textContent = hms;
      clockSpan.classList.toggle("is-paused", live.isPaused);
    }

    const liveTodayMin = Math.max(0, Math.floor((live.elapsedSec || 0) / 60));
    const fmtCompactHm = (mins) => {
      const mTotal = Math.max(0, Math.floor(mins));
      const hh = Math.floor(mTotal / 60);
      const mm = mTotal % 60;
      const hu = tr("unitH");
      const mu = state.lang === "ru" ? "м" : "m";
      if (hh === 0) return mm > 0 ? `${mm} ${mu}` : `0 ${hu}`;
      if (mm === 0) return `${hh} ${hu}`;
      return `${hh}${hu} ${String(mm).padStart(2, "0")}${mu}`;
    };
    const mObj = state.data?.month;
    const todayIso = state.data?.schedule?.today_date || "";
    const isCurrentMonth = mObj && todayIso && mObj.ym === todayIso.slice(0, 7);
    if (isCurrentMonth && mObj.summary && typeof mObj.summary.completed_past_worked_minutes === "number") {
      const totalExactMin = mObj.summary.completed_past_worked_minutes + liveTodayMin;
      const hEl = $("homeKpiHours");
      if (hEl) {
        const nextH = fmtCompactHm(totalExactMin);
        if (hEl.textContent !== nextH) hEl.textContent = nextH;
      }
      const subTodayEl = $("homeKpiTodaySub");
      if (subTodayEl) {
        const nextTd = tr("homeKpiTodayFmt", { v: fmtCompactHm(liveTodayMin) });
        if (subTodayEl.textContent !== nextTd) subTodayEl.textContent = nextTd;
      }
    }

    if (subEl) {
      let nextSub = "";
      if (live.phase === "departed") {
        nextSub = tr("statusDepartedSub", {
          time: live.departureTime || today.departure_time || "",
          worked: dayHoursStr(today),
        });
      } else if (live.phase === "before_start") {
        nextSub = tr("statusBeforeStartSub", { start: live.startLabel, h: stdH });
      } else if (live.phase === "paused") {
        nextSub = tr("statusLivePausedSub", { h: stdH });
      } else if (live.phase === "overtime") {
        nextSub = tr("statusOvertimeSub", { h: stdH, start: live.startLabel });
      } else if (live.phase === "completed") {
        nextSub = tr("statusCompletedSub", { worked: dayHoursStr(today) });
      } else if (today.deducted_minutes > 0) {
        nextSub = tr("statusLiveDedSub", {
          start: live.startLabel,
          ded: fmtHours(today.deducted_minutes),
          plan: dayHoursStr(today),
        });
      } else if (today.status === "remote") {
        nextSub = tr("statusRemoteLiveSub", { start: live.startLabel, h: stdH });
      } else if (live.hasArrival) {
        nextSub = tr("statusLiveArrSub", { time: live.startLabel, h: stdH });
      } else {
        nextSub = tr("statusLiveAutoSub", { start: live.startLabel, h: stdH });
      }
      if (subEl.textContent !== nextSub) subEl.textContent = nextSub;
    }
  }

  function updateClock() {
    const sec = getCompanyNowSeconds();
    const hh = Math.floor(sec / 3600) % 24;
    const mm = Math.floor((sec % 3600) / 60);
    const el = $("liveClock");
    if (el) {
      const hm = `${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;
      if (el.textContent !== hm) el.textContent = hm;
    }
  }

  function tickLiveTimers() {
    updateClock();
    updateHomeLiveStatus();
    const extraMin = Math.floor((Date.now() - state.fetchedAtMs) / 60000);
    const openExit = state.data?.open_exit;
    if (openExit && $("openExitSub")) {
      const txt = tr("openExitMeta", {
        hm: openExit.start_hm,
        dur: fmtDur((openExit.elapsed_minutes || 0) + extraMin),
      });
      if ($("openExitSub").textContent !== txt) $("openExitSub").textContent = txt;
    }
    document.querySelectorAll("#todayExitsList [data-live-exit-reason]").forEach((el) => {
      const base = Number(el.dataset.liveExitBaseMin || 0);
      const curMin = base + extraMin;
      const reason = el.dataset.liveExitReason;
      const nextTxt = reason === "business"
        ? (curMin > 0 ? `${tr("titleExitBusiness")} (${fmtDur(curMin)} · ${tr("exitBusinessTag")})` : `${tr("titleExitBusiness")} (${tr("exitBusinessTag")})`)
        : (curMin === 0 ? `${tr("titleExitPersonal")} (${tr("exitAwayInProgress")})` : `${tr("titleExitPersonal")} (−${fmtDur(curMin)})`);
      if (el.textContent !== nextTxt) el.textContent = nextTxt;
    });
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
    if (state.voiceState !== "idle") {
      stopAssistantVoice({ cancel: true });
    }
    state.openSheetId = null;
    $("sheetBackdrop").classList.remove("open");
    document.querySelectorAll(".bottom-sheet.open").forEach((s) => s.classList.remove("open"));
    document.body.style.overflow = "";
    if (tg && tg.BackButton) { try { tg.BackButton.hide(); } catch (_) {} }
    if (withHaptic) haptic("selection");
  }

  function openLeaveSheet(eventType, preselectDate = null) {
    state.leaveType = eventType;
    state.leaveScope = "one";
    const targetIso = preselectDate || state.data?.schedule?.today_date || isoDate(new Date());
    const d = new Date(targetIso + "T12:00:00");
    state.pickerYear = d.getFullYear();
    state.pickerMonth = d.getMonth() + 1;
    state.pickStart = targetIso;
    state.pickEnd = targetIso;
    if ($("leaveCommentInput")) $("leaveCommentInput").value = "";

    $("leaveSheetTitle").textContent = leaveTitle(eventType);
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
    const dObj = dict();
    $("sheetCalMonthLabel").textContent = `${dObj.months[state.pickerMonth - 1]} ${state.pickerYear}`;

    const wdRow = $("sheetCalWeekdays");
    wdRow.textContent = "";
    for (const wd of dObj.weekdaysShort) {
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

  // Exit Sheet UI (3 modes: hours | interval | now)
  function updateExitSheetUI() {
    $("optExitBusiness").classList.toggle("active", state.exitReason === "business");
    $("optExitPersonal").classList.toggle("active", state.exitReason === "personal");
    $("personalExitOptions").classList.toggle("hidden", state.exitReason !== "personal");

    const posMap = { hours: "0", interval: "1", now: "2" };
    const pmToggle = $("personalModeToggle");
    pmToggle.dataset.pos = posMap[state.personalMode] || "0";
    $("btnPmodeHours").classList.toggle("active", state.personalMode === "hours");
    $("btnPmodeInterval").classList.toggle("active", state.personalMode === "interval");
    $("btnPmodeNow").classList.toggle("active", state.personalMode === "now");
    $("personalSliderBlock").classList.toggle("hidden", state.personalMode !== "hours");
    $("personalIntervalBlock").classList.toggle("hidden", state.personalMode !== "interval");
    $("personalNowHint").classList.toggle("hidden", state.personalMode !== "now");

    const stdMin = state.data?.schedule?.standard_work_minutes || 540;
    const alreadyDed = state.data?.today?.deducted_minutes || 0;

    // Slider preview
    const slider = $("exitDurationSlider");
    slider.value = String(state.exitDurationMin);
    const pct = ((state.exitDurationMin - 15) / (360 - 15)) * 100;
    slider.style.setProperty("--pct", `${Math.max(0, Math.min(100, pct))}%`);
    $("exitSliderVal").textContent = fmtDur(state.exitDurationMin);
    const netMin = Math.max(0, stdMin - alreadyDed - state.exitDurationMin);
    $("exitNetPreview").textContent = tr("netPreview", { net: fmtHours(netMin) });

    document.querySelectorAll("#exitPresetRow .preset-btn").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.min) === state.exitDurationMin);
    });

    // Interval preview
    const sMin = parseHmMinutes(state.exitStartHm);
    const eMin = parseHmMinutes(state.exitEndHm);
    if (sMin != null && eMin != null && eMin > sMin) {
      const diff = eMin - sMin;
      $("exitIntervalDur").textContent = fmtDur(diff);
      const netInt = Math.max(0, stdMin - alreadyDed - diff);
      $("exitIntervalNetPreview").textContent = tr("netPreview", { net: fmtHours(netInt) });
    } else {
      $("exitIntervalDur").textContent = "—";
      $("exitIntervalNetPreview").textContent = tr("invalidInterval");
    }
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

  async function handleCheckInOffice() {
    await runBusy($("btnCheckInOffice"), async () => {
      const res = await apiCall("checkin", {});
      ingestState(res);
      triggerCelebration(tr("celebCheckIn"));
    });
  }

  async function handleCheckOutOffice() {
    await runBusy($("btnCheckOutOffice"), async () => {
      const res = await apiCall("checkout", {});
      ingestState(res);
      triggerCelebration(tr("celebCheckOut"));
    });
  }

  async function handleUndoCheckOut() {
    await runBusy($("btnUndoCheckOut"), async () => {
      const res = await apiCall("checkout/undo", {});
      ingestState(res);
      showToast(tr("toastPresenceRestored"), "success");
    });
  }

  function confirmDialog(message) {
    if (tg && typeof tg.showConfirm === "function") {
      return new Promise((resolve) => {
        try {
          tg.showConfirm(message, (ok) => resolve(Boolean(ok)));
        } catch (_) {
          resolve(window.confirm(message));
        }
      });
    }
    return Promise.resolve(window.confirm(message));
  }

  async function handleRosterClearAll() {
    const counts = state.data?.office_roster?.counts || {};
    const activeTotal =
      counts.active_total ??
      ((counts.in_office || 0) + (counts.remote || 0) + (counts.out_now || 0));
    if (activeTotal <= 0) {
      showToast(tr("toastNoneActive"), "default");
      return;
    }
    const confirmed = await confirmDialog(tr("confirmRosterClearAll", { count: activeTotal }));
    if (!confirmed) return;

    await runBusy($("btnRosterClearAll"), async () => {
      const res = await apiCall("admin/clear-all-presence", {
        departure_time: getCompanyNowHm(),
      });
      const clearedCnt = res.cleared_count ?? activeTotal;
      ingestState(res);
      showToast(tr("toastAllCleared", { count: clearedCnt }), "success");
    });
  }

  async function handleSubmitAdminClearOne() {
    if (!state.admClearUser) return;
    const depTime = ($("admClearOneTime")?.value || state.admClearTime || getCompanyNowHm()).trim();
    if (parseHmMinutes(depTime) == null) {
      showToast(tr("invalidArrivalRange"), "error");
      return;
    }
    const targetName = state.admClearUser.full_name;
    await runBusy($("btnSubmitAdminClearOne"), async () => {
      const res = await apiCall("admin/clear-presence", {
        user_id: state.admClearUser.id,
        action: "clear",
        departure_time: depTime,
      });
      closeAllSheets(false);
      ingestState(res);
      showToast(tr("toastOneCleared", { name: targetName }), "success");
    });
  }

  async function handleRosterRestoreOne(emp) {
    if (!emp) return;
    await runBusy(null, async () => {
      const res = await apiCall("admin/clear-presence", {
        user_id: emp.id,
        action: "restore",
      });
      ingestState(res);
      showToast(tr("toastOneRestored", { name: emp.full_name }), "success");
    });
  }

  async function handleSubmitAdminAutoClear() {
    const enabled = Boolean($("admAutoClearEnabled")?.checked);
    const timeVal = ($("admAutoClearTime")?.value || state.admAutoClearTime || "22:00").trim();
    if (parseHmMinutes(timeVal) == null) {
      showToast(tr("invalidArrivalRange"), "error");
      return;
    }
    const scope = state.admAutoClearScope === "selected" ? "selected" : "all";
    const userIds = scope === "selected" ? [...state.admAutoClearUserIds] : [];
    if (enabled && scope === "selected" && userIds.length === 0) {
      showToast(tr("errAcSelectEmployee"), "error");
      return;
    }
    await runBusy($("btnSubmitAdminAutoClear"), async () => {
      const res = await apiCall("admin/auto-clear", {
        enabled,
        time: timeVal,
        scope,
        user_ids: userIds,
      });
      closeAllSheets(false);
      ingestState(res);
      showToast(tr("toastAutoClearSaved"), "success");
    });
  }

  async function handleSubmitAdminArrival() {
    if (!state.admArrUser) return;
    const workDate = ($("admArrDate")?.value || state.data?.schedule?.today_date || isoDate(new Date())).trim();
    const comment = ($("admArrCommentInput")?.value || "").trim();
    const payload = {
      user_id: state.admArrUser.id,
      work_date: workDate,
      mode: state.admArrMode,
      note: comment,
    };

    if (state.admArrMode === "range") {
      const sMin = parseHmMinutes(state.admArrStart);
      const eMin = parseHmMinutes(state.admArrEnd);
      if (sMin == null || eMin == null || eMin <= sMin) {
        showToast(tr("invalidArrivalRange"), "error");
        return;
      }
      payload.arrival_time = state.admArrStart;
      payload.arrival_time_end = state.admArrEnd;
    } else {
      const tMin = parseHmMinutes(state.admArrExact);
      if (tMin == null) {
        showToast(tr("invalidArrivalRange"), "error");
        return;
      }
      payload.arrival_time = state.admArrExact;
    }

    await runBusy($("btnSubmitAdminArrival"), async () => {
      const res = await apiCall("admin/mark-arrival", payload);
      closeAllSheets(false);
      ingestState(res);
      triggerCelebration(tr("celebAdminArrival"));
    });
  }

  async function handleClearAdminArrival() {
    if (!state.admArrUser) return;
    const workDate = ($("admArrDate")?.value || state.data?.schedule?.today_date || isoDate(new Date())).trim();
    await runBusy($("btnClearAdminArrival"), async () => {
      const res = await apiCall("admin/mark-arrival", {
        user_id: state.admArrUser.id,
        work_date: workDate,
        mode: "clear",
      });
      closeAllSheets(false);
      ingestState(res);
      showToast(tr("toastArrivalCleared"), "success");
    });
  }

  async function handleLanguageChange(newLang) {
    if (!I18N[newLang] || newLang === state.lang) return;
    state.lang = newLang;
    haptic("selection");
    applyStaticTranslations();
    if (state.data?.registered) {
      renderHome();
      renderPersonalCalendar();
      renderOfficeRoster();
      renderProfile();
    }
    if (state.openSheetId === "leaveSheet") {
      $("leaveSheetTitle").textContent = leaveTitle(state.leaveType);
      renderSheetCalendar();
    } else if (state.openSheetId === "exitSheet") {
      updateExitSheetUI();
    } else if (state.openSheetId === "adminArrivalSheet") {
      updateAdminArrivalUI();
    } else if (state.openSheetId === "adminClearOneSheet") {
      updateAdminClearOneUI();
    } else if (state.openSheetId === "adminAutoClearSheet") {
      updateAdminAutoClearUI();
    } else if (state.openSheetId === "assistantSheet") {
      renderAssistantExamples();
      renderAssistantMessages();
    }
    if (!INIT_DATA) {
      showToast(tr("toastLangUpdated"), "success");
      return;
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
    const payload = {
      reason_type: state.exitReason,
      comment,
    };

    if (state.exitReason === "business") {
      payload.mode = "log";
    } else if (state.personalMode === "now") {
      payload.mode = "now";
    } else if (state.personalMode === "interval") {
      const sMin = parseHmMinutes(state.exitStartHm);
      const eMin = parseHmMinutes(state.exitEndHm);
      if (sMin == null || eMin == null || eMin <= sMin) {
        showToast(tr("invalidInterval"), "error");
        return;
      }
      payload.mode = "hours";
      payload.start_hm = state.exitStartHm;
      payload.end_hm = state.exitEndHm;
      payload.duration_minutes = eMin - sMin;
    } else {
      payload.mode = "hours";
      payload.duration_minutes = state.exitDurationMin;
    }

    await runBusy($("btnSubmitExit"), async () => {
      const res = await apiCall("exit", payload);
      if ($("exitCommentInput")) $("exitCommentInput").value = "";
      closeAllSheets(false);
      ingestState(res);
      triggerCelebration(tr("celebExit"));
    });
  }

  async function handleReturnOffice(exitId = null) {
    const payload = exitId ? { exit_id: exitId } : {};
    await runBusy($("btnReturnOffice"), async () => {
      const res = await apiCall("exit/return", payload);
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

  // =========================================================================
  // Smart Assistant Bottom Sheet
  // =========================================================================
  function syncAssistantExamplesVisibility() {
    const wrap = $("assistantExamples");
    if (!wrap) return;
    const hasMsgs = state.assistantHistory.some((m) => m.role === "user" || m.role === "bot");
    const show = state.assistantExamplesOpen === null ? !hasMsgs : Boolean(state.assistantExamplesOpen);
    wrap.classList.toggle("collapsed", !show);
  }

  function renderAssistantExamples() {
    const wrap = $("assistantExamples");
    if (!wrap) return;
    wrap.textContent = "";
    const examples = dict().assistantExamples || I18N.ru.assistantExamples;
    for (const phrase of examples) {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "assistant-chip";
      chip.textContent = phrase;
      chip.addEventListener("click", () => {
        const input = $("assistantInput");
        if (input) input.value = phrase;
        handleAssistantSubmit(phrase);
      });
      wrap.appendChild(chip);
    }
    syncAssistantExamplesVisibility();
  }

  function renderAssistantMessages() {
    const box = $("assistantMessages");
    if (!box) return;
    box.textContent = "";

    const clearBtn = $("btnAssistantClear");
    if (clearBtn) {
      const hasMsgs = state.assistantHistory.some((m) => m.role === "user" || m.role === "bot");
      clearBtn.classList.toggle("hidden", !hasMsgs);
      clearBtn.setAttribute("aria-label", tr("assistantClearAria"));
      clearBtn.title = tr("assistantClearAria");
    }

    const items = state.assistantHistory.length
      ? state.assistantHistory
      : [{ role: "bot", text: tr("assistantWelcome"), summary: "" }];

    for (const msg of items) {
      const bubble = document.createElement("div");
      bubble.className = `assist-msg ${msg.role}`;
      const textNode = document.createElement("div");
      textNode.textContent = msg.text;
      bubble.appendChild(textNode);

      if (msg.summary) {
        const pill = document.createElement("span");
        pill.className = "assist-summary-pill";
        pill.textContent = `✓ ${msg.summary}`;
        bubble.appendChild(pill);
      }
      box.appendChild(bubble);
    }
    box.scrollTop = box.scrollHeight;
    syncAssistantExamplesVisibility();
  }

  function syncAdminBroadcastUI() {
    document.querySelectorAll("#admBcKindGroup .adm-bc-chip").forEach((b) => {
      b.classList.toggle("active", b.dataset.bcKind === state.admBcKind);
    });
    document.querySelectorAll("#admBcAudienceGroup .adm-bc-chip").forEach((b) => {
      b.classList.toggle("active", b.dataset.bcAud === state.admBcAudience);
    });
    const isSingle = Boolean(state.admBcTargetUser);
    $("admBcAudienceField")?.classList.toggle("hidden", isSingle);
    $("admBcTargetEmpBox")?.classList.toggle("hidden", !isSingle);
    if (isSingle && $("admBcTargetEmpName")) {
      $("admBcTargetEmpName").textContent = `👤 ${state.admBcTargetUser.full_name}`;
    }
  }

  function openAdminBroadcastSheet(emp = null) {
    if (!state.data?.user?.is_admin) return;
    state.admBcTargetUser = emp ? { id: emp.id, full_name: emp.full_name } : null;
    state.admBcKind = emp ? "ping_checkin" : "message";
    state.admBcAudience = emp ? "selected" : "all";
    const inp = $("admBcMessage");
    if (inp) {
      inp.value = emp ? tr("admBcTplIn") : "";
    }
    syncAdminBroadcastUI();
    openSheet("adminBroadcastSheet");
  }

  async function submitAdminBroadcast() {
    if (state.busy) return;
    const msg = ($("admBcMessage")?.value || "").trim();
    if (state.admBcKind === "message" && !msg) {
      showToast(tr("admBcErrEmpty"), "error");
      return;
    }
    const body = {
      kind: state.admBcKind,
      audience: state.admBcTargetUser ? "selected" : state.admBcAudience,
      message: msg,
    };
    if (state.admBcTargetUser) {
      body.user_ids = [Number(state.admBcTargetUser.id)];
    }
    state.busy = true;
    const btn = $("btnSubmitAdminBroadcast");
    if (btn) btn.disabled = true;
    try {
      const res = await apiCall("admin/broadcast", body);
      if (res.office_roster) {
        state.data.office_roster = res.office_roster;
        renderOfficeRoster();
      }
      const r = res.result || {};
      closeAllSheets(false);
      showToast(tr("admBcSentToast", { sent: r.sent_count || 0, total: r.total_targets || 0 }), "success");
    } catch (err) {
      showToast((err && err.message) || tr("toastNetError"), "error");
    } finally {
      state.busy = false;
      if (btn) btn.disabled = false;
    }
  }

  async function handleAssistantClear() {
    if (state.assistantSending) return;
    if (state.voiceState !== "idle") stopAssistantVoice({ cancel: true });
    haptic("selection");
    state.assistantHistory = [];
    saveAssistantHistoryCache([]);
    renderAssistantMessages();
    try {
      const res = await apiCall("assistant/clear", {});
      ingestState(res);
    } catch (_) {
      // Local memory already cleared
    }
    showToast(tr("assistantCleared"), "success");
  }

  function openAssistantSheet() {
    if (!state.data?.registered) {
      showToast(tr("onbSubtitle"), "error");
      return;
    }
    renderAssistantExamples();
    renderAssistantMessages();
    updateAssistantVoiceUI();
    openSheet("assistantSheet");
    const isTouch = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
    if (!isTouch) {
      setTimeout(() => $("assistantInput")?.focus(), 160);
    }
  }

  // =========================================================================
  // Voice Command Input (Multilingual RU/RO/EN: Server Audio + WAV + Speech)
  // =========================================================================
  function getVoiceLocale(lang) {
    if (lang === "ro") return "ro-RO";
    if (lang === "en") return "en-US";
    return "ru-RU";
  }

  function clearVoiceTimers() {
    if (state.voiceTimerId) {
      clearInterval(state.voiceTimerId);
      state.voiceTimerId = null;
    }
    if (state.voiceMaxStopId) {
      clearTimeout(state.voiceMaxStopId);
      state.voiceMaxStopId = null;
    }
    if (state.voiceStartWatchdogId) {
      clearTimeout(state.voiceStartWatchdogId);
      state.voiceStartWatchdogId = null;
    }
    if (state.voiceStopWatchdogId) {
      clearTimeout(state.voiceStopWatchdogId);
      state.voiceStopWatchdogId = null;
    }
    if (state.voicePreviewTimerId) {
      clearInterval(state.voicePreviewTimerId);
      state.voicePreviewTimerId = null;
    }
    if (state.voiceHideCancelId) {
      clearTimeout(state.voiceHideCancelId);
      state.voiceHideCancelId = null;
    }
  }

  function stopVoiceMeterAndAudioGraph() {
    if (state.voiceMeterRafId) {
      cancelAnimationFrame(state.voiceMeterRafId);
      state.voiceMeterRafId = null;
    }
    const bar = $("assistantVoiceStatus");
    if (bar) {
      bar.classList.remove("is-live-meter");
      bar.querySelectorAll(".voice-status-bars i").forEach((el) => {
        el.style.height = "";
      });
    }
    if (state.voiceWavProcessor) {
      state.voiceWavProcessor.onaudioprocess = null;
      try { state.voiceWavProcessor.disconnect(); } catch (_) {}
      state.voiceWavProcessor = null;
    }
    if (state.voiceWavSource) {
      try { state.voiceWavSource.disconnect(); } catch (_) {}
      state.voiceWavSource = null;
    }
    if (state.voiceWavGain) {
      try { state.voiceWavGain.disconnect(); } catch (_) {}
      state.voiceWavGain = null;
    }
    state.voiceAnalyser = null;
    if (state.voiceAudioCtx) {
      const ctx = state.voiceAudioCtx;
      state.voiceAudioCtx = null;
      try {
        if (ctx.state !== "closed") ctx.close().catch(() => {});
      } catch (_) {}
    }
  }

  function releaseVoiceStream() {
    if (state.voiceStream) {
      try {
        state.voiceStream.getTracks().forEach((t) => t.stop());
      } catch (_) {}
      state.voiceStream = null;
    }
  }

  function stopCompanionLiveCaptions() {
    const liveRec = state.voiceLiveSpeechRec;
    state.voiceLiveSpeechRec = null;
    if (liveRec) {
      liveRec.onstart = null;
      liveRec.onresult = null;
      liveRec.onerror = null;
      liveRec.onend = null;
      try { liveRec.abort(); } catch (_) {
        try { liveRec.stop(); } catch (_) {}
      }
    }
  }

  function detachVoiceHandles({ abortSpeech = false, stopRecorder = false } = {}) {
    stopCompanionLiveCaptions();

    const rec = state.voiceRecognition;
    state.voiceRecognition = null;
    if (rec) {
      rec.onstart = null;
      rec.onresult = null;
      rec.onerror = null;
      rec.onend = null;
      try {
        if (abortSpeech) rec.abort();
        else rec.stop();
      } catch (_) {
        try { rec.abort(); } catch (_) {}
      }
    }

    const recorder = state.voiceRecorder;
    state.voiceRecorder = null;
    if (recorder) {
      recorder.ondataavailable = null;
      recorder.onstop = null;
      recorder.onerror = null;
      if (stopRecorder && recorder.state && recorder.state !== "inactive") {
        try { recorder.stop(); } catch (_) {}
      }
    }
  }

  function setVoiceLivePreview(text) {
    const cleaned = String(text || "").replace(/\s+/g, " ").trim();
    state.voiceLiveText = cleaned;
    const preview = $("assistantVoicePreview");
    const textEl = $("assistantVoicePreviewText");
    if (textEl) {
      if (cleaned) {
        textEl.textContent = cleaned;
        textEl.classList.remove("is-placeholder");
      } else {
        textEl.textContent = tr("voicePreviewPlaceholder");
        textEl.classList.add("is-placeholder");
      }
    }
    if (preview) {
      preview.scrollTop = preview.scrollHeight;
    }
    const input = $("assistantInput");
    if (input && cleaned) {
      input.value = state.voiceBaseInput
        ? `${state.voiceBaseInput} ${cleaned}`.trim()
        : cleaned;
    }
  }

  function resetVoiceToIdle({ abortSpeech = true, stopRecorder = true } = {}) {
    clearVoiceTimers();
    stopVoiceMeterAndAudioGraph();
    detachVoiceHandles({ abortSpeech, stopRecorder });
    releaseVoiceStream();
    state.voiceChunks = [];
    state.voiceWavBuffers = [];
    state.voiceLiveText = "";
    state.voiceLiveGotBrowserWords = false;
    state.voiceLiveServerActive = false;
    state.voicePreviewInFlight = false;
    state.voicePreviewLastByteSize = 0;
    state.voiceMode = null;
    state.voiceStopping = false;
    state.voiceState = "idle";
    updateAssistantVoiceUI();
  }

  function formatVoiceElapsed(ms) {
    const sec = Math.max(0, Math.floor(ms / 1000));
    const mm = String(Math.floor(sec / 60)).padStart(2, "0");
    const ss = String(sec % 60).padStart(2, "0");
    return `${mm}:${ss}`;
  }

  function updateAssistantVoiceUI() {
    const btn = $("btnAssistantVoice");
    const bar = $("assistantVoiceStatus");
    const lbl = $("assistantVoiceStatusText");
    const timer = $("assistantVoiceTimer");
    const cancelBtn = $("btnAssistantVoiceCancel");
    const preview = $("assistantVoicePreview");
    const previewLabel = $("assistantVoicePreviewLabel");
    const previewLangBadge = $("assistantVoiceLangBadge");
    const previewText = $("assistantVoicePreviewText");
    const isStart = state.voiceState === "starting";
    const isRec = state.voiceState === "recording";
    const isTr = state.voiceState === "transcribing";
    const isActive = isStart || isRec;

    if (btn) {
      btn.classList.toggle("is-recording", isActive);
      btn.classList.toggle("is-transcribing", isTr);
      btn.setAttribute("aria-pressed", isActive ? "true" : "false");
      btn.setAttribute("aria-label", isActive ? tr("voiceStopAria") : tr("voiceStartAria"));
      btn.disabled = isTr || state.assistantSending;
    }
    if (preview) {
      preview.classList.toggle("hidden", !isRec && !isTr);
      preview.classList.toggle("is-finalizing", isTr);
    }
    if (previewLabel) {
      previewLabel.textContent = tr("voicePreviewLabel");
    }
    if (previewLangBadge) {
      previewLangBadge.textContent = state.data?.voice_server_enabled
        ? "RU · RO · EN"
        : String(state.lang || "ru").toUpperCase();
    }
    if (previewText) {
      if (state.voiceLiveText) {
        previewText.textContent = state.voiceLiveText;
        previewText.classList.remove("is-placeholder");
      } else {
        previewText.textContent = tr("voicePreviewPlaceholder");
        previewText.classList.add("is-placeholder");
      }
    }
    if (bar) {
      bar.classList.toggle("hidden", !isActive && !isTr);
      bar.classList.toggle("is-transcribing", isTr || isStart);
    }
    if (lbl) {
      if (isTr) lbl.textContent = tr("voiceTranscribing");
      else if (isStart) lbl.textContent = tr("voiceStarting");
      else lbl.textContent = tr("voiceListening");
    }
    if (timer) {
      timer.textContent = isRec
        ? formatVoiceElapsed(Date.now() - (state.voiceStartedAtMs || Date.now()))
        : "";
    }
    if (cancelBtn) {
      cancelBtn.setAttribute("aria-label", tr("voiceCancelAria"));
    }
  }

  function blobToBase64(blob) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onloadend = () => {
        const res = String(reader.result || "");
        const commaIdx = res.indexOf(",");
        resolve(commaIdx >= 0 ? res.slice(commaIdx + 1) : res);
      };
      reader.onerror = () => reject(new Error("Audio read failed"));
      reader.readAsDataURL(blob);
    });
  }

  function canCaptureAudio() {
    return Boolean(
      navigator.mediaDevices &&
      typeof navigator.mediaDevices.getUserMedia === "function"
    );
  }

  function getAudioContextCtor() {
    return window.AudioContext || window.webkitAudioContext || null;
  }

  function pickRecorderMimeType() {
    if (typeof MediaRecorder === "undefined" || typeof MediaRecorder.isTypeSupported !== "function") {
      return "";
    }
    const candidates = [
      "audio/webm;codecs=opus",
      "audio/webm",
      "audio/mp4",
      "audio/ogg;codecs=opus",
    ];
    return candidates.find((m) => MediaRecorder.isTypeSupported(m)) || "";
  }

  function encodeWav16k(float32Chunks, inputSampleRate) {
    const srcRate = Math.max(8000, Number(inputSampleRate) || 44100);
    const targetRate = 16000;
    let totalLen = 0;
    for (let i = 0; i < float32Chunks.length; i++) {
      totalLen += float32Chunks[i].length;
    }
    if (totalLen === 0) return new Blob([], { type: "audio/wav" });

    const merged = new Float32Array(totalLen);
    let offset = 0;
    for (let i = 0; i < float32Chunks.length; i++) {
      merged.set(float32Chunks[i], offset);
      offset += float32Chunks[i].length;
    }

    let samples;
    if (srcRate === targetRate) {
      samples = merged;
    } else {
      const ratio = srcRate / targetRate;
      const outLen = Math.max(1, Math.floor(merged.length / ratio));
      samples = new Float32Array(outLen);
      for (let i = 0; i < outLen; i++) {
        const start = Math.floor(i * ratio);
        const end = Math.min(merged.length, Math.max(start + 1, Math.floor((i + 1) * ratio)));
        let sum = 0;
        for (let j = start; j < end; j++) sum += merged[j];
        samples[i] = sum / (end - start);
      }
    }

    const dataSize = samples.length * 2;
    const buffer = new ArrayBuffer(44 + dataSize);
    const view = new DataView(buffer);
    const writeStr = (pos, str) => {
      for (let i = 0; i < str.length; i++) view.setUint8(pos + i, str.charCodeAt(i));
    };

    writeStr(0, "RIFF");
    view.setUint32(4, 36 + dataSize, true);
    writeStr(8, "WAVE");
    writeStr(12, "fmt ");
    view.setUint32(16, 16, true); // PCM chunk size
    view.setUint16(20, 1, true); // Linear PCM
    view.setUint16(22, 1, true); // Mono
    view.setUint32(24, targetRate, true);
    view.setUint32(28, targetRate * 2, true); // Byte rate
    view.setUint16(32, 2, true); // Block align
    view.setUint16(34, 16, true); // 16-bit
    writeStr(36, "data");
    view.setUint32(40, dataSize, true);

    let ptr = 44;
    for (let i = 0; i < samples.length; i++) {
      const s = Math.max(-1, Math.min(1, samples[i]));
      view.setInt16(ptr, s < 0 ? s * 0x8000 : s * 0x7fff, true);
      ptr += 2;
    }
    return new Blob([buffer], { type: "audio/wav" });
  }

  function startVoiceMeter(stream, sessionId, existingCtx = null, existingSource = null) {
    try {
      const AudioCtx = getAudioContextCtor();
      if (!AudioCtx && !existingCtx) return;
      const ctx = existingCtx || new AudioCtx();
      if (!existingCtx) state.voiceAudioCtx = ctx;
      if (ctx.state === "suspended") ctx.resume().catch(() => {});

      const source = existingSource || ctx.createMediaStreamSource(stream);
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 256;
      analyser.smoothingTimeConstant = 0.65;
      source.connect(analyser);
      state.voiceAnalyser = analyser;

      const bar = $("assistantVoiceStatus");
      const bars = bar ? Array.from(bar.querySelectorAll(".voice-status-bars i")) : [];
      if (!bar || bars.length === 0) return;

      bar.classList.add("is-live-meter");
      const buf = new Uint8Array(analyser.frequencyBinCount);
      const weights = [0.75, 1.0, 0.9, 0.65];

      const tick = () => {
        if (state.voiceSessionId !== sessionId || state.voiceState !== "recording" || !state.voiceAnalyser) {
          return;
        }
        analyser.getByteTimeDomainData(buf);
        let sumSq = 0;
        for (let i = 0; i < buf.length; i++) {
          const norm = (buf[i] - 128) / 128;
          sumSq += norm * norm;
        }
        const rms = Math.sqrt(sumSq / buf.length);
        const level = Math.min(1, rms * 5.2);
        const now = performance.now() / 180;
        bars.forEach((el, idx) => {
          const shimmer = 0.85 + 0.15 * Math.sin(now + idx * 1.3);
          const h = Math.round(4 + level * 10 * (weights[idx] || 0.8) * shimmer);
          el.style.height = `${Math.max(4, Math.min(14, h))}px`;
        });
        state.voiceMeterRafId = requestAnimationFrame(tick);
      };
      state.voiceMeterRafId = requestAnimationFrame(tick);
    } catch (_) {
      // Non-critical visual enhancement; CSS wave animation remains active
    }
  }

  // Stream A: Optional companion browser SpeechRecognition for 50ms live word-by-word captions
  // while high-accuracy server audio recording runs in parallel. Never blocks or throws errors.
  function startCompanionLiveCaptions(sessionId) {
    if (state.voiceSpeechBroken) return;
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (typeof SpeechRec !== "function") return;
    try {
      const liveRec = new SpeechRec();
      liveRec.lang = getVoiceLocale(state.lang);
      liveRec.interimResults = true;
      liveRec.continuous = true;
      liveRec.maxAlternatives = 1;
      state.voiceLiveSpeechRec = liveRec;

      liveRec.onresult = (event) => {
        if (
          state.voiceSessionId !== sessionId ||
          state.voiceState !== "recording" ||
          state.voiceLiveServerActive
        ) {
          return;
        }
        const finals = [];
        const interims = [];
        for (let i = 0; i < event.results.length; i++) {
          const res = event.results[i];
          const txt = (res[0] && res[0].transcript) ? String(res[0].transcript).trim() : "";
          if (!txt) continue;
          if (res.isFinal) finals.push(txt);
          else interims.push(txt);
        }
        const combined = [...finals, ...interims].join(" ").replace(/\s+/g, " ").trim();
        if (combined) {
          state.voiceLiveGotBrowserWords = true;
          setVoiceLivePreview(combined);
        }
      };

      liveRec.onerror = () => {
        if (state.voiceSessionId !== sessionId) return;
        stopCompanionLiveCaptions();
      };
      liveRec.onend = () => {
        if (state.voiceLiveSpeechRec === liveRec) state.voiceLiveSpeechRec = null;
      };
      liveRec.start();
    } catch (_) {
      stopCompanionLiveCaptions();
    }
  }

  function normalizeRecordedMime(rawMime) {
    const base = String(rawMime || "audio/webm").split(";")[0].trim().toLowerCase();
    if (base === "video/mp4" || base === "audio/x-m4a" || base === "audio/m4a") return "audio/mp4";
    if (base === "video/webm") return "audio/webm";
    if (base === "application/ogg") return "audio/ogg";
    if (base === "audio/x-wav" || base === "audio/wave") return "audio/wav";
    return base || "audio/webm";
  }

  // Stream B: Real-time periodic audio snapshots sent to server transcription
  // for streamable containers (WebM / WAV) so users see live RU/RO/EN words while speaking.
  function startLivePreviewLoop(sessionId, recMime) {
    if (!state.data?.voice_server_enabled) return;
    const normMime = normalizeRecordedMime(recMime);
    // MP4 containers need the final moov atom written on stop(), so skip partial snapshots for MP4
    if (normMime === "audio/mp4") return;
    if (state.voicePreviewTimerId) clearInterval(state.voicePreviewTimerId);
    state.voicePreviewInFlight = false;
    state.voicePreviewLastByteSize = 0;

    state.voicePreviewTimerId = setInterval(async () => {
      if (
        state.voiceSessionId !== sessionId ||
        state.voiceState !== "recording" ||
        state.voiceStopping ||
        state.voicePreviewInFlight
      ) {
        return;
      }

      let snapBlob = null;
      let snapMime = normMime;
      if (state.voiceMode === "wav") {
        if (state.voiceWavBuffers.length === 0) return;
        snapBlob = encodeWav16k(state.voiceWavBuffers.slice(), state.voiceWavSampleRate);
        snapMime = "audio/wav";
      } else if (state.voiceMode === "recorder") {
        if (state.voiceChunks.length === 0) return;
        snapBlob = new Blob(state.voiceChunks.slice(), { type: snapMime });
      }
      if (!snapBlob || snapBlob.size < 512) return;
      if (snapBlob.size <= state.voicePreviewLastByteSize + 256) return;

      state.voicePreviewInFlight = true;
      state.voicePreviewLastByteSize = snapBlob.size;
      try {
        const audioB64 = await blobToBase64(snapBlob);
        if (state.voiceSessionId !== sessionId || state.voiceState !== "recording") return;
        const cleanMime = normalizeRecordedMime(snapMime);
        const res = await apiCall(
          "assistant/transcribe",
          {
            audio_base64: audioB64,
            mime_type: cleanMime,
            language: state.lang,
            partial: true,
          },
          10000
        );
        if (state.voiceSessionId !== sessionId || state.voiceState !== "recording") return;
        const spoken = String(res?.transcript || "").trim();
        if (spoken) {
          state.voiceLiveServerActive = true;
          setVoiceLivePreview(spoken);
        }
      } catch (_) {
        // Silent ignore for partial preview errors; final transcription on stop handles errors
      } finally {
        state.voicePreviewInFlight = false;
      }
    }, 2500);
  }

  function startVoiceClock(sessionId) {
    if (state.voiceTimerId) clearInterval(state.voiceTimerId);
    if (state.voiceMaxStopId) clearTimeout(state.voiceMaxStopId);
    state.voiceStartedAtMs = Date.now();
    updateAssistantVoiceUI();
    state.voiceTimerId = setInterval(() => {
      if (state.voiceSessionId === sessionId && state.voiceState === "recording") {
        const timer = $("assistantVoiceTimer");
        if (timer) timer.textContent = formatVoiceElapsed(Date.now() - state.voiceStartedAtMs);
      }
    }, 250);
    // Safety cap: 30 seconds max per voice command
    state.voiceMaxStopId = setTimeout(() => {
      if (state.voiceSessionId === sessionId && state.voiceState === "recording") {
        stopAssistantVoice({ cancel: false });
      }
    }, 30000);
  }

  function finalizeVoiceCommand(text) {
    const cleaned = String(text || "").trim();
    const input = $("assistantInput");
    if (!cleaned) {
      showToast(tr("voiceNoSpeech"), "default");
      return;
    }
    if (input) input.value = cleaned;
    haptic("notify", "success");
    handleAssistantSubmit(cleaned);
  }

  function fallbackFromBrokenSpeech(sessionId) {
    if (state.voiceSessionId !== sessionId) return;
    state.voiceSpeechBroken = true;
    resetVoiceToIdle({ abortSpeech: true, stopRecorder: false });
    if (state.data?.voice_server_enabled && canCaptureAudio()) {
      startAudioCaptureMode();
    } else if (!state.data?.voice_server_enabled) {
      showToast(tr("voiceNeedApiKey"), "error");
      pushAssistantVoiceNotice(tr("voiceNeedApiKey"));
    } else {
      showToast(tr("voiceNotSupported"), "error");
      pushAssistantVoiceNotice(tr("voiceNotSupported"));
    }
  }

  function startSpeechRecognitionMode(SpeechRec) {
    const sessionId = ++state.voiceSessionId;
    let rec;
    try {
      rec = new SpeechRec();
    } catch (_) {
      fallbackFromBrokenSpeech(sessionId);
      return;
    }

    rec.lang = getVoiceLocale(state.lang);
    rec.interimResults = true;
    rec.continuous = true;
    rec.maxAlternatives = 1;

    const input = $("assistantInput");
    state.voiceBaseInput = (input?.value || "").trim();
    state.voiceTranscript = "";
    state.voiceLiveText = "";
    state.voiceStopping = false;
    state.voiceMode = "speech";
    state.voiceRecognition = rec;
    state.voiceState = "recording";
    startVoiceClock(sessionId);

    let engineStarted = false;

    state.voiceStartWatchdogId = setTimeout(() => {
      if (state.voiceSessionId !== sessionId || engineStarted || state.voiceTranscript) return;
      fallbackFromBrokenSpeech(sessionId);
    }, 5000);

    rec.onstart = () => {
      if (state.voiceSessionId !== sessionId) return;
      engineStarted = true;
      if (state.voiceStartWatchdogId) {
        clearTimeout(state.voiceStartWatchdogId);
        state.voiceStartWatchdogId = null;
      }
    };

    rec.onresult = (event) => {
      if (state.voiceSessionId !== sessionId) return;
      engineStarted = true;
      if (state.voiceStartWatchdogId) {
        clearTimeout(state.voiceStartWatchdogId);
        state.voiceStartWatchdogId = null;
      }
      const finals = [];
      const interims = [];
      for (let i = 0; i < event.results.length; i++) {
        const res = event.results[i];
        const txt = (res[0] && res[0].transcript) ? String(res[0].transcript).trim() : "";
        if (!txt) continue;
        if (res.isFinal) finals.push(txt);
        else interims.push(txt);
      }
      const combined = [...finals, ...interims].join(" ").replace(/\s+/g, " ").trim();
      state.voiceTranscript = combined;
      setVoiceLivePreview(combined);
    };

    rec.onerror = (event) => {
      if (state.voiceSessionId !== sessionId) return;
      const code = event?.error || "";
      if (code === "aborted") {
        resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
        return;
      }
      const recoverableForFallback =
        code === "service-not-allowed" ||
        code === "network" ||
        code === "audio-capture" ||
        code === "language-not-supported";
      if (recoverableForFallback && canCaptureAudio() && !state.voiceTranscript) {
        fallbackFromBrokenSpeech(sessionId);
        return;
      }
      resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
      if (code === "not-allowed" || code === "service-not-allowed") {
        showToast(tr("voicePermDenied"), "error");
        pushAssistantVoiceNotice(tr("voicePermDenied"));
      } else if (code === "no-speech") {
        showToast(tr("voiceNoSpeech"), "default");
      } else {
        showToast(tr("voiceError"), "error");
        pushAssistantVoiceNotice(tr("voiceError"));
      }
    };

    rec.onend = () => {
      if (state.voiceSessionId !== sessionId) return;
      const captured = (
        state.voiceBaseInput
          ? `${state.voiceBaseInput} ${state.voiceTranscript}`.trim()
          : state.voiceTranscript
      ).trim();
      if (!captured && state.data?.voice_server_enabled && canCaptureAudio()) {
        state.voiceSpeechBroken = true;
      }
      state.voiceSessionId++;
      resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
      finalizeVoiceCommand(captured);
    };

    try {
      rec.start();
    } catch (_) {
      fallbackFromBrokenSpeech(sessionId);
    }
  }

  function prewarmAudioContext() {
    try {
      const AudioCtx = getAudioContextCtor();
      if (!AudioCtx) return null;
      const ctx = new AudioCtx();
      if (ctx.state === "suspended") ctx.resume().catch(() => {});
      return ctx;
    } catch (_) {
      return null;
    }
  }

  function pushAssistantVoiceNotice(msg) {
    const clean = String(msg || "").trim();
    if (!clean) return;
    state.assistantHistory.push({ role: "error", text: clean, summary: "" });
    renderAssistantMessages();
  }

  async function convertBlobToWav16k(blob) {
    const AudioCtx = getAudioContextCtor();
    if (!AudioCtx || !blob || blob.size < 128) return null;
    let ctx = null;
    let decodeTimer = null;
    try {
      const arrayBuf = await blob.arrayBuffer();
      if (!arrayBuf || arrayBuf.byteLength < 128) return null;
      ctx = new AudioCtx();
      const decoded = await Promise.race([
        ctx.decodeAudioData(arrayBuf.slice(0)),
        new Promise((_, reject) => {
          decodeTimer = setTimeout(() => reject(new Error("decode timeout")), 4000);
        }),
      ]);
      if (!decoded || !decoded.length || decoded.numberOfChannels < 1) return null;
      const ch0 = decoded.getChannelData(0);
      let mono;
      if (decoded.numberOfChannels > 1) {
        const ch1 = decoded.getChannelData(1);
        mono = new Float32Array(ch0.length);
        for (let i = 0; i < ch0.length; i++) mono[i] = (ch0[i] + ch1[i]) * 0.5;
      } else {
        mono = ch0;
      }
      const wavBlob = encodeWav16k([mono], decoded.sampleRate || 44100);
      return wavBlob && wavBlob.size >= 128 ? wavBlob : null;
    } catch (_) {
      return null;
    } finally {
      if (decodeTimer) clearTimeout(decodeTimer);
      if (ctx) {
        try {
          if (ctx.state !== "closed") ctx.close().catch(() => {});
        } catch (_) {}
      }
    }
  }

  async function processRecordedAudioBlob(blob, recMime, sessionId) {
    if (state.voiceSessionId !== sessionId) return;
    const fallbackLiveText = String(state.voiceLiveText || "").trim();
    if (!blob || blob.size < 128) {
      const baseText = state.voiceBaseInput;
      resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
      if (fallbackLiveText) {
        finalizeVoiceCommand(baseText ? `${baseText} ${fallbackLiveText}`.trim() : fallbackLiveText);
      } else {
        showToast(tr("voiceNoSpeech"), "default");
      }
      return;
    }

    state.voiceState = "transcribing";
    updateAssistantVoiceUI();

    try {
      let uploadBlob = blob;
      let cleanMime = normalizeRecordedMime(recMime || blob.type || "audio/webm");
      // Transcode compressed container (e.g. iOS MP4 / Android WebM) to universal 16kHz PCM WAV
      // whenever WebAudio decodeAudioData succeeds; falls back cleanly to raw blob otherwise.
      if (cleanMime !== "audio/wav") {
        const wavConverted = await convertBlobToWav16k(blob);
        if (state.voiceSessionId !== sessionId) return;
        if (wavConverted) {
          uploadBlob = wavConverted;
          cleanMime = "audio/wav";
        }
      }
      const audioB64 = await blobToBase64(uploadBlob);
      if (state.voiceSessionId !== sessionId) return;
      const res = await apiCall(
        "assistant/transcribe",
        {
          audio_base64: audioB64,
          mime_type: cleanMime,
          language: state.lang,
          partial: false,
        },
        35000
      );
      if (state.voiceSessionId !== sessionId) return;
      const spoken = String(res?.transcript || "").trim() || fallbackLiveText;
      const baseText = state.voiceBaseInput;
      resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
      const combined = baseText ? `${baseText} ${spoken}`.trim() : spoken;
      finalizeVoiceCommand(combined);
    } catch (err) {
      if (state.voiceSessionId !== sessionId) return;
      const baseText = state.voiceBaseInput;
      resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
      if (fallbackLiveText) {
        finalizeVoiceCommand(baseText ? `${baseText} ${fallbackLiveText}`.trim() : fallbackLiveText);
        return;
      }
      const errMsg = (err && err.message) || tr("voiceError");
      haptic("notify", "error");
      showToast(errMsg, "error");
      pushAssistantVoiceNotice(errMsg);
    }
  }

  async function processRecordedAudioChunks(chunks, recMime, sessionId) {
    if (state.voiceSessionId !== sessionId) return;
    const normMime = normalizeRecordedMime(recMime || "audio/webm");
    if (!chunks || chunks.length === 0) {
      if (Date.now() - (state.voiceStartedAtMs || 0) >= 400) {
        state.voiceRecorderBroken = true;
      }
      await processRecordedAudioBlob(null, normMime, sessionId);
      return;
    }
    const blob = new Blob(chunks, { type: normMime });
    if (blob.size < 128 && Date.now() - (state.voiceStartedAtMs || 0) >= 400) {
      state.voiceRecorderBroken = true;
    }
    await processRecordedAudioBlob(blob, normMime, sessionId);
  }

  function startWavCapture(stream, sessionId, prewarmedCtx = null) {
    const AudioCtx = getAudioContextCtor();
    if (!AudioCtx && !prewarmedCtx) {
      try { stream.getTracks().forEach((t) => t.stop()); } catch (_) {}
      resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
      showToast(tr("voiceNotSupported"), "error");
      pushAssistantVoiceNotice(tr("voiceNotSupported"));
      return false;
    }

    try {
      const ctx = prewarmedCtx && prewarmedCtx.state !== "closed" ? prewarmedCtx : new AudioCtx();
      if (ctx.state === "suspended") ctx.resume().catch(() => {});
      const source = ctx.createMediaStreamSource(stream);
      const processor = ctx.createScriptProcessor(4096, 1, 1);
      const zeroGain = ctx.createGain();
      zeroGain.gain.value = 0;

      const input = $("assistantInput");
      state.voiceBaseInput = (input?.value || "").trim();
      state.voiceLiveText = "";
      state.voiceLiveGotBrowserWords = false;
      state.voiceLiveServerActive = false;
      state.voiceWavBuffers = [];
      state.voiceWavSampleRate = ctx.sampleRate || 44100;
      state.voiceAudioCtx = ctx;
      state.voiceWavSource = source;
      state.voiceWavProcessor = processor;
      state.voiceWavGain = zeroGain;
      state.voiceStream = stream;
      state.voiceMode = "wav";
      state.voiceState = "recording";

      processor.onaudioprocess = (ev) => {
        if (state.voiceSessionId !== sessionId || state.voiceState !== "recording") return;
        const ch = ev.inputBuffer.getChannelData(0);
        if (ch && ch.length > 0) {
          state.voiceWavBuffers.push(new Float32Array(ch));
        }
      };

      source.connect(processor);
      processor.connect(zeroGain);
      zeroGain.connect(ctx.destination);

      startVoiceClock(sessionId);
      startVoiceMeter(stream, sessionId, ctx, source);
      return true;
    } catch (_) {
      try { stream.getTracks().forEach((t) => t.stop()); } catch (_) {}
      resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
      showToast(tr("voiceError"), "error");
      pushAssistantVoiceNotice(tr("voiceError"));
      return false;
    }
  }

  async function requestMicStream(sessionId) {
    const preferredConstraints = {
      audio: {
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
      },
    };
    const timeoutPromise = new Promise((_, reject) => {
      state.voiceStartWatchdogId = setTimeout(
        () => reject(Object.assign(new Error("Mic timeout"), { name: "NotAllowedError" })),
        30000
      );
    });
    try {
      return await Promise.race([
        navigator.mediaDevices.getUserMedia(preferredConstraints),
        timeoutPromise,
      ]);
    } catch (err) {
      if (state.voiceSessionId !== sessionId) throw err;
      const name = err?.name || "";
      if (name === "OverconstrainedError" || name === "TypeError") {
        return await Promise.race([
          navigator.mediaDevices.getUserMedia({ audio: true }),
          timeoutPromise,
        ]);
      }
      throw err;
    }
  }

  async function startAudioCaptureMode(prewarmedCtx = null) {
    if (!canCaptureAudio()) {
      if (prewarmedCtx && prewarmedCtx.state !== "closed") {
        try { prewarmedCtx.close().catch(() => {}); } catch (_) {}
      }
      showToast(tr("voiceNotSupported"), "error");
      pushAssistantVoiceNotice(tr("voiceNotSupported"));
      return;
    }

    const sessionId = ++state.voiceSessionId;
    state.voiceMode = "recorder";
    state.voiceStopping = false;
    state.voiceLiveText = "";
    state.voiceLiveGotBrowserWords = false;
    state.voiceLiveServerActive = false;
    state.voiceState = "starting";
    updateAssistantVoiceUI();

    let stream;
    try {
      stream = await requestMicStream(sessionId);
    } catch (err) {
      if (prewarmedCtx && prewarmedCtx.state !== "closed") {
        try { prewarmedCtx.close().catch(() => {}); } catch (_) {}
      }
      if (state.voiceSessionId !== sessionId) return;
      resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
      const SpeechRec = !state.voiceSpeechBroken
        ? (window.SpeechRecognition || window.webkitSpeechRecognition)
        : null;
      const name = err?.name || "";
      const isPermDenied = name === "NotAllowedError" || name === "PermissionDeniedError";
      if (!isPermDenied && typeof SpeechRec === "function") {
        startSpeechRecognitionMode(SpeechRec);
        return;
      }
      const msg = isPermDenied ? tr("voicePermDenied") : tr("voiceError");
      showToast(msg, "error");
      pushAssistantVoiceNotice(msg);
      return;
    } finally {
      if (state.voiceStartWatchdogId) {
        clearTimeout(state.voiceStartWatchdogId);
        state.voiceStartWatchdogId = null;
      }
    }

    // If user already tapped stop/cancel while permission prompt was open
    if (state.voiceSessionId !== sessionId) {
      try { stream.getTracks().forEach((t) => t.stop()); } catch (_) {}
      if (prewarmedCtx && prewarmedCtx.state !== "closed") {
        try { prewarmedCtx.close().catch(() => {}); } catch (_) {}
      }
      return;
    }

    const mimeType = pickRecorderMimeType();

    // Prefer native MediaRecorder on all platforms (iOS audio/mp4, Android/Desktop audio/webm).
    // Fall back to pre-warmed 16kHz WAV capture only when MediaRecorder is unavailable or previously failed.
    if (state.voiceRecorderBroken || typeof MediaRecorder === "undefined") {
      startWavCapture(stream, sessionId, prewarmedCtx);
      return;
    }

    // Close unused prewarmed AudioContext so MediaRecorder has exclusive access to the audio route on iOS/Android
    if (prewarmedCtx && prewarmedCtx.state !== "closed") {
      try { prewarmedCtx.close().catch(() => {}); } catch (_) {}
    }

    let recorder;
    try {
      recorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);
    } catch (_) {
      state.voiceRecorderBroken = true;
      startWavCapture(stream, sessionId);
      return;
    }

    const input = $("assistantInput");
    state.voiceBaseInput = (input?.value || "").trim();
    state.voiceChunks = [];
    state.voiceStream = stream;
    state.voiceRecorder = recorder;
    state.voiceMode = "recorder";
    state.voiceState = "recording";
    const resolvedMime = normalizeRecordedMime(recorder.mimeType || mimeType || "audio/webm");
    startVoiceClock(sessionId);
    // Single-shot transcription on stop avoids burning Gemini quota / mobile bandwidth during recording
    // and keeps AudioContext detached from MediaRecorder's live stream (prevents WebKit silent recordings).

    recorder.ondataavailable = (ev) => {
      if (state.voiceSessionId !== sessionId) return;
      if (ev.data && ev.data.size > 0) state.voiceChunks.push(ev.data);
    };

    recorder.onerror = () => {
      if (state.voiceSessionId !== sessionId) return;
      state.voiceRecorderBroken = true;
      resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
      showToast(tr("voiceError"), "error");
      pushAssistantVoiceNotice(tr("voiceError"));
    };

    recorder.onstop = () => {
      if (state.voiceSessionId !== sessionId) return;
      clearVoiceTimers();
      stopCompanionLiveCaptions();
      stopVoiceMeterAndAudioGraph();
      releaseVoiceStream();
      const chunks = state.voiceChunks.slice();
      const recMime = normalizeRecordedMime(recorder.mimeType || mimeType || "audio/webm");
      state.voiceChunks = [];
      state.voiceRecorder = null;
      state.voiceMode = null;
      state.voiceStopping = false;
      processRecordedAudioChunks(chunks, recMime, sessionId);
    };

    try {
      if (resolvedMime === "audio/mp4") {
        recorder.start();
      } else {
        recorder.start(250);
      }
    } catch (_) {
      try {
        recorder.start();
      } catch (_) {
        state.voiceRecorderBroken = true;
        stopVoiceMeterAndAudioGraph();
        state.voiceRecorder = null;
        startWavCapture(stream, sessionId);
      }
    }
  }

  function stopAssistantVoice({ cancel = false } = {}) {
    const activeSession = state.voiceSessionId;

    // Immediate cancellation (sheet closed, ✕ clicked, submit pressed, or second tap while stopping)
    if (cancel || state.voiceState === "starting" || state.voiceState === "transcribing" || state.voiceStopping) {
      state.voiceSessionId++;
      resetVoiceToIdle({ abortSpeech: true, stopRecorder: true });
      return;
    }

    if (state.voiceMode === "wav") {
      state.voiceStopping = true;
      clearVoiceTimers();
      stopCompanionLiveCaptions();
      const buffers = state.voiceWavBuffers.slice();
      const sampleRate = state.voiceWavSampleRate || 44100;
      state.voiceWavBuffers = [];
      stopVoiceMeterAndAudioGraph();
      releaseVoiceStream();
      state.voiceMode = null;
      state.voiceStopping = false;
      const wavBlob = encodeWav16k(buffers, sampleRate);
      processRecordedAudioBlob(wavBlob, "audio/wav", activeSession);
      return;
    }

    if (state.voiceMode === "speech" && state.voiceRecognition) {
      const captured = (
        state.voiceBaseInput
          ? `${state.voiceBaseInput} ${state.voiceTranscript}`.trim()
          : state.voiceTranscript
      ).trim();

      if (captured) {
        state.voiceSessionId++;
        resetVoiceToIdle({ abortSpeech: false, stopRecorder: false });
        finalizeVoiceCommand(captured);
        return;
      }

      state.voiceStopping = true;
      if (state.voiceStartWatchdogId) {
        clearTimeout(state.voiceStartWatchdogId);
        state.voiceStartWatchdogId = null;
      }
      try {
        state.voiceRecognition.stop();
      } catch (_) {
        state.voiceSessionId++;
        resetVoiceToIdle({ abortSpeech: true, stopRecorder: false });
        showToast(tr("voiceNoSpeech"), "default");
        return;
      }
      state.voiceStopWatchdogId = setTimeout(() => {
        if (state.voiceSessionId !== activeSession) return;
        const lateCaptured = (
          state.voiceBaseInput
            ? `${state.voiceBaseInput} ${state.voiceTranscript}`.trim()
            : state.voiceTranscript
        ).trim();
        if (!lateCaptured && state.data?.voice_server_enabled && canCaptureAudio()) {
          state.voiceSpeechBroken = true;
        }
        state.voiceSessionId++;
        resetVoiceToIdle({ abortSpeech: true, stopRecorder: false });
        if (lateCaptured) finalizeVoiceCommand(lateCaptured);
        else showToast(tr("voiceNoSpeech"), "default");
      }, 550);
      return;
    }

    if (state.voiceMode === "recorder" && state.voiceRecorder) {
      const recorder = state.voiceRecorder;
      state.voiceStopping = true;
      clearVoiceTimers();
      stopCompanionLiveCaptions();
      stopVoiceMeterAndAudioGraph();
      // Do NOT call recorder.requestData() before stop() — on WebKit/iOS audio/mp4 that causes empty/corrupt chunks!
      try {
        if (recorder.state && recorder.state !== "inactive") {
          recorder.stop();
        } else {
          const chunks = state.voiceChunks.slice();
          const recMime = normalizeRecordedMime(recorder.mimeType || "audio/webm");
          state.voiceChunks = [];
          detachVoiceHandles({ abortSpeech: false, stopRecorder: false });
          releaseVoiceStream();
          processRecordedAudioChunks(chunks, recMime, activeSession);
          return;
        }
      } catch (_) {
        state.voiceSessionId++;
        resetVoiceToIdle({ abortSpeech: false, stopRecorder: true });
        showToast(tr("voiceError"), "error");
        return;
      }
      state.voiceStopWatchdogId = setTimeout(() => {
        if (state.voiceSessionId !== activeSession) return;
        const chunks = state.voiceChunks.slice();
        const recMime = normalizeRecordedMime(recorder.mimeType || "audio/webm");
        state.voiceChunks = [];
        detachVoiceHandles({ abortSpeech: false, stopRecorder: false });
        releaseVoiceStream();
        if (chunks.length > 0) {
          processRecordedAudioChunks(chunks, recMime, activeSession);
        } else {
          state.voiceRecorderBroken = true;
          processRecordedAudioBlob(null, recMime, activeSession);
        }
      }, 1500);
      return;
    }

    state.voiceSessionId++;
    resetVoiceToIdle({ abortSpeech: true, stopRecorder: true });
  }

  function toggleAssistantVoice() {
    if (state.assistantSending) return;
    if (state.voiceState === "transcribing") {
      haptic("selection");
      stopAssistantVoice({ cancel: true });
      return;
    }
    if (state.voiceState === "recording" || state.voiceState === "starting") {
      haptic("selection");
      stopAssistantVoice({ cancel: false });
      return;
    }
    $("assistantInput")?.blur();
    haptic("impact", "light");

    const serverVoice = Boolean(state.data?.voice_server_enabled);
    const SpeechRec = !state.voiceSpeechBroken
      ? (window.SpeechRecognition || window.webkitSpeechRecognition)
      : null;

    if (serverVoice && canCaptureAudio()) {
      // Pre-warm AudioContext synchronously inside user click gesture only if WAV fallback might be needed
      const prewarmedCtx = (state.voiceRecorderBroken || typeof MediaRecorder === "undefined")
        ? prewarmAudioContext()
        : null;
      startAudioCaptureMode(prewarmedCtx);
    } else if (typeof SpeechRec === "function") {
      startSpeechRecognitionMode(SpeechRec);
    } else if (!serverVoice) {
      showToast(tr("voiceNeedApiKey"), "error");
      pushAssistantVoiceNotice(tr("voiceNeedApiKey"));
    } else {
      showToast(tr("voiceNotSupported"), "error");
      pushAssistantVoiceNotice(tr("voiceNotSupported"));
    }
  }

  async function handleAssistantSubmit(explicitText = null) {
    if (state.assistantSending) return;
    if (explicitText == null && state.voiceState !== "idle") {
      if (state.voiceState === "recording") {
        haptic("selection");
        stopAssistantVoice({ cancel: false });
        return;
      }
      if (state.voiceState === "transcribing") {
        return;
      }
      stopAssistantVoice({ cancel: true });
    } else if (state.voiceState !== "idle") {
      stopAssistantVoice({ cancel: true });
    }
    const input = $("assistantInput");
    const sendBtn = $("btnAssistantSend");
    const raw = (explicitText != null ? explicitText : (input?.value || "")).trim();
    if (!raw) return;

    if (input) input.value = "";
    state.assistantHistory.push({ role: "user", text: raw, summary: "" });
    const thinkingEntry = { role: "bot", text: tr("assistantThinking"), summary: "" };
    state.assistantHistory.push(thinkingEntry);
    renderAssistantMessages();

    state.assistantSending = true;
    sendBtn?.classList.add("loading");
    if (sendBtn) sendBtn.disabled = true;
    updateAssistantVoiceUI();

    try {
      const recentHistory = state.assistantHistory
        .filter((m) => m !== thinkingEntry && (m.role === "user" || m.role === "bot"))
        .slice(-13, -1)
        .map((m) => ({
          role: m.role,
          text: String(m.text || "").slice(0, 400),
          summary: String(m.summary || "").slice(0, 160),
        }));
      const res = await apiCall("assistant", {
        message: raw,
        language: state.lang,
        history: recentHistory,
      });
      const info = res.assistant || {};
      const idx = state.assistantHistory.indexOf(thinkingEntry);
      const botEntry = {
        role: "bot",
        text: info.reply || tr("celebSaved"),
        summary: info.summary || "",
      };
      if (idx >= 0) state.assistantHistory[idx] = botEntry;
      else state.assistantHistory.push(botEntry);

      if (Array.isArray(res.assistant_history)) {
        state.assistantHistory = res.assistant_history.map((m) => ({
          role: m.role === "bot" ? "bot" : "user",
          text: String(m.text || ""),
          summary: String(m.summary || ""),
        }));
      }
      saveAssistantHistoryCache(state.assistantHistory, res);

      ingestState(res);
      renderAssistantMessages();
      if (info.action_taken && info.action_taken !== "clarify" && info.action_taken !== "none" && info.action_taken !== "status_info") {
        haptic("notify", "success");
      }
    } catch (err) {
      const idx = state.assistantHistory.indexOf(thinkingEntry);
      const errEntry = {
        role: "error",
        text: (err && err.message) || tr("toastNetError"),
        summary: "",
      };
      if (idx >= 0) state.assistantHistory[idx] = errEntry;
      else state.assistantHistory.push(errEntry);
      renderAssistantMessages();
      haptic("notify", "error");
    } finally {
      state.assistantSending = false;
      sendBtn?.classList.remove("loading");
      if (sendBtn) sendBtn.disabled = false;
      updateAssistantVoiceUI();
    }
  }

  async function loadMonth(year, month) {
    const ym = `${year}-${String(month).padStart(2, "0")}`;
    state.calYear = year;
    state.calMonth = month;
    state.selectedCalDate = null;
    try {
      const res = await apiCall("state", { month: ym });
      ingestState(res);
    } catch (err) {
      showToast(err.message || tr("toastNetError"), "error");
    }
  }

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

    $("btnHeaderAssistant")?.addEventListener("click", () => {
      haptic("impact", "light");
      openAssistantSheet();
    });

    $("btnAssistantVoice")?.addEventListener("click", () => {
      toggleAssistantVoice();
    });

    $("btnAssistantClear")?.addEventListener("click", () => {
      handleAssistantClear();
    });

    $("btnAssistantVoiceCancel")?.addEventListener("click", () => {
      haptic("selection");
      stopAssistantVoice({ cancel: true });
    });

    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) {
        if (state.voiceHideCancelId) {
          clearTimeout(state.voiceHideCancelId);
          state.voiceHideCancelId = null;
        }
        return;
      }
      // Never cancel while waiting for OS mic permission dialog ("starting") or uploading ("transcribing")
      if (state.voiceState === "recording") {
        if (state.voiceHideCancelId) clearTimeout(state.voiceHideCancelId);
        const sid = state.voiceSessionId;
        state.voiceHideCancelId = setTimeout(() => {
          state.voiceHideCancelId = null;
          if (document.hidden && state.voiceSessionId === sid && state.voiceState === "recording") {
            stopAssistantVoice({ cancel: true });
          }
        }, 2500);
      }
    });

    $("assistantForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      handleAssistantSubmit();
    });

    // Workplace Check-in / Check-out / Restore buttons on Home status card
    $("btnCheckInOffice")?.addEventListener("click", handleCheckInOffice);
    $("btnCheckOutOffice")?.addEventListener("click", handleCheckOutOffice);
    $("btnUndoCheckOut")?.addEventListener("click", handleUndoCheckOut);

    // Bottom nav & swipe navigation
    document.querySelectorAll("#bottomNav .nav-item").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });
    bindTabSwipeNavigation();

    // Profile quick actions & theme switch
    $("btnProfGoHome")?.addEventListener("click", () => switchTab("tabHome", "right"));
    $("btnProfOpenCalendar")?.addEventListener("click", () => switchTab("tabCalendar", "right"));
    document.querySelectorAll("#profThemeSwitch .seg-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const choice = btn.dataset.themeChoice;
        if (!choice || choice === state.theme) return;
        haptic("selection");
        applyTheme(choice, true);
      });
    });

    // Admin Office Roster controls
    document.querySelectorAll("#officeFilterBar .roster-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        const bucket = chip.dataset.bucket;
        if (!bucket) return;
        state.officeFilter = bucket;
        if (state.officeSearch) {
          state.officeSearch = "";
          if ($("officeSearchInput")) $("officeSearchInput").value = "";
        }
        haptic("selection");
        renderOfficeRoster();
      });
    });

    $("officeSearchInput")?.addEventListener("input", (e) => {
      state.officeSearch = e.target.value || "";
      renderOfficeRoster();
    });

    $("btnRefreshRoster")?.addEventListener("click", () => {
      haptic("impact", "light");
      refreshOfficeRoster(true);
    });

    $("btnRosterClearAll")?.addEventListener("click", handleRosterClearAll);
    $("btnRosterAutoClear")?.addEventListener("click", openAdminAutoClearSheet);
    $("btnRosterBroadcast")?.addEventListener("click", () => openAdminBroadcastSheet(null));
    $("btnToggleExamples")?.addEventListener("click", () => {
      const wrap = $("assistantExamples");
      const currentlyHidden = wrap ? wrap.classList.contains("collapsed") : true;
      state.assistantExamplesOpen = currentlyHidden;
      syncAssistantExamplesVisibility();
    });
    document.querySelectorAll("#admBcKindGroup .adm-bc-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextKind = btn.dataset.bcKind || "message";
        state.admBcKind = nextKind;
        const inp = $("admBcMessage");
        if (inp) {
          const tplMap = {
            ping_checkin: tr("admBcTplIn"),
            ping_checkout: tr("admBcTplOut"),
            ack_request: tr("admBcTplAck"),
          };
          const allTpls = Object.values(tplMap);
          if (!inp.value.trim() || allTpls.includes(inp.value.trim())) {
            inp.value = tplMap[nextKind] || "";
          }
        }
        syncAdminBroadcastUI();
      });
    });
    document.querySelectorAll("#admBcAudienceGroup .adm-bc-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.admBcAudience = btn.dataset.bcAud || "all";
        syncAdminBroadcastUI();
      });
    });
    $("btnSubmitAdminBroadcast")?.addEventListener("click", submitAdminBroadcast);

    // Admin Clear Single Employee Sheet controls
    $("admClearOneTime")?.addEventListener("input", (e) => {
      state.admClearTime = e.target.value || getCompanyNowHm();
      updateAdminClearOneUI();
    });
    document.querySelectorAll("#admClearOnePresets .preset-btn").forEach((b) => {
      b.addEventListener("click", () => {
        const dep = b.dataset.dep;
        state.admClearTime = dep === "now" ? getCompanyNowHm() : (dep || "18:00");
        if ($("admClearOneTime")) $("admClearOneTime").value = state.admClearTime;
        haptic("selection");
        updateAdminClearOneUI(dep === "now" ? "now" : null);
      });
    });
    $("btnSubmitAdminClearOne")?.addEventListener("click", handleSubmitAdminClearOne);

    // Admin Auto-Clear Schedule Sheet controls
    $("admAutoClearEnabled")?.addEventListener("change", (e) => {
      state.admAutoClearEnabled = Boolean(e.target.checked);
    });
    $("admAutoClearTime")?.addEventListener("input", (e) => {
      state.admAutoClearTime = e.target.value || "22:00";
      updateAdminAutoClearUI();
    });
    document.querySelectorAll("#admAutoClearPresets .preset-btn").forEach((b) => {
      b.addEventListener("click", () => {
        state.admAutoClearTime = b.dataset.ac || "22:00";
        if ($("admAutoClearTime")) $("admAutoClearTime").value = state.admAutoClearTime;
        haptic("selection");
        updateAdminAutoClearUI();
      });
    });
    $("btnAdmAutoClearAll")?.addEventListener("click", () => {
      state.admAutoClearScope = "all";
      haptic("selection");
      updateAdminAutoClearUI();
    });
    $("btnAdmAutoClearSelected")?.addEventListener("click", () => {
      state.admAutoClearScope = "selected";
      haptic("selection");
      updateAdminAutoClearUI();
    });
    $("btnAdmAcSelectAll")?.addEventListener("click", () => {
      const emps = state.data?.office_roster?.employees || [];
      state.admAutoClearUserIds = emps.map((e) => Number(e.id));
      haptic("selection");
      renderAdminAutoClearEmployees();
    });
    $("btnAdmAcClearAll")?.addEventListener("click", () => {
      state.admAutoClearUserIds = [];
      haptic("selection");
      renderAdminAutoClearEmployees();
    });
    $("btnSubmitAdminAutoClear")?.addEventListener("click", handleSubmitAdminAutoClear);

    // Admin Mark Arrival Sheet controls (exact time vs arrival window)
    $("admArrDate")?.addEventListener("change", (e) => {
      state.admArrDate = e.target.value || "";
    });
    $("btnAdmArrExact")?.addEventListener("click", () => {
      state.admArrMode = "exact";
      haptic("selection");
      updateAdminArrivalUI();
    });
    $("btnAdmArrRange")?.addEventListener("click", () => {
      state.admArrMode = "range";
      haptic("selection");
      updateAdminArrivalUI();
    });
    $("admArrExactTime")?.addEventListener("input", (e) => {
      state.admArrExact = e.target.value || "09:00";
      updateAdminArrivalUI();
    });
    document.querySelectorAll("#admArrExactPresets .preset-btn").forEach((b) => {
      b.addEventListener("click", () => {
        let hm = b.dataset.hm;
        if (hm === "now") {
          hm = getCompanyNowHm();
        }
        state.admArrExact = hm || "09:00";
        if ($("admArrExactTime")) $("admArrExactTime").value = state.admArrExact;
        haptic("selection");
        updateAdminArrivalUI();
      });
    });
    $("admArrRangeStart")?.addEventListener("input", (e) => {
      state.admArrStart = e.target.value || "09:00";
      updateAdminArrivalUI();
    });
    $("admArrRangeEnd")?.addEventListener("input", (e) => {
      state.admArrEnd = e.target.value || "10:00";
      updateAdminArrivalUI();
    });
    document.querySelectorAll("#admArrRangePresets .preset-btn").forEach((b) => {
      b.addEventListener("click", () => {
        state.admArrStart = b.dataset.start || "09:00";
        state.admArrEnd = b.dataset.end || "10:00";
        if ($("admArrRangeStart")) $("admArrRangeStart").value = state.admArrStart;
        if ($("admArrRangeEnd")) $("admArrRangeEnd").value = state.admArrEnd;
        haptic("selection");
        updateAdminArrivalUI();
      });
    });
    $("btnSubmitAdminArrival")?.addEventListener("click", handleSubmitAdminArrival);
    $("btnClearAdminArrival")?.addEventListener("click", handleClearAdminArrival);

    // 4 main employee buttons
    $("btnOpenConcediu")?.addEventListener("click", () => openLeaveSheet("concediu"));
    $("btnOpenMedical")?.addEventListener("click", () => openLeaveSheet("medical"));
    $("btnOpenRemote")?.addEventListener("click", () => openLeaveSheet("remote"));
    $("btnOpenExit")?.addEventListener("click", () => {
      state.exitReason = "business";
      state.personalMode = "hours";
      state.exitDurationMin = 60;
      $("exitStartTime").value = state.exitStartHm;
      $("exitEndTime").value = state.exitEndHm;
      updateExitSheetUI();
      openSheet("exitSheet");
    });
    $("btnReturnOffice")?.addEventListener("click", () => {
      handleReturnOffice(state.data?.open_exit?.id || null);
    });

    // Quick actions from interactive Calendar Day Detail card
    $("btnDayQuickConcediu")?.addEventListener("click", () => openLeaveSheet("concediu", state.selectedCalDate));
    $("btnDayQuickMedical")?.addEventListener("click", () => openLeaveSheet("medical", state.selectedCalDate));
    $("btnDayQuickRemote")?.addEventListener("click", () => openLeaveSheet("remote", state.selectedCalDate));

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
    $("btnPmodeInterval")?.addEventListener("click", () => {
      state.personalMode = "interval";
      haptic("selection");
      updateExitSheetUI();
    });
    $("btnPmodeNow")?.addEventListener("click", () => {
      state.personalMode = "now";
      haptic("selection");
      updateExitSheetUI();
    });
    $("exitStartTime")?.addEventListener("input", (e) => {
      state.exitStartHm = e.target.value;
      updateExitSheetUI();
    });
    $("exitEndTime")?.addEventListener("input", (e) => {
      state.exitEndHm = e.target.value;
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

    // Open Web Admin Panel (from Home, Profile, or Office Roster tab)
    const openAdminWebPanel = () => {
      const rawUrl = state.data?.admin_link || "/admin";
      let resolvedUrl = rawUrl;
      try {
        resolvedUrl = new URL(rawUrl, window.location.origin).href;
      } catch (_err) {
        resolvedUrl = rawUrl;
      }
      if (tg && typeof tg.openLink === "function" && resolvedUrl.startsWith("https://")) {
        tg.openLink(resolvedUrl);
      } else {
        window.location.href = resolvedUrl;
      }
    };
    $("btnOpenAdminPanel")?.addEventListener("click", openAdminWebPanel);
    $("btnOfficeOpenAdmin")?.addEventListener("click", openAdminWebPanel);

    // Onboarding
    function showClaimStep(matches) {
      $("onbInputStep").classList.add("hidden");
      $("onbConfirmStep").classList.add("hidden");
      $("onbClaimStep").classList.remove("hidden");

      const promptEl = $("onbClaimPrompt");
      if (matches.length === 1) {
        promptEl.textContent = tr("onbClaimPromptSingle", {
          name: matches[0].full_name,
          date: matches[0].registered_dmy || matches[0].registered_date || "—",
        });
      } else {
        promptEl.textContent = tr("onbClaimPromptMulti");
      }

      const listEl = $("onbClaimMatches");
      listEl.textContent = "";
      for (const m of matches) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "claim-match-btn";
        const mainSpan = document.createElement("span");
        mainSpan.textContent = tr("onbClaimYesBtn", { name: m.full_name });
        const metaSpan = document.createElement("span");
        metaSpan.className = "claim-match-meta";
        metaSpan.textContent = tr("onbClaimSince", { date: m.registered_dmy || "—" });
        btn.appendChild(mainSpan);
        btn.appendChild(metaSpan);
        btn.addEventListener("click", () => {
          runBusy(btn, async () => {
            const res = await apiCall("register", {
              full_name: state.pendingName,
              language: state.lang,
              claim_user_id: m.id,
            });
            $("onbClaimStep").classList.add("hidden");
            ingestState(res);
            triggerCelebration(tr("celebReg"));
          });
        });
        listEl.appendChild(btn);
      }
    }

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
      $("onbClaimStep")?.classList.add("hidden");
      $("onbConfirmStep").classList.remove("hidden");
    });
    $("onbEditBtn")?.addEventListener("click", () => {
      $("onbConfirmStep").classList.add("hidden");
      $("onbClaimStep")?.classList.add("hidden");
      $("onbInputStep").classList.remove("hidden");
      $("onbFullNameInput")?.focus();
    });
    $("onbClaimBackBtn")?.addEventListener("click", () => {
      $("onbClaimStep")?.classList.add("hidden");
      $("onbConfirmStep").classList.add("hidden");
      $("onbInputStep").classList.remove("hidden");
      $("onbFullNameInput")?.focus();
    });
    $("onbConfirmBtn")?.addEventListener("click", () => {
      runBusy($("onbConfirmBtn"), async () => {
        const res = await apiCall("register", { full_name: state.pendingName, language: state.lang });
        if (res && res.needs_claim_confirm && Array.isArray(res.matches) && res.matches.length) {
          showClaimStep(res.matches);
          return;
        }
        ingestState(res);
        triggerCelebration(tr("celebReg"));
      });
    });
    $("onbClaimCreateNewBtn")?.addEventListener("click", () => {
      runBusy($("onbClaimCreateNewBtn"), async () => {
        const res = await apiCall("register", {
          full_name: state.pendingName,
          language: state.lang,
          force_create: true,
        });
        $("onbClaimStep")?.classList.add("hidden");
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
    if (tg) {
      try { tg.ready(); tg.expand(); } catch (_) {}
      if (typeof tg.onEvent === "function") {
        try {
          tg.onEvent("viewportChanged", syncViewportMetrics);
          tg.onEvent("safeAreaChanged", syncViewportMetrics);
          tg.onEvent("contentSafeAreaChanged", syncViewportMetrics);
        } catch (_) {}
      }
    }
    syncViewportMetrics();
    window.addEventListener("resize", syncViewportMetrics);
    if (window.visualViewport && typeof window.visualViewport.addEventListener === "function") {
      window.visualViewport.addEventListener("resize", syncViewportMetrics);
    }
    initTheme();
    bindEvents();
    applyStaticTranslations();
    if (!INIT_DATA) {
      $("loadingView")?.classList.add("hidden");
      $("onboardingView")?.classList.add("hidden");
      $("mainView")?.classList.add("hidden");
      $("bottomNav")?.classList.add("hidden");
      $("btnHeaderAssistant")?.classList.add("hidden");
      $("telegramOnlyView")?.classList.remove("hidden");
      return;
    }
    try {
      const initial = await apiCall("state");
      ingestState(initial);
    } catch (err) {
      $("loadingView").classList.add("hidden");
      showToast((err && err.message) || tr("toastNetError"), "error");
    }
    setInterval(tickLiveTimers, 1000);
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
