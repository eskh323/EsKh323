import json
import sys
sys.path.insert(0, "/storage/emulated/0/MyStock/EsStk")
import os
import time
import requests
import pandas as pd
from datetime import datetime
from path_utils import STOCKS_FILE, TASI_FILE, DATA_DIR

# ============================================================
# 📊 قائمة الأسهم
# ============================================================
STOCK_MAPPING = {
    '1213.SR': 'نسيج',         '1212.SR': 'أسترا الصناعية',
    '1214.SR': 'شاكر',         '1302.SR': 'بوان',
    '1303.SR': 'الصناعات الكهربائية', '2040.SR': 'الخزف السعودي',
    '2110.SR': 'الكابلات السعودية',   '2160.SR': 'أميانتيت',
    '2320.SR': 'البابطين',     '2370.SR': 'مسك',
    '4110.SR': 'باتك',         '4140.SR': 'صادرات',
    '4142.SR': 'كابلات الرياض','4143.SR': 'تالكو',
    '4144.SR': 'رؤوم',         '4145.SR': 'العبيكان للزجاج',
    '1831.SR': 'مهارة',        '1832.SR': 'صدر',
    '1833.SR': 'الموارد',      '1834.SR': 'سماسكو',
    '1835.SR': 'تمكين',        '4031.SR': 'الخدمات الأرضية',
    '4040.SR': 'سابتكو',       '4260.SR': 'بدجت السعودية',
    '4261.SR': 'ذيب',          '4262.SR': 'لومي',
    '4264.SR': 'ناس',          '2130.SR': 'صدق',
    '2340.SR': 'ارتيكس',       '4011.SR': 'لازوردي',
    '4012.SR': 'الأصيل',       '4180.SR': 'مجموعة فتيحي',
    '1810.SR': 'سيرا',         '1820.SR': 'بات',
    '1830.SR': 'لجام للرياضة', '4170.SR': 'شمس',
    '4290.SR': 'الخليج للتدريب','4291.SR': 'الوطنية للتعليم',
    '4292.SR': 'عطاء',         '6002.SR': 'هرفي للأغذية',
    '6012.SR': 'ريدان',        '6013.SR': 'التطويرية الغذائية',
    '6014.SR': 'الآمار',       '6016.SR': 'برغرايززر',
    '4071.SR': 'العربية',      '4008.SR': 'ساكو',
    '4050.SR': 'ساسكو',        '2222.SR': 'أرامكو السعودية',
    '2030.SR': 'المصافي',      '2381.SR': 'الحفر العربية',
    '4030.SR': 'البحري',       '4200.SR': 'الدريس',
    '1210.SR': 'بي سي آي',    '1301.SR': 'أسلاك',
    '1321.SR': 'أنابيب الشرق', '1322.SR': 'أماك',
    '2001.SR': 'كيمانول',      '2020.SR': 'سابك للمغذيات',
    '2090.SR': 'جبسكو',        '2150.SR': 'زجاج',
    '2170.SR': 'اللجين',       '2180.SR': 'فيبكو',
    '2200.SR': 'أنابيب',       '2210.SR': 'نماء للكيماويات',
    '2220.SR': 'معدنية',       '2223.SR': 'لوبريف',
    '2240.SR': 'الزامل للصناعة','2250.SR': 'المجموعة السعودية',
    '2290.SR': 'ينساب',        '2310.SR': 'سبكيم العالمية',
    '2330.SR': 'المتقدمة',     '2350.SR': 'كيان السعودية',
    '2360.SR': 'الفخارية',     '3002.SR': 'أسمنت نجران',
    '3003.SR': 'أسمنت المدينة','3004.SR': 'أسمنت الشمالية',
    '3005.SR': 'أسمنت أم القرى','3007.SR': 'الواحة',
    '3010.SR': 'أسمنت العربية','3020.SR': 'أسمنت اليمامة',
    '3030.SR': 'أسمنت السعودية','3040.SR': 'أسمنت القصيم',
    '3080.SR': 'أسمنت الشرقية','3090.SR': 'أسمنت تبوك',
    '4051.SR': 'باعظيم',       '4190.SR': 'جرير',
    '4191.SR': 'أبو معطي',     '4192.SR': 'السيف غاليري',
    '4193.SR': 'نايس ون',      '4001.SR': 'أسواق العثيم',
    '4061.SR': 'أنعام القابضة','4160.SR': 'ثمار',
    '4161.SR': 'بن داود',       '4162.SR': 'المنجم',
    '4163.SR': 'الدواء',        '4164.SR': 'النهدي',
    '2100.SR': 'وفرة',         '2270.SR': 'سدافكو',
    '2280.SR': 'المراعي',      '2281.SR': 'تنمية',
    '2282.SR': 'نقي',          '2285.SR': 'المطاحن العربية',
    '2286.SR': 'المطاحن الرابعة','2287.SR': 'إنتاج',
    '4080.SR': 'سناد القابضة', '6001.SR': 'حلواني إخوان',
    '6010.SR': 'نادك',         '6020.SR': 'جاكو',
    '6040.SR': 'تبوك الزراعية','6070.SR': 'الجوف الزراعية',
    '6090.SR': 'جازادكو',      '4165.SR': 'الماجد',
    '2230.SR': 'الكيميائية',   '4004.SR': 'دلة الصحية',
    '4013.SR': 'سليمان الحبيب','4014.SR': 'دار المعدات',
    '4016.SR': 'أفالون فارما', '1182.SR': 'أملاك',
    '1183.SR': 'سهل',          '2120.SR': 'متطورة',
    '4081.SR': 'النايفات',     '4082.SR': 'مرنة',
    '4083.SR': 'تسهيل',        '4130.SR': 'درب السعودية',
    '7202.SR': 'سلوشنز',       '7203.SR': 'علم',
    '7204.SR': 'توبي',         '7211.SR': 'عزم',
    '7010.SR': 'الاتصالات',    '7020.SR': 'اتحاد اتصالات'
}

