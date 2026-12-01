
import sqlite3
from pathlib import Path
import pandas as pd

DB = Path(__file__).resolve().parent.parent / "data" / "smartsignal.db"
HORIZONS = (5, 10, 20)

def expected_group(n):
    if n <= 20:
        return "NGAN_1_20"
    elif n <= 60:
        return "TRUNG_21_60"
    return "DAI_TREN_60"

def audit(db=DB):
    db = Path(db)

    con = sqlite3.connect(
        f"file:{db.resolve().as_posix()}?mode=ro",
        uri=True
    )

    try:
        events = pd.read_sql_query(
            "SELECT * FROM academy_evaluations ORDER BY symbol, event_id",
            con
        )

        bars = pd.read_sql_query(
            """
            SELECT symbol, trading_date, close
            FROM daily_bars
            ORDER BY symbol, trading_date
            """,
            con
        )

        if events.empty:
            raise ValueError("No D4 records")

        required_cols = {
            "duration_sessions",
            "duration_group",
            "outcome_5d",
            "outcome_10d",
            "outcome_20d"
        }

        missing_cols = required_cols - set(events.columns)

        if missing_cols:
            raise ValueError(f"Missing D4 columns: {missing_cols}")

        date_maps = {
            symbol: {
                date: i for i, date in enumerate(group["trading_date"])
            }
            for symbol, group in bars.groupby("symbol")
        }

        date_rows = {
            symbol: group.reset_index(drop=True)
            for symbol, group in bars.groupby("symbol")
        }

        errors = []

        for e in events.itertuples(index=False):
            mp = date_maps[e.symbol]
            g = date_rows[e.symbol]

            if e.status_date < e.available_date:
                errors.append((e.event_id, "invalid chronology"))

            # Kiem tra so phien va nhom thoi han
            if e.start_date not in mp or e.status_date not in mp:
                errors.append((e.event_id, "missing duration date"))
            else:
                duration = mp[e.status_date] - mp[e.start_date] + 1

                if duration < 1:
                    errors.append((e.event_id, "invalid duration"))
                elif (
                    int(e.duration_sessions) != duration
                    or e.duration_group != expected_group(duration)
                ):
                    errors.append((e.event_id, "wrong duration group"))

            if e.latest_status != "CONFIRMED" and e.eligible == 1:
                errors.append((e.event_id, "eligible non-confirmed"))

            if e.eligible == 1 and e.direction not in ("UP", "DOWN"):
                errors.append((e.event_id, "invalid direction"))

            if e.eligible == 1 and e.entry_date != e.status_date:
                errors.append((e.event_id, "wrong entry date"))

            if e.eligible == 1:
                if e.entry_date not in mp:
                    errors.append((e.event_id, "missing entry date"))
                else:
                    ix = mp[e.entry_date]
                    price = float(g.at[ix, "close"])

                    if abs(float(e.entry_close) - price) > 1e-7:
                        errors.append((e.event_id, "entry price mismatch"))

            for h in HORIZONS:
                state = getattr(e, f"outcome_{h}d")
                ret = getattr(e, f"return_{h}d_pct")
                end_date = getattr(e, f"exit_{h}d_date")

                if pd.notna(ret):
                    if e.eligible != 1 or e.entry_date not in mp:
                        errors.append(
                            (e.event_id, f"{h}d return without valid entry")
                        )
                        continue

                    ix = mp[e.entry_date]

                    if ix + h >= len(g):
                        errors.append(
                            (e.event_id, f"{h}d horizon beyond data")
                        )
                        continue

                    expected_date = g.at[ix + h, "trading_date"]

                    if end_date != expected_date:
                        errors.append(
                            (e.event_id, f"{h}d wrong exit date")
                        )

                    end_close = float(g.at[ix + h, "close"])
                    direction = 1 if e.direction == "UP" else -1

                    expected_return = (
                        end_close / float(e.entry_close) - 1
                    ) * 100 * direction

                    if abs(float(ret) - expected_return) > 1e-7:
                        errors.append(
                            (e.event_id, f"{h}d incorrect return")
                        )

                elif (
                    e.eligible == 1
                    and e.entry_date in mp
                    and len(g) - mp[e.entry_date] - 1 < h
                    and state != "CENSORED"
                ):
                    errors.append(
                        (e.event_id, f"{h}d missing CENSORED")
                    )

        missing = con.execute("""
            SELECT COUNT(*)
            FROM pattern_events p
            LEFT JOIN academy_evaluations a
            ON p.event_id = a.event_id
            WHERE a.event_id IS NULL
        """).fetchone()[0]

        orphan = con.execute("""
            SELECT COUNT(*)
            FROM academy_evaluations a
            LEFT JOIN pattern_events p
            ON a.event_id = p.event_id
            WHERE p.event_id IS NULL
        """).fetchone()[0]

        duplicate = con.execute("""
            SELECT COUNT(*) - COUNT(DISTINCT event_id)
            FROM academy_evaluations
        """).fetchone()[0]

        original = con.execute(
            "SELECT COUNT(*) FROM pattern_events"
        ).fetchone()[0]

        print("\nSMARTSIGNAL - DAY 4 AUDIT")
        print(f"Events: {len(events)} | Original patterns: {original}")
        print(
            f"Missing: {missing} | Orphan: {orphan} "
            f"| Duplicate: {duplicate} "
            f"| Horizon/date/return/duration issues: {len(errors)}"
        )

        for error in errors[:10]:
            print(error)

        passed = (
            len(errors) == 0
            and missing == 0
            and orphan == 0
            and duplicate == 0
        )

        print("KET LUAN:", "PASS" if passed else "FAIL")

        if not passed:
            raise SystemExit(1)

    finally:
        con.close()

if __name__ == "__main__":
    audit()
