"""Entry point.  GUI: python main.py   |   Headless batch: python main.py --batch 30 [--csv out.csv]"""
import argparse
from antidrone.config import Config


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, help="run N trials per scenario headless")
    ap.add_argument("--csv", help="save batch table to CSV")
    a = ap.parse_args()
    if a.batch:
        from antidrone.batch import run_batch, save_csv
        rows, cm = run_batch(Config(), a.batch)
        print(f"{'Scenario':28}{'Compl%':>8}{'Disr%':>8}{'Delay s':>9}{'MaxDev m':>10}{'Unsafe%':>9}{'Alarm%':>8}")
        for r in rows:
            print(f"{r['scenario']:28}{r['completion']:8.0f}{r['disruption']:8.0f}{r['delay']:9.1f}"
                  f"{r['max_dev']:10.0f}{r['safety']:9.0f}{r['alarm']:8.0f}")
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in cm.items()})
        if a.csv: save_csv(rows, a.csv)
    else:
        from qt_app import run
        run()


if __name__ == "__main__":
    main()
