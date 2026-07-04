# config.py

# ============================================================
# ⚙️ إعدادات التحليل الأساسية
# ============================================================

# الحد الأدنى المطلوب من الأيام اليومية لتحليل السهم
MIN_DAILY_BARS = 60

# الحد الأفضل لتحليل الاتجاه طويل المدى
PREFERRED_DAILY_BARS = 200

# إعدادات weekly aggregation
WEEKLY_RULE = "W-FRI"

# الأعمدة الأساسية المطلوبة للأسهم
REQUIRED_STOCK_COLUMNS = ["Date", "Open", "High", "Low", "Close", "Volume"]

# الأعمدة الأساسية المطلوبة لتاسي
REQUIRED_TASI_COLUMNS = ["Date", "Open", "High", "Low", "Close", "Volume"]

# قيم افتراضية
DEFAULT_SECTOR = "Unknown"

# إعدادات التنظيف
DROP_DUPLICATE_DATES = True
SORT_BY_DATE = True
REMOVE_INVALID_OHLC = True

# إعدادات مستقبلية
ENABLE_STRICT_VALIDATION = False
