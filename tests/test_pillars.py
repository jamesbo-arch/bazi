"""10 个验证用例。

8 组：1984–2024 之间挑选的常规日期，与 sxtwl（寿星天文历）直接结果对照一致。
2 组边界：
  - 立春前夜：2024-02-04 16:00（立春 16:26:53），年柱仍为癸卯，不是甲辰。
  - 晚子时：1990-06-15 23:30，日柱保留当日辛亥，时柱为戊子（不切到次日壬子日的庚子）。

第 11 组（agriculture-equivalent）演示农历输入与第 2 组阳历输入产出同一八字。
"""

from __future__ import annotations

import pytest

from bazi import compute_bazi


# (label, year, month, day, hour, minute, is_lunar, is_leap, gender, expected_4柱)
CASES = [
    ("1984-09-15 12:30 男 阳历",
     1984, 9, 15, 12, 30, False, False, "男",
     "甲子 癸酉 壬子 丙午"),

    ("1990-06-15 10:00 女 阳历",
     1990, 6, 15, 10, 0, False, False, "女",
     "庚午 壬午 辛亥 癸巳"),

    ("2000-01-15 08:00 男 阳历",
     2000, 1, 15, 8, 0, False, False, "男",
     "己卯 丁丑 壬申 甲辰"),

    ("2005-07-21 14:45 女 阳历",
     2005, 7, 21, 14, 45, False, False, "女",
     "乙酉 癸未 丙午 乙未"),

    ("2010-11-08 09:20 男 阳历",
     2010, 11, 8, 9, 20, False, False, "男",
     "庚寅 丁亥 壬戌 乙巳"),

    ("2015-03-20 17:30 女 阳历",
     2015, 3, 20, 17, 30, False, False, "女",
     "乙未 己卯 乙未 乙酉"),

    ("2020-08-22 22:15 男 阳历",
     2020, 8, 22, 22, 15, False, False, "男",
     "庚子 甲申 丁酉 辛亥"),

    ("2024-06-15 03:50 女 阳历",
     2024, 6, 15, 3, 50, False, False, "女",
     "甲辰 庚午 庚戌 戊寅"),

    # 边界 1：立春前夕（2024-02-04 立春 16:26:53）
    ("2024-02-04 16:00 男 阳历 [立春前]",
     2024, 2, 4, 16, 0, False, False, "男",
     "癸卯 乙丑 戊戌 庚申"),

    # 边界 2：晚子时（采用早晚子时分立 / 子正换日规则）
    ("1990-06-15 23:30 女 阳历 [晚子时]",
     1990, 6, 15, 23, 30, False, False, "女",
     "庚午 壬午 辛亥 戊子"),
]


@pytest.mark.parametrize(
    "label,y,m,d,h,mi,lunar,leap,gender,expected",
    CASES,
    ids=[c[0] for c in CASES],
)
def test_known_charts(label, y, m, d, h, mi, lunar, leap, gender, expected):
    bz = compute_bazi(y, m, d, h, mi, is_lunar=lunar, is_leap_month=leap, gender=gender)
    assert bz.as_string() == expected, f"{label}: 实际={bz.as_string()}"


def test_lunar_input_matches_solar_equivalent():
    """农历 1990-05-23 10:00 = 阳历 1990-06-15 10:00，应得到完全相同的八字。"""
    by_solar = compute_bazi(1990, 6, 15, 10, 0, is_lunar=False, gender="女")
    by_lunar = compute_bazi(1990, 5, 23, 10, 0, is_lunar=True, gender="女")
    assert by_lunar.as_string() == by_solar.as_string() == "庚午 壬午 辛亥 癸巳"


def test_late_zi_vs_early_zi_distinction():
    """晚子时（23:30）与次日早子时（00:30），时支同为子，但日柱不同。"""
    late = compute_bazi(1990, 6, 15, 23, 30, gender="男")     # 当日 = 辛亥
    early_next = compute_bazi(1990, 6, 16, 0, 30, gender="男")  # 次日 = 壬子
    assert str(late.day) == "辛亥"
    assert str(early_next.day) == "壬子"
    # 时支都是子
    assert str(late.hour)[1] == "子"
    assert str(early_next.hour)[1] == "子"
    # 时干不同（五鼠遁：辛日子时戊子；壬日子时庚子）
    assert str(late.hour) == "戊子"
    assert str(early_next.hour) == "庚子"


def test_year_boundary_at_lichun():
    """立春当日，立春时刻前后年柱应翻转。"""
    before = compute_bazi(2024, 2, 4, 16, 0, gender="男")   # 16:00 < 立春 16:26:53
    after = compute_bazi(2024, 2, 4, 17, 0, gender="男")    # 17:00 > 立春
    assert str(before.year) == "癸卯"
    assert str(after.year) == "甲辰"
    # 月柱也应翻转：丑 → 寅
    assert str(before.month) == "乙丑"
    assert str(after.month) == "丙寅"


def test_invalid_hour_rejected():
    with pytest.raises(ValueError):
        compute_bazi(2024, 1, 1, 24, 0)
    with pytest.raises(ValueError):
        compute_bazi(2024, 1, 1, 0, 60)
