#!/bin/bash
# Leyon Sports Limited - One-Command Setup
set -e
echo "🏆 LEYON SPORTS — SETUP STARTING"
echo "================================="

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.10+"; exit 1
fi
echo "✓ Python: $(python3 --version)"

# Virtualenv
if [ ! -d "venv" ]; then
    echo "→ Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate
echo "✓ Virtualenv activated"

# Dependencies
echo "→ Installing dependencies (may take a minute)..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo "✓ Dependencies installed"

# .env
if [ ! -f ".env" ]; then
    echo "→ Creating .env from template..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
    else
        cat > .env << 'ENV'
DEBUG=True
DJANGO_SECRET_KEY=dev-secret-change-in-production-$(date +%s)
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
DEFAULT_FROM_EMAIL=noreply@leyonsports.in
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
ENV
    fi
    echo "✓ .env created (edit for production)"
fi

# Migrations
echo "→ Creating migrations for all apps..."
python manage.py makemigrations accounts tournaments payments matches rankings notifications academies clash finance content api dashboard 2>&1 | grep -v "No changes" || true
echo "→ Applying migrations..."
python manage.py migrate

# Collect static
echo "→ Collecting static files..."
python manage.py collectstatic --noinput 2>&1 | tail -1

# Seed data
echo "→ Seeding sample data..."
python manage.py seed_data 2>&1 | tail -5 || echo "  (Seed command not found - skipping)"

# Superuser hint
echo ""
echo "================================="
echo "✅ SETUP COMPLETE!"
echo "================================="
echo ""
echo "🚀 START THE SERVER:"
echo "   source venv/bin/activate"
echo "   python manage.py runserver"
echo ""
echo "🔑 DEFAULT LOGIN:"
echo "   Super Admin: admin@leyonsports.in / Admin@1234"
echo "   Organizer:   organizer@leyonsports.in / Organizer@1234"
echo "   Player:      arjun.kumar@example.com / Player@1234"
echo ""
echo "🌐 URLS:"
echo "   Public site:    http://localhost:8000/"
echo "   Admin dashboard: http://localhost:8000/dashboard/"
echo "   Django admin:    http://localhost:8000/admin/"
echo ""
echo "📖 Read README.md for full setup, configuration, and deployment guide."
echo "================================="
