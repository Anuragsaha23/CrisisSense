import os
import pandas as pd
from ml_model import ml_predict

# ── Keywords ──
KEYWORDS_HIGH   = ["shortage", "panic", "running out", "queues"]
KEYWORDS_MEDIUM = ["rising", "increase", "demand"]

CITY_COORDS = {
    "Kolkata":   [22.5726, 88.3639],
    "Delhi":     [28.7041, 77.1025],
    "Mumbai":    [19.0760, 72.8777],
    "Chennai":   [13.0827, 80.2707],
    "Bangalore": [12.9716, 77.5946],
    "Hyderabad": [17.3850, 78.4867],
    "Pune":      [18.5204, 73.8567],
    "Ahmedabad": [23.0225, 72.5714],
    "Jaipur":    [26.9124, 75.7873],
    "Lucknow":   [26.8467, 80.9462],
}

CITY_LIST = list(CITY_COORDS.keys())


# ── Data Loading ──

def load_data():
    """Load and return panic_df and price_df from the data folder."""
    base_dir   = os.path.dirname(os.path.abspath(__file__))
    panic_path = os.path.join(base_dir, "data", "panic_data.csv")
    price_path = os.path.join(base_dir, "data", "price_data.csv")

    panic_df           = pd.read_csv(panic_path)
    price_df           = pd.read_csv(price_path)
    price_df["date"]   = pd.to_datetime(price_df["date"])

    return panic_df, price_df


# ── Core Scoring ──

def compute_panic_score(df):
    """Compute a combined panic score for a subset of headlines."""
    score = 0
    count = len(df)

    if count == 0:
        return 0.2

    for _, row in df.iterrows():
        text          = row["headline"].lower()
        base          = row["panic_score"]
        keyword_boost = (
            0.2 if any(w in text for w in KEYWORDS_HIGH)
            else 0.1 if any(w in text for w in KEYWORDS_MEDIUM)
            else 0
        )
        ml_score = ml_predict(text)
        combined = (0.5 * base) + (0.3 * keyword_boost) + (0.2 * ml_score)
        score   += combined

    return min(score / count, 1.0)


# ── Filtering ──

def filter_data(panic_df, price_df, city, commodity):
    """Return filtered panic and price dataframes for the selected city/commodity."""
    filtered_panic = panic_df[panic_df["location"] == city]
    if filtered_panic.empty:
        filtered_panic = panic_df.sample(10).copy()
        filtered_panic["location"] = city

    if commodity == "All":
        filtered_price = price_df[price_df["city"] == city]
    else:
        filtered_price = price_df[
            (price_df["commodity"] == commodity) &
            (price_df["city"] == city)
        ]

    if filtered_price.empty:
        filtered_price = price_df.sample(20).copy()
        filtered_price["city"] = city

    return filtered_panic, filtered_price


# ── Main Metric Calculations ──

def compute_metrics(filtered_panic, filtered_price):
    """
    Compute all dashboard metrics for the selected city/commodity.
    Returns a dict with all values needed by the UI.
    """
    panic_score  = compute_panic_score(filtered_panic)
    latest       = filtered_price["price"].iloc[-1]
    avg          = filtered_price["price"].mean()
    std          = filtered_price["price"].std()
    price_change = (latest - avg) / avg
    volatility   = std / avg if avg != 0 else 0

    panic_index = int((panic_score * 0.5 + price_change * 0.3 + volatility * 0.2) * 100)
    panic_index = max(0, min(panic_index, 100))
    confidence  = max(50, min(int((1 - volatility) * 100), 95))

    # Panic type
    if panic_score > 0.6 and abs(price_change) < 0.05:
        panic_type = "Fake Panic (Hype)"
        pt_color   = "red"
    elif panic_score > 0.6 and abs(price_change) >= 0.05:
        panic_type = "Real Panic (Actual Shortage)"
        pt_color   = "yellow"
    else:
        panic_type = "Normal Situation"
        pt_color   = "green"

    # Decision
    if panic_index < 30 and price_change < 0.05:
        decision  = "DO NOT PANIC"
        dec_color = "green"
    elif panic_index < 60:
        decision  = "MONITOR SITUATION"
        dec_color = "yellow"
    else:
        decision  = "POSSIBLE SHORTAGE"
        dec_color = "red"

    status_map = {
        "green":  ("stable",   "● SYSTEM STABLE"),
        "yellow": ("watch",    "● WATCH CLOSELY"),
        "red":    ("critical", "● HIGH RISK"),
    }
    status_cls, status_text = status_map[dec_color]

    reality = int((1 - abs(price_change)) * 100)
    gap     = abs(int(panic_score * 100) - reality)

    gap_color = "red" if gap > 40 else "yellow" if gap > 20 else "green"
    gap_label = (
        "Likely Exaggerated" if gap > 40 and "Fake" in panic_type
        else "Moderate Gap" if gap > 20
        else "Matches Reality"
    )

    top_alert = (
        filtered_panic
        .sort_values(by="panic_score", ascending=False)
        .iloc[0]["headline"]
    )

    return {
        "panic_score":  panic_score,
        "panic_index":  panic_index,
        "confidence":   confidence,
        "panic_type":   panic_type,
        "pt_color":     pt_color,
        "decision":     decision,
        "dec_color":    dec_color,
        "status_cls":   status_cls,
        "status_text":  status_text,
        "reality":      reality,
        "gap":          gap,
        "gap_color":    gap_color,
        "gap_label":    gap_label,
        "top_alert":    top_alert,
        "price_change": price_change,
    }


# ── City Comparison ──

def compute_city_comparison(panic_df, price_df):
    """Build the city comparison table as a DataFrame."""
    city_analysis = []

    for city, _ in CITY_COORDS.items():
        panic_subset = panic_df[panic_df["location"] == city]
        price_subset = price_df[price_df["city"] == city]
        p_score      = compute_panic_score(panic_subset)

        if not price_subset.empty:
            _latest = price_subset["price"].iloc[-1]
            _avg    = price_subset["price"].mean()
            change  = (_latest - _avg) / _avg
        else:
            change  = 0.1

        _panic_index   = int(p_score * 100)
        _reality_score = int((1 - abs(change)) * 100)
        _gap           = abs(_panic_index - _reality_score)

        city_analysis.append({
            "City":    city,
            "Panic":   _panic_index,
            "Reality": _reality_score,
            "Gap":     _gap,
        })

    return (
        pd.DataFrame(city_analysis)
        .sort_values(by="Panic", ascending=False)
        .reset_index(drop=True)
    )