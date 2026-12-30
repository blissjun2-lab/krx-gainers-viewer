#!/usr/bin/env python3
"""data/gainers.json -> app/src/main/assets/{gainers.json,gainers.js} 동기화.

usage: python3 tools/sync_assets.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "gainers.json")
ASSETS = os.path.join(ROOT, "app", "src", "main", "assets")
OUT_JSON = os.path.join(ASSETS, "gainers.json")
OUT_JS = os.path.join(ASSETS, "gainers.js")


def fail(msg: str) -> int:
    print(f"data/gainers.json: {msg}", file=sys.stderr)
    return 1


def _is_ymd(s) -> bool:
    if not isinstance(s, str) or len(s) != 10:
        return False
    if s[4] != "-" or s[7] != "-":
        return False
    y, m, d = s[0:4], s[5:7], s[8:10]
    if not (y.isdigit() and m.isdigit() and d.isdigit()):
        return False
    return 1 <= int(m) <= 12 and 1 <= int(d) <= 31


ALERT_STATUSES = {
    "normal", "caution", "warning_notice", "warning",
    "risk_notice", "risk", "halt_notice", "halted", "unknown",
}


def _is_number(v) -> bool:
    return not isinstance(v, bool) and isinstance(v, (int, float))


def _validate_cutline(c, where: str):
    """경고/정지 커트라인 객체(또는 null) 검증."""
    if c is None:
        return None
    if not isinstance(c, dict):
        return f"{where}가 객체 또는 null이 아닙니다."
    if not _is_number(c.get("price")) or c.get("price") <= 0:
        return f"{where}.price가 0보다 큰 숫자가 아닙니다."
    if not _is_number(c.get("pctFromClose")):
        return f"{where}.pctFromClose가 숫자가 아닙니다."
    if not isinstance(c.get("rule"), str) or not c.get("rule").strip():
        return f"{where}.rule이 비어 있습니다."
    if not isinstance(c.get("reachableTomorrow"), bool):
        return f"{where}.reachableTomorrow가 true/false가 아닙니다."
    note = c.get("note")
    if note is not None and not isinstance(note, str):
        return f"{where}.note가 문자열이 아닙니다."
    return None


def _validate_alert(alert, where: str):
    """선택 필드 alert(시장경보·커트라인) 검증. 없으면 None."""
    if alert is None:
        return None
    if not isinstance(alert, dict):
        return f"{where}가 객체가 아닙니다."
    if alert.get("status") not in ALERT_STATUSES:
        return f"{where}.status가 허용값이 아닙니다."
    label = alert.get("label")
    if not isinstance(label, str) or not label.strip():
        return f"{where}.label이 비어 있습니다."
    for key in ("detail", "asOf", "targetDate", "source"):
        v = alert.get(key)
        if v is not None and not isinstance(v, str):
            return f"{where}.{key}가 문자열이 아닙니다."
    for key in ("asOf", "targetDate"):
        v = alert.get(key)
        if v is not None and v != "" and not _is_ymd(v):
            return f"{where}.{key}가 YYYY-MM-DD가 아닙니다."
    if "top100Excluded" in alert and not isinstance(alert.get("top100Excluded"), bool):
        return f"{where}.top100Excluded가 true/false가 아닙니다."
    rank = alert.get("top100Rank")
    if rank is not None and (isinstance(rank, bool) or not isinstance(rank, int)):
        return f"{where}.top100Rank가 정수가 아닙니다."
    # --- optional: alert.asOfClose (v1.5.1 — 기준 거래일 확정 종가) ---
    asc = alert.get("asOfClose")
    if asc is not None and (isinstance(asc, bool) or not isinstance(asc, (int, float)) or asc <= 0):
        return f"{where}.asOfClose가 0보다 큰 숫자가 아닙니다."
    for key in ("warningCutline", "haltCutline"):
        if key in alert:
            err = _validate_cutline(alert.get(key), f"{where}.{key}")
            if err:
                return err
    return None


def main() -> int:
    with open(SRC, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data.get("meta"), dict):
        return fail("meta 객체가 없습니다.")

    days = data.get("days")
    if not isinstance(days, list) or not days:
        return fail("days 배열이 비어 있습니다.")

    item_catalyst_states = {"alive", "long_term", "none", "done", "canceled"}
    total_items = 0
    alert_counts = {}

    def _count_alert(alert):
        if isinstance(alert, dict):
            st = alert.get("status")
            alert_counts[st] = alert_counts.get(st, 0) + 1
    for i, day in enumerate(days):
        if not isinstance(day, dict):
            return fail(f"days[{i}]가 객체가 아닙니다.")
        if not day.get("date"):
            return fail(f"days[{i}].date가 없습니다.")
        items = day.get("items")
        if not isinstance(items, list):
            return fail(f"days[{i}].items 배열이 없습니다.")
        for j, item in enumerate(items):
            for key in ("name", "code"):
                if not item.get(key):
                    return fail(f"{day['date']} items[{j}].{key}가 없습니다.")
            for key in ("changePct", "close", "valueEok"):
                if not isinstance(item.get(key), (int, float)):
                    return fail(f"{day['date']} items[{j}].{key}가 숫자가 아닙니다.")
            # --- optional: theme / themes (테마별 묶어보기) ---
            th = item.get("theme")
            if th is not None and not isinstance(th, str):
                return fail(f"{day['date']} items[{j}].theme이 문자열이 아닙니다.")
            ths = item.get("themes")
            if ths is not None:
                if not isinstance(ths, list) or any(not isinstance(t, str) for t in ths):
                    return fail(f"{day['date']} items[{j}].themes가 문자열 배열이 아닙니다.")
            # --- optional: item.catalyst (급등주·추적관찰 카드용 요약 배지) ---
            ic = item.get("catalyst")
            if ic is not None:
                if not isinstance(ic, dict):
                    return fail(f"{day['date']} items[{j}].catalyst가 객체가 아닙니다.")
                if ic.get("status") not in item_catalyst_states:
                    return fail(f"{day['date']} items[{j}].catalyst.status가 허용값이 아닙니다.")
                for key in ("dateText", "title", "nextDate"):
                    v = ic.get(key)
                    if v is not None and not isinstance(v, str):
                        return fail(f"{day['date']} items[{j}].catalyst.{key}가 문자열이 아닙니다.")
                nd = ic.get("nextDate")
                if nd is not None and not _is_ymd(nd):
                    return fail(f"{day['date']} items[{j}].catalyst.nextDate가 YYYY-MM-DD가 아닙니다.")
            # --- optional: item.alert (시장경보 상태 · 다음 거래일 경고/정지 커트라인) ---
            err = _validate_alert(item.get("alert"), f"{day['date']} items[{j}].alert")
            if err:
                return fail(err)
            _count_alert(item.get("alert"))
        total_items += len(items)

    # --- optional: condC in meta (조건 C: 상한가 & 300억↑) ---
    meta = data["meta"]
    if "condC" in meta:
        cond_c = meta["condC"]
        if not isinstance(cond_c, dict):
            return fail("meta.condC가 객체가 아닙니다.")
        v = cond_c.get("minValueEok")
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return fail("meta.condC.minValueEok가 숫자가 아닙니다.")

    # --- optional: tracking (±5% 추적관찰). 없거나 비어 있어도 정상 ---
    tracking_count = 0
    tracking = data.get("tracking")
    if tracking is not None:
        if not isinstance(tracking, dict):
            return fail("tracking이 객체가 아닙니다.")
        band = tracking.get("bandPct", 5)
        max_days = tracking.get("maxTradingDays", 5)
        if isinstance(band, bool) or not isinstance(band, (int, float)) or band <= 0:
            return fail("tracking.bandPct가 0보다 큰 숫자가 아닙니다.")
        if isinstance(max_days, bool) or not isinstance(max_days, int) or max_days < 1:
            return fail("tracking.maxTradingDays가 1 이상의 정수가 아닙니다.")
        t_items = tracking.get("items", [])
        if not isinstance(t_items, list):
            return fail("tracking.items 배열이 없습니다.")
        for k, ti in enumerate(t_items):
            if not isinstance(ti, dict):
                return fail(f"tracking.items[{k}]가 객체가 아닙니다.")
            if not ti.get("code"):
                return fail(f"tracking.items[{k}].code가 없습니다.")
            if not ti.get("baseDate"):
                return fail(f"tracking.items[{k}].baseDate가 없습니다.")
            bc = ti.get("baseClose")
            if bc is not None and (isinstance(bc, bool) or not isinstance(bc, (int, float))):
                return fail(f"tracking.items[{k}].baseClose가 숫자가 아닙니다.")
            off = ti.get("dayOffset", 1)
            if isinstance(off, bool) or not isinstance(off, int) or off < 1 or off > max_days:
                return fail(f"tracking.items[{k}].dayOffset이 1~{max_days} 사이의 정수가 아닙니다.")
            for key in ("currentClose", "diffPct"):
                v = ti.get(key)
                if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))):
                    return fail(f"tracking.items[{k}].{key}가 숫자 또는 null이 아닙니다.")
            ib = ti.get("inBand")
            if ib is not None and not isinstance(ib, bool):
                return fail(f"tracking.items[{k}].inBand가 true/false/null이 아닙니다.")
            # --- optional: tracking.items[].alert ---
            err = _validate_alert(ti.get("alert"), f"tracking.items[{k}].alert")
            if err:
                return fail(err)
            _count_alert(ti.get("alert"))
        tracking_count = len(t_items)

    # --- optional: catalysts (일정 탭: 테마·공시·기업 일정) ---
    catalyst_total = 0
    catalyst_states = {"alive": 0, "long_term": 0, "done": 0, "canceled": 0}
    catalysts = data.get("catalysts")
    if catalysts is not None:
        if not isinstance(catalysts, list):
            return fail("catalysts가 배열이 아닙니다.")
        allowed = {"alive", "long_term", "done", "canceled"}
        for k, c in enumerate(catalysts):
            if not isinstance(c, dict):
                return fail(f"catalysts[{k}]가 객체가 아닙니다.")
            for key in ("code", "name", "label", "dateText", "title"):
                if not isinstance(c.get(key), str) or not c.get(key).strip():
                    return fail(f"catalysts[{k}].{key}가 비어 있습니다.")
            if c.get("status") not in allowed:
                return fail(f"catalysts[{k}].status가 allowed 값이 아닙니다.")
            bd = c.get("baseDate")
            if bd is not None and not _is_ymd(bd):
                return fail(f"catalysts[{k}].baseDate가 YYYY-MM-DD가 아닙니다.")
            bc = c.get("baseClose")
            if bc is not None and (isinstance(bc, bool) or not isinstance(bc, (int, float))):
                return fail(f"catalysts[{k}].baseClose가 숫자가 아닙니다.")
            # --- optional: catalysts[].currentDate / currentClose / diffPct (v1.5.1 최근 종가) ---
            cd = c.get("currentDate")
            if cd is not None and not _is_ymd(cd):
                return fail(f"catalysts[{k}].currentDate가 YYYY-MM-DD가 아닙니다.")
            cc = c.get("currentClose")
            if cc is not None and (isinstance(cc, bool) or not isinstance(cc, (int, float))):
                return fail(f"catalysts[{k}].currentClose가 숫자 또는 null이 아닙니다.")
            dp = c.get("diffPct")
            if dp is not None and (isinstance(dp, bool) or not isinstance(dp, (int, float))):
                return fail(f"catalysts[{k}].diffPct가 숫자 또는 null이 아닙니다.")
            nd = c.get("nextDate")
            if nd is not None and not _is_ymd(nd):
                return fail(f"catalysts[{k}].nextDate가 YYYY-MM-DD 또는 null이 아닙니다.")
            for key in ("detail", "riskNote", "source"):
                v = c.get(key)
                if v is not None and not isinstance(v, str):
                    return fail(f"catalysts[{k}].{key}가 문자열이 아닙니다.")
            mss = c.get("milestones")
            if mss is not None:
                if not isinstance(mss, list):
                    return fail(f"catalysts[{k}].milestones가 배열이 아닙니다.")
                for m, msv in enumerate(mss):
                    if not isinstance(msv, dict):
                        return fail(f"catalysts[{k}].milestones[{m}]가 객체가 아닙니다.")
                    if not isinstance(msv.get("label"), str) or not msv.get("label").strip():
                        return fail(f"catalysts[{k}].milestones[{m}].label이 비어 있습니다.")
                    md = msv.get("date")
                    if md is not None and not _is_ymd(md):
                        return fail(f"catalysts[{k}].milestones[{m}].date가 YYYY-MM-DD 또는 null이 아닙니다.")
            # --- optional: catalysts[].alert ---
            err = _validate_alert(c.get("alert"), f"catalysts[{k}].alert")
            if err:
                return fail(err)
            _count_alert(c.get("alert"))
            catalyst_states[c["status"]] += 1
        catalyst_total = len(catalysts)

    os.makedirs(ASSETS, exist_ok=True)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    with open(OUT_JS, "w", encoding="utf-8") as f:
        f.write("// AUTO-GENERATED by tools/sync_assets.py from data/gainers.json — do not edit.\n")
        f.write("window.__BUNDLED_GAINERS__ = ")
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    latest = max(str(d["date"]) for d in days)
    print(
        f"synced: {len(days)} days, {total_items} items, "
        f"tracking={tracking_count}, latest={latest}, dataTime={meta.get('dataTime')}"
    )
    print(
        f"catalysts: {catalyst_total} "
        f"(alive={catalyst_states['alive']}, long_term={catalyst_states['long_term']}, "
        f"done={catalyst_states['done']}, canceled={catalyst_states['canceled']})"
    )
    if alert_counts:
        parts = ", ".join(f"{k}={v}" for k, v in sorted(alert_counts.items()))
        print(f"alerts: {sum(alert_counts.values())} ({parts})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
