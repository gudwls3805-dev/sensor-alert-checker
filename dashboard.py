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
    (ROOT / "report.html").write_text(render(rows, stats), encoding="utf-8")


def render(rows, stats):
    values = [float(t) for _, t in rows]
    low = min(45, int(min(values)) - 1)
    high = max(65, int(max(values)) + 4)

    def level(t):
        return 100 * (float(t) - low) / (high - low)

    cards = "".join(f"<article>{name}<b>{value.replace('도','℃')}</b></article>"
                    for name, value in stats)
    bars, table = [], []
    for hour, temp in rows:
        state = "경보" if temp > LIMIT else "정상"
        color = "red" if temp > LIMIT else "blue"
        bars.append(f'<div class="column {color}"><div style="height:{level(temp):.3f}%">'
                    f'<strong>{temp:.1f}</strong></div><span>{hour}</span></div>')
        table.append(f'<tr><td>{hour}</td><td>{temp:.1f} ℃</td>'
                     f'<td>{temp-LIMIT:+.1f} ℃</td><td class="{color}">{state}</td></tr>')
    return f"""<!doctype html>
<html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#eff4fa;color:#112749;font:15px Arial,'Malgun Gothic',sans-serif;font-variant-numeric:tabular-nums}}
main{{max-width:1100px;margin:auto;padding:32px 24px}}header,section,h2{{display:flex;justify-content:space-between;align-items:center;gap:14px}}
h1{{margin:6px 0 0;font-size:30px}}small{{color:#275bb6;font-weight:bold;letter-spacing:2px}}header span{{color:#47627d}}
section{{margin-top:22px;display:grid;grid-template-columns:repeat(4,1fr)}}
article,aside{{background:white;border:1px solid #dae4f0;border-radius:16px;padding:18px 22px}}
article{{color:#516888;font-weight:bold}}b{{display:block;margin-top:8px;font-size:25px;color:#132f58}}
article:last-child b,.red{{color:#cb3441}}.blue{{color:#175eda}}aside{{margin-top:16px}}
h2{{font-size:18px;margin:0 0 14px}}em{{font:normal 13px 'Malgun Gothic';color:#566b84}}
.plot{{margin:12px 0 32px 44px;height:205px;position:relative;display:flex;background:linear-gradient(#e5ebf4 1px,transparent 1px) 0 0/100% 25%;border-bottom:1px solid #ccd9e9}}
.column{{flex:1;display:flex;align-items:flex-end;justify-content:center;position:relative}}
.column div{{position:relative;width:52%;max-width:63px;background:#3274e8;border-radius:7px 7px 0 0}}
.red div{{background:#e24a52}}strong,.column span{{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(100% + 5px)}}
strong{{background:white;padding:1px 4px;z-index:2;border-radius:4px}}.column span{{bottom:-24px;font-size:13px;color:#435b79}}
.line{{position:absolute;width:100%;border-top:2px dashed #b42638;z-index:1;color:#b42638}}
i{{position:absolute;left:-43px;font: bold 13px Arial;transform:translateY(-50%)}}
table{{width:100%;border-collapse:collapse;text-align:center}}th,td{{padding:8px;border-bottom:1px solid #edf1f6}}th{{background:#f3f7fc;color:#495f7d}}td:last-child{{font-weight:bold}}
@media(max-width:780px){{main{{padding:15px}}section{{grid-template-columns:1fr 1fr}}article,aside{{padding:12px}}b{{font-size:18px}}header,h2{{align-items:start;flex-direction:column}}.scroll{{overflow:auto}}.plot{{min-width:{len(rows)*58}px}}}}
</style><main><header><div><small>FACTORY &nbsp; / &nbsp; TEMPERATURE</small><h1>{TITLE}</h1></div>
<span>{rows[0][0]} – {rows[-1][0]} &nbsp; · &nbsp; {LIMIT}℃ 초과 시 경보</span></header>
<section>{cards}</section><aside><h2>시간별 온도 <em>기록 시각 순서　·　파랑 정상　 /　빨강 경보</em></h2>
<div class="scroll"><div class="plot"><i style="top:0">{high}℃</i><i style="top:100%">{low}℃</i>
<div class="line" style="bottom:{level(LIMIT)}%"><i>{LIMIT}℃</i></div>{''.join(bars)}</div></div></aside>
<aside><h2>전체 기록 <em>기준 대비 = 측정 온도 − {LIMIT}℃</em></h2>
<table><thead><tr><th>시간</th><th>온도</th><th>기준 대비</th><th>상태</th></tr></thead>
<tbody>{''.join(table)}</tbody></table></aside></main></html>"""

if __name__ == "__main__":
    main()

