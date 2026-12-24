from pathlib import Path
from subprocess import check_output
import sys, tempfile, shutil

root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    p = Path(temp)
    shutil.copy(root/'dashboard.py', p)
    data = (root/'sensor_log.csv').read_text(encoding='utf-8-sig').strip()
    cases = [(data, 8, 3), ('시간,온도\n13:00,58.1\n12:00,58.0', 2, 1),
             (data+'\n18:00,61.5', 9, 4)]
    for csv_data, n, alarms in cases:
        (p/'sensor_log.csv').write_text(csv_data, encoding='utf-8-sig')
        out = check_output([sys.executable, '-X', 'utf8', p/'dashboard.py']).decode()
        html = (p/'report.html').read_text(encoding='utf8')
        assert html.count('class="column red"') == alarms == out.count('경보')
        assert html.count('<tr>') == n + 1 and f'기록 수: {n}건' in out
        if n == 8:
            assert '55.5도' in out and '14:00 60.0도 '+'■'*15+' 경보' in out
            assert out.index('16:00') < out.index('17:00')
        if n == 2:
            assert '12:00 58.0도 '+'■'*13 in out.splitlines()
        if n == 9:
            assert '61.5도 (18:00)' in out and '18:00' in html
        print(f'PASS  기록 {n}건 / 경보 {alarms}회')
