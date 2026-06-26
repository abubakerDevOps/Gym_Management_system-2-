

# ---------- Window ----------
APP_TITLE = "FitZone Gym Management System"
APP_MIN_WIDTH = 1100
APP_MIN_HEIGHT = 650

# ---------- Color Palette (modern dark sidebar + light content) ----------
COLOR_SIDEBAR = "#1f2937"        # dark slate
COLOR_SIDEBAR_ACTIVE = "#374151"  # lighter slate for hover/active nav item
COLOR_ACCENT = "#f97316"          # orange accent (energetic, gym-like)
COLOR_ACCENT_DARK = "#ea580c"
COLOR_BG = "#f3f4f6"              # light gray content background
COLOR_CARD = "#ffffff"
COLOR_TEXT_DARK = "#111827"
COLOR_TEXT_MUTED = "#6b7280"
COLOR_SUCCESS = "#16a34a"
COLOR_DANGER = "#dc2626"
COLOR_WARNING = "#d97706"
COLOR_WHITE = "#ffffff"

# ---------- Fonts ----------
FONT_FAMILY = "Segoe UI"          # falls back gracefully on non-Windows systems
FONT_TITLE = (FONT_FAMILY, 20, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 12)
FONT_HEADING = (FONT_FAMILY, 14, "bold")
FONT_NORMAL = (FONT_FAMILY, 10)
FONT_NORMAL_BOLD = (FONT_FAMILY, 10, "bold")
FONT_BUTTON = (FONT_FAMILY, 10, "bold")
FONT_SIDEBAR = (FONT_FAMILY, 11)
FONT_STAT_NUMBER = (FONT_FAMILY, 22, "bold")

# ---------- Database ----------
DB_NAME = "gym.db"

# ---------- Membership Plans (name -> (price, duration_in_days)) ----------
MEMBERSHIP_PLANS = {
    "Monthly": (3000, 30),
    "Quarterly": (8000, 90),
    "Half-Yearly": (15000, 180),
    "Yearly": (28000, 365),
}

PAYMENT_METHODS = ["Cash", "Card", "Bank Transfer", "Easypaisa/JazzCash"]

# Default admin account created automatically on first run
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"
