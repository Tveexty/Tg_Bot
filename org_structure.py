from __future__ import annotations

import json
import re
from typing import Any

from i18n import DEFAULT_LANGUAGE, normalize_lang

# ======================================================================
# Корпоративная структура отделов и должностей (Crowe Portal)
# Двуязычный каталог (RU / RO + EN), расширяемый через БД (app_settings)
# или переменную окружения EXTRA_DEPARTMENTS_JSON (например, Stagiari).
# ======================================================================

_KEY_RE = re.compile(r"^[a-z0-9_]{2,48}$")

DEFAULT_ORG_DEPARTMENTS: tuple[dict[str, Any], ...] = (
    {
        "key": "managing_partner",
        "names": {
            "ru": "Кабинет Управляющего партнёра",
            "ro": "Cabinetul Managing Partner",
            "en": "Managing Partner Office",
        },
        "short_names": {
            "ru": "Упр. партнёр",
            "ro": "Managing Partner",
            "en": "Managing Partner",
        },
        "positions": (
            {
                "key": "managing_partner",
                "names": {
                    "ru": "Управляющий партнёр",
                    "ro": "Managing Partner",
                    "en": "Managing Partner",
                },
            },
            {
                "key": "personal_assistant",
                "names": {
                    "ru": "Персональный ассистент",
                    "ro": "Asistent personal",
                    "en": "Personal Assistant",
                },
            },
            {
                "key": "lawyer_assistant",
                "names": {
                    "ru": "Помощник юриста",
                    "ro": "Asistent juridic",
                    "en": "Lawyer Assistant",
                },
            },
        ),
    },
    {
        "key": "legal",
        "names": {
            "ru": "Юридический отдел",
            "ro": "Departamentul Juridic",
            "en": "Legal Department",
        },
        "short_names": {
            "ru": "Юристы",
            "ro": "Juriști",
            "en": "Legal",
        },
        "positions": (
            {
                "key": "head_legal_senior_lawyer",
                "names": {
                    "ru": "Руководитель юротдела, старший юрист",
                    "ro": "Șef secție juridică, Jurist senior",
                    "en": "Head of Legal Section, Senior Lawyer",
                },
            },
            {
                "key": "junior_lawyer",
                "names": {
                    "ru": "Младший юрист",
                    "ro": "Jurist junior",
                    "en": "Junior Lawyer",
                },
            },
            {
                "key": "lawyer_assistant",
                "names": {
                    "ru": "Помощник юриста",
                    "ro": "Asistent juridic",
                    "en": "Lawyer Assistant",
                },
            },
        ),
    },
    {
        "key": "accounting",
        "names": {
            "ru": "Бухгалтерия и финансы",
            "ro": "Contabilitate și Finanțe",
            "en": "Accounting & Finance",
        },
        "short_names": {
            "ru": "Бухгалтерия",
            "ro": "Contabilitate",
            "en": "Accounting",
        },
        "positions": (
            {
                "key": "accountant",
                "names": {
                    "ru": "Бухгалтер",
                    "ro": "Contabil",
                    "en": "Accountant",
                },
            },
            {
                "key": "accountant_assistant",
                "names": {
                    "ru": "Помощник бухгалтера",
                    "ro": "Asistent contabil",
                    "en": "Accountant Assistant",
                },
            },
        ),
    },
    {
        "key": "sales_marketing",
        "names": {
            "ru": "Продажи и маркетинг",
            "ro": "Vânzări și Marketing",
            "en": "Sales & Marketing",
        },
        "short_names": {
            "ru": "Продажи",
            "ro": "Vânzări",
            "en": "Sales",
        },
        "positions": (
            {
                "key": "key_account_director",
                "names": {
                    "ru": "Директор по работе с клиентами",
                    "ro": "Director clienți cheie",
                    "en": "Key Account Director",
                },
            },
            {
                "key": "project_manager",
                "names": {
                    "ru": "Менеджер проектов",
                    "ro": "Manager de proiect",
                    "en": "Project Manager",
                },
            },
        ),
    },
    {
        "key": "administrative",
        "names": {
            "ru": "Администрация и HR",
            "ro": "Administrație și HR",
            "en": "Administration & HR",
        },
        "short_names": {
            "ru": "Администрация",
            "ro": "Administrație",
            "en": "Administration",
        },
        "positions": (
            {
                "key": "chief_admin_officer_advocate",
                "names": {
                    "ru": "Административный директор, адвокат",
                    "ro": "Director administrativ, Avocat",
                    "en": "Chief Administrative Officer, Advocate",
                },
            },
            {
                "key": "office_manager",
                "names": {
                    "ru": "Офис-менеджер",
                    "ro": "Office Manager",
                    "en": "Office Manager",
                },
            },
            {
                "key": "hr_manager",
                "names": {
                    "ru": "HR-менеджер",
                    "ro": "Manager Resurse Umane",
                    "en": "HR Manager",
                },
            },
            {
                "key": "financial_investment_consultant",
                "names": {
                    "ru": "Финансовый и инвестиционный консультант",
                    "ro": "Consultant financiar și investiții",
                    "en": "Financial & Investment Consultant",
                },
            },
        ),
    },
    {
        "key": "it",
        "names": {
            "ru": "IT-департамент",
            "ro": "Departamentul IT",
            "en": "IT Department",
        },
        "short_names": {
            "ru": "IT",
            "ro": "IT",
            "en": "IT",
        },
        "positions": (
            {
                "key": "it_project_manager",
                "names": {
                    "ru": "IT-менеджер проектов",
                    "ro": "Manager proiecte IT",
                    "en": "IT Project Manager",
                },
            },
            {
                "key": "it_specialist",
                "names": {
                    "ru": "IT-специалист",
                    "ro": "Specialist IT",
                    "en": "IT Specialist",
                },
            },
        ),
    },
)


