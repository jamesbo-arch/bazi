"""命令行入口：python -m bazi --help。"""

import argparse
import json
import sys

from .pillars import compute_bazi


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="bazi",
        description="计算四柱八字（输入支持阳历或农历，时间按北京时间）",
    )
    p.add_argument("year", type=int)
    p.add_argument("month", type=int)
    p.add_argument("day", type=int)
    p.add_argument("hour", type=int, help="0–23")
    p.add_argument("minute", type=int, nargs="?", default=0, help="0–59，默认 0")
    p.add_argument("--lunar", action="store_true", help="按农历解析输入日期")
    p.add_argument("--leap", action="store_true", help="（农历）该月为闰月")
    p.add_argument("--gender", choices=["男", "女", "male", "female"], default=None)
    p.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = p.parse_args(argv)

    bz = compute_bazi(
        args.year, args.month, args.day, args.hour, args.minute,
        is_lunar=args.lunar, is_leap_month=args.leap, gender=args.gender,
    )
    if args.json:
        print(json.dumps(bz.as_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"四柱：{bz.as_string()}")
        print(f"  年柱：{bz.year}")
        print(f"  月柱：{bz.month}（节：{bz.jie_used}）")
        print(f"  日柱：{bz.day}")
        print(f"  时柱：{bz.hour}")
        print(f"  阳历：{bz.solar.strftime('%Y-%m-%d %H:%M')}  性别：{bz.gender}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
