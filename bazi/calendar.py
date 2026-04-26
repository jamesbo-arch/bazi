"""sxtwl 的薄包装：节气时刻查询 + 农历↔阳历转换。

所有时间都按北京时间（UTC+8）处理。sxtwl.JD2DD 返回的也是北京时间。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import sxtwl

from .constants import JIE_INDICES


@dataclass(frozen=True, slots=True)
class JieQiEvent:
    """一个节气事件（含名称索引与精确时刻）。"""

    jq_index: int
    moment: datetime


def _jd_to_datetime(jd: float) -> datetime:
    t = sxtwl.JD2DD(jd)
    # sxtwl 的小时/分/秒是浮点。为避免误差，先化为整数秒。
    total_seconds = int(round(float(t.h) * 3600 + float(t.m) * 60 + float(t.s)))
    # 偶尔会有 24:00 的边界，这里归一到下一日。
    days_carry, sec_in_day = divmod(total_seconds, 86400)
    hh, rem = divmod(sec_in_day, 3600)
    mm, ss = divmod(rem, 60)
    base = datetime(int(t.Y), int(t.M), int(t.D), hh, mm, ss)
    if days_carry:
        from datetime import timedelta
        base = base + timedelta(days=days_carry)
    return base


def jieqi_events(year: int) -> list[JieQiEvent]:
    """返回某太阳年附近的所有节气事件（sxtwl 通常给出约 25 个，覆盖跨年）。"""
    raw = sxtwl.getJieQiByYear(year)
    return [JieQiEvent(jq_index=jq.jqIndex, moment=_jd_to_datetime(jq.jd)) for jq in raw]


def jie_events_window(year: int) -> list[JieQiEvent]:
    """合并 [year-1, year, year+1] 三年的"节"事件并按时间排序。

    用于在出生时间前后稳定地查找上一个/下一个"节"。
    """
    seen: set[tuple[int, datetime]] = set()
    merged: list[JieQiEvent] = []
    for y in (year - 1, year, year + 1):
        for ev in jieqi_events(y):
            if ev.jq_index not in JIE_INDICES:
                continue
            key = (ev.jq_index, ev.moment)
            if key in seen:
                continue
            seen.add(key)
            merged.append(ev)
    merged.sort(key=lambda e: e.moment)
    return merged


def previous_jie(birth: datetime) -> JieQiEvent:
    """找出 ≤ birth 的最后一个"节"。"""
    events = jie_events_window(birth.year)
    last = None
    for ev in events:
        if ev.moment <= birth:
            last = ev
        else:
            break
    if last is None:
        # 极小概率：出生时间早于 [year-2, ..] 的所有节，扩大窗口
        for y in range(birth.year - 2, birth.year - 5, -1):
            for ev in jieqi_events(y):
                if ev.jq_index in JIE_INDICES and ev.moment <= birth:
                    if last is None or ev.moment > last.moment:
                        last = ev
        if last is None:
            raise ValueError(f"找不到 {birth} 之前的节气事件")
    return last


def lichun_of(year: int) -> datetime:
    """该公历年立春时刻。"""
    for ev in jieqi_events(year):
        if ev.jq_index == 3:  # 立春
            return ev.moment
    # sxtwl 的 getJieQiByYear(Y) 通常包含次年立春之前所有节气；如果未命中再扫前一年
    for ev in jieqi_events(year - 1):
        if ev.jq_index == 3 and ev.moment.year == year:
            return ev.moment
    raise ValueError(f"未找到 {year} 年立春")


def lunar_to_solar(year: int, month: int, day: int, is_leap: bool = False) -> datetime:
    """农历 → 阳历日期（仅日期，时间需另行附加）。"""
    if is_leap and sxtwl.getRunMonth(year) != month:
        raise ValueError(f"{year} 年农历不存在闰{month}月")
    d = sxtwl.fromLunar(year, month, day, is_leap)
    return datetime(d.getSolarYear(), d.getSolarMonth(), d.getSolarDay())


def solar_day_pillar(birth: datetime) -> tuple[int, int]:
    """返回出生当日的日柱（天干索引, 地支索引）。

    采用"子正换日"——calendar 日期即对应日柱，时刻不影响日柱选取。
    """
    d = sxtwl.fromSolar(birth.year, birth.month, birth.day)
    gz = d.getDayGZ()
    return gz.tg, gz.dz