def slugify_org_key(raw: str, fallback: str = "custom") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", str(raw or "").strip().lower()).strip("_")
    if len(cleaned) < 2:
        cleaned = fallback
    return cleaned[:48]


def _normalize_names_dict(raw_names: Any, fallback_label: str) -> dict[str, str]:
    if isinstance(raw_names, dict):
        ru = str(raw_names.get("ru") or raw_names.get("ro") or raw_names.get("en") or fallback_label).strip()
        ro = str(raw_names.get("ro") or raw_names.get("ru") or raw_names.get("en") or fallback_label).strip()
        en = str(raw_names.get("en") or raw_names.get("ro") or raw_names.get("ru") or fallback_label).strip()
        return {"ru": ru[:120], "ro": ro[:120], "en": en[:120]}
    lbl = str(raw_names or fallback_label).strip()[:120] or fallback_label
    return {"ru": lbl, "ro": lbl, "en": lbl}


def _normalize_department_entry(entry: dict[str, Any]) -> dict[str, Any] | None:
    if not isinstance(entry, dict):
        return None
    raw_key = str(entry.get("key") or "").strip().lower()
    if not raw_key or not _KEY_RE.match(raw_key):
        raw_key = slugify_org_key(
            str(entry.get("name_ro") or entry.get("name_ru") or entry.get("name") or ""),
            fallback="",
        )
    if not raw_key or not _KEY_RE.match(raw_key):
        return None

    names_src = entry.get("names")
    if not isinstance(names_src, dict):
        names_src = {
            "ru": entry.get("name_ru") or entry.get("name") or entry.get("name_ro") or raw_key,
            "ro": entry.get("name_ro") or entry.get("name") or entry.get("name_ru") or raw_key,
            "en": entry.get("name_en") or entry.get("name_ro") or entry.get("name_ru") or raw_key,
        }
    names = _normalize_names_dict(names_src, raw_key)

    short_src = entry.get("short_names")
    short_names = (
        _normalize_names_dict(short_src, names["ro"])
        if isinstance(short_src, dict)
        else dict(names)
    )

    positions: list[dict[str, Any]] = []
    seen_pos: set[str] = set()
    raw_positions = entry.get("positions") or ()
    if isinstance(raw_positions, (list, tuple)):
        for p in raw_positions:
            if isinstance(p, str):
                p_lbl = p.strip()
                if not p_lbl:
                    continue
                p_key = slugify_org_key(p_lbl, fallback="role")
                p_names = _normalize_names_dict(p_lbl, p_lbl)
            elif isinstance(p, dict):
                p_names_src = p.get("names")
                if not isinstance(p_names_src, dict):
                    p_names_src = {
                        "ru": p.get("name_ru") or p.get("name") or p.get("name_ro") or "",
                        "ro": p.get("name_ro") or p.get("name") or p.get("name_ru") or "",
                        "en": p.get("name_en") or p.get("name_ro") or p.get("name_ru") or "",
                    }
                p_key = str(p.get("key") or "").strip().lower()
                if not p_key or not _KEY_RE.match(p_key):
                    p_key = slugify_org_key(
                        str(p_names_src.get("en") or p_names_src.get("ro") or p_names_src.get("ru") or ""),
                        fallback="role",
                    )
                p_names = _normalize_names_dict(p_names_src, p_key)
            else:
                continue
            if p_key in seen_pos:
                continue
            seen_pos.add(p_key)
            positions.append({"key": p_key, "names": p_names})

    if not positions:
        return None
    return {
        "key": raw_key,
        "names": names,
        "short_names": short_names,
        "positions": positions,
    }


def parse_extra_departments_json(raw_json: str | None) -> list[dict[str, Any]]:
    if not raw_json or not str(raw_json).strip():
        return []
    try:
        parsed = json.loads(raw_json)
    except Exception:
        return []
    if not isinstance(parsed, list):
        return []
    result: list[dict[str, Any]] = []
    for item in parsed:
        norm = _normalize_department_entry(item)
        if norm is not None:
            result.append(norm)
    return result


