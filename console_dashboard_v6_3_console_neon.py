from __future__ import annotations
from pathlib import Path
import json
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.rule import Rule
from rich.columns import Columns
from rich.align import Align
from rich import box

# =========================
# Console / Theme
# =========================
console = Console()

NEON = {
    "bg": "#07111a",
    "cyan": "#53d8fb",
    "blue": "#4da3ff",
    "green": "#3ddc97",
    "red": "#ff5d73",
    "yellow": "#f7c65f",
    "purple": "#a970ff",
    "orange": "#ff9f43",
    "white": "#eaf7ff",
    "muted": "#8aa4b8",
    "border": "#163247",
}

# =========================
# إعدادات
# =========================
DEFAULT_CANDIDATES = [
    "outputs/ranked_stocks.csv",
    "./outputs/ranked_stocks.csv",
    "/storage/emulated/0/outputs/ranked_stocks.csv",
    "/storage/emulated/0/Documents/outputs/ranked_stocks.csv",
    "/storage/emulated/0/Download/ranked_stocks.csv",
    "/storage/emulated/0/ranked_stocks.csv",
]

CONFIG_CANDIDATES = [
    "config.json",
    "./config.json",
    "data/config.json",
    "./data/config.json",
    "outputs/config.json",
    "/storage/emulated/0/config.json",
    "/storage/emulated/0/Documents/config.json",
    "/storage/emulated/0/Download/config.json",
]

COLUMN_MAP = {
    "name": "Name",
    "symbol": "Symbol",
    "price": "Close",
    "change_pct": "Return_1D_Pct",
    "final_score": "Final_Score",
    "trend_score": "Trend_Score",
    "momentum_score": "Momentum_Score",
    "relative_score": "Relative_Score",
    "structure_score": "Structure_Score",
    "risk_score": "Risk_Score",
    "setup_label": "Setup_Label",
    "structure_state": "Structure_State",
    "rsi": "RSI_14",
    "roc": "ROC_20",
    "atr_pct": "ATR_14_Pct",
    "volume": "Volume",
    "breakout": "Breakout_Above_20D",
    "pullback_pct": "Pullback_From_20D_High_Pct",
    "range_contraction": "Range_Contraction_Ratio_5_20",
}

DEFAULT_CONFIG = {
    "provider": "groq",
    "groq_api_key": "",
    "groq_model": "llama-3.1-8b-instant",

    "data_path": "",
    "export_dir": "outputs",

    "enable_ai": True,
    "ai_scope": "top_n",
    "ai_top_n": 5,
    "ai_on_search": False,
    "ai_cache_enabled": True,
    "ai_cache_file": "outputs/ai_cache.json",
    "ai_cache_ttl_days": 2,

    "top_table_n": 5,
    "category_top_n": 2,
    "search_result_n": 3,

    "console_width": 88,
    "final_candidates_top_n": 8,
    "common_rank_top_n": 8,
    "watchlist": []
}

GLOBAL_STATE = {
    "ai_cache": {}
}


# =========================
# Styling Helpers
# =========================
def style_value(text, color="white", bold=False):
    s = f"{NEON.get(color, color)}"
    if bold:
        s += " bold"
    return Text(str(text), style=s)


def pct_style(x):
    if pd.isna(x):
        return Text("-", style=NEON["muted"])
    color = "green" if x > 0 else "red" if x < 0 else "yellow"
    sign = "+" if x > 0 else ""
    return Text(f"{sign}{x:.2f}%", style=f"{NEON[color]} bold")


def score_style(x):
    if pd.isna(x):
        return Text("-", style=NEON["muted"])
    color = "green" if x >= 75 else "yellow" if x >= 60 else "red"
    return Text(f"{x:.0f}", style=f"{NEON[color]} bold")


def profile_chip(profile: str) -> Text:
    p = str(profile).strip()
    if p == "محافظ":
        return Text("🟢 محافظ", style=f"{NEON['green']} bold")
    if p == "متوسط":
        return Text("🟡 متوسط", style=f"{NEON['yellow']} bold")
    return Text("🔴 هجومي", style=f"{NEON['red']} bold")


def status_chip(status: str) -> Text:
    s = str(status).strip()
    if "اختراق+زخم" in s:
        return Text(s, style=f"{NEON['green']} bold")
    if "اختراق" in s or "زخم" in s or "صاعد" in s:
        return Text(s, style=f"{NEON['cyan']} bold")
    if "سحب" in s or "انكماش" in s:
        return Text(s, style=f"{NEON['yellow']} bold")
    if "ضعيف" in s:
        return Text(s, style=f"{NEON['red']} bold")
    return Text(s, style=f"{NEON['muted']}")


def display_symbol(symbol: str) -> str:
    if pd.isna(symbol):
        return ""
    return str(symbol).replace(".SR", "").strip()


def display_stock_name(name: str, symbol: str) -> str:
    if pd.isna(name) and pd.isna(symbol):
        return "-"
    return f"{name} ({display_symbol(symbol)})"


def format_price(x) -> str:
    if pd.isna(x):
        return "-"
    return f"{x:,.2f}"


def normalize_text(x: str) -> str:
    if x is None:
        return ""
    return str(x).strip().lower().replace(".sr", "")


def safe_col(df: pd.DataFrame, key: str):
    col = COLUMN_MAP.get(key)
    if col in df.columns:
        return df[col]
    return pd.Series([np.nan] * len(df), index=df.index)


# =========================
# Rich UI
# =========================
def neon_header():
    title = Text("⚡ V6.3 Console Neon Dashboard", style=f"{NEON['cyan']} bold")
    sub = Text("Saudi Market Scanner • Dark Neon Console UI", style=NEON["muted"])
    panel = Panel(
        Align.center(Group(title, sub)),
        border_style=NEON["blue"],
        box=box.ROUNDED,
        title="[bold #a970ff]MARKET[/bold #a970ff]",
        subtitle="[bold #3ddc97]READY[/bold #3ddc97]",
        padding=(1, 2)
    )
    console.print(panel)


def print_rule(title: str, color="cyan"):
    console.print(Rule(Text(title, style=f"{NEON[color]} bold")))


def card(title: str, value: str, subtitle: str = "", color="cyan"):
    body = Group(
        Text(str(value), style=f"{NEON['white']} bold"),
        Text(str(subtitle), style=NEON["muted"])
    )
    return Panel(
        Align.center(body),
        title=f"[bold {NEON[color]}]{title}[/bold {NEON[color]}]",
        border_style=NEON[color],
        box=box.ROUNDED,
        padding=(1, 2)
    )