CONFIG_FILE  = os.path.join(DATA_DIR, "config.json")
SAHMAK_URL   = "https://app.sahmk.sa/api/v1/quote/TASI/"


# ============================================================
# 🔑 مفتاح Sahmak
# ============================================================
def load_sahmak_key():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("sahmak_api_key", "").strip()
    except FileNotFoundError:
        return ""


# ============================================================
# 🌐 جلب بيانات تاسي من Sahmak
# ============================================================
def update_tasi():
    print("\n📈 جلب بيانات تاسي من Sahmak API...")

    api_key = load_sahmak_key()
    if not api_key:
        print("  ⚠️  مفتاح Sahmak غير موجود - تخطي تاسي")
        return False

    try:
        r = requests.get(
            SAHMAK_URL,
            headers={"X-API-Key": api_key},
            timeout=15
        )
        if r.status_code != 200:
            print(f"  ❌ HTTP {r.status_code}")
            return False

        d     = r.json()
        today = datetime.now().strftime("%Y-%m-%d")

        new_record = {
            "Date":          today,
            "Close":         round(float(d.get("price",  0)), 2),
            "High":          round(float(d.get("high",   0)), 2),
            "Low":           round(float(d.get("low",    0)), 2),
            "Open":          round(float(d.get("open",   0)), 2),
            "Volume":        int(d.get("volume", 0)),
            "Change":        d.get("change", 0),
            "Change_Pct":    d.get("change_percent", 0),
            "Inflow_Value":  d.get("liquidity", {}).get("inflow_value",  0),
            "Outflow_Value": d.get("liquidity", {}).get("outflow_value", 0),
            "Net_Value":     d.get("liquidity", {}).get("net_value",     0),
            "Updated_At":    d.get("updated_at", "")
        }

        try:
            with open(TASI_FILE, "r", encoding="utf-8") as f:
                tasi_json = json.load(f)
            records = tasi_json.get("data", [])
        except FileNotFoundError:
            print("  ⚠️  ملف tasi_data.json غير موجود - شغّل convert_tasi.py أولاً")
            return False

        existing_dates = {rec["Date"] for rec in records}
        if today in existing_dates:
            for i, rec in enumerate(records):
                if rec["Date"] == today:
                    records[i] = {**rec, **new_record}
                    break
            action = "تحديث"
        else:
            records.append(new_record)
            records.sort(key=lambda x: x["Date"])
            action = "إضافة"

        tasi_json.update({
            "data":          records,
            "total_records": len(records),
            "date_to":       records[-1]["Date"],
            "last_updated":  datetime.now().strftime("%Y-%m-%d %H:%M")
        })

        with open(TASI_FILE, "w", encoding="utf-8") as f:
            json.dump(tasi_json, f, ensure_ascii=False, indent=2)

        print(f"  ✅ {action} {today} | إغلاق: {new_record['Close']} | تغيير: {new_record['Change_Pct']}%")
        return True

    except Exception as e:
        print(f"  ❌ خطأ: {e}")
        return False


# ============================================================
# 📥 جلب سهم من Yahoo Finance
# ============================================================
def get_headers():
    return {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }


