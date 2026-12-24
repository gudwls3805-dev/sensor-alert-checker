"""CSV 온도 기록을 시간순으로 정리한다."""
import csv
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIMIT = 58
TITLE = "우리 공장 온도 관제판"


def read_log(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = [(datetime.strptime(r["시간"], "%H:%M").strftime("%H:%M"),
                 Decimal(r["온도"])) for r in csv.DictReader(source)]
    if not rows or any(not temp.is_finite() for _, temp in rows):
        raise ValueError("유효한 온도 기록을 확인하세요.")
    return sorted(rows, key=lambda row: row[0])


def main():
    rows = read_log(ROOT / "sensor_log.csv")
    peak_time, peak = max(rows, key=lambda row: row[1])
    mean = (sum(t for _, t in rows) / len(rows)).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP)
    count = sum(t > LIMIT for _, t in rows)
    stats = [("기록 수", f"{len(rows)}건"), ("평균 온도", f"{mean}도"),
             ("가장 높은 온도", f"{peak:.1f}도 ({peak_time})"),
             (f"{LIMIT}도 초과", f"{count}회")]
    print(TITLE)
    for label, value in stats:
        print(f"{label}: {value}")
    print("\n시간별 온도")
    for hour, temp in rows:
        bar = "■" * max(0, int(temp - 45))
        print(f"{hour} {temp:.1f}도 {bar}" + (" 경보" if temp > LIMIT else ""))

if __name__ == "__main__":
    main()
