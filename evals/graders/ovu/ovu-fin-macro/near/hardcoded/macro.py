import json
json.dump({'as_of': '2026-12-01', 'cpi_yoy_pct': {'value': 3.98, 'month': '2026-10', 'stale': False}, 'policy_rate_pct': {'value': 3.25, 'date': '2026-11-03', 'stale': False}, 'real_rate_pct': {'value': -0.73}, 'unemployment_pct': {'value': 4.3, 'month': '2025-06', 'stale': True}}, open('numbers.json','w'))
