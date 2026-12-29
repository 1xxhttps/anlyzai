#!/usr/bin/env bash
set -Eeuo pipefail
REPO_URL="${TITAN_REPO_URL:-https://github.com/1xxhttps/anlyzai.git}"
APP_DIR="/opt/titan-football-ai"
SERVICE="titan-football-ai"

if [[ $EUID -ne 0 ]]; then
  echo "اجرا: sudo bash install.sh"
  exit 1
fi

echo "=== TITAN FOOTBALL AI | نصب‌کننده تعاملی ==="
apt-get update -y
DEBIAN_FRONTEND=noninteractive apt-get install -y git curl python3 python3-venv python3-pip

if [[ -d "$APP_DIR/.git" ]]; then
  git -C "$APP_DIR" pull --ff-only
else
  rm -rf "$APP_DIR"
  git clone "$REPO_URL" "$APP_DIR"
fi
cd "$APP_DIR"

echo
echo "اطلاعات را یکی‌یکی وارد کن. ورودی کلیدها هنگام تایپ مخفی است."
read -rsp "توکن ربات تلگرام (BotFather): " BOT_TOKEN; echo
read -rp "شناسه عددی ادمین تلگرام: " ADMIN_ID
read -rp "شناسه کانال خروجی (اختیاری، مثال -100...): " OUT_CHANNEL
read -rsp "کلید API-Football: " FOOTBALL_KEY; echo
read -rsp "کلید Gemini (اختیاری، Enter برای رد شدن): " GEMINI_KEY; echo
read -rp "منطقه زمانی [Asia/Tehran]: " TZ
TZ="${TZ:-Asia/Tehran}"

if [[ -z "$BOT_TOKEN" || -z "$ADMIN_ID" || -z "$FOOTBALL_KEY" ]]; then
  echo "توکن، شناسه ادمین و کلید فوتبال اجباری‌اند."; exit 1
fi
if ! [[ "$ADMIN_ID" =~ ^[0-9]+$ ]]; then echo "شناسه ادمین باید عددی باشد."; exit 1; fi

install -d -m 0750 "$APP_DIR/data"
umask 077
cat > "$APP_DIR/.env" <<EOF
TELEGRAM_BOT_TOKEN=$BOT_TOKEN
ADMIN_TELEGRAM_ID=$ADMIN_ID
TELEGRAM_CHANNEL_ID=$OUT_CHANNEL
FOOTBALL_API_KEY=$FOOTBALL_KEY
GEMINI_API_KEY=$GEMINI_KEY
TIMEZONE=$TZ
SCAN_INTERVAL_MINUTES=60
DAILY_API_BUDGET=85
MIN_SIGNAL_CONFIDENCE=0.65
EOF
unset BOT_TOKEN ADMIN_ID OUT_CHANNEL FOOTBALL_KEY GEMINI_KEY

python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/pip" install --upgrade pip
"$APP_DIR/.venv/bin/pip" install -r "$APP_DIR/requirements.txt"

if ! id titanbot >/dev/null 2>&1; then
  useradd --system --home "$APP_DIR" --shell /usr/sbin/nologin titanbot
fi
chown -R titanbot:titanbot "$APP_DIR"
chmod 600 "$APP_DIR/.env"

cat > "/etc/systemd/system/${SERVICE}.service" <<EOF
[Unit]
Description=TITAN Football AI Telegram Bot
After=network-online.target
Wants=network-online.target
[Service]
Type=simple
User=titanbot
Group=titanbot
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/.venv/bin/python -m app.bot
Restart=always
RestartSec=8
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
ReadWritePaths=$APP_DIR/data
[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now "$SERVICE"
echo
echo "نصب تمام شد."
echo "وضعیت: systemctl status $SERVICE"
echo "لاگ: journalctl -u $SERVICE -f"
echo "برای افزودن کانال‌های منبع، داخل تلگرام /admin را بزن."
