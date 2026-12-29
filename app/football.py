import httpx
from .config import FOOTBALL_API_KEY, TIMEZONE
BASE='https://v3.football.api-sports.io'
class APIError(Exception): pass
async def get(endpoint, params=None):
    if not FOOTBALL_API_KEY: raise APIError("کلید API-Football تنظیم نشده است.")
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            r=await client.get(f'{BASE}/{endpoint}',headers={'x-apisports-key':FOOTBALL_API_KEY},params=params or {})
            r.raise_for_status(); data=r.json()
    except Exception as e: raise APIError(f"خطای ارتباط API: {e}") from e
    if data.get('errors'): raise APIError(str(data['errors']))
    return data.get('response',[])
async def today():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    day=datetime.now(ZoneInfo(TIMEZONE)).date().isoformat()
    return await get('fixtures',{'date':day,'timezone':TIMEZONE})
async def live(): return await get('fixtures',{'live':'all','timezone':TIMEZONE})
async def stats(fixture): return await get('fixtures/statistics',{'fixture':fixture})
async def match(fixture): return await get('fixtures',{'id':fixture,'timezone':TIMEZONE})
async def team_search(q): return await get('teams',{'search':q})
async def recent(team_id): return await get('fixtures',{'team':team_id,'last':5,'timezone':TIMEZONE})
def fmt(x):
    f=x.get('fixture',{}); t=x.get('teams',{}); l=x.get('league',{}); g=x.get('goals',{})
    return f"⚽ {t.get('home',{}).get('name','?')} {g.get('home','-')} - {g.get('away','-')} {t.get('away',{}).get('name','?')}\n🏆 {l.get('name','—')} | {f.get('status',{}).get('short','—')} | ID: {f.get('id','—')}"
