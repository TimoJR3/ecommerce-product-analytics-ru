"""Generate a small deterministic events sample for dbt CI runs.

Synthetic data with the same schema as data/processed/events_clean.parquet.
It deliberately includes edge cases the models must handle: events without
user_session, out-of-order cart/purchase, sessions split by a >30 min gap,
repeat buyers across months and zero-price events.
"""

from pathlib import Path

import numpy as np
import pandas as pd

OUTPUT = Path(__file__).with_name("sample_events.csv")
BRANDS = ["runail", "irisk", "masura", "grattol", None]
CATEGORIES = [None, "appliances.environment.vacuum", "stationery.cartrige", "furniture.bathroom.bath"]


def main(seed: int = 2020) -> None:
    rng = np.random.default_rng(seed)
    rows = []
    start = pd.Timestamp("2019-10-01")
    for user_id in range(1, 121):
        for session_number in range(rng.integers(1, 5)):
            session_start = start + pd.Timedelta(minutes=int(rng.integers(0, 150 * 24 * 60)))
            missing_session = rng.random() < 0.08
            session_id = "" if missing_session else f"s{user_id}_{session_number}"
            product_id = int(rng.integers(1000, 1040))
            category = rng.integers(0, len(CATEGORIES))
            price = float(rng.choice([0.0, 2.5, 5.97, 11.9, 34.0], p=[0.03, 0.3, 0.3, 0.27, 0.1]))
            steps = ["view"] * int(rng.integers(1, 4))
            if rng.random() < 0.35:
                steps.append("cart")
                if rng.random() < 0.5:
                    steps.append("purchase")
            if rng.random() < 0.05:
                steps.insert(0, "cart")  # out-of-order event before the first view
            offset = 0
            for step in steps:
                offset += int(rng.integers(1, 12))
                if missing_session and rng.random() < 0.2:
                    offset += 45  # inactivity gap that must split a derived session
                rows.append(
                    {
                        "event_time": session_start + pd.Timedelta(minutes=offset),
                        "event_type": step,
                        "product_id": product_id,
                        "category_id": int(2000 + category),
                        "category_code": CATEGORIES[category],
                        "brand": BRANDS[int(rng.integers(0, len(BRANDS)))],
                        "price": price,
                        "user_id": user_id,
                        "user_session": session_id,
                    }
                )
    events = pd.DataFrame(rows).sort_values(["event_time", "user_id"]).reset_index(drop=True)
    events.to_csv(OUTPUT, index=False)
    print(f"{len(events)} events -> {OUTPUT.name}")


if __name__ == "__main__":
    main()
