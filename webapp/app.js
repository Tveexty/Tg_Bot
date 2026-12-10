(() => {
  "use strict";

  const I18N = {
    ru: {
      pageTitle: "TimeTrack — Учёт рабочего времени",
      brandSub: "Учёт рабочего времени",
      demoBanner: "Демо-режим предпросмотра · откройте через Telegram для синхронизации",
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
      assistantSheetSub: "Напишите своими словами — помощник сам оформит отпуск, удалёнку или выход",
      assistantInputPh: "Например: ухожу в отпуск с завтрашнего дня до следующего понедельника",
      assistantWelcome: "Привет! Напишите, что нужно отметить — например, отпуск на период, удалёнку, выход из офиса или возврат. Я всё выставлю за вас.",
      assistantThinking: "Выполняю запрос...",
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
      btnUndoCheckOut: "Я ещё на работе (вернуть)",
      departureSelfPill: "Уход зафиксирован: {time}",
      departureAdminPill: "Уход отмечен админом: {time}",
      departureAutoPill: "Авто-завершение: {time}",
      statusDepartedSub: "Рабочий день завершён в {time} · засчитано {worked} ч",
      statusOvertimeSub: "Сверх нормы ({h} ч) · работает с {start}",
      celebCheckOut: "Хорошего отдыха! Уход зафиксирован",
      toastPresenceRestored: "Присутствие восстановлено",

      filterDeparted: "Ушли",
      rosterBadgeDeparted: "Ушёл",
      rosterDepTag: "Ушёл: {time}",
      rosterDepAdminTag: "Ушёл: {time} (админ)",
      rosterDepAutoTag: "Ушёл: {time} (авто)",
      rosterClearBtn: "Убрать ✕",
      rosterRestoreBtn: "Вернуть",
      btnRosterClearAll: "🧹 Убрать у всех",
      btnRosterAutoClearOn: "⏰ Авто-сброс: {time}",
      btnRosterAutoClearOff: "⏰ Авто-сброс: выкл",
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
      lblAdmAutoClearTime: "Во сколько убирать всех",
      admAutoClearHint: "Те, кто работает после 18:00 и сам нажмёт «Я ушёл», сохранят своё точное время. В выбранное время авто-сброс уберёт только тех, кто забыл отметиться.",
      btnSubmitAdminAutoClear: "Сохранить расписание",
      toastAutoClearSaved: "Расписание авто-сброса сохранено!",

      profLangTitle: "Язык интерфейса",
      profLangSub: "Мгновенно синхронизируется с Telegram-ботом",
      profNormTitle: "Правила учёта",
      profLblNorm: "Норма по умолчанию",
      profLblHours: "Рабочий график",
      profLblTz: "Часовой пояс",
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
      demoBanner: "Mod demo · deschideți din Telegram pentru sincronizare",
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
      assistantSheetSub: "Scrieți cu propriile cuvinte — asistentul setează concediul, distanța sau ieșirea",
      assistantInputPh: "De ex.: merg în concediu de mâine până lunea viitoare",
      assistantWelcome: "Salut! Scrieți-mi ce trebuie marcat — concediu pe o perioadă, lucru la distanță, ieșire din oficiu sau revenire. Fac totul pentru dvs.",
      assistantThinking: "Procesez cererea...",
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
      btnUndoCheckOut: "Încă lucrez (revino)",
      departureSelfPill: "Plecare înregistrată: {time}",
      departureAdminPill: "Plecare marcată de admin: {time}",
      departureAutoPill: "Auto-încheiere: {time}",
      statusDepartedSub: "Ziua încheiată la {time} · calculat {worked} h",
      statusOvertimeSub: "Peste program ({h} h) · lucrează de la {start}",
      celebCheckOut: "Seară frumoasă! Plecare înregistrată",
      toastPresenceRestored: "Prezența a fost restabilită",

      filterDeparted: "Plecați",
      rosterBadgeDeparted: "Plecat",
      rosterDepTag: "Plecat: {time}",
      rosterDepAdminTag: "Plecat: {time} (admin)",
      rosterDepAutoTag: "Plecat: {time} (auto)",
      rosterClearBtn: "Elimină ✕",
      rosterRestoreBtn: "Revino",
      btnRosterClearAll: "🧹 Elimină toți",
      btnRosterAutoClearOn: "⏰ Auto-reset: {time}",
      btnRosterAutoClearOff: "⏰ Auto-reset: oprit",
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
      admAutoClearHint: "Cei care lucrează după 18:00 și apasă singuri «Am plecat» își păstrează ora exactă. La ora setată vor fi curățați doar cei care au uitat.",
      btnSubmitAdminAutoClear: "Salvează programul",
      toastAutoClearSaved: "Programul auto-reset a fost salvat!",

      profLangTitle: "Limba interfeței",
      profLangSub: "Se sincronizează instant cu botul Telegram",
      profNormTitle: "Reguli de evidență",
      profLblNorm: "Normă implicită",
      profLblHours: "Program",
      profLblTz: "Fus orar",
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
      demoBanner: "Preview demo mode · open from Telegram bot to sync",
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
      assistantSheetSub: "Type in plain words — the assistant schedules vacation, remote days, or exits for you",
      assistantInputPh: "e.g., I'm taking vacation from tomorrow until next Monday",
      assistantWelcome: "Hi! Tell me what you need — like vacation dates, remote work, stepping out, or returning to the office. I'll set it up for you.",
      assistantThinking: "Working on it...",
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
      btnUndoCheckOut: "Still Working (Restore)",
      departureSelfPill: "Departure logged: {time}",
      departureAdminPill: "Departure marked by admin: {time}",
      departureAutoPill: "Auto-cleared: {time}",
      statusDepartedSub: "Workday finished at {time} · credited {worked} h",
      statusOvertimeSub: "Overtime (norm {h} h) · working since {start}",
      celebCheckOut: "Have a great evening! Departure logged",
      toastPresenceRestored: "Presence restored",

      filterDeparted: "Left",
      rosterBadgeDeparted: "Left",
      rosterDepTag: "Left: {time}",
      rosterDepAdminTag: "Left: {time} (admin)",
      rosterDepAutoTag: "Left: {time} (auto)",
      rosterClearBtn: "Remove ✕",
      rosterRestoreBtn: "Restore",
      btnRosterClearAll: "🧹 Clear Everyone",
      btnRosterAutoClearOn: "⏰ Auto-clear: {time}",
      btnRosterAutoClearOff: "⏰ Auto-clear: off",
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
      admAutoClearHint: "Employees working past 18:00 who tap «I'm Leaving» themselves keep their exact departure time. At the scheduled hour, only those who forgot are cleared.",
      btnSubmitAdminAutoClear: "Save Schedule",
      toastAutoClearSaved: "Auto-clear schedule saved!",

      profLangTitle: "Interface language",
      profLangSub: "Synced immediately with Telegram bot",
      profNormTitle: "Tracking rules",
      profLblNorm: "Default daily norm",
      profLblHours: "Work schedule",
      profLblTz: "Time zone",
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
  const IS_DEMO = !INIT_DATA;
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
    admAutoClearEnabled: true,
    admAutoClearTime: "22:00",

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
  };

  const demoStore = {
    full_name: "Максим Кистол",
    is_admin: true,
    lang: "ru",
    timesheets: {},
    leaves: [],
    exits: [],
    demoArrivals: {},
    demoDepartures: {},
    autoClear: { enabled: true, time: "22:00" },
    nextId: 1,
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

    // Если уход уже зафиксирован (сотрудником, админом или авто-сбросом) — замораживаем таймер на времени ухода
    if (dayObj?.departure_time) {
      const depSec = parseHmSeconds(dayObj.departure_time);
      const elapsedSec =
        depSec != null ? Math.max(0, depSec - startSec - completedDedSec) : targetSec;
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

    if (!hasArrival && nowSec < startSec) {
      return {
        elapsedSec: 0,
        targetSec,
        phase: "before_start",
        startLabel,
        hasArrival: false,
        isPaused: false,
      };
    }

    // Не обрезаем счётчик на 9 часах, чтобы те, кто работает после 18:00, видели реальное время до ухода
    const rawElapsed = Math.max(0, nowSec - startSec - completedDedSec - openPersonalSec);
    let phase = "running";
    if (isPaused) {
      phase = "paused";
    } else if (targetSec > 0 && rawElapsed > targetSec) {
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
  // Demo Engine (browser preview outside Telegram)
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
      const base = status === "present" || status === "remote" ? 540 : 0;
      const worked = base > 0 ? Math.max(0, base - ded) : 0;
      const arrMode = ov?.arrival_mode || null;
      const arrTime = ov?.arrival_time || null;
      const arrEnd = ov?.arrival_time_end || null;
      const arrDisp = arrTime ? (arrMode === "range" && arrEnd ? `${arrTime}–${arrEnd}` : arrTime) : "";
      const depTime = ov?.departure_time || null;
      const depBy = ov?.departure_marked_by || null;
      return {
        date: dIso,
        status,
        status_label: statusLabel(status),
        code: statusCode(status),
        is_weekend: isWknd,
        is_future: dIso > todayIso,
        is_default: !ov && ded === 0,
        is_manual_override: false,
        worked_minutes: worked,
        worked_hours: Math.round((worked / 60) * 100) / 100,
        worked_hours_str: fmtHours(worked),
        deducted_minutes: ded,
        deducted_hours: Math.round((ded / 60) * 100) / 100,
        note: ov?.note || "",
        exits: dayExits,
        arrival_mode: arrMode,
        arrival_time: arrTime,
        arrival_time_end: arrEnd,
        arrival_display: arrDisp,
        arrival_marked_by: ov?.arrival_marked_by || null,
        arrival_start_seconds:
          typeof ov?.arrival_start_seconds === "number"
            ? ov.arrival_start_seconds
            : (arrTime ? parseHmSeconds(arrTime) : null),
        is_checked_in: Boolean(arrTime),
        departure_time: depTime,
        departure_marked_by: depBy,
        is_departed: Boolean(depTime),
      };
    };

    const monthDays = [];
    let totW = 0, attW = 0, cP = 0, cR = 0, cC = 0, cM = 0;
    let totalWorkdays = 0, attOffice = 0, attRemote = 0;
    const monthEndIso = `${y}-${String(m).padStart(2, "0")}-${String(daysInMonth).padStart(2, "0")}`;
    for (let d = 1; d <= daysInMonth; d++) {
      const dIso = `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
      const r = resolve(dIso);
      totW += r.worked_minutes;
      if (!r.is_weekend) totalWorkdays++;
      if (!r.is_future) attW += r.worked_minutes;
      if (r.status === "present") { cP++; if (!r.is_future) attOffice++; }
      else if (r.status === "remote") { cR++; if (!r.is_future) attRemote++; }
      else if (r.status === "concediu") cC++;
      else if (r.status === "medical") cM++;
      monthDays.push(r);
    }

    const openExit = demoStore.exits.find((e) => e.is_open) || null;
    const nowHm = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
    const todayResolved = resolve(todayIso);
    demoStore.demoArrivals = demoStore.demoArrivals || {};
    demoStore.demoDepartures = demoStore.demoDepartures || {};

    const demoRoster = demoStore.is_admin
      ? (() => {
          const selfBucket = todayResolved.is_departed
            ? "departed"
            : openExit
              ? "out_now"
              : todayResolved.status === "present"
                ? "in_office"
                : todayResolved.status === "remote"
                  ? "remote"
                  : "away";
          const mkArr = (uid, fallback = {}) => {
            const a = demoStore.demoArrivals[uid] || fallback;
            const t1 = a.arrival_time || null;
            const t2 = a.arrival_time_end || null;
            const md = a.arrival_mode || null;
            return {
              arrival_mode: md,
              arrival_time: t1,
              arrival_time_end: t2,
              arrival_display: t1 ? (md === "range" && t2 ? `${t1}–${t2}` : t1) : "",
              arrival_marked_by: a.arrival_marked_by || null,
              is_checked_in: Boolean(t1),
            };
          };
          const mkDep = (uid, defaultBucket) => {
            const dep = demoStore.demoDepartures[uid];
            if (dep && dep.departure_time) {
              return {
                bucket: "departed",
                departure_time: dep.departure_time,
                departure_marked_by: dep.departure_marked_by || "admin",
                is_departed: true,
              };
            }
            return {
              bucket: defaultBucket,
              departure_time: null,
              departure_marked_by: null,
              is_departed: false,
            };
          };
          const employees = [
            {
              id: 1,
              telegram_id: 1,
              full_name: demoStore.full_name,
              is_admin: true,
              bucket: selfBucket,
              status: todayResolved.status,
              status_label: statusLabel(todayResolved.status),
              worked_minutes: todayResolved.worked_minutes,
              worked_hours: todayResolved.worked_hours,
              worked_hours_str: todayResolved.worked_hours_str,
              deducted_minutes: todayResolved.deducted_minutes,
              deducted_hours: todayResolved.deducted_hours,
              note: todayResolved.note,
              open_exit: openExit,
              exits_count: todayResolved.exits.length,
              arrival_mode: todayResolved.arrival_mode,
              arrival_time: todayResolved.arrival_time,
              arrival_time_end: todayResolved.arrival_time_end,
              arrival_display: todayResolved.arrival_display,
              arrival_marked_by: todayResolved.arrival_marked_by,
              is_checked_in: todayResolved.is_checked_in,
              departure_time: todayResolved.departure_time,
              departure_marked_by: todayResolved.departure_marked_by,
              is_departed: todayResolved.is_departed,
            },
            {
              id: 2,
              telegram_id: 2,
              full_name: "Елена Морару",
              is_admin: false,
              status: "present",
              status_label: statusLabel("present"),
              worked_minutes: 540,
              worked_hours: 9,
              worked_hours_str: "9",
              deducted_minutes: 0,
              deducted_hours: 0,
              note: "",
              open_exit: null,
              exits_count: 0,
              ...mkArr(2, { arrival_mode: "exact", arrival_time: "09:05", arrival_marked_by: "self" }),
              ...mkDep(2, "in_office"),
            },
            {
              id: 3,
              telegram_id: 3,
              full_name: "Андрей Попеску",
              is_admin: false,
              status: "remote",
              status_label: statusLabel("remote"),
              worked_minutes: 540,
              worked_hours: 9,
              worked_hours_str: "9",
              deducted_minutes: 0,
              deducted_hours: 0,
              note: "",
              open_exit: null,
              exits_count: 0,
              ...mkArr(3),
              ...mkDep(3, "remote"),
            },
            {
              id: 4,
              telegram_id: 4,
              full_name: "Ольга Сырбу",
              is_admin: false,
              bucket: "away",
              status: "concediu",
              status_label: statusLabel("concediu"),
              worked_minutes: 0,
              worked_hours: 0,
              worked_hours_str: "0",
              deducted_minutes: 0,
              deducted_hours: 0,
              note: "",
              open_exit: null,
              exits_count: 0,
              departure_time: null,
              departure_marked_by: null,
              is_departed: false,
              ...mkArr(4),
            },
          ];
          const counts = { in_office: 0, remote: 0, out_now: 0, departed: 0, away: 0, active_total: 0, total: employees.length };
          for (const e of employees) counts[e.bucket] = (counts[e.bucket] || 0) + 1;
          counts.active_total = counts.in_office + counts.remote + counts.out_now;
          return {
            date: todayIso,
            date_dmy: dmy(todayIso),
            now_hm: nowHm,
            counts,
            employees,
            auto_clear: { ...demoStore.autoClear },
          };
        })()
      : null;

    return {
      ok: true,
      registered: true,
      language: demoStore.lang,
      user: { id: 1, telegram_id: 1, full_name: demoStore.full_name, role: "admin", is_admin: demoStore.is_admin, language: demoStore.lang },
      schedule: {
        work_start: "09:00",
        work_end: "18:00",
        work_start_seconds: 9 * 3600,
        work_end_seconds: 18 * 3600,
        standard_work_hours: 9,
        standard_work_minutes: 540,
        timezone: "Europe/Chisinau",
        now_iso: now.toISOString(),
        now_hm: nowHm,
        now_seconds_of_day: now.getHours() * 3600 + now.getMinutes() * 60 + now.getSeconds(),
        today_date: todayIso,
        today_dmy: dmy(todayIso),
        weekday: (now.getDay() + 6) % 7,
      },
      today: todayResolved,
      open_exit: openExit,
      month: {
        ym: `${y}-${String(m).padStart(2, "0")}`,
        year: y,
        month: m,
        days: monthDays,
        summary: {
          worked_hours: Math.round((totW / 60) * 100) / 100,
          worked_hours_str: fmtHours(totW),
          attended_hours: Math.round((attW / 60) * 100) / 100,
          attended_hours_str: fmtHours(attW),
          present_days: cP,
          remote_days: cR,
          concediu_days: cC,
          medical_days: cM,
          total_workdays: totalWorkdays,
          attended_office_days: attOffice,
          attended_remote_days: attRemote,
          is_past_month: monthEndIso < todayIso,
        },
      },
      leaves: demoStore.leaves,
      admin_link: "/admin",
      office_roster: demoRoster,
    };
  }

  async function demoCall(endpoint, body = {}) {
    const now = new Date();
    const hm = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
    const nowSec = now.getHours() * 3600 + now.getMinutes() * 60 + now.getSeconds();
    const todayIso = isoDate(now);
    if (endpoint === "state") return buildDemoPayload(body.month || null);
    if (endpoint === "checkin") {
      const prev = demoStore.timesheets[todayIso] || {};
      demoStore.timesheets[todayIso] = {
        ...prev,
        status: "present",
        arrival_mode: "exact",
        arrival_time: hm,
        arrival_time_end: null,
        arrival_marked_by: "self",
        arrival_start_seconds: nowSec,
        departure_time: null,
        departure_marked_by: null,
      };
      return buildDemoPayload();
    }
    if (endpoint === "checkout") {
      const prev = demoStore.timesheets[todayIso] || { status: "present" };
      demoStore.timesheets[todayIso] = {
        ...prev,
        departure_time: hm,
        departure_marked_by: "self",
      };
      demoStore.exits.forEach((e) => { if (e.is_open) { e.is_open = false; e.end_hm = hm; } });
      return buildDemoPayload();
    }
    if (endpoint === "checkout/undo") {
      const prev = demoStore.timesheets[todayIso];
      if (prev) {
        prev.departure_time = null;
        prev.departure_marked_by = null;
      }
      return buildDemoPayload();
    }
    if (endpoint === "admin/mark-arrival") {
      demoStore.demoArrivals = demoStore.demoArrivals || {};
      const uid = Number(body.user_id) || 1;
      const isClear = body.mode === "clear";
      const val = isClear
        ? {}
        : {
            arrival_mode: body.mode || "exact",
            arrival_time: body.arrival_time || hm,
            arrival_time_end: body.mode === "range" ? body.arrival_time_end : null,
            arrival_marked_by: "admin",
          };
      if (uid === 1) {
        const dKey = body.work_date || todayIso;
        demoStore.timesheets[dKey] = { ...(demoStore.timesheets[dKey] || { status: "present" }), status: "present", ...val };
      } else {
        demoStore.demoArrivals[uid] = val;
      }
      return buildDemoPayload();
    }
    if (endpoint === "admin/clear-presence") {
      const uid = Number(body.user_id) || 1;
      const action = String(body.action || "clear").toLowerCase();
      const depTime = body.departure_time || hm;
      if (uid === 1) {
        const prev = demoStore.timesheets[todayIso] || { status: "present" };
        demoStore.timesheets[todayIso] =
          action === "restore"
            ? { ...prev, departure_time: null, departure_marked_by: null }
            : { ...prev, departure_time: depTime, departure_marked_by: "admin" };
      } else {
        if (action === "restore") delete demoStore.demoDepartures[uid];
        else demoStore.demoDepartures[uid] = { departure_time: depTime, departure_marked_by: "admin" };
      }
      return buildDemoPayload();
    }
    if (endpoint === "admin/clear-all-presence") {
      const depTime = body.departure_time || hm;
      let cnt = 0;
      const prev1 = demoStore.timesheets[todayIso] || { status: "present" };
      if ((prev1.status === "present" || prev1.status === "remote") && !prev1.departure_time) {
        demoStore.timesheets[todayIso] = { ...prev1, departure_time: depTime, departure_marked_by: "admin" };
        cnt++;
      }
      for (const uid of [2, 3]) {
        if (!demoStore.demoDepartures[uid]?.departure_time) {
          demoStore.demoDepartures[uid] = { departure_time: depTime, departure_marked_by: "admin" };
          cnt++;
        }
      }
      const res = buildDemoPayload();
      res.cleared_count = cnt;
      return res;
    }
    if (endpoint === "admin/auto-clear") {
      if (body.enabled !== undefined) demoStore.autoClear.enabled = Boolean(body.enabled);
      if (body.time) demoStore.autoClear.time = String(body.time);
      const res = buildDemoPayload();
      res.auto_clear = { ...demoStore.autoClear };
      return res;
    }
    if (endpoint === "admin/roster") {
      const p = buildDemoPayload();
      return { ok: true, office_roster: p.office_roster };
    }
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
      demoStore.leaves.unshift({
        id: demoStore.nextId++,
        event_type: body.event_type,
        title: leaveTitle(body.event_type),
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
      const isNow = isBus ? body.mode !== "closed" : body.mode === "now";
      let dur = isNow ? null : isBus ? 0 : Number(body.duration_minutes) || 60;
      let startHm = hm;
      let endHm = isNow ? null : hm;
      if (!isBus && !isNow && body.start_hm && body.end_hm) {
        const sM = parseHmMinutes(body.start_hm);
        const eM = parseHmMinutes(body.end_hm);
        if (sM != null && eM != null && eM > sM) {
          startHm = body.start_hm;
          endHm = body.end_hm;
          dur = eM - sM;
        }
      }
      demoStore.exits.push({
        id: demoStore.nextId++,
        work_date: isoDate(now),
        reason_type: body.reason_type,
        is_deductible: !isBus,
        start_hm: startHm,
        end_hm: endHm,
        returned_at: null,
        returned_hm: null,
        is_returned: false,
        can_return: true,
        duration_minutes: dur,
        elapsed_minutes: dur || 0,
        startedAtMs: Date.now(),
        is_open: isNow,
        comment: body.comment || "",
      });
      return buildDemoPayload();
    }
    if (endpoint === "exit/return") {
      const reqId = body.exit_id ? Number(body.exit_id) : null;
      let target = null;
      if (reqId) {
        target = demoStore.exits.find((e) => e.id === reqId) || null;
      } else {
        target =
          [...demoStore.exits].reverse().find((e) => e.is_open) ||
          [...demoStore.exits].reverse().find((e) => e.work_date === todayIso && !e.is_returned) ||
          null;
      }
      if (target && !target.is_returned) {
        const elapsedSinceStart = Math.max(
          1,
          Math.round((Date.now() - (target.startedAtMs || Date.now())) / 60000)
        );
        if (target.is_open) {
          // Live open exit: save actual elapsed duration (for instant demo testing use at least 15m if < 1m)
          const savedDur = elapsedSinceStart >= 2 ? elapsedSinceStart : Math.max(15, target.elapsed_minutes || 15);
          target.duration_minutes = savedDur;
          target.elapsed_minutes = savedDur;
          target.end_hm = hm;
        } else if (target.reason_type === "personal") {
          // Planned personal exit: if actually delayed >= 2m since logging, update to actual; otherwise preserve planned duration
          if (elapsedSinceStart >= 2) {
            target.duration_minutes = elapsedSinceStart;
            target.elapsed_minutes = elapsedSinceStart;
            target.end_hm = hm;
          } else {
            target.duration_minutes = Math.max(5, Number(target.duration_minutes) || 60);
            target.elapsed_minutes = target.duration_minutes;
          }
        }
        target.is_open = false;
        target.returned_at = now.toISOString();
        target.returned_hm = hm;
        target.is_returned = true;
        target.can_return = false;
      }
      return buildDemoPayload();
    }
    if (endpoint === "exit/delete") {
      demoStore.exits = demoStore.exits.filter((e) => e.id !== body.exit_id);
      return buildDemoPayload();
    }
    if (endpoint === "assistant") {
      return await demoAssistantCall(String(body.message || "").trim());
    }
    return buildDemoPayload();
  }

  function addDaysDate(baseDate, days) {
    const d = new Date(baseDate.getFullYear(), baseDate.getMonth(), baseDate.getDate());
    d.setDate(d.getDate() + days);
    return d;
  }

  function resolveDemoWeekday(anchorDate, targetPyWd, strictlyAfter) {
    // targetPyWd: 0=Mon..6=Sun
    const anchorPyWd = (anchorDate.getDay() + 6) % 7;
    let diff = (targetPyWd - anchorPyWd + 7) % 7;
    if (diff === 0 && strictlyAfter) diff = 7;
    return addDaysDate(anchorDate, diff);
  }

  function extractDemoDateRange(text, todayDate) {
    const lower = text.toLowerCase();
    const tokens = [];
    const addTok = (start, end, kind, val) => {
      if (tokens.some((t) => !(end <= t.start || start >= t.end))) return;
      tokens.push({ start, end, kind, val });
    };

    // YYYY-MM-DD
    for (const m of lower.matchAll(/\b(20\d{2})-(\d{1,2})-(\d{1,2})\b/g)) {
      addTok(m.index, m.index + m[0].length, "date", new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])));
    }
    // DD.MM(.YYYY)
    for (const m of lower.matchAll(/\b(\d{1,2})[./](\d{1,2})(?:[./](20\d{2}|\d{2}))?\b/g)) {
      const dd = Number(m[1]), mm = Number(m[2]);
      if (dd < 1 || dd > 31 || mm < 1 || mm > 12) continue;
      let yy = m[3] ? Number(m[3]) : todayDate.getFullYear();
      if (yy < 100) yy += 2000;
      const cand = new Date(yy, mm - 1, dd);
      if (!m[3] && cand < addDaysDate(todayDate, -30)) cand.setFullYear(yy + 1);
      addTok(m.index, m.index + m[0].length, "date", cand);
    }
    // Relative words
    const rels = [
      [/послезавтр\S*|poim[âa]ine\b|day\s+after\s+tomorrow\b/g, 2],
      [/завтр\S*|завтреш\S*|m[âa]ine\b|tomorrow\b/g, 1],
      [/сегодн\S*|azi\b|ast[ăa]zi\b|today\b/g, 0],
    ];
    for (const [rx, off] of rels) {
      for (const m of lower.matchAll(rx)) {
        addTok(m.index, m.index + m[0].length, "date", addDaysDate(todayDate, off));
      }
    }
    // Weekdays
    const wds = [
      [0, /(?:(следующ\S*|ближайш\S*|viitor\S*|urm[ăa]tor\S*|next)\s+)?(?:понедельник\S*|luni\b|lunea\b|monday\b|mon\b)/g],
      [1, /(?:(следующ\S*|ближайш\S*|viitor\S*|urm[ăa]tor\S*|next)\s+)?(?:вторник\S*|mar[țt]i\b|mar[țt]ea\b|tuesday\b|tue\b)/g],
      [2, /(?:(следующ\S*|ближайш\S*|viitor\S*|urm[ăa]tor\S*|next)\s+)?(?:сред[уыаеё]\S*|miercuri\b|miercurea\b|wednesday\b|wed\b)/g],
      [3, /(?:(следующ\S*|ближайш\S*|viitor\S*|urm[ăa]tor\S*|next)\s+)?(?:четверг\S*|joi\b|joia\b|thursday\b|thu\b)/g],
      [4, /(?:(следующ\S*|ближайш\S*|viitor\S*|urm[ăa]tor\S*|next)\s+)?(?:пятниц\S*|vineri\b|vinerea\b|friday\b|fri\b)/g],
      [5, /(?:(следующ\S*|ближайш\S*|viitor\S*|urm[ăa]tor\S*|next)\s+)?(?:суббот\S*|s[âa]mb[ăa]t[ăa]\b|saturday\b|sat\b)/g],
      [6, /(?:(следующ\S*|ближайш\S*|viitor\S*|urm[ăa]tor\S*|next)\s+)?(?:воскресен\S*|duminic[ăa]\b|sunday\b|sun\b)/g],
    ];
    for (const [wdIdx, rx] of wds) {
      for (const m of lower.matchAll(rx)) {
        addTok(m.index, m.index + m[0].length, "weekday", { wd: wdIdx, hasNext: Boolean(m[1]) });
      }
    }
    tokens.sort((a, b) => a.start - b.start);

    let durDays = null;
    const mW = lower.match(/(?:на|pe|for)\s+(\d+)\s*(?:недел|s[ăa]pt[ăa]m|week)/);
    if (mW) durDays = Math.min(60, Math.max(1, Number(mW[1]) * 7));
    else {
      const mD = lower.match(/(?:на|pe|for)\s+(\d+)\s*(?:дн|день|zile|zi|day)/);
      if (mD) durDays = Math.min(60, Math.max(1, Number(mD[1])));
    }

    const mat = (tok, anchor, strictly) =>
      tok.kind === "date" ? tok.val : resolveDemoWeekday(anchor, tok.val.wd, strictly || tok.val.hasNext);

    if (tokens.length === 0) {
      return { start: todayDate, end: durDays ? addDaysDate(todayDate, durDays - 1) : todayDate };
    }
    if (tokens.length === 1) {
      const hasUntil = /\b(?:до|по|p[âa]n[ăa]\s+la|until|to)\b/.test(lower);
      const hasFrom = /\b(?:с|со|от|de\s+la|din|from|starting)\b/.test(lower);
      if (hasUntil && !hasFrom) {
        const endD = mat(tokens[0], todayDate, true);
        return { start: endD < todayDate ? endD : todayDate, end: endD };
      }
      const startD = mat(tokens[0], todayDate, false);
      return { start: startD, end: durDays ? addDaysDate(startD, durDays - 1) : startD };
    }
    const startD = mat(tokens[0], todayDate, false);
    let endD = mat(tokens[1], startD, true);
    if (endD < startD) {
      endD = tokens[1].kind === "weekday" ? resolveDemoWeekday(startD, tokens[1].val.wd, true) : startD;
    }
    return { start: startD, end: endD };
  }

  async function demoAssistantCall(message) {
    const now = new Date();
    const todayDate = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const hm = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
    const lower = message.toLowerCase();
    const lc = state.lang;

    const replyLoc = (ru, ro, en) => (lc === "ro" ? ro : lc === "en" ? en : ru);

    // 1. Return from exit
    if (/(?:вернул|на месте уже|уже в офисе|am revenit|m-?am [îi]ntors|i['’]?m back|back in office|returned)/i.test(lower) &&
        !/(?:отпуск|больнич|удал[ёе]н|concedi|medical|remote|vacation)/i.test(lower)) {
      const openOrUnret = [...demoStore.exits].reverse().find((e) => e.is_open || !e.is_returned);
      if (!openOrUnret) {
        const st = buildDemoPayload();
        st.assistant = {
          reply: replyLoc(
            "Сейчас нет открытого выхода из офиса.",
            "Nu aveți nicio ieșire activă de închis acum.",
            "You don't have an active office exit right now."
          ),
          action_taken: "none",
          summary: "",
          needs_clarification: false,
        };
        return st;
      }
      const st = await demoCall("exit/return", { exit_id: openOrUnret.id });
      const durTxt = fmtDur(openOrUnret.duration_minutes || 15);
      st.assistant = {
        reply: replyLoc(
          `С возвращением! Возврат в ${hm} зафиксирован, время отсутствия (${durTxt}) сохранено.`,
          `Bine ați revenit! Revenirea la ${hm} a fost salvată (absență: ${durTxt}).`,
          `Welcome back! Return at ${hm} saved (away: ${durTxt}).`
        ),
        action_taken: "return_exit",
        summary: `${hm} · ${durTxt}`,
        needs_clarification: false,
      };
      return st;
    }

    // 2. Check-out
    if (/(?:уш[ёе]л(?:\s+домой|\s+с работы)?|заверш\S*\s+день|am plecat|check\s*-?\s*out|leaving work)/i.test(lower) &&
        !/(?:отпуск|больнич|выход|врач|мед|клиент|банк)/i.test(lower)) {
      const st = await demoCall("checkout");
      st.assistant = {
        reply: replyLoc(
          `Зафиксировал уход в ${hm}. Хорошего отдыха!`,
          `Ziua de lucru a fost încheiată la ${hm}. Seară frumoasă!`,
          `Workday ended at ${hm}. Have a great evening!`
        ),
        action_taken: "check_out",
        summary: `${hm}`,
        needs_clarification: false,
      };
      return st;
    }

    // 3. Check-in
    if (/(?:я приш[ёе]л|я пришла|я на работе|присутствую|sunt prezent|sunt la oficiu|check\s*-?\s*in)/i.test(lower) &&
        !/(?:отпуск|больнич|удал[ёе]н|выход|вышел)/i.test(lower)) {
      const st = await demoCall("checkin");
      st.assistant = {
        reply: replyLoc(
          `Отметил ваш приход на рабочее место в ${hm}.`,
          `Prezența confirmată! Sosirea la ${hm} a fost salvată.`,
          `Checked in! Arrival at ${hm} saved.`
        ),
        action_taken: "check_in",
        summary: `${hm}`,
        needs_clarification: false,
      };
      return st;
    }

    // 4. Cancel leave
    if (/(?:отмен|удали|убер|убрат|anuleaz|șterg|sterg|cancel|remove|delete)/i.test(lower) &&
        /(?:отпуск|больнич|удал[ёе]н|concedi|medical|remote|vacation|запис|последн)/i.test(lower)) {
      let evType = null;
      if (/отпуск|concedi|vacation/.test(lower)) evType = "concediu";
      else if (/больнич|medical|sick/.test(lower)) evType = "medical";
      else if (/удал[ёе]н|distan|remote/.test(lower)) evType = "remote";
      const found = demoStore.leaves.find((l) => !evType || l.event_type === evType);
      if (!found) {
        const st = buildDemoPayload();
        st.assistant = {
          reply: replyLoc("Активных записей для отмены не найдено.", "Nu am găsit nicio înregistrare activă.", "No matching leave entry found."),
          action_taken: "none",
          summary: "",
          needs_clarification: false,
        };
        return st;
      }
      const st = await demoCall("leave/cancel", { event_id: found.id });
      const per = found.start_date === found.end_date ? found.start_dmy : `${found.start_dmy} – ${found.end_dmy}`;
      st.assistant = {
        reply: replyLoc(`Отменил «${found.title}» (${per}).`, `Am anulat ${found.title} (${per}).`, `Cancelled ${found.title} (${per}).`),
        action_taken: "cancel_leave",
        summary: `${found.title} · ${per}`,
        needs_clarification: false,
      };
      return st;
    }

    // 5. Office Exit
    const hasLeaveKw = /(?:отпуск|concedi|vacation|больнич|sick\s*leave|удал[ёе]н|из дома|distan|remote|\bwfh\b)/i.test(lower);
    if (!hasLeaveKw && /(?:выхож|вышел|вышла|выйду|отойд|отош[ёе]л|к врачу|мед\S*\s*причин|в банк|в поликлиник|клиент|по рабоч|по личн|ies din oficiu|la medic|step out|stepping out|doctor|medical appointment)/i.test(lower)) {
      const isBus = /(?:по работ|рабоч\S* дел|клиент|serviciu|work business|client)/i.test(lower);
      const hmMatches = [...message.matchAll(/\b([01]?\d|2[0-3])[:.]([0-5]\d)\b/g)];
      const mHr = lower.match(/(\d+(?:[.,]\d+)?)\s*(?:час|ч\b|ore\b|or[ăa]\b|hours?|h\b)/);
      const mMin = lower.match(/(\d+)\s*(?:мин|minute|min\b)/);
      let durMin = 0;
      if (mHr) durMin += Math.round(parseFloat(mHr[1].replace(",", ".")) * 60);
      if (mMin) durMin += parseInt(mMin[1], 10);

      const exitBody = {
        reason_type: isBus ? "business" : "personal",
        comment: message.slice(0, 140),
      };
      if (isBus) {
        exitBody.mode = "now";
      } else if (hmMatches.length >= 2) {
        exitBody.mode = "hours";
        exitBody.start_hm = `${String(hmMatches[0][1]).padStart(2, "0")}:${hmMatches[0][2]}`;
        exitBody.end_hm = `${String(hmMatches[1][1]).padStart(2, "0")}:${hmMatches[1][2]}`;
      } else if (durMin > 0) {
        exitBody.mode = "hours";
        exitBody.duration_minutes = durMin;
      } else {
        exitBody.mode = "now";
      }
      const st = await demoCall("exit", exitBody);
      st.assistant = {
        reply: replyLoc(
          `Зафиксировал выход из офиса (${isBus ? "по рабочим делам" : "по личным делам"}) с ${hm}. Когда вернётесь — нажмите «Вернуться», и время отсутствия сохранится.`,
          `Am înregistrat ieșirea din oficiu de la ${hm}. Când reveniți, apăsați «Revin» pentru a salva durata.`,
          `Logged office exit from ${hm}. Tap «Return» when you're back to save the exact duration.`
        ),
        action_taken: "create_exit",
        summary: `${isBus ? tr("titleExitBusiness") : tr("titleExitPersonal")} · ${hm}`,
        needs_clarification: false,
      };
      return st;
    }

    // 6. Leave / Sick / Remote
    let evType = null;
    if (/(?:больнич|заболел|болею|concediu medical|medical|sick)/i.test(lower)) evType = "medical";
    else if (/(?:удал[ёе]н|из дома|distan|de acas|remote|work from home|\bwfh\b)/i.test(lower)) evType = "remote";
    else if (/(?:отпуск|отгул|concedi|vacation|holiday|day off|time off|\bpto\b)/i.test(lower)) evType = "concediu";

    if (evType) {
      const { start, end } = extractDemoDateRange(message, todayDate);
      const sIso = isoDate(start);
      const eIso = isoDate(end);
      const st = await demoCall("leave", {
        event_type: evType,
        start_date: sIso,
        end_date: eIso,
        comment: "",
      });
      const title = leaveTitle(evType);
      const period = sIso === eIso ? dmy(sIso) : `${dmy(sIso)} – ${dmy(eIso)}`;
      st.assistant = {
        reply: replyLoc(
          `Готово! Оформил «${title}»: ${period}.`,
          `Gata! Am înregistrat ${title}: ${period}.`,
          `Done! Scheduled ${title}: ${period}.`
        ),
        action_taken: "record_leave",
        summary: `${title} · ${period}`,
        needs_clarification: false,
      };
      return st;
    }

    // 7. Clarify
    const st = buildDemoPayload();
    st.assistant = {
      reply: replyLoc(
        "Не совсем понял запрос. Напишите, например:\n• «Ухожу в отпуск с завтрашнего дня до следующего понедельника»\n• «Завтра работаю на удалёнке»\n• «Вышел по мед. причинам» или «Я вернулся»",
        "Nu am înțeles complet cererea. Încercați:\n• «Merg în concediu de mâine până lunea viitoare»\n• «Mâine lucrez la distanță»\n• «Ies la medic» sau «Am revenit»",
        "I didn't fully catch that. Try saying:\n• \"I'm taking vacation from tomorrow until next Monday\"\n• \"Working remote tomorrow\"\n• \"Stepping out for a doctor visit\" or \"I'm back\""
      ),
      action_taken: "clarify",
      summary: "",
      needs_clarification: true,
    };
    return st;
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
    set("demoBannerText", "demoBanner");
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
    set("admAutoClearHint", "admAutoClearHint");
    set("btnSubmitAdminAutoClearText", "btnSubmitAdminAutoClear");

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

    // Today exits list
    const exitsCard = $("todayExitsCard");
    const exitsList = $("todayExitsList");
    exitsList.textContent = "";
    const exits = today.exits || [];
    exitsCard.classList.toggle("hidden", exits.length === 0);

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
      const savedMin = ex.duration_minutes != null ? ex.duration_minutes : (ex.elapsed_minutes || 0);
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
      if (dayObj.arrival_display) {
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

    $("kpiValHours").textContent = `${planHoursStr}${tr("unitH")}`;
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

  function syncBottomNav() {
    const isAdmin = Boolean(state.data?.user?.is_admin);
    const nav = $("bottomNav");
    const officeBtn = $("navOfficeBtn");
    if (nav) nav.classList.toggle("has-admin", isAdmin);
    if (officeBtn) officeBtn.classList.toggle("hidden", !isAdmin);

    if (!isAdmin && state.activeTab === "tabOffice") {
      state.activeTab = "tabHome";
    }

    document.querySelectorAll(".tab-panel").forEach((p) => {
      p.classList.toggle("active", p.id === state.activeTab);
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

  function switchTab(tab) {
    if (!tab) return;
    if (tab === "tabOffice" && !state.data?.user?.is_admin) return;
    state.activeTab = tab;
    syncBottomNav();
    haptic("selection");
    if (tab === "tabOffice") {
      refreshOfficeRoster(false);
    }
  }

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
    const autoCfg = roster?.auto_clear || { enabled: true, time: "22:00" };
    if ($("btnRosterAutoClearText")) {
      $("btnRosterAutoClearText").textContent = autoCfg.enabled
        ? tr("btnRosterAutoClearOn", { time: autoCfg.time || "22:00" })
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
          (arrText ? `${arrText} · ` : "") +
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
        subEl.textContent = arrText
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
          (arrText ? `${arrText} · ` : "") +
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
    const cfg = state.data?.office_roster?.auto_clear || { enabled: true, time: "22:00" };
    state.admAutoClearEnabled = Boolean(cfg.enabled);
    state.admAutoClearTime = cfg.time || "22:00";
    if ($("admAutoClearEnabled")) $("admAutoClearEnabled").checked = state.admAutoClearEnabled;
    if ($("admAutoClearTime")) $("admAutoClearTime").value = state.admAutoClearTime;
    updateAdminAutoClearUI();
    openSheet("adminAutoClearSheet");
  }

  function updateAdminAutoClearUI() {
    document.querySelectorAll("#admAutoClearPresets .preset-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.ac === state.admAutoClearTime);
    });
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

  function renderProfile() {
    const user = state.data.user;
    const sched = state.data.schedule;
    $("profAvatar").textContent = initials(user.full_name);
    $("profName").textContent = user.full_name;
    $("profRole").textContent = user.is_admin ? tr("roleAdmin") : tr("roleEmployee");
    $("profValNorm").textContent = tr("normDayFmt", { h: sched.standard_work_hours });
    $("profValHours").textContent = `${sched.work_start} – ${sched.work_end}`;
    $("profValTz").textContent = sched.timezone;
    $("adminPromoCard").classList.toggle("hidden", !user.is_admin);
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
    const openExit = state.data?.open_exit;
    if (openExit && $("openExitSub")) {
      const extraMin = Math.floor((Date.now() - state.fetchedAtMs) / 60000);
      const txt = tr("openExitMeta", {
        hm: openExit.start_hm,
        dur: fmtDur((openExit.elapsed_minutes || 0) + extraMin),
      });
      if ($("openExitSub").textContent !== txt) $("openExitSub").textContent = txt;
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
    await runBusy($("btnSubmitAdminAutoClear"), async () => {
      const res = await apiCall("admin/auto-clear", {
        enabled,
        time: timeVal,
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
  }

  function renderAssistantMessages() {
    const box = $("assistantMessages");
    if (!box) return;
    box.textContent = "";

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
  }

  function openAssistantSheet() {
    if (!state.data?.registered && !IS_DEMO) {
      showToast(tr("onbSubtitle"), "error");
      return;
    }
    renderAssistantExamples();
    renderAssistantMessages();
    openSheet("assistantSheet");
    setTimeout(() => $("assistantInput")?.focus(), 160);
  }

  async function handleAssistantSubmit(explicitText = null) {
    if (state.assistantSending) return;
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

    try {
      const res = await apiCall("assistant", { message: raw });
      const info = res.assistant || {};
      const idx = state.assistantHistory.indexOf(thinkingEntry);
      const botEntry = {
        role: "bot",
        text: info.reply || tr("celebSaved"),
        summary: info.summary || "",
      };
      if (idx >= 0) state.assistantHistory[idx] = botEntry;
      else state.assistantHistory.push(botEntry);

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

    $("assistantForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      handleAssistantSubmit();
    });

    // Workplace Check-in / Check-out / Restore buttons on Home status card
    $("btnCheckInOffice")?.addEventListener("click", handleCheckInOffice);
    $("btnCheckOutOffice")?.addEventListener("click", handleCheckOutOffice);
    $("btnUndoCheckOut")?.addEventListener("click", handleUndoCheckOut);

    // Bottom nav
    document.querySelectorAll("#bottomNav .nav-item").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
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

    // Open Web Admin Panel (from Profile or Office Roster tab)
    const openAdminWebPanel = () => {
      const url = state.data?.admin_link || "/admin";
      if (tg && typeof tg.openLink === "function" && url.startsWith("https://")) {
        tg.openLink(url);
      } else {
        window.location.href = url;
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
    setInterval(tickLiveTimers, 1000);
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
