"""Compare complete-render and sort-order hashes across the measured core pair. MIT."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else 'artifacts')
checks = 0
for profile, field in (('', 'html_sha256'), ('-sorted', 'html_sha256'), ('-filter', 'order_sha256')):
    for count in (10, 100, 1000, 5000):
        before = json.loads((root / f'baseline{profile}-{count}.json').read_text(encoding='utf-8-sig'))
        after = json.loads((root / f'candidate{profile}-{count}.json').read_text(encoding='utf-8-sig'))
        assert before[field] == after[field], (profile, count, 'visible output/order changed')
        assert before['pages'] == after['pages'] == count
        checks += 1
print(f'PASS {checks} baseline/candidate rendering and ordering hashes match')