def diagnostics_panel(config: dict, client):
    table = Table(box=box.SIMPLE_HEAVY, expand=True, show_header=False)
    table.add_column("k", style=NEON["muted"], width=22)
    table.add_column("v", style=NEON["white"])

    rows = [
        ("provider", config.get("provider")),
        ("groq_model", config.get("groq_model")),
        ("data_path", config.get("data_path")),
        ("export_dir", config.get("export_dir")),
        ("enable_ai", config.get("enable_ai")),
        ("ai_scope", config.get("ai_scope")),
        ("ai_top_n", config.get("ai_top_n")),
        ("ai_cache_enabled", config.get("ai_cache_enabled")),
        ("console_width", config.get("console_width")),
        ("watchlist_count", len(config.get("watchlist", []))),
        ("AI state", "Groq مفعّل" if client is not None else "fallback محلي"),
    ]
    for k, v in rows:
        table.add_row(str(k), str(v))

    console.print(Panel(table, title="[bold #53d8fb]تشخيص البداية[/bold #53d8fb]",
                        border_style=NEON["border"], box=box.ROUNDED))


# =========================
# إعدادات وملفات
# =========================
def resolve_config_path():
    for candidate in CONFIG_CANDIDATES:
        if Path(candidate).exists():
            console.print(f"[bold {NEON['green']}]تم العثور على config.json هنا:[/bold {NEON['green']}] {candidate}")
            return candidate
    console.print(f"[bold {NEON['yellow']}]لم يتم العثور على config.json - سيتم استخدام الإعدادات الافتراضية[/bold {NEON['yellow']}]")
    return None


def load_config() -> dict:
    config_path = resolve_config_path()
    merged = DEFAULT_CONFIG.copy()

    if not config_path:
        return merged

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                merged.update(data)
    except Exception as e:
        console.print(f"[bold {NEON['red']}]تعذر قراءة config.json:[/bold {NEON['red']}] {e}")

    return merged


def resolve_data_path(config: dict):
    preferred = str(config.get("data_path", "")).strip()
    if preferred and Path(preferred).exists():
        return preferred

    print_rule("البحث عن ملف البيانات", "purple")

    found = []
    for candidate in ([preferred] if preferred else []) + DEFAULT_CANDIDATES:
        if candidate and Path(candidate).exists() and candidate not in found:
            found.append(candidate)

    if found:
        console.print(f"[bold {NEON['green']}]تم العثور على الملفات التالية:[/bold {NEON['green']}]")
        for i, p in enumerate(found, 1):
            console.print(f"{i}) {p}")

        choice = input("اختر رقم الملف أو Enter للأول: ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(found):
                return found[idx]
        return found[0]

    console.print(f"[bold {NEON['red']}]لم يتم العثور على الملف تلقائيًا.[/bold {NEON['red']}]")
    custom = input("ألصق المسار الكامل ثم Enter: ").strip()
    return custom


def load_ranked_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path).copy()


# =========================
# فحص الأعمدة
# =========================
def validate_columns(df: pd.DataFrame):
    required = [
        "Name", "Symbol", "Close", "Return_1D_Pct", "Final_Score",
        "Trend_Score", "Momentum_Score", "Relative_Score",
        "Structure_Score", "Risk_Score"
    ]
    optional = [
        "RSI_14", "ROC_20", "ATR_14_Pct", "Volume",
        "Breakout_Above_20D", "Pullback_From_20D_High_Pct",
        "Range_Contraction_Ratio_5_20", "Setup_Label", "Structure_State"
    ]

    missing_required = [c for c in required if c not in df.columns]
    missing_optional = [c for c in optional if c not in df.columns]

    body = []
    if missing_required:
        body.append(Text("أعمدة أساسية مفقودة", style=f"{NEON['red']} bold"))
        for c in missing_required:
            body.append(Text(f"- {c}", style=NEON["red"]))
    else:
        body.append(Text("جميع الأعمدة الأساسية موجودة", style=f"{NEON['green']} bold"))

    if missing_optional:
        body.append(Text("\nأعمدة اختيارية غير موجودة", style=f"{NEON['yellow']} bold"))
        for c in missing_optional:
            body.append(Text(f"- {c}", style=NEON["yellow"]))
    else:
        body.append(Text("جميع الأعمدة الاختيارية موجودة", style=f"{NEON['cyan']}"))

    console.print(Panel(Group(*body), title="[bold #53d8fb]فحص الأعمدة[/bold #53d8fb]",
                        border_style=NEON["border"], box=box.ROUNDED))
    return missing_required


# =========================
# AI Cache
# =========================
def ensure_parent(path_str: str):
    p = Path(path_str)
    if p.parent:
        p.parent.mkdir(parents=True, exist_ok=True)


def load_ai_cache(config: dict) -> dict:
    if not config.get("ai_cache_enabled", True):
        return {}
    path = str(config.get("ai_cache_file", "outputs/ai_cache.json")).strip()
    if not path or not Path(path).exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_ai_cache(cache: dict, config: dict):
    if not config.get("ai_cache_enabled", True):
        return
    path = str(config.get("ai_cache_file", "outputs/ai_cache.json")).strip()
    if not path:
        return
    try:
        ensure_parent(path)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
    except Exception as e:
        console.print(f"[bold {NEON['red']}]تعذر حفظ AI cache:[/bold {NEON['red']}] {e}")


def make_ai_cache_key(row, mode: str) -> str:
    symbol = display_symbol(row.get(COLUMN_MAP["symbol"], ""))
    final_score = row.get(COLUMN_MAP["final_score"], "")
    change_pct = row.get(COLUMN_MAP["change_pct"], "")
    status = row.get("Status", "")
    return f"{mode}|{symbol}|{final_score}|{change_pct}|{status}"


def get_cached_ai(cache: dict, key: str, ttl_days: int = 2):
    item = cache.get(key)
    if not isinstance(item, dict):
        return None
    ts = item.get("timestamp")
    if not ts:
        return None
    try:
        dt = datetime.fromisoformat(ts)
        if datetime.now() - dt > timedelta(days=ttl_days):
            return None
    except Exception:
        return None
    rating = item.get("rating")
    note = item.get("note")
    if rating and note:
        return rating, note
    return None


def set_cached_ai(cache: dict, key: str, rating: str, note: str):
    cache[key] = {
        "timestamp": datetime.now().isoformat(),
        "rating": rating,
        "note": note
    }


# =========================
# Groq
# =========================
def get_groq_api_key(config: dict) -> str | None:
    for key in ["groq_api_key", "api_key", "GROQ_API_KEY"]:
        val = config.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return None


def get_groq_model(config: dict) -> str:
    model = config.get("groq_model")
    if isinstance(model, str) and model.strip():
        return model.strip()
    return "llama-3.1-8b-instant"


def init_groq_client(config: dict):
    if not config.get("enable_ai", True):
        return None

    provider = str(config.get("provider", "")).strip().lower()
    if provider and provider != "groq":
        return None

    api_key = get_groq_api_key(config)
    if not api_key:
        return None

    try:
        from groq import Groq
        return Groq(api_key=api_key)
    except Exception:
        return None


