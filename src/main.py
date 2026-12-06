import random
import statistics
import time
from datetime import date, timedelta
from decimal import Decimal
from src.engine import price_bond
from src.models import BondSpec, DayCountConvention

def run_benchmark(num_bonds: int = 10_000) -> None:
    random.seed(42)
    conventions = list(DayCountConvention)
    settlement = date(2026, 12, 6)
    portfolio = []
    for i in range(num_bonds):
        years = random.randint(1, 30)
        bond = BondSpec(
            bond_id=f"YUBI-BOND-{i:05d}",
            face_value=Decimal("1000.00"),
            coupon_rate=Decimal(str(round(random.uniform(0.0, 0.12), 4))),
            frequency=random.choice([0, 1, 2, 4]),
            issue_date=date(2024, 1, 1),
            maturity_date=settlement + timedelta(days=365 * years),
            day_count=random.choice(conventions),
        )
        ytm = Decimal(str(round(random.uniform(-0.01, 0.15), 4)))
        portfolio.append((bond, ytm))
    latencies_us = []
    sample_results = []
    t0_total = time.perf_counter()
    for idx, (bond, ytm) in enumerate(portfolio):
        t0 = time.perf_counter()
        res = price_bond(bond, settlement, ytm)
        t1 = time.perf_counter()
        latencies_us.append((t1 - t0) * 1_000_000)
        if idx < 3:
            sample_results.append(res)
    total_sec = time.perf_counter() - t0_total
    latencies_us.sort()
    p50 = statistics.median(latencies_us)
    p95 = latencies_us[int(0.95 * num_bonds)]
    p99 = latencies_us[int(0.99 * num_bonds)]
    throughput = num_bonds / total_sec
    print("=== Yubi High-Precision Bond Pricing Engine ===")
    print(f"Bonds Priced : {num_bonds}")
    print(f"Total Time   : {total_sec:.4f} s")
    print(f"Throughput   : {throughput:,.0f} bonds/sec")
    print(f"Latency p50  : {p50:.2f} us | p95: {p95:.2f} us | p99: {p99:.2f} us\n")
    for r in sample_results:
        print(f"{r.bond_id} | Clean: {r.clean_price} | Dirty: {r.dirty_price} | Accrued: {r.accrued_interest} | ModDur: {r.modified_duration} | DV01: {r.dv01} | Elasticity: {r.price_elasticity}")

if __name__ == "__main__":
    run_benchmark(10_000)