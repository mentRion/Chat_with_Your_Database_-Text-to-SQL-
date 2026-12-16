# ──────────────────────────────────────────────────────────────
# App config
# ──────────────────────────────────────────────────────────────
PAGE_TITLE = "DataPulse · Ask your data"
PAGE_ICON = "🗄️"

# Colors that stay legible on both light and dark themes. Neutrals are derived
# from the active theme's text color, so Streamlit's Light/Dark/System setting
# keeps working.
ACCENT = "#4C7DF0"
OK = "#2E9E73"
BLOCK = "#E5484D"
WARN = "#D9822B"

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
