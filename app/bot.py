import logging, re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from .config import BOT_TOKEN, ADMIN_ID, OUT_CHANNEL, SCAN_INTERVAL
from . import db
from . import football, engine
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
log=logging.getLogger('titan')
def admin(uid): return bool(ADMIN_ID and uid==ADMIN_ID)
def menu(uid):
    rows=[[InlineKeyboardButton('📅 مسابقات امروز',callback_data='today'),InlineKeyboardButton('🔴 زنده',callback_data='live')],
          [InlineKeyboardButton('🔎 جستجوی تیم',callback_data='teamhelp'),InlineKeyboardButton('📊 آمار سیگنال',callback_data='stats')]]
    if admin(uid): rows += [[InlineKeyboardButton('⚙️ مدیریت (۱ تا ۱۲)',callback_data='admin')]]
    return InlineKeyboardMarkup(rows)
def admin_menu():
    labels=['وضعیت سرویس','مسابقات زنده','مسابقات امروز','افزودن کانال منبع','فهرست منابع','حذف منبع','سیگنال‌های منابع','سیگنال‌های مستقل','آمار و وین‌ریت ثبت‌شده','آخرین خطاها','راهنمای دسترسی کانال','تنظیمات']
    return InlineKeyboardMarkup([[InlineKeyboardButton(f'{i+1}. {v}',callback_data=f'a{i+1}')] for i,v in enumerate(labels)])
async def start(u,c):
    await u.message.reply_text('⚽ به TITAN خوش آمدی. برای شروع یکی از گزینه‌ها را انتخاب کن.',reply_markup=menu(u.effective_user.id))
async def fixtures(u,items,title):
    if not items: await u.effective_message.reply_text(title+'\nمسابقه‌ای پیدا نشد.'); return
    await u.effective_message.reply_text(title+'\n\n'+'\n\n'.join(football.fmt(x) for x in items[:15]))
async def today_cmd(u,c):
    try: await fixtures(u,await football.today(),'📅 مسابقات امروز')
    except Exception as e: await u.effective_message.reply_text('خطا: '+str(e))
async def live_cmd(u,c):
    try: await fixtures(u,await football.live(),'🔴 مسابقات زنده')
    except Exception as e: await u.effective_message.reply_text('خطا: '+str(e))
async def team_cmd(u,c):
    if not c.args: return await u.message.reply_text('مثال: /team Arsenal')
    try:
        ts=await football.team_search(' '.join(c.args))
        if not ts: return await u.message.reply_text('تیمی پیدا نشد.')
        team=ts[0]['team']; games=await football.recent(team['id'])
        await u.message.reply_text(f"🔎 {team['name']}\n"+'\n\n'.join(football.fmt(x) for x in games))
    except Exception as e: await u.message.reply_text('خطا: '+str(e))
async def admin_cmd(u,c):
    if not admin(u.effective_user.id): return await u.message.reply_text('دسترسی ندارید.')
    await u.message.reply_text('⚙️ پنل مدیریت TITAN',reply_markup=admin_menu())
async def stats_cmd(u,c):
    s=db.stats(); total=(s['won'] or 0)+(s['lost'] or 0); rate=(s['won'] or 0)/total*100 if total else 0
    await u.effective_message.reply_text(f"📈 ثبت‌شده‌ها: {s['total'] or 0}\nبرد: {s['won'] or 0} | باخت: {s['lost'] or 0}\nوین‌ریت تسویه‌شده: {rate:.1f}%\nسیگنال‌های باز در محاسبه نیستند.")
async def source_post(u,c):
    msg=u.channel_post
    if not msg: return
    rows=db.sources()
    if not any(str(x['chat_id'])==str(msg.chat_id) for x in rows): return
    body=msg.text or msg.caption or ''
    parsed=engine.parse_source_signal(body)
    db.save_source_message(msg.chat_id,msg.message_id,body,parsed or '')
    log.info('Source message captured from %s',msg.chat_id)