def local_ai_rating(row, mode: str) -> tuple[str, str]:
    final_score = row.get(COLUMN_MAP["final_score"], np.nan)
    trend = row.get(COLUMN_MAP["trend_score"], np.nan)
    momentum = row.get(COLUMN_MAP["momentum_score"], np.nan)
    relative = row.get(COLUMN_MAP["relative_score"], np.nan)
    structure = row.get(COLUMN_MAP["structure_score"], np.nan)
    risk = row.get(COLUMN_MAP["risk_score"], np.nan)
    roc = row.get(COLUMN_MAP["roc"], np.nan)
    ret = row.get(COLUMN_MAP["change_pct"], np.nan)

    numeric_score = 0.0
    if pd.notna(final_score): numeric_score += final_score * 0.30
    if pd.notna(trend): numeric_score += trend * 0.15
    if pd.notna(momentum): numeric_score += momentum * 0.18
    if pd.notna(relative): numeric_score += relative * 0.08
    if pd.notna(structure): numeric_score += structure * 0.10
    if pd.notna(risk): numeric_score += risk * 0.08
    if row.get("flag_breakout", False): numeric_score += 5
    if row.get("flag_momentum", False): numeric_score += 5
    if row.get("flag_pullback", False): numeric_score += 3
    if row.get("flag_lowvol", False): numeric_score += 2
    if row.get("flag_weak", False): numeric_score -= 8
    if pd.notna(roc): numeric_score += max(min(roc, 12), -5) * 0.7
    if pd.notna(ret): numeric_score += max(min(ret, 5), -3) * 0.5
    numeric_score = max(0, min(100, numeric_score))

    if numeric_score >= 85:
        return f"A+ ({numeric_score:.0f}/100)", "مرشح قوي جدًا"
    elif numeric_score >= 78:
        return f"A ({numeric_score:.0f}/100)", "قوي"
    elif numeric_score >= 70:
        return f"B+ ({numeric_score:.0f}/100)", "جيد جدًا"
    elif numeric_score >= 62:
        return f"B ({numeric_score:.0f}/100)", "جيد"
    elif numeric_score >= 55:
        return f"C+ ({numeric_score:.0f}/100)", "متوسط+"
    elif numeric_score >= 48:
        return f"C ({numeric_score:.0f}/100)", "متوسط"
    return f"D ({numeric_score:.0f}/100)", "ضعيف نسبيًا"


def generate_ai_rating(row, mode: str, client=None, model: str = "llama-3.1-8b-instant",
                       cache: dict | None = None, config: dict | None = None) -> tuple[str, str]:
    base_score, base_note = local_ai_rating(row, mode)

    if client is None or not config or not config.get("enable_ai", True):
        return base_score, base_note

    cache_key = make_ai_cache_key(row, mode)
    ttl = int(config.get("ai_cache_ttl_days", 2))
    if cache is not None and config.get("ai_cache_enabled", True):
        cached = get_cached_ai(cache, cache_key, ttl_days=ttl)
        if cached:
            return cached

    try:
        prompt = f"""
قيّم هذا السهم في وضع {mode} كتقييم فني/مضاربي مختصر جدًا.
أعد فقط JSON صحيح بهذا الشكل:
{{
  "rating": "A+ أو A أو B+ أو B أو C+ أو C أو D",
  "note": "جملة عربية قصيرة جدًا لا تتجاوز 8 كلمات"
}}

الاسم: {row.get(COLUMN_MAP["name"], "")}
الرمز: {display_symbol(row.get(COLUMN_MAP["symbol"], ""))}
Final_Score: {row.get(COLUMN_MAP["final_score"], "")}
Trend: {row.get(COLUMN_MAP["trend_score"], "")}
Momentum: {row.get(COLUMN_MAP["momentum_score"], "")}
Relative: {row.get(COLUMN_MAP["relative_score"], "")}
Structure: {row.get(COLUMN_MAP["structure_score"], "")}
Risk: {row.get(COLUMN_MAP["risk_score"], "")}
RSI: {row.get(COLUMN_MAP["rsi"], "")}
ROC: {row.get(COLUMN_MAP["roc"], "")}
Change%: {row.get(COLUMN_MAP["change_pct"], "")}
Status: {row.get("Status", "")}
Reason: {row.get("Reason", "")}
"""
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "أنت محلل فني مختصر جدًا. أعد فقط JSON صالح."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=120
        )
        text = completion.choices[0].message.content.strip()

        rating, note = None, None
        try:
            data = json.loads(text)
            rating = str(data.get("rating", "")).strip()
            note = str(data.get("note", "")).strip()
        except Exception:
            pass

        if not rating:
            rating = base_score.split(" ")[0]
        if not note:
            note = "ملاحظة مختصرة"

        numeric_part = base_score.split("(", 1)[-1] if "(" in base_score else ""
        final_score_text = f"{rating} ({numeric_part}" if numeric_part else rating

        if cache is not None and config.get("ai_cache_enabled", True):
            set_cached_ai(cache, cache_key, final_score_text, note)

        return final_score_text, note
    except Exception:
        return base_score, base_note


