import os

# ============================================================
# 📁 المسارات المركزية للمشروع
# /storage/emulated/0/MyStock/EsStk/
# ============================================================

# المجلد الجذر للمشروع
BASE_DIR = "/storage/emulated/0/MyStock/EsStk"

# مجلد البيانات الرئيسي
DATA_DIR = os.path.join(BASE_DIR, "data")

# مجلدات البيانات الفرعية
RAW_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
CACHE_DIR = os.path.join(DATA_DIR, "cache")
OUTPUT_DIR = os.path.join(DATA_DIR, "output")
REPORTS_DIR = os.path.join(OUTPUT_DIR, "reports")

# ملفات البيانات الأساسية
STOCKS_FILE = os.path.join(RAW_DIR, "stocks_raw.json")
TASI_FILE = os.path.join(RAW_DIR, "tasi_data.json")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")

# ملفات مستقبلية مفيدة للتحليل
RANKED_RESULTS_JSON = os.path.join(OUTPUT_DIR, "ranked_results.json")
RANKED_RESULTS_CSV = os.path.join(OUTPUT_DIR, "ranked_results.csv")
MARKET_SUMMARY_JSON = os.path.join(OUTPUT_DIR, "market_summary.json")
HTML_REPORT_FILE = os.path.join(REPORTS_DIR, "tasi_report.html")


# ============================================================
# 🛠️ إنشاء المجلدات الأساسية إذا لم تكن موجودة
# ============================================================
def ensure_directories():
    directories = [
        BASE_DIR,
        DATA_DIR,
        RAW_DIR,
        PROCESSED_DIR,
        CACHE_DIR,
        OUTPUT_DIR,
        REPORTS_DIR,
    ]

    for directory in directories:
        os.makedirs(directory, exist_ok=True)


# ============================================================
# 📄 التحقق من وجود الملفات الأساسية
# ============================================================
def path_exists(path):
    return os.path.exists(path)


def get_project_paths():
    return {
        "BASE_DIR": BASE_DIR,
        "DATA_DIR": DATA_DIR,
        "RAW_DIR": RAW_DIR,
        "PROCESSED_DIR": PROCESSED_DIR,
        "CACHE_DIR": CACHE_DIR,
        "OUTPUT_DIR": OUTPUT_DIR,
        "REPORTS_DIR": REPORTS_DIR,
        "STOCKS_FILE": STOCKS_FILE,
        "TASI_FILE": TASI_FILE,
        "CONFIG_FILE": CONFIG_FILE,
        "RANKED_RESULTS_JSON": RANKED_RESULTS_JSON,
        "RANKED_RESULTS_CSV": RANKED_RESULTS_CSV,
        "MARKET_SUMMARY_JSON": MARKET_SUMMARY_JSON,
        "HTML_REPORT_FILE": HTML_REPORT_FILE,
    }


# ============================================================
# ▶️ تشغيل مباشر للفحص والطباعة
# ============================================================
if __name__ == "__main__":
    ensure_directories()

    print("📁 مسارات المشروع:")
    for key, value in get_project_paths().items():
        print(f"   {key}: {value}")

    print("\n📌 حالة الملفات الأساسية:")
    print(f"   STOCKS_FILE موجود؟ {'نعم' if path_exists(STOCKS_FILE) else 'لا'}")
    print(f"   TASI_FILE   موجود؟ {'نعم' if path_exists(TASI_FILE) else 'لا'}")
    print(f"   CONFIG_FILE موجود؟ {'نعم' if path_exists(CONFIG_FILE) else 'لا'}")