def fetch_stock(symbol, range_period="5y"):
    try:
        url = (
            f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            f"?interval=1d&range={range_period}"
        )
        r = requests.get(url, headers=get_headers(), timeout=15)
        r.raise_for_status()

        data = r.json()
        result = data["chart"]["result"][0]
        quote = result["indicators"]["quote"][0]
        timestamps = result.get("timestamp", [])

        df = pd.DataFrame({
            "Date":   pd.to_datetime(timestamps, unit="s").strftime("%Y-%m-%d"),
            "Open":   quote.get("open", []),
            "Close":  quote.get("close", []),
            "High":   quote.get("high", []),
            "Low":    quote.get("low", []),
            "Volume": quote.get("volume", [])
        })

        if df.empty:
            return None

        for col in ["Open", "Close", "High", "Low"]:
            df[col] = pd.to_numeric(df[col], errors="coerce").round(2)

        df["Volume"] = pd.to_numeric(df["Volume"], errors="coerce").fillna(0).astype(int)

        df = df.dropna(subset=["Date", "Open", "Close", "High", "Low"])
        df = df.drop_duplicates(subset=["Date"], keep="last")
        df = df.sort_values("Date").reset_index(drop=True)

        return df

    except Exception as e:
        print(f"  ❌ خطأ {symbol}: {e}")
        return None


# ============================================================
# 🔄 دمج بيانات الأسهم
# ============================================================
def merge_data(existing_records, new_df):
    """
    دمج حسب التاريخ:
    - إذا التاريخ جديد -> إضافة
    - إذا التاريخ موجود -> تحديث السجل بنفس التاريخ
    """
    existing_map = {r["Date"]: r for r in existing_records}
    added = 0
    updated = 0

    for record in new_df.to_dict(orient="records"):
        date = record["Date"]
        if date in existing_map:
            old_record = existing_map[date]
            merged_record = {**old_record, **record}
            if old_record != merged_record:
                updated += 1
            existing_map[date] = merged_record
        else:
            existing_map[date] = record
            added += 1

    merged_records = list(existing_map.values())
    merged_records.sort(key=lambda x: x["Date"])
    return merged_records, added, updated


# ============================================================
# 🚀 التشغيل الرئيسي
# ============================================================
def main():
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    print(f"\n🚀 بدء التحديث - {now}")
    print("=" * 50)

    # ── 1. تحديث تاسي أولاً ──
    update_tasi()
    print()

    # ── 2. تحديث الأسهم ──
    first_run = not os.path.exists(STOCKS_FILE)

    if first_run:
        print("📦 أول تشغيل → جلب بيانات 5 سنوات")
        range_period = "5y"
        all_data = {}
    else:
        print("🔄 تحديث يومي → تحديث آخر الأيام وإضافة الجديد")
        range_period = "5d"
        with open(STOCKS_FILE, "r", encoding="utf-8") as f:
            all_data = json.load(f)

    total = len(STOCK_MAPPING)
    success = 0
    failed = []

    for i, (symbol, name) in enumerate(STOCK_MAPPING.items(), 1):
        print(f"[{i:3}/{total}] {symbol} - {name}", end=" ... ")

        new_df = fetch_stock(symbol, range_period)

        if new_df is None or new_df.empty:
            print("تخطي ⚠️")
            failed.append(symbol)
            time.sleep(0.5)
            continue

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

        if first_run:
            all_data[symbol] = {
                "name": name,
                "last_updated": now_str,
                "data": new_df.to_dict(orient="records")
            }
            print(f"✅ {len(new_df)} يوم")
        else:
            if symbol not in all_data:
                all_data[symbol] = {
                    "name": name,
                    "last_updated": now_str,
                    "data": new_df.to_dict(orient="records")
                }
                print(f"✅ جديد ({len(new_df)} يوم)")
            else:
                merged, added, updated = merge_data(all_data[symbol]["data"], new_df)
                all_data[symbol]["data"] = merged
                all_data[symbol]["last_updated"] = now_str
                all_data[symbol]["name"] = name
                print(f"✅ +{added} إضافة / {updated} تحديث (إجمالي: {len(merged)})")

        success += 1
        time.sleep(0.7)

    os.makedirs(os.path.dirname(STOCKS_FILE), exist_ok=True)
    with open(STOCKS_FILE, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 50)
    print(f"✅ تم الحفظ: {STOCKS_FILE}")
    print(f"📊 ناجح: {success} | فشل: {len(failed)}")
    if failed:
        print(f"⚠️  فشلت: {', '.join(failed)}")
    print(f"🕐 انتهى: {datetime.now().strftime('%Y-%m-%d %H:%M')}")


if __name__ == "__main__":
    main()