def build_org_catalog(
    *,
    env_extra_json: str | None = None,
    db_custom_json: str | None = None,
) -> list[dict[str, Any]]:
    """
    Собирает единый каталог отделов и должностей:
    1) Базовые 6 отделов Crowe
    2) Дополнительные отделы/должности из EXTRA_DEPARTMENTS_JSON (env)
    3) Пользовательские отделы/должности из БД (app_settings.custom_org_catalog), например Stagiari.
    """
    by_key: dict[str, dict[str, Any]] = {}
    order: list[str] = []

    def _merge_entry(entry: dict[str, Any]) -> None:
        key = entry["key"]
        if key not in by_key:
            order.append(key)
            by_key[key] = {
                "key": key,
                "names": dict(entry["names"]),
                "short_names": dict(entry["short_names"]),
                "positions": [
                    {"key": p["key"], "names": dict(p["names"])}
                    for p in entry["positions"]
                ],
            }
            return
        existing = by_key[key]
        existing["names"].update(entry["names"])
        existing["short_names"].update(entry["short_names"])
        existing_pos_keys = {p["key"] for p in existing["positions"]}
        for p in entry["positions"]:
            if p["key"] not in existing_pos_keys:
                existing["positions"].append({"key": p["key"], "names": dict(p["names"])})
                existing_pos_keys.add(p["key"])

    for base_entry in DEFAULT_ORG_DEPARTMENTS:
        norm = _normalize_department_entry(base_entry)
        if norm:
            _merge_entry(norm)

    for extra_src in (env_extra_json, db_custom_json):
        for extra_entry in parse_extra_departments_json(extra_src):
            _merge_entry(extra_entry)

    return [by_key[k] for k in order]


def serialize_org_catalog(
    catalog: list[dict[str, Any]],
    lang: str = DEFAULT_LANGUAGE,
) -> list[dict[str, Any]]:
    lc = normalize_lang(lang)
    out: list[dict[str, Any]] = []
    for dept in catalog:
        out.append(
            {
                "key": dept["key"],
                "label": dept["names"].get(lc) or dept["names"].get("ro") or dept["key"],
                "short_label": dept["short_names"].get(lc)
                or dept["names"].get(lc)
                or dept["key"],
                "names": dict(dept["names"]),
                "short_names": dict(dept["short_names"]),
                "is_custom": dept["key"] not in {d["key"] for d in DEFAULT_ORG_DEPARTMENTS},
                "positions": [
                    {
                        "key": pos["key"],
                        "label": pos["names"].get(lc) or pos["names"].get("ro") or pos["key"],
                        "names": dict(pos["names"]),
                    }
                    for pos in dept["positions"]
                ],
            }
        )
    return out


def validate_dept_position(
    catalog: list[dict[str, Any]],
    department_key: str | None,
    position_key: str | None,
) -> tuple[bool, str, str]:
    """
    Строго проверяет, что department_key существует в каталоге,
    а position_key принадлежит именно этому департаменту.
    Возвращает (is_valid, normalized_dept_key, normalized_pos_key).
    """
    d_key = str(department_key or "").strip().lower()
    p_key = str(position_key or "").strip().lower()
    if not d_key or not p_key:
        return False, "", ""
    for dept in catalog:
        if dept["key"] == d_key:
            for pos in dept["positions"]:
                if pos["key"] == p_key:
                    return True, d_key, p_key
            return False, d_key, ""
    return False, "", ""


def get_department_label(
    catalog: list[dict[str, Any]],
    department_key: str | None,
    lang: str = DEFAULT_LANGUAGE,
    *,
    short: bool = False,
) -> str:
    d_key = str(department_key or "").strip().lower()
    if not d_key:
        return ""
    lc = normalize_lang(lang)
    for dept in catalog:
        if dept["key"] == d_key:
            bucket = dept["short_names"] if short else dept["names"]
            return bucket.get(lc) or dept["names"].get(lc) or dept["names"].get("ro") or d_key
    return d_key


def get_position_label(
    catalog: list[dict[str, Any]],
    department_key: str | None,
    position_key: str | None,
    lang: str = DEFAULT_LANGUAGE,
) -> str:
    d_key = str(department_key or "").strip().lower()
    p_key = str(position_key or "").strip().lower()
    if not p_key:
        return ""
    lc = normalize_lang(lang)
    for dept in catalog:
        if d_key and dept["key"] != d_key:
            continue
        for pos in dept["positions"]:
            if pos["key"] == p_key:
                return pos["names"].get(lc) or pos["names"].get("ro") or p_key
    for dept in catalog:
        for pos in dept["positions"]:
            if pos["key"] == p_key:
                return pos["names"].get(lc) or pos["names"].get("ro") or p_key
    return p_key
