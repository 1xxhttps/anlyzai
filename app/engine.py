from . import db
from .config import MIN_CONFIDENCE
# Conservative candidate detector: heuristic only, not a trained or calibrated model.
def parse_source_signal(text):
    import re
    patterns=[r'(?i)(over|under)\s*([0-9]+(?:\.5)?)',r'(?i)(بالای|زیر)\s*([0-9]+(?:\.5)?)']
    for p in patterns:
        m=re.search(p,text)
        if m: return f"{m.group(1)} {m.group(2)}"
    return None
def evaluate_live_corners(fixture, stat_rows):
    # Uses observed corner count and elapsed match time; deliberately requires a conservative threshold.
    total=0; elapsed=0
    try:
        elapsed=int(fixture.get('fixture',{}).get('status',{}).get('elapsed') or 0)
        for team in stat_rows:
            for s in team.get('statistics',[]):
                if s.get('type')=='Corner Kicks' and s.get('value') is not None:
                    total += int(str(s['value']).replace('%',''))
    except (ValueError,TypeError): return None
    if elapsed < 25 or elapsed > 82 or total < 5: return None
    pace=total/max(elapsed,1)*90
    # Shrink extreme pace toward a conservative league-neutral prior; heuristic confidence is not a probability.
    score=max(0.0,min(1.0,0.50 + (pace-9.0)*0.035))
    if score < MIN_CONFIDENCE: return None
    return {'market':'Corners', 'selection':'Over 8.5 total corners (watchlist)', 'confidence':round(score,2),
            'rationale':f'{elapsed} دقیقه، {total} کرنر ثبت‌شده؛ برآورد صرفاً الگوریتم ساده سرعت بازی است.'}
