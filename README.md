# 🏆 Leyon Sports Limited

**India's premier multi-sport tournament management platform.**

> *PLAY HARD. WE HANDLE THE REST.*

A complete Django 4.2 platform for tournament organizers, players, and academies. Built with custom branded admin dashboard, multi-gateway payments, WhatsApp notifications, live scoring, 4-format exports, and a 4-theme dynamic design system.

---

## 📋 Table of Contents

1. [Quick Start](#-quick-start)
2. [What's Included](#-whats-included)
3. [Default Credentials](#-default-credentials)
4. [Project Structure](#-project-structure)
5. [Configuration & Environment](#%EF%B8%8F-configuration--environment)
6. [Integrations Setup (Manual Steps)](#-integrations-setup-manual-steps)
7. [Deployment Guide](#-deployment-guide)
8. [Manual Tasks Required](#%EF%B8%8F-manual-tasks-required)
9. [Common Issues & Fixes](#-common-issues--fixes)
10. [Phase 2 Features (Roadmap)](#-phase-2-features-roadmap)

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip
- (Optional) PostgreSQL 14+ for production

### Setup (1 command)

```bash
bash setup.sh
```

This script:
- Creates a virtual environment
- Installs all dependencies
- Creates `.env` from template
- Runs migrations
- Collects static files
- Seeds sample data (sample tournaments, players, etc.)

### Start the server

```bash
source venv/bin/activate
python manage.py runserver
```

Visit:
- **Public site**: http://localhost:8000/
- **Admin Dashboard**: http://localhost:8000/dashboard/
- **Django Admin**: http://localhost:8000/admin/

---

## ✅ What's Included

### 🎨 Public Website
- ✅ **4-theme dynamic system** — admin can switch site theme from dashboard (Leyon Original, Leyon Light, Energy Sports, Elite Sports)
- ✅ **Homepage** with video hero (admin uploadable) or static hero
- ✅ **Tournament listings** with filters
- ✅ **Tournament detail pages** with registration flow
- ✅ **Player rankings** by sport
- ✅ **Player profiles** with QR codes
- ✅ **Academies directory**
- ✅ **Leyon Clash** challenge system
- ✅ **Gallery** of tournament photos
- ✅ **About, Contact, FAQ** pages
- ✅ **Live Scoreboard** (`/live/`) — public real-time match view
- ✅ **Mobile-responsive** throughout
- ✅ **PWA support** (manifest.json, service worker)

### 🛠️ Admin Dashboard (`/dashboard/`)
- ✅ **Branded sidebar layout** — Black + Red Leyon design
- ✅ **KPI dashboard home** — 4 KPI cards + 4 Chart.js charts
- ✅ **Analytics page** — 4 charts (revenue, sport, profit, player growth)
- ✅ **Tournament CRUD** — full Create/Read/Update/Delete with detail pages
- ✅ **Tournament approve workflow** — pending → approved → live
- ✅ **Player management** — list, search, detail view
- ✅ **Payment management** — view all, retry WhatsApp
- ✅ **Registration management** — approve, mark paid
- ✅ **Live Score input** — referee panel for live matches
- ✅ **Hero Media management** — upload homepage video + page slideshows
- ✅ **Settings page** — theme, branding, hero text, contact info
- ✅ **Integrations setup** — OTP/Payment/WhatsApp providers
- ✅ **Exports** — 16 download options (4 categories × 4 formats)

### 💬 Notifications & Communication
- ✅ **Post-payment WhatsApp** — triggered on payment success (multi-provider)
- ✅ **Post-payment Email** — with PDF receipt attached
- ✅ **In-app notification bell** — unread count + dropdown
- ✅ **WhatsApp providers**: Meta Cloud API, Twilio, MSG91, Manual (wa.me links)
- ✅ **Editable message templates** — change WhatsApp/email copy without code edits

### 💳 Payments
- ✅ **Multi-gateway** — Razorpay, Cashfree, Stripe (config-driven)
- ✅ **Mock payment** for development (no real money)
- ✅ **PDF receipts** — branded, auto-generated
- ✅ **Idempotent notifications** — won't double-send WhatsApp/email
- ✅ **Manual mark-paid** — admin can mark cash payments as received

### 📊 Exports Engine
| Data | Excel | CSV | PDF | Word |
|------|-------|-----|-----|------|
| Payments | ✅ | ✅ | ✅ | ✅ |
| Players | ✅ | ✅ | ✅ | ✅ |
| Tournaments | ✅ | ✅ | ✅ | ✅ |
| Registrations | ✅ | ✅ | ✅ | ✅ |

All exports are Leyon-branded with logo, header, and footer.

---

## 🔑 Default Credentials

After running `setup.sh`, these accounts are seeded:

| Role | Email | Password | Lands On |
|------|-------|----------|----------|
| Super Admin | `admin@leyonsports.in` | `Admin@1234` | `/dashboard/` |
| Organizer | `organizer@leyonsports.in` | `Organizer@1234` | `/dashboard/` (limited) |
| Player | `arjun.kumar@example.com` | `Player@1234` | `/profile/` |

> ⚠️ **CHANGE THESE PASSWORDS IMMEDIATELY in production!**

---

## 📁 Project Structure

```
leyon/
├── leyon/                       # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── accounts/                # User auth, player/organizer profiles, OTP
│   ├── tournaments/             # Tournament + Registration models
│   ├── payments/                # Payment, transactions
│   ├── matches/                 # Match + LiveScore models, public live views
│   ├── rankings/                # Ranking calculations, formulas
│   ├── notifications/           # Notification model + bell
│   ├── academies/               # Academy partner directory
│   ├── clash/                   # Challenge match system
│   ├── finance/                 # Tournament P&L
│   ├── content/                 # SiteSettings, themes, pages, gallery
│   ├── core/                    # Homepage, about, contact, generic views
│   ├── api/                     # REST API endpoints (DRF)
│   ├── analytics/               # Analytics data layer
│   └── dashboard/               # ✨ NEW: Custom admin dashboard
│       ├── models.py            # HeroVideo, HeroSlide, MessageTemplate, IntegrationConfig
│       ├── views.py             # All dashboard views + Chart.js APIs
│       ├── services.py          # WhatsApp + Email sender service
│       ├── exports/handlers.py  # CSV/Excel/PDF/Word export engine
│       └── decorators.py        # @admin_required, etc.
├── templates/
│   ├── base/                    # Public site base template + navbar
│   ├── public/                  # Public pages
│   ├── accounts/                # Login, register, profile templates
│   ├── tournaments/             # Tournament list/detail
│   ├── dashboard/               # ✨ Admin dashboard templates
│   └── ...
├── static/                      # CSS, JS, images, fonts, logo
├── media/                       # User uploads (player photos, hero videos)
├── scripts/                     # Backup, deploy helpers
├── requirements.txt             # Python dependencies
├── setup.sh                     # One-command setup
├── manage.py                    # Django entry point
├── Dockerfile                   # Container build
├── docker-compose.yml           # Multi-service local dev
└── README.md                    # ← You are here
```

---

## ⚙️ Configuration & Environment

Edit `.env` in the project root:

```bash
# === Core ===
DEBUG=True                          # False in production!
DJANGO_SECRET_KEY=generate-a-50-char-random-string
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.in

# === Database ===
# SQLite (default - dev only)
DATABASE_URL=sqlite:///db.sqlite3
# PostgreSQL (production)
# DATABASE_URL=postgres://user:pass@host:5432/dbname

# === Email ===
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend  # Dev: prints to console
# EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend   # Production
# EMAIL_HOST=smtp.gmail.com
# EMAIL_PORT=587
# EMAIL_USE_TLS=True
# EMAIL_HOST_USER=your-email@gmail.com
# EMAIL_HOST_PASSWORD=app-specific-password
DEFAULT_FROM_EMAIL=Leyon Sports <noreply@leyonsports.in>

# === Site ===
SITE_URL=http://localhost:8000      # Used in WhatsApp/email links
TIMEZONE=Asia/Kolkata

# === Optional: External Services ===
# Most integrations are configured via dashboard UI (NOT .env)
# But Sentry (optional error tracking) is .env-based:
# SENTRY_DSN=https://xxx@sentry.io/yyy
```

To generate a secure SECRET_KEY:
```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

---

## 🔌 Integrations Setup (Manual Steps)

**All integration credentials are stored in the database** and configured via:

**`/dashboard/integrations/`** (after logging in as admin)

You DO NOT need to edit code or `.env` to switch providers.

### 📱 OTP / SMS Setup

#### Option A: MSG91 (Recommended for India)
1. Sign up at https://msg91.com
2. Verify your sender ID (e.g., "LEYON") — usually takes 1-2 days
3. Create an SMS template, submit for DLT registration (Indian regulatory requirement)
4. After approval, go to MSG91 Dashboard → API → copy your **AuthKey**
5. In Leyon Dashboard → Integrations → OTP:
   - Provider: **MSG91**
   - API Key: paste your AuthKey
   - Sender ID: `LEYON` (or yours)
   - Template ID: from your approved template
   - Check ✓ **Activate this provider**

#### Option B: Twilio (Global)
1. Sign up at https://twilio.com — get $15 trial credit
2. Buy an Indian SMS-capable number (~$1/month)
3. Note your **Account SID** and **Auth Token** from Console
4. Install Twilio SDK: `pip install twilio`
5. Configure in dashboard with credentials

#### Option C: Console (Dev only)
- No setup. OTPs print to your server console. Use for development only.

---

### 💳 Payment Gateway Setup

#### Razorpay (Recommended for India)

**Steps to get LIVE keys (after KYC):**
1. Sign up at https://razorpay.com
2. Complete KYC (business verification) — takes 2-3 days
3. Once KYC approved → Settings → API Keys → **Generate Live Key**
4. You get: `rzp_live_xxxxxxxxxxxxx` (Key ID) + Secret (shown only once — copy now!)
5. In Leyon Dashboard → Integrations → Payment:
   - Provider: **Razorpay**
   - API Key: `rzp_live_xxxxxxxxxxxxx`
   - API Secret: your secret
   - Webhook Secret: (next step)
   - Activate ✓

**CRITICAL — Set Up Webhook (for automatic payment confirmation):**
1. In Razorpay Dashboard → Settings → Webhooks → Add Webhook
2. URL: `https://yourdomain.in/payments/webhook/razorpay/`
3. Secret: generate a 20-char random string
4. Events to enable: `payment.captured`, `payment.failed`, `refund.processed`
5. Save the webhook secret in Leyon Dashboard too
6. **Test** by clicking "Send Test Webhook" in Razorpay

**TEST keys (for development):**
- Use `rzp_test_xxxxxxxxxxx` keys (no KYC needed)
- Use test card: `4111 1111 1111 1111`, any future expiry, any CVV

---

### 💬 WhatsApp Business API Setup

WhatsApp setup is the most complex. There are 3 paths:

#### Option A: Meta WhatsApp Business Cloud API (Recommended — Free Tier)

**Step 1: Get a Meta Developer Account**
1. https://developers.facebook.com → Get Started
2. Create a Meta Business Account at https://business.facebook.com
3. Verify your business (requires phone + email)

**Step 2: Create a WhatsApp Business App**
1. https://developers.facebook.com/apps → Create App → Business
2. Add WhatsApp product to your app
3. You get a **Phone Number ID** and **Temporary Access Token** (24hr)

**Step 3: Get Permanent Access Token**
1. Business Settings → System Users → Create
2. Generate Token → Select your app → Permissions: `whatsapp_business_messaging`, `whatsapp_business_management`
3. Token never expires (until you revoke)
4. Copy this token!

**Step 4: Submit Message Templates for Approval**

This is **MANDATORY** — Meta doesn't allow free-form messages, only pre-approved templates.

In Meta Business Manager → WhatsApp → Message Templates → Create:

**Template: Payment Confirmation (Utility)**
- Name: `payment_confirmation`
- Category: Utility
- Language: English (en)
- Header (optional): `🏆 Registration Confirmed`
- Body:
  ```
  Hi {{1}}, your registration for {{2}} is confirmed!
  
  Date: {{3}}
  Venue: {{4}}
  Reg ID: {{5}}
  Amount Paid: ₹{{6}}
  
  View receipt: {{7}}
  ```
- Footer: `— Leyon Sports`
- Buttons: URL → "View Tournament" → `{{8}}`

Approval typically takes **24-48 hours**.

**Step 5: Configure in Leyon Dashboard**
- Provider: **Meta WhatsApp Business Cloud API**
- API Key / Access Token: your permanent token
- Phone Number ID (extra config): the ID from Step 2
- API Version: `v20.0`
- Activate ✓

#### Option B: Twilio WhatsApp (Easier Setup, Higher Cost)
1. Twilio Console → Messaging → Try WhatsApp
2. Use the Sandbox for testing (no approval needed)
3. For production, request WhatsApp Sender via Twilio's process (1-2 weeks)
4. Configure with Account SID + Auth Token

#### Option C: Manual Mode (No API)
Set Provider to **Manual** in dashboard.
- The app generates `wa.me/` links for the admin
- Admin clicks the link → opens WhatsApp Web/App with pre-filled message
- Admin manually clicks Send
- Works without any approval — good for low volume

---

### 📧 Email Setup

#### Gmail SMTP (Easy)
1. Enable 2-Factor Auth on your Gmail account
2. Generate an **App Password**: https://myaccount.google.com/apppasswords
3. In `.env`:
   ```
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=your-email@gmail.com
   EMAIL_HOST_PASSWORD=the-16-char-app-password
   DEFAULT_FROM_EMAIL=Leyon Sports <your-email@gmail.com>
   ```

#### SendGrid (Production scale)
1. Sign up at https://sendgrid.com — free 100 emails/day
2. Verify your sender domain
3. Get API key from Settings → API Keys
4. Set in `.env`:
   ```
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST=smtp.sendgrid.net
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=apikey
   EMAIL_HOST_PASSWORD=your-sendgrid-api-key
   ```

---

## 🌐 Deployment Guide

### Option 1: DigitalOcean Droplet (Recommended — ₹2,000/month)

**Step 1: Create Droplet**
1. https://digitalocean.com → New Droplet
2. Image: Ubuntu 24.04
3. Plan: Basic Premium AMD · 4GB RAM · 80GB SSD ($24/month)
4. Region: Bangalore (BLR1)
5. SSH key authentication

**Step 2: SSH In & Install Dependencies**
```bash
ssh root@your-droplet-ip

# System packages
apt update && apt upgrade -y
apt install -y python3.11 python3.11-venv python3-pip \
    postgresql postgresql-contrib nginx redis-server \
    git certbot python3-certbot-nginx supervisor \
    libjpeg-dev zlib1g-dev libpq-dev

# Non-root user
adduser leyon
usermod -aG sudo leyon
rsync --archive --chown=leyon:leyon ~/.ssh /home/leyon/
```

**Step 3: Setup PostgreSQL**
```bash
sudo -u postgres psql <<EOF
CREATE DATABASE leyon;
CREATE USER leyon WITH PASSWORD 'strong-password-here';
ALTER ROLE leyon SET timezone TO 'Asia/Kolkata';
GRANT ALL PRIVILEGES ON DATABASE leyon TO leyon;
EOF
```

**Step 4: Deploy Code**
```bash
su - leyon
cd /home/leyon

# Upload code (replace with your method)
git clone https://github.com/yourorg/leyon.git
# OR scp -r leyon/ leyon@your-ip:/home/leyon/

cd leyon
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn

# Create production .env
nano .env
```

`.env` for production:
```
DEBUG=False
DJANGO_SECRET_KEY=<generate-50-char-secret>
ALLOWED_HOSTS=leyonsports.in,www.leyonsports.in
DATABASE_URL=postgres://leyon:strong-password-here@localhost:5432/leyon
DEFAULT_FROM_EMAIL=Leyon Sports <noreply@leyonsports.in>
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=<your-sendgrid-key>
SITE_URL=https://leyonsports.in
```

**Step 5: Initial Setup**
```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
python manage.py seed_data  # optional: seed sample data
```

**Step 6: Gunicorn Service**
```bash
sudo nano /etc/systemd/system/leyon.service
```
```ini
[Unit]
Description=Leyon Sports Gunicorn
After=network.target

[Service]
User=leyon
Group=www-data
WorkingDirectory=/home/leyon/leyon
EnvironmentFile=/home/leyon/leyon/.env
ExecStart=/home/leyon/leyon/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/home/leyon/leyon/leyon.sock \
    leyon.wsgi:application
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now leyon
sudo systemctl status leyon  # should be "active (running)"
```

**Step 7: Nginx**
```bash
sudo nano /etc/nginx/sites-available/leyon
```
```nginx
server {
    listen 80;
    server_name leyonsports.in www.leyonsports.in;

    client_max_body_size 50M;

    location /static/ {
        alias /home/leyon/leyon/staticfiles/;
        expires 30d;
    }
    location /media/ {
        alias /home/leyon/leyon/media/;
        expires 7d;
    }
    location / {
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass http://unix:/home/leyon/leyon/leyon.sock;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/leyon /etc/nginx/sites-enabled/
sudo nginx -t  # test config
sudo systemctl reload nginx
```

**Step 8: Free SSL (Let's Encrypt)**
```bash
sudo certbot --nginx -d leyonsports.in -d www.leyonsports.in
# Follow prompts. Certificate auto-renews via cron.
```

**Step 9: DNS Setup (at your domain registrar)**
- A record: `@` → your droplet IP
- A record: `www` → your droplet IP
- TTL: 300 (5 min) for fast updates

Done! Visit https://leyonsports.in

---

### Option 2: Railway.app (Easiest — $5-25/month)

1. Push code to GitHub repo
2. https://railway.app → Login with GitHub
3. New Project → Deploy from GitHub repo
4. Add PostgreSQL service (1 click)
5. Add environment variables in Railway UI:
   - `DEBUG=False`
   - `DJANGO_SECRET_KEY=...`
   - `ALLOWED_HOSTS=*.up.railway.app`
6. Custom domain: Settings → Domains → Add Domain
7. SSL automatic

**Required files in repo:**

`railway.toml`:
```toml
[build]
builder = "NIXPACKS"

[deploy]
startCommand = "python manage.py migrate && python manage.py collectstatic --noinput && gunicorn leyon.wsgi --bind 0.0.0.0:$PORT --workers 3"
```

---

### Option 3: Render.com (Free Tier Available)

`render.yaml`:
```yaml
services:
  - type: web
    name: leyon-web
    runtime: python
    buildCommand: "pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate"
    startCommand: "gunicorn leyon.wsgi:application"
    envVars:
      - key: DEBUG
        value: "False"
      - key: DJANGO_SECRET_KEY
        generateValue: true
      - key: DATABASE_URL
        fromDatabase:
          name: leyon-db
          property: connectionString

databases:
  - name: leyon-db
    plan: starter
```

Push to GitHub, connect Render to repo, deploy.

---

### Option 4: Docker

```bash
# Build
docker compose build

# Run
docker compose up -d

# Migrate (first time)
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

---

## ⚠️ Manual Tasks Required

Things Claude could NOT do automatically — **you must do these yourself**:

### 🔐 Critical (Before going live)

- [ ] **Change all default passwords** (admin@leyonsports.in / Admin@1234, etc.)
- [ ] **Generate new DJANGO_SECRET_KEY** (`python -c "import secrets; print(secrets.token_urlsafe(50))"`)
- [ ] **Set DEBUG=False** in production .env
- [ ] **Set ALLOWED_HOSTS** to your real domain
- [ ] **Switch DATABASE_URL** to PostgreSQL (not SQLite)
- [ ] **Enable HTTPS** (Certbot or Cloudflare)
- [ ] **Configure email backend** (Gmail / SendGrid / SES) — not console
- [ ] **Test payment flow** end-to-end with real Razorpay account

### 🔌 Integration Setup

- [ ] **Razorpay**: Sign up, get LIVE keys (after KYC), configure webhook (see Integrations section)
- [ ] **Meta WhatsApp**: Create Business account, get Phone Number ID + Access Token, submit templates for approval (24-48hr wait)
- [ ] **MSG91**: Sign up, verify sender ID, register DLT template (1-2 days)
- [ ] **Email SMTP**: Configure Gmail App Password or SendGrid API key

### 🎨 Branding

- [ ] **Upload logo** to `static/img/leyon-logo.png` (replace placeholder)
- [ ] **Upload hero video** via `/dashboard/hero/video/` (MP4, recommended ≤10MB)
- [ ] **Upload page slideshow images** via `/dashboard/hero/slide/add/`
- [ ] **Configure site name & tagline** at `/dashboard/settings/`
- [ ] **Choose active theme** from 4 presets

### 📝 Content

- [ ] **Create real tournaments** (delete seed data first)
- [ ] **Write Privacy Policy** page (`/admin/content/page/`)
- [ ] **Write Terms & Conditions** page
- [ ] **Write Refund Policy** page
- [ ] **Add FAQ entries**
- [ ] **Upload gallery photos** (via Django admin: `/admin/content/galleryitem/`)
- [ ] **Add academy partners** (`/admin/academies/academy/`)

### 🌐 Domain & Infrastructure

- [ ] **Buy a domain** (Namecheap, GoDaddy, BigRock, etc.)
- [ ] **Set up DNS** (A records pointing to server IP)
- [ ] **Configure Cloudflare** (optional but recommended for DDoS protection + CDN)
- [ ] **Set up server backups** (cron job + S3, or DigitalOcean snapshots)
- [ ] **Set up monitoring** (UptimeRobot free tier — sends alert if site goes down)
- [ ] **Set up error tracking** (Sentry free tier — captures crashes)

### 📊 Operational

- [ ] **Test live score input** on a real device (referee mobile)
- [ ] **Train admin users** on dashboard
- [ ] **Train organizers** on tournament creation
- [ ] **Run a test tournament** before public launch
- [ ] **Create support email** (support@leyonsports.in)
- [ ] **Set up WhatsApp support number** for player queries

### 🚀 Advanced (Optional — Phase 2)

The following features are **NOT in the current build** but are documented in the master plan PDF. Each requires manual building or external service setup:

- [ ] **Automated countdown notifications** (3/day with day-by-day messages)
- [ ] **Player badges & achievements** (150+ badges, gamification)
- [ ] **Team / squad management** (cricket teams, football clubs)
- [ ] **In-app chat & community forums** (tournament rooms, sport communities, DMs)
- [ ] **ELO skill matchmaking** (Find players your level)
- [ ] **Player stat comparison tool** (head-to-head comparisons)
- [ ] **Calendar sync** (iCal feed for Google/Apple Calendar)
- [ ] **Flexible prize pool** with auto-certificate generation
- [ ] **Background workers** (Django-Q2 for async tasks)
- [ ] **CI/CD pipeline** (GitHub Actions auto-deploy)
- [ ] **Mobile app** (React Native iOS/Android)

---

## 🐞 Common Issues & Fixes

### "CSS not loading / page is unstyled"
- **Run**: `python manage.py collectstatic --noinput`
- **Check**: `DEBUG=True` for development, or Nginx config for production
- **Verify**: `/static/css/leyon.css` returns CSS in browser DevTools

### "Profile crashes after login"
- **Cause**: User has no PlayerProfile (typically admin users)
- **Fix**: This is now handled automatically — admins redirect to `/dashboard/`, not `/profile/`

### "WhatsApp not sending after payment"
- **Check**: `/dashboard/integrations/` → WhatsApp provider is **Active**
- **Check**: API keys correct
- **Check**: Phone Number ID set (for Meta)
- **Check**: Message template approved by Meta (24-48hr)
- **Try**: Manual retry from `/dashboard/payments/` (click WhatsApp icon)
- **Debug**: Check `logs/django.log` for error messages

### "Live scores not updating"
- The public live page auto-refreshes every 10 seconds
- Admin must input scores via `/dashboard/live/<match_id>/`
- Match must have status = "live" (set in admin or score input)

### "Migrations failing"
- Delete `db.sqlite3` and `apps/*/migrations/0001_initial.py` (except `__init__.py`)
- Run: `python manage.py makemigrations`
- Run: `python manage.py migrate`

### "Can't access /dashboard/"
- Login first at `/login/` with admin credentials
- Only users with `is_admin=True` or `is_organizer=True` can access dashboard

### "Razorpay test payments fail"
- Use Razorpay TEST keys (start with `rzp_test_`)
- Use test card: `4111 1111 1111 1111`, any future expiry, any CVV
- Webhook URL must be **HTTPS** even for test mode

### "Email not sending"
- Default config uses console backend (prints to terminal)
- For real email, configure SMTP in `.env` (see Email Setup section)
- Test with: `python manage.py shell` → `from django.core.mail import send_mail; send_mail('Test', 'Hello', 'from@email.com', ['to@email.com'])`

---

## 🚀 Phase 2 Features (Roadmap)

The current build is the **solid MVP**. Phase 2 features are designed but not yet implemented. See **`Leyon_Sports_Master_Plan.pdf`** (delivered separately) for complete specifications of:

1. **Automated countdown notifications** (3x daily, day-by-day messages from 7 days to tournament day)
2. **Flexible prize pool** (cash/trophy/certificate/medal/voucher with admin upload)
3. **Auto-generated certificates** (6+ templates, downloadable PDFs with verification URLs)
4. **Player badges** (150+ achievements, tier system)
5. **Team management** (cricket teams, football clubs with rankings)
6. **In-app chat** (tournament rooms, sport communities, DMs)
7. **ELO matchmaking** (skill-based player matching)
8. **Player comparison** (head-to-head stats with prediction polls)
9. **Calendar sync** (iCal feed for Google/Apple Calendar)
10. **Mobile app** (React Native)

---

## 📞 Support & Docs

- **Master Plan PDF**: 57-page architectural document with all specs
- **Issue?**: Check the "Common Issues & Fixes" section above
- **Need help?**: support@leyonsports.in

---

## 📄 License

© 2025 Leyon Sports Limited. All rights reserved.
Proprietary software — internal use only.

---

**🏆 PLAY HARD. WE HANDLE THE REST.**
