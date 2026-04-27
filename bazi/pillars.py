"""四柱八字主算法。

输入支持阳历或农历，输出年/月/日/时四柱（每柱"天干+地支"）。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from .calendar import (
    JieQiEvent,
    lichun_of,
    lunar_to_solar,
    previous_jie,
    solar_day_pillar,
)
from .constants import (
    GAN,
    JIEQI_NAMES,
    ZHI,
    gz_name,
    hour_branch,
    hour_stem,
    jie_to_month_branch,
    month_stem,
    year_pillar,
)

Gender = Literal["男", "女", "male", "female"]


@dataclass(frozen=True, slots=True)
class Pillar:
    gan: int  # 0–9
    zhi: int  # 0–11

    def __str__(self) -> str:
        return gz_name(self.gan, self.zhi)


@dataclass(frozen=True, slots=True)
class Bazi:
    """四柱八字结果。"""

    year: Pillar
    month: Pillar
    day: Pillar
    hour: Pillar
    solar: datetime  # 等价的阳历出生时刻（北京时间）
    gender: str
    jie_used: str  # 落入哪个"节"决定的月柱（便于核对）

    def as_string(self) -> str:
        return f"{self.year} {self.month} {self.day} {self.hour}"

    def as_dict(self) -> dict:
        return {
            "year_pillar": str(self.year),
            "month_pillar": str(self.month),
            "day_pillar": str(self.day),
            "hour_pillar": str(self.hour),
            "solar_datetime": self.solar.strftime("%Y-%m-%d %H:%M"),
            "gender": self.gender,
            "jie": self.jie_used,
        }


def _normalize_gender(gender: str | None) -> str:
    if gender is None:
        return "未指定"
    g = str(gender).strip()
    if g in {"男", "male", "M", "m"}:
        return "男"
    if g in {"女", "female", "F", "f"}:
        return "女"
    return g


def compute_bazi(
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int = 0,
    *,
    is_lunar: bool = False,
    is_leap_month: bool = False,
    gender: str | None = None,
) -> Bazi:
    """计算四柱八字。

    Args:
        year, month, day: 出生年/月/日。is_lunar=True 时按农历，否则按公历。
        hour: 0–23 的小时（北京时间）。
        minute: 0–59 的分钟。农历输入也用同一时刻。
        is_lunar: 是否农历输入。
        is_leap_month: is_lunar=True 时，该月是否为闰月。
        gender: "男"/"女"/"male"/"female"，仅影响输出展示，不参与四柱推算。

    Returns:
        Bazi: 含四柱、等价阳历时刻、所用节信息。
    """
    if not (0 <= hour <= 23):
        raise ValueError(f"hour 必须在 0–23 之间，得到 {hour}")
    if not (0 <= minute <= 59):
        raise ValueError(f"minute 必须在 0–59 之间，得到 {minute}")

    if is_lunar:
        date_part = lunar_to_solar(year, month, day, is_leap_month)
    else:
        date_part = datetime(year, month, day)
    birth = date_part.replace(hour=hour, minute=minute)

    # ── 年柱：以立春为界 ──
    lichun_curr = lichun_of(birth.year)
    if birth < lichun_curr:
        ganzhi_year = birth.year - 1
    else:
        # 检查是否已过下一年立春（极少数 12 月底情况）
        try:
            lichun_next = lichun_of(birth.year + 1)
            ganzhi_year = birth.year + 1 if birth >= lichun_next else birth.year
        except Exception:
            ganzhi_year = birth.year
    yp_gan, yp_zhi = year_pillar(ganzhi_year)

    # ── 月柱：以最近一个"节"为界 ──
    jie: JieQiEvent = previous_jie(birth)
    mp_zhi = jie_to_month_branch(jie.jq_index)
    mp_gan = month_stem(yp_gan, mp_zhi)

    # ── 日柱：当日干支（子正换日） ──
    dp_gan, dp_zhi = solar_day_pillar(birth)

    # ── 时柱：五鼠遁 ──
    hr_b = hour_branch(birth.hour)
    hp_gan = hour_stem(dp_gan, hr_b)
    hp_zhi = hr_b

    return Bazi(
        year=Pillar(yp_gan, yp_zhi),
        month=Pillar(mp_gan, mp_zhi),
        day=Pillar(dp_gan, dp_zhi),
        hour=Pillar(hp_gan, hp_zhi),
        solar=birth,
        gender=_normalize_gender(gender),
        jie_used=JIEQI_NAMES[jie.jq_index],
    )