async def callbacks(u,c):
    q=u.callback_query; await q.answer(); d=q.data
    if d=='today': return await today_cmd(u,c)
    if d=='live': return await live_cmd(u,c)
    if d=='teamhelp': return await q.message.reply_text('برای جستجو: /team نام تیم')
    if d=='stats': return await stats_cmd(u,c)
    if d=='admin':
        if admin(q.from_user.id): return await q.message.reply_text('پنل مدیریت',reply_markup=admin_menu())
        return
    if not d.startswith('a') or not admin(q.from_user.id): return
    n=int(d[1:])
    if n==1: return await q.message.reply_text('ربات فعال است. پایگاه داده SQLite برقرار است.')
    if n==2: return await live_cmd(u,c)
    if n==3: return await today_cmd(u,c)
    if n==4: return await q.message.reply_text('برای افزودن منبع، شناسه عددی کانال را بفرست: /addsource -1001234567890')
    if n==5:
        src=db.sources()
        return await q.message.reply_text('منابع:\n'+'\n'.join(f"{x['chat_id']} — {x['title']}" for x in src) if src else 'هنوز منبعی ثبت نشده.')
    if n==6: return await q.message.reply_text('حذف منبع: /delsource شناسه_کانال')
    if n==7: return await q.message.reply_text('پیام‌های دریافتی کانال‌ها در دیتابیس ثبت می‌شوند. فقط پیام‌های جدید پس از دسترسی ربات.')
    if n==8: return await q.message.reply_text('تحلیل مستقل فعلاً موتور پایش کرنر زنده آزمایشی دارد؛ سیگنال قطعی یا نرخ برد تضمین‌شده ندارد.')
    if n==9: return await stats_cmd(u,c)
    if n==10: return await q.message.reply_text('برای مشاهده خطاها، لاگ سرویس systemd را در VPS بررسی کن.')
    if n==11: return await q.message.reply_text('ربات باید در کانال منبع ادمین باشد و دسترسی مشاهده/دریافت پست کانال داشته باشد. کانال خصوصی نیازمند مجوز عضویت است.')
    if n==12: return await q.message.reply_text('تنظیمات محرمانه فقط در فایل /opt/titan-football-ai/.env روی VPS قرار دارند.')
async def addsource(u,c):
    if not admin(u.effective_user.id): return
    if not c.args: return await u.message.reply_text('فرمت: /addsource -1001234567890')
    cid=c.args[0]
    db.add_source(cid,cid)
    await u.message.reply_text('منبع ثبت شد. ربات را در آن کانال ادمین کن تا پیام‌های جدید قابل دریافت باشند.')
async def delsource(u,c):
    if not admin(u.effective_user.id): return
    if not c.args: return await u.message.reply_text('فرمت: /delsource -1001234567890')
    db.remove_source(c.args[0]); await u.message.reply_text('منبع حذف شد.')
async def scan_job(app):
    try:
        games=await football.live()
        for game in games[:2]:
            fid=game.get('fixture',{}).get('id')
            if not fid: continue
            rows=await football.stats(fid)
            candidate=engine.evaluate_live_corners(game,rows)
            if candidate:
                text=(f"⚽ TITAN | پایش زنده کرنر\n{football.fmt(game)}\n"
                      f"بازار: {candidate['market']}\nارزیابی: {candidate['selection']}\n"
                      f"امتیاز الگوریتمی: {candidate['confidence']:.2f}\n"
                      f"دلیل: {candidate['rationale']}\n⚠️ خروجی آزمایشی؛ احتمال کالیبره‌شده یا توصیه شرط‌بندی نیست.")
                db.add_signal(fid,candidate['market'],candidate['selection'],candidate['confidence'],candidate['rationale'])
                if OUT_CHANNEL:
                    try: await app.bot.send_message(chat_id=OUT_CHANNEL,text=text)
                    except Exception: log.exception('Could not publish signal')
    except Exception: log.exception('Scheduled scan failed')
async def scheduled_scan(context):
    await scan_job(context.application)
async def post_init(app):
    db.init()
    app.job_queue.run_repeating(scheduled_scan,interval=SCAN_INTERVAL*60,first=40)
def main():
    if not BOT_TOKEN: raise SystemExit('TELEGRAM_BOT_TOKEN تنظیم نشده است.')
    db.init()
    app=Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler('start',start)); app.add_handler(CommandHandler('today',today_cmd))
    app.add_handler(CommandHandler('live',live_cmd)); app.add_handler(CommandHandler('team',team_cmd))
    app.add_handler(CommandHandler('admin',admin_cmd)); app.add_handler(CommandHandler('stats',stats_cmd))
    app.add_handler(CommandHandler('addsource',addsource)); app.add_handler(CommandHandler('delsource',delsource))
    app.add_handler(CallbackQueryHandler(callbacks)); app.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST,source_post))
    log.info('TITAN started'); app.run_polling(allowed_updates=Update.ALL_TYPES)
if __name__=='__main__': main()
