"""干支常量与五虎遁/五鼠遁口诀的纯函数实现。"""

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"

# 24 节气名称，索引与 sxtwl 的 jqIndex 对齐
JIEQI_NAMES = (
    "冬至", "小寒", "大寒", "立春", "雨水", "惊蛰",
    "春分", "清明", "谷雨", "立夏", "小满", "芒种",
    "夏至", "小暑", "大暑", "立秋", "处暑", "白露",
    "秋分", "寒露", "霜降", "立冬", "小雪", "大雪",
)

# 12 个"节"（月柱分界），按 sxtwl jqIndex
JIE_INDICES = (3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 1)


def gz_name(gan_idx: int, zhi_idx: int) -> str:
    return GAN[gan_idx % 10] + ZHI[zhi_idx % 12]


def jie_to_month_branch(jq_index: int) -> int:
    """节气 jqIndex → 月支索引（子=0, 丑=1, …, 寅=2 …）。

    立春(3)→寅(2)，惊蛰(5)→卯(3)…大雪(23)→子(0)，小寒(1)→丑(1)。
    """
    return ((jq_index + 1) // 2) % 12


def year_pillar(year: int) -> tuple[int, int]:
    """干支年 → (天干索引, 地支索引)。公元 4 年为甲子年。"""
    n = (year - 4) % 60
    return n % 10, n % 12


def month_stem(year_gan_idx: int, month_zhi_idx: int) -> int:
    """五虎遁：年干 + 月支 → 月干索引。

    甲己之年丙作首：寅月干 = (2 * 年干 + 2) % 10。
    """
    yin_stem = (2 * year_gan_idx + 2) % 10
    months_after_yin = (month_zhi_idx - 2 + 12) % 12
    return (yin_stem + months_after_yin) % 10


def hour_branch(hour: int) -> int:
    """0–23 时 → 时支索引。子时 = 23:00–01:00 = 0。"""
    return ((hour + 1) % 24) // 2


def hour_stem(day_gan_idx: int, hr_branch: int) -> int:
    """五鼠遁：日干 + 时支 → 时干索引。

    甲己还加甲：子时干 = (2 * 日干) % 10。
    """
    zi_stem = (2 * day_gan_idx) % 10
    return (zi_stem + hr_branch) % 10
