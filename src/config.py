# ──────────────────────────────────────────────────────────────
# App config
# ──────────────────────────────────────────────────────────────
PAGE_TITLE = "DataPulse · Ask your data"
PAGE_ICON = "🗄️"

# Neon minimalist dark theme tokens.
BG_PRIMARY = "#050505"
BG_SECONDARY = "#111111"
BG_TERTIARY = "#1B1B1B"
BG_HOVER = "#252525"
BORDER = "#303030"
TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#A0A0A0"
ACCENT = "#00D49A"
ACCENT_HOVER = "#00B985"
OK = "#00D49A"
BLOCK = "#FF5C6C"
WARN = "#F5A623"

ANALYTICS_QUESTIONS = [
    "Which top 5 countries generated the highest total invoice revenue?",
    "Who are the top 5 best-selling artists by total revenue?",
    "How much total sales revenue did each Sales Support Agent generate?",
    "Which music genres have the most tracks in the catalog?",
]

GUARDRAIL_QUESTIONS = [
    "How much did we spend on Spotify ads last quarter?",
    "DELETE FROM Invoice WHERE BillingCountry = 'USA';",
]

SCHEMA = [
    ("Customer", "Buyers, countries, support reps"),
    ("Employee", "Staff, titles, reporting lines"),
    ("Invoice", "Order headers, dates, totals"),
    ("InvoiceLine", "Track sales, prices, quantities"),
    ("Track", "Songs, duration, composer, price"),
    ("Album", "Album titles and artist links"),
    ("Artist", "Recording artists and bands"),
    ("Genre", "Music categories"),
]