# =========================
# الإشارات
# =========================
def infer_base_flags(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    final_score = safe_col(out, "final_score").fillna(0)
    trend = safe_col(out, "trend_score").fillna(0)
    momentum = safe_col(out, "momentum_score").fillna(0)
    relative = safe_col(out, "relative_score").fillna(0)
    structure = safe_col(out, "structure_score").fillna(0)
    risk = safe_col(out, "risk_score").fillna(0)
    roc = safe_col(out, "roc").fillna(0)
    ret = safe_col(out, "change_pct").fillna(0)
    breakout = safe_col(out, "breakout").fillna(False).astype(bool)
    pullback = safe_col(out, "pullback_pct")

    out["flag_weak"] = (
        (final_score < 45) |
        ((trend < 40) & (roc < 0)) |
        ((ret < -2.0) & (momentum < 50)) |
        ((structure < 35) & (risk < 35))
    )

    out["flag_breakout"] = breakout
    out["flag_momentum"] = (
        (momentum >= 75) |
        ((roc > 6) & (ret > 1)) |
        ((momentum >= 68) & (roc > 4))
    )
    out["flag_pullback"] = (
        (trend >= 60) &
        (structure >= 55) &
        (pullback <= -0.5) &
        (pullback >= -8.0) &
        (~out["flag_weak"])
    )
    out["flag_uptrend"] = (
        (trend >= 60) &
        (final_score >= 60) &
        (relative >= 50)
    )
    out["flag_quality"] = (
        (final_score >= 65) &
        (trend >= 60) &
        (structure >= 60) &
        (risk >= 55)
    )
    return out


def apply_mode_specific_flags(df: pd.DataFrame, mode: str) -> pd.DataFrame:
    out = df.copy()
    contraction = safe_col(out, "range_contraction")

    if mode == "strict":
        out["flag_lowvol"] = contraction <= 0.90
    elif mode == "aggressive":
        out["flag_lowvol"] = contraction <= 1.00
    else:
        out["flag_lowvol"] = contraction <= 0.95

    return out


def build_reason(row) -> str:
    reasons = []
    if row.get("flag_breakout", False): reasons.append("اختراق")
    if row.get("flag_momentum", False): reasons.append("زخم")
    if row.get("flag_pullback", False): reasons.append("سحب")
    if row.get("flag_lowvol", False): reasons.append("انكماش")

    rsi = row.get(COLUMN_MAP["rsi"], np.nan)
    roc = row.get(COLUMN_MAP["roc"], np.nan)
    trend = row.get(COLUMN_MAP["trend_score"], np.nan)

    if pd.notna(rsi):
        if rsi >= 70:
            reasons.append("RSI مرتفع")
        elif rsi >= 55:
            reasons.append("RSI جيد")

    if pd.notna(roc) and roc >= 6:
        reasons.append("ROC قوي")
    if pd.notna(trend) and trend >= 70:
        reasons.append("اتجاه قوي")

    if not reasons:
        reasons.append("توازن فني")

    return " + ".join(reasons[:3])


def resolve_status(row) -> str:
    if row.get("flag_weak", False): return "ضعيف"
    if row.get("flag_breakout", False) and row.get("flag_momentum", False): return "اختراق+زخم"
    if row.get("flag_momentum", False) and row.get("flag_pullback", False): return "زخم+سحب"
    if row.get("flag_uptrend", False) and row.get("flag_lowvol", False): return "صاعد+انكماش"
    if row.get("flag_breakout", False): return "اختراق"
    if row.get("flag_momentum", False): return "زخم"
    if row.get("flag_pullback", False): return "سحب"
    if row.get("flag_lowvol", False): return "انكماش"
    if row.get("flag_uptrend", False): return "صاعد"
    return "محايد"


# =========================
# الأوضاع
# =========================
def apply_mode_filter_and_rank(df: pd.DataFrame, mode: str) -> pd.DataFrame:
    out = infer_base_flags(df)
    out = apply_mode_specific_flags(out, mode)
    final_score = safe_col(out, "final_score").fillna(0)

    if mode == "strict":
        filtered = out[
            (safe_col(out, "final_score") >= 60) &
            (safe_col(out, "trend_score") >= 55) &
            (safe_col(out, "risk_score") >= 45) &
            (safe_col(out, "structure_score") >= 50) &
            (~out["flag_weak"])
        ].copy()

        filtered["Mode_Score"] = (
            filtered[COLUMN_MAP["final_score"]] * 0.34 +
            filtered[COLUMN_MAP["trend_score"]] * 0.24 +
            filtered[COLUMN_MAP["structure_score"]] * 0.18 +
            filtered[COLUMN_MAP["relative_score"]] * 0.10 +
            filtered[COLUMN_MAP["risk_score"]] * 0.10 +
            filtered["flag_breakout"].astype(int) * 2.0 +
            filtered["flag_quality"].astype(int) * 2.5
        )

    elif mode == "aggressive":
        filtered = out[
            (final_score >= 45) &
            (~out["flag_weak"])
        ].copy()

        filtered["Mode_Score"] = (
            filtered[COLUMN_MAP["final_score"]] * 0.28 +
            filtered[COLUMN_MAP["momentum_score"]] * 0.22 +
            filtered[COLUMN_MAP["trend_score"]] * 0.12 +
            filtered[COLUMN_MAP["relative_score"]] * 0.08 +
            filtered[COLUMN_MAP["structure_score"]] * 0.08 +
            filtered[COLUMN_MAP["risk_score"]] * 0.08 +
            filtered[COLUMN_MAP["roc"]].clip(lower=-10, upper=20) * 1.6 +
            filtered[COLUMN_MAP["change_pct"]].clip(lower=-5, upper=8) * 1.4 +
            filtered["flag_breakout"].astype(int) * 2.0 +
            filtered["flag_momentum"].astype(int) * 2.5 +
            filtered["flag_lowvol"].astype(int) * 1.0 +
            filtered["flag_pullback"].astype(int) * 1.3
        )

    else:
        filtered = out[
            (final_score >= 50) &
            (~out["flag_weak"])
        ].copy()

        filtered["Mode_Score"] = (
            filtered[COLUMN_MAP["final_score"]] * 0.38 +
            filtered[COLUMN_MAP["trend_score"]] * 0.18 +
            filtered[COLUMN_MAP["momentum_score"]] * 0.14 +
            filtered[COLUMN_MAP["relative_score"]] * 0.10 +
            filtered[COLUMN_MAP["structure_score"]] * 0.10 +
            filtered[COLUMN_MAP["risk_score"]] * 0.06 +
            filtered["flag_breakout"].astype(int) * 1.8 +
            filtered["flag_momentum"].astype(int) * 1.5 +
            filtered["flag_pullback"].astype(int) * 1.2
        )

    filtered["Status"] = filtered.apply(resolve_status, axis=1)
    filtered["Reason"] = filtered.apply(build_reason, axis=1)
    filtered["AI_Rating"] = ""
    filtered["AI_Note"] = ""

    filtered = filtered.sort_values(
        ["Mode_Score", COLUMN_MAP["final_score"], COLUMN_MAP["trend_score"]],
        ascending=False
    ).reset_index(drop=True)

    filtered["Rank"] = np.arange(1, len(filtered) + 1)
    return filtered


# =========================
# تقارير / بطاقات
# =========================
def build_kpis(df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "count": 0, "avg_score": 0, "breakouts": 0,
            "momentum": 0, "weak": 0, "lowvol": 0,
            "pullback": 0, "uptrend": 0
        }
    return {
        "count": len(df),
        "avg_score": round(df[COLUMN_MAP["final_score"]].mean(), 1),
        "breakouts": int(df["flag_breakout"].sum()),
        "momentum": int(df["flag_momentum"].sum()),
        "weak": int(df["flag_weak"].sum()),
        "lowvol": int(df["flag_lowvol"].sum()),
        "pullback": int(df["flag_pullback"].sum()),
        "uptrend": int(df["flag_uptrend"].sum()),
    }


def print_kpi_cards(mode: str, kpis: dict):
    cards = [
        card("الوضع", mode, "Mode", "purple"),
        card("عدد الأسهم", kpis["count"], "Candidates", "cyan"),
        card("متوسط الدرجة", kpis["avg_score"], "Avg Score", "green"),
        card("اختراق", kpis["breakouts"], "Breakouts", "blue"),
        card("زخم", kpis["momentum"], "Momentum", "yellow"),
        card("ضعيف", kpis["weak"], "Weak", "red"),
    ]
    console.print(Columns(cards, expand=True))


def apply_ai_to_topn(df: pd.DataFrame, mode: str, client, model: str, config: dict, cache: dict):
    if df is None or df.empty:
        return df
    if not config.get("enable_ai", True) or client is None:
        return df
    if str(config.get("ai_scope", "top_n")).strip().lower() != "top_n":
        return df

    top_n = int(config.get("ai_top_n", 5))
    top_n = max(0, min(top_n, len(df)))

    for idx in df.head(top_n).index:
        row = df.loc[idx]
        ai_score, ai_note = generate_ai_rating(
            row=row, mode=mode, client=client, model=model, cache=cache, config=config
        )
        df.at[idx, "AI_Rating"] = ai_score
        df.at[idx, "AI_Note"] = ai_note
    return df


def print_top_cards(df: pd.DataFrame, mode: str, n: int = 5):
    print_rule(f"أفضل {n} • {mode}", "cyan")

    panels = []
    for _, row in df.head(n).iterrows():
        name = display_stock_name(row[COLUMN_MAP["name"]], row[COLUMN_MAP["symbol"]])
        body = Group(
            Text(name, style=f"{NEON['white']} bold"),
            Text(f"السعر: {format_price(row[COLUMN_MAP['price']])}", style=NEON["cyan"]),
            Text.assemble("التغير: ", pct_style(row[COLUMN_MAP["change_pct"]])),
            Text.assemble("الدرجة: ", score_style(row[COLUMN_MAP["final_score"]])),
            Text.assemble("الحالة: ", status_chip(row["Status"])),
            Text(f"السبب: {row['Reason']}", style=NEON["muted"]),
            Text(f"AI: {row['AI_Rating']} | {row['AI_Note']}", style=NEON["yellow"]) if str(row.get("AI_Rating", "")).strip() else Text("")
        )
        panels.append(
            Panel(body, border_style=NEON["border"], box=box.ROUNDED,
                  title=f"[bold {NEON['purple']}]#{int(row['Rank'])}[/bold {NEON['purple']}]")
        )

    console.print(Columns(panels, expand=True))


def print_compact_table(df: pd.DataFrame, title: str, n: int = 5):
    table = Table(title=title, box=box.ROUNDED, border_style=NEON["border"], expand=True)
    table.add_column("#", justify="center", style=NEON["purple"], width=4)
    table.add_column("السهم", style=NEON["white"], overflow="fold")
    table.add_column("السعر", justify="right", style=NEON["cyan"])
    table.add_column("%", justify="right")
    table.add_column("درجة", justify="center")
    table.add_column("حالة", style=NEON["muted"])

    for _, row in df.head(n).iterrows():
        table.add_row(
            str(int(row["Rank"])),
            display_stock_name(row[COLUMN_MAP["name"]], row[COLUMN_MAP["symbol"]]),
            format_price(row[COLUMN_MAP["price"]]),
            pct_style(row[COLUMN_MAP["change_pct"]]),
            score_style(row[COLUMN_MAP["final_score"]]),
            status_chip(row["Status"]),
        )

    console.print(table)


def print_category_lists(df: pd.DataFrame, top_n: int = 2):
    cats = [
        "اختراق+زخم", "زخم+سحب", "صاعد+انكماش",
        "اختراق", "زخم", "سحب", "انكماش", "صاعد"
    ]

    parts = []
    for cat in cats:
        subset = df[df["Status"] == cat].head(top_n)
        t = Table(box=box.SIMPLE, show_header=False, expand=True)
        t.add_column(style=NEON["white"])
        if subset.empty:
            t.add_row(Text("لا توجد", style=NEON["muted"]))
        else:
            for _, row in subset.iterrows():
                t.add_row(
                    Text(
                        f"{display_stock_name(row[COLUMN_MAP['name']], row[COLUMN_MAP['symbol']])} | "
                        f"ر{row['Rank']} | د{row[COLUMN_MAP['final_score']]:.0f}",
                        style=NEON["white"]
                    )
                )
        parts.append(
            Panel(t, title=f"[bold {NEON['yellow']}]{cat}[/bold {NEON['yellow']}]",
                  border_style=NEON["border"], box=box.ROUNDED)
        )
    console.print(Columns(parts, expand=True))


def export_mode_csv(df: pd.DataFrame, mode: str, export_dir: str = "outputs"):
    Path(export_dir).mkdir(parents=True, exist_ok=True)
    out_path = Path(export_dir) / f"{mode}_report_v6_3_console_neon.csv"

    export_cols = [
        COLUMN_MAP["name"], COLUMN_MAP["symbol"], COLUMN_MAP["price"], COLUMN_MAP["change_pct"],
        COLUMN_MAP["final_score"], COLUMN_MAP["trend_score"], COLUMN_MAP["momentum_score"],
        COLUMN_MAP["relative_score"], COLUMN_MAP["structure_score"], COLUMN_MAP["risk_score"],
        COLUMN_MAP["rsi"], COLUMN_MAP["roc"], COLUMN_MAP["atr_pct"], COLUMN_MAP["volume"],
        COLUMN_MAP["setup_label"], COLUMN_MAP["structure_state"],
        "Rank", "Mode_Score", "Status", "Reason", "AI_Rating", "AI_Note",
        "flag_breakout", "flag_momentum", "flag_pullback", "flag_lowvol", "flag_uptrend", "flag_weak"
    ]
    export_cols = [c for c in export_cols if c in df.columns]
    df[export_cols].to_csv(out_path, index=False, encoding="utf-8-sig")
    return str(out_path)


def print_mode_report(df: pd.DataFrame, mode: str, config: dict, client=None, model: str = ""):
    ranked = apply_mode_filter_and_rank(df, mode)

    if ranked.empty:
        console.print(Panel("لا توجد نتائج.", title=f"[bold {NEON['red']}]{mode}[/bold {NEON['red']}]",
                            border_style=NEON["red"], box=box.ROUNDED))
        return None

    cache = GLOBAL_STATE["ai_cache"]
    ranked = apply_ai_to_topn(ranked, mode=mode, client=client, model=model, config=config, cache=cache)

    print_rule(f"الوضع • {mode}", "purple")
    print_kpi_cards(mode, build_kpis(ranked))
    print_top_cards(ranked, mode=mode, n=int(config.get("ai_top_n", 5)))
    print_compact_table(ranked, f"جدول مختصر • {mode}", n=int(config.get("top_table_n", 5)))
    print_category_lists(ranked, top_n=int(config.get("category_top_n", 2)))

    exported = export_mode_csv(ranked, mode, export_dir=str(config.get("export_dir", "outputs")))
    console.print(Panel(f"تم حفظ التقرير:\n{exported}", border_style=NEON["green"], box=box.ROUNDED))
    return ranked


# =========================
# Master / Unified
# =========================
def build_symbol_master(mode_results: dict) -> pd.DataFrame:
    rows = []
    for mode, df in mode_results.items():
        if df is None or df.empty:
            continue
        for _, row in df.iterrows():
            rows.append({
                "Symbol": display_symbol(row[COLUMN_MAP["symbol"]]),
                "Name": row.get(COLUMN_MAP["name"], ""),
                f"{mode}_Rank": row.get("Rank", np.nan),
                f"{mode}_Mode_Score": row.get("Mode_Score", np.nan),
                f"{mode}_Final_Score": row.get(COLUMN_MAP["final_score"], np.nan),
                f"{mode}_Status": row.get("Status", ""),
            })

    if not rows:
        return pd.DataFrame()

    master = pd.DataFrame(rows).groupby(["Symbol", "Name"], as_index=False).first()

    for mode in ["strict", "balanced", "aggressive"]:
        for suffix in ["Rank", "Mode_Score", "Final_Score", "Status"]:
            col = f"{mode}_{suffix}"
            if col not in master.columns:
                master[col] = np.nan if suffix != "Status" else ""

    master["In_Strict"] = master["strict_Rank"].notna()
    master["In_Balanced"] = master["balanced_Rank"].notna()
    master["In_Aggressive"] = master["aggressive_Rank"].notna()
    master["Presence_Count"] = master[["In_Strict", "In_Balanced", "In_Aggressive"]].sum(axis=1)
    return master


def classify_profile(row) -> str:
    if row["In_Strict"] and row["In_Balanced"]:
        return "محافظ"
    if row["In_Balanced"] and row["In_Aggressive"]:
        return "متوسط"
    if row["In_Aggressive"] and not row["In_Strict"] and not row["In_Balanced"]:
        return "هجومي"
    if row["In_Strict"]:
        return "محافظ"
    if row["In_Balanced"]:
        return "متوسط"
    return "هجومي"


def compute_unified_score(master: pd.DataFrame) -> pd.DataFrame:
    out = master.copy()

    out["best_final_score"] = out[
        ["strict_Final_Score", "balanced_Final_Score", "aggressive_Final_Score"]
    ].max(axis=1, skipna=True)

    out["best_mode_score"] = out[
        ["strict_Mode_Score", "balanced_Mode_Score", "aggressive_Mode_Score"]
    ].max(axis=1, skipna=True)

    out["strict_bonus"] = np.where(out["In_Strict"], 10, 0)
    out["balanced_bonus"] = np.where(out["In_Balanced"], 7, 0)
    out["aggressive_bonus"] = np.where(out["In_Aggressive"], 4, 0)
    out["presence_bonus"] = out["Presence_Count"] * 6

    out["Unified_Score"] = (
        out["best_final_score"].fillna(0) * 0.55 +
        out["best_mode_score"].fillna(0) * 0.20 +
        out["strict_bonus"] +
        out["balanced_bonus"] +
        out["aggressive_bonus"] +
        out["presence_bonus"]
    )

    out["Profile"] = out.apply(classify_profile, axis=1)

    return out.sort_values(
        ["Presence_Count", "Unified_Score", "best_final_score"],
        ascending=False
    ).reset_index(drop=True)
def print_final_candidates(mode_results: dict, config: dict):
    master = build_symbol_master(mode_results)
    if master.empty:
        console.print(Panel("لا توجد بيانات.", border_style=NEON["red"], box=box.ROUNDED))
        return

    ranked = compute_unified_score(master)
    top_n = int(config.get("final_candidates_top_n", 8))
    final_df = ranked.head(top_n).copy()

    print_rule("أفضل المرشحين النهائيين", "green")

    panels = []
    for i, (_, row) in enumerate(final_df.iterrows(), 1):
        body = Group(
            Text(f"{row['Name']} ({row['Symbol']})", style=f"{NEON['white']} bold"),
            Text(f"Unified Score: {row['Unified_Score']:.1f}", style=NEON["cyan"]),
            profile_chip(row["Profile"]),
            Text(f"الظهور في الأوضاع: {int(row['Presence_Count'])}", style=NEON["muted"])
        )
        panels.append(
            Panel(body, title=f"[bold {NEON['purple']}]#{i}[/bold {NEON['purple']}]",
                  border_style=NEON["border"], box=box.ROUNDED)
        )
    console.print(Columns(panels, expand=True))

    export_dir = str(config.get("export_dir", "outputs"))
    Path(export_dir).mkdir(parents=True, exist_ok=True)
    out_path = Path(export_dir) / "final_candidates_v6_3_console_neon.csv"
    final_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    console.print(Panel(f"تم حفظ المرشحين النهائيين:\n{out_path}",
                        border_style=NEON["green"], box=box.ROUNDED))


def print_common_ranked(mode_results: dict, config: dict):
    master = build_symbol_master(mode_results)
    if master.empty:
        console.print(Panel("لا توجد بيانات.", border_style=NEON["red"], box=box.ROUNDED))
        return

    ranked = compute_unified_score(master)
    common = ranked[ranked["Presence_Count"] >= 2].copy()

    print_rule("الأسهم المشتركة حسب القوة", "cyan")

    if common.empty:
        console.print(Panel("لا توجد أسهم مشتركة في وضعين أو أكثر.", border_style=NEON["yellow"], box=box.ROUNDED))
        return

    top_n = int(config.get("common_rank_top_n", 8))
    table = Table(box=box.ROUNDED, border_style=NEON["border"], expand=True)
    table.add_column("#", style=NEON["purple"], width=4)
    table.add_column("السهم", style=NEON["white"])
    table.add_column("Unified", justify="right", style=NEON["cyan"])
    table.add_column("الظهور", justify="center", style=NEON["yellow"])
    table.add_column("النوع", style=NEON["white"])

    for i, (_, row) in enumerate(common.head(top_n).iterrows(), 1):
        table.add_row(
            str(i),
            f"{row['Name']} ({row['Symbol']})",
            f"{row['Unified_Score']:.1f}",
            str(int(row["Presence_Count"])),
            profile_chip(row["Profile"])
        )
    console.print(table)


def print_aggressive_only(mode_results: dict, top_n: int = 15):
    ag = mode_results.get("aggressive")
    st = mode_results.get("strict")
    ba = mode_results.get("balanced")

    if ag is None or ag.empty:
        console.print(Panel("لا توجد نتائج في aggressive.", border_style=NEON["red"], box=box.ROUNDED))
        return

    st_set = set() if st is None or st.empty else set(st[COLUMN_MAP["symbol"]].astype(str).str.replace(".SR", "", regex=False).tolist())
    ba_set = set() if ba is None or ba.empty else set(ba[COLUMN_MAP["symbol"]].astype(str).str.replace(".SR", "", regex=False).tolist())

    ag_df = ag.copy()
    ag_df["_sym_"] = ag_df[COLUMN_MAP["symbol"]].astype(str).str.replace(".SR", "", regex=False)
    only_ag = ag_df[(~ag_df["_sym_"].isin(st_set)) & (~ag_df["_sym_"].isin(ba_set))].copy()

    print_rule("الأسهم الحصرية في aggressive", "red")

    if only_ag.empty:
        console.print(Panel("لا توجد أسهم حصرية في aggressive.", border_style=NEON["yellow"], box=box.ROUNDED))
        return

    table = Table(box=box.ROUNDED, border_style=NEON["border"], expand=True)
    table.add_column("#", style=NEON["purple"], width=4)
    table.add_column("السهم", style=NEON["white"])
    table.add_column("Mode", justify="right", style=NEON["cyan"])
    table.add_column("درجة", justify="center")
    table.add_column("حالة")

    for i, (_, row) in enumerate(only_ag.head(top_n).iterrows(), 1):
        table.add_row(
            str(i),
            display_stock_name(row[COLUMN_MAP["name"]], row[COLUMN_MAP["symbol"]]),
            f"{row['Mode_Score']:.2f}",
            score_style(row[COLUMN_MAP["final_score"]]),
            status_chip(row["Status"])
        )
    console.print(table)


def run_watchlist(mode_results: dict, config: dict):
    watchlist = config.get("watchlist", [])
    if not isinstance(watchlist, list) or not watchlist:
        console.print(Panel("لا توجد watchlist في config.json", border_style=NEON["yellow"], box=box.ROUNDED))
        return

    print_rule("تقرير Watchlist", "purple")
    table = Table(box=box.ROUNDED, border_style=NEON["border"], expand=True)
    table.add_column("السهم", style=NEON["white"])
    table.add_column("strict", style=NEON["cyan"])
    table.add_column("balanced", style=NEON["yellow"])
    table.add_column("aggressive", style=NEON["red"])

    for symbol in watchlist:
        q = normalize_text(symbol)
        row_vals = [q]

        for mode in ["strict", "balanced", "aggressive"]:
            df = mode_results.get(mode)
            if df is None or df.empty:
                row_vals.append("—")
                continue

            symbol_col = df[COLUMN_MAP["symbol"]].astype(str).str.lower().str.replace(".sr", "", regex=False)
            matched = df[symbol_col == q]
            if matched.empty:
                row_vals.append("—")
            else:
                r = matched.iloc[0]
                row_vals.append(f"ر{r['Rank']} | {r['Status']}")

        table.add_row(*row_vals)
    console.print(table)


def compare_single_symbol(mode_results: dict):
    print_rule("مقارنة سهم بين الأوضاع", "cyan")
    query = input("أدخل الرمز: ").strip()
    if not query:
        return

    q = normalize_text(query)
    table = Table(box=box.ROUNDED, border_style=NEON["border"], expand=True)
    table.add_column("الوضع", style=NEON["purple"])
    table.add_column("النتيجة", style=NEON["white"])

    found = False
    for mode, df in mode_results.items():
        if df is None or df.empty:
            table.add_row(mode, "لا توجد بيانات")
            continue

        symbol_col = df[COLUMN_MAP["symbol"]].astype(str).str.lower().str.replace(".sr", "", regex=False)
        matched = df[symbol_col == q]

        if matched.empty:
            table.add_row(mode, "غير موجود")
            continue

        found = True
        row = matched.iloc[0]
        table.add_row(
            mode,
            f"رتبة={row['Rank']} | Mode={row['Mode_Score']:.2f} | درجة={row[COLUMN_MAP['final_score']]:.0f} | حالة={row['Status']}"
        )

    console.print(table)
    if not found:
        console.print(Panel("السهم غير موجود في أي وضع.", border_style=NEON["red"], box=box.ROUNDED))


def search_stock_across_modes(mode_results: dict, config: dict):
    print_rule("البحث بين الأوضاع", "green")
    query = input("أدخل الرمز أو جزء من الاسم: ").strip()
    if not query:
        return
    q = normalize_text(query)
    limit = int(config.get("search_result_n", 3))

    for mode, df in mode_results.items():
        if df is None or df.empty:
            continue

        name_col = df[COLUMN_MAP["name"]].astype(str).str.lower()
        symbol_col = df[COLUMN_MAP["symbol"]].astype(str).str.lower().str.replace(".sr", "", regex=False)
        matched = df[name_col.str.contains(q, na=False) | symbol_col.str.contains(q, na=False)].copy()

        if matched.empty:
            continue

        print_rule(f"نتائج {mode}", "yellow")
        print_compact_table(matched, f"مطابقة • {mode}", n=limit)


def explain_why_not_in_strict(raw_df: pd.DataFrame):
    print_rule("سبب عدم الظهور في strict", "red")
    query = input("أدخل الرمز: ").strip()
    if not query:
        return

    q = normalize_text(query)
    symbol_col = raw_df[COLUMN_MAP["symbol"]].astype(str).str.lower().str.replace(".sr", "", regex=False)
    matched = raw_df[symbol_col == q]

    if matched.empty:
        console.print(Panel("السهم غير موجود أصلًا في الملف الخام.", border_style=NEON["red"], box=box.ROUNDED))
        return

    row = matched.iloc[0]
    enriched = infer_base_flags(raw_df)
    enriched_row = enriched[symbol_col == q].iloc[0]

    checks = {
        "Final >= 60": row.get(COLUMN_MAP["final_score"], np.nan) >= 60 if pd.notna(row.get(COLUMN_MAP["final_score"], np.nan)) else False,
        "Trend >= 55": row.get(COLUMN_MAP["trend_score"], np.nan) >= 55 if pd.notna(row.get(COLUMN_MAP["trend_score"], np.nan)) else False,
        "Risk >= 45": row.get(COLUMN_MAP["risk_score"], np.nan) >= 45 if pd.notna(row.get(COLUMN_MAP["risk_score"], np.nan)) else False,
        "Structure >= 50": row.get(COLUMN_MAP["structure_score"], np.nan) >= 50 if pd.notna(row.get(COLUMN_MAP["structure_score"], np.nan)) else False,
        "Not Weak": not bool(enriched_row.get("flag_weak", False))
    }

    table = Table(box=box.ROUNDED, border_style=NEON["border"], expand=True)
    table.add_column("الشرط", style=NEON["white"])
    table.add_column("النتيجة", style=NEON["white"])

    for k, v in checks.items():
        table.add_row(k, Text("نعم", style=NEON["green"]) if v else Text("لا", style=NEON["red"]))

    console.print(Panel(Group(
        Text(f"السهم: {display_stock_name(row.get(COLUMN_MAP['name'], ''), row.get(COLUMN_MAP['symbol'], ''))}", style=f"{NEON['cyan']} bold"),
        table
    ), border_style=NEON["border"], box=box.ROUNDED))


def save_summary(mode_results: dict, config: dict):
    export_dir = str(config.get("export_dir", "outputs"))
    Path(export_dir).mkdir(parents=True, exist_ok=True)
    summary_path = Path(export_dir) / "market_summary_v6_3_console_neon.txt"

    master = build_symbol_master(mode_results)
    ranked = compute_unified_score(master) if not master.empty else pd.DataFrame()

    lines = []
    lines.append("V6.3 Console Neon Summary")
    lines.append("=" * 50)

    for mode, df in mode_results.items():
        lines.append(f"\nالوضع: {mode}")
        if df is None or df.empty:
            lines.append("لا توجد نتائج.")
            continue
        lines.append(f"عدد الأسهم: {len(df)}")
        for _, row in df.head(3).iterrows():
            lines.append(
                f"- {display_stock_name(row[COLUMN_MAP['name']], row[COLUMN_MAP['symbol']])}"
                f" | رتبة {row['Rank']} | درجة {row[COLUMN_MAP['final_score']]:.0f} | {row['Status']}"
            )

    lines.append("\nأفضل المرشحين النهائيين:")
    if ranked.empty:
        lines.append("لا توجد.")
    else:
        for _, row in ranked.head(5).iterrows():
            lines.append(
                f"- {row['Name']} ({row['Symbol']}) | Unified={row['Unified_Score']:.1f} | {row['Profile']}"
            )

    with open(summary_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    console.print(Panel(f"تم حفظ الملخص:\n{summary_path}", border_style=NEON["green"], box=box.ROUNDED))


# =========================
# تشغيل
# =========================
def run_modes(raw_df: pd.DataFrame, modes: list[str], config: dict, client, model: str):
    results = {}
    for mode in modes:
        results[mode] = print_mode_report(raw_df, mode, config=config, client=client, model=model)
    return results


def ensure_all_modes_ready(raw_df, config, client, model, mode_results):
    required = ["strict", "balanced", "aggressive"]
    if all(k in mode_results and mode_results[k] is not None for k in required):
        return mode_results
    console.print(f"[bold {NEON['yellow']}]سيتم تشغيل الأوضاع الثلاثة أولًا...[/bold {NEON['yellow']}]")
    return run_modes(raw_df, required, config, client, model)


def menu():
    items = [
        "1) تشغيل جميع الأوضاع",
        "2) strict فقط",
        "3) balanced فقط",
        "4) aggressive فقط",
        "5) البحث بين الأوضاع",
        "6) مقارنة سهم",
        "7) تقرير watchlist",
        "8) سبب عدم الظهور في strict",
        "9) أفضل المرشحين النهائيين",
        "10) الأسهم المشتركة حسب القوة",
        "11) الأسهم الحصرية في aggressive",
        "12) خروج"
    ]

    body = Group(*[Text(x, style=NEON["white"]) for x in items])

    console.print(
        Panel(
            body,
            title=f"[bold {NEON['cyan']}]القائمة الرئيسية V6.3[/bold {NEON['cyan']}]",
            border_style=NEON["border"],
            box=box.ROUNDED,
            padding=(1, 2)
        )
    )

    return input("اختر رقمًا: ").strip()


def main():
    neon_header()

    config = load_config()
    client = init_groq_client(config)
    model = get_groq_model(config)
    GLOBAL_STATE["ai_cache"] = load_ai_cache(config)

    diagnostics_panel(config, client)

    path = resolve_data_path(config)
    if not path:
        console.print(
            Panel(
                "لم يتم تحديد مسار الملف.",
                border_style=NEON["red"],
                box=box.ROUNDED
            )
        )
        return

    try:
        raw_df = load_ranked_data(path)
    except Exception as e:
        console.print(
            Panel(
                f"خطأ في قراءة الملف:\n{e}",
                border_style=NEON["red"],
                box=box.ROUNDED
            )
        )
        return

    missing_required = validate_columns(raw_df)
    if missing_required:
        console.print(
            Panel(
                "لا يمكن المتابعة بسبب غياب أعمدة أساسية.",
                border_style=NEON["red"],
                box=box.ROUNDED
            )
        )
        return

    console.print(
        Panel(
            Group(
                Text(f"ملف البيانات: {path}", style=NEON["cyan"]),
                Text(f"حجم البيانات: {raw_df.shape}", style=NEON["white"])
            ),
            title=f"[bold {NEON['purple']}]لوحة مراقبة السوق V6.3 + Console Neon[/bold {NEON['purple']}]",
            border_style=NEON["blue"],
            box=box.ROUNDED
        )
    )

    mode_results = {}

    while True:
        choice = menu()

        if choice == "1":
            mode_results = run_modes(raw_df, ["strict", "balanced", "aggressive"], config, client, model)
            save_summary(mode_results, config)
            save_ai_cache(GLOBAL_STATE["ai_cache"], config)

        elif choice == "2":
            mode_results["strict"] = print_mode_report(raw_df, "strict", config=config, client=client, model=model)
            save_ai_cache(GLOBAL_STATE["ai_cache"], config)

        elif choice == "3":
            mode_results["balanced"] = print_mode_report(raw_df, "balanced", config=config, client=client, model=model)
            save_ai_cache(GLOBAL_STATE["ai_cache"], config)

        elif choice == "4":
            mode_results["aggressive"] = print_mode_report(raw_df, "aggressive", config=config, client=client, model=model)
            save_ai_cache(GLOBAL_STATE["ai_cache"], config)

        elif choice == "5":
            mode_results = ensure_all_modes_ready(raw_df, config, client, model, mode_results)
            search_stock_across_modes(mode_results, config)

        elif choice == "6":
            mode_results = ensure_all_modes_ready(raw_df, config, client, model, mode_results)
            compare_single_symbol(mode_results)

        elif choice == "7":
            mode_results = ensure_all_modes_ready(raw_df, config, client, model, mode_results)
            run_watchlist(mode_results, config)

        elif choice == "8":
            explain_why_not_in_strict(raw_df)

        elif choice == "9":
            mode_results = ensure_all_modes_ready(raw_df, config, client, model, mode_results)
            print_final_candidates(mode_results, config)

        elif choice == "10":
            mode_results = ensure_all_modes_ready(raw_df, config, client, model, mode_results)
            print_common_ranked(mode_results, config)

        elif choice == "11":
            mode_results = ensure_all_modes_ready(raw_df, config, client, model, mode_results)
            print_aggressive_only(mode_results, top_n=15)

        elif choice == "12":
            save_ai_cache(GLOBAL_STATE["ai_cache"], config)
            console.print(
                Panel(
                    Text("تم الخروج.", style=f"{NEON['green']} bold"),
                    border_style=NEON["green"],
                    box=box.ROUNDED
                )
            )
            break

        else:
            console.print(
                Panel(
                    "خيار غير صحيح.",
                    border_style=NEON["red"],
                    box=box.ROUNDED
                )
            )


if __name__ == "__main__":
    main()
