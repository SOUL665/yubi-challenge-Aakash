from datetime import date
from decimal import Decimal
import pytest
from src.engine import price_bond
from src.models import BondSpec, DayCountConvention

def test_par_bond_invariant():
    bond = BondSpec("PAR-TEST", Decimal("1000"), Decimal("0.08"), 2, date(2025, 1, 1), date(2030, 1, 1), DayCountConvention.THIRTY_360)
    res = price_bond(bond, date(2026, 1, 1), Decimal("0.08"))
    assert abs(res.clean_price - Decimal("1000.000000")) < Decimal("0.01")
    assert res.accrued_interest == Decimal("0.000000")

def test_clean_dirty_accrued_identity():
    bond = BondSpec("DIRTY-CLEAN", Decimal("1000"), Decimal("0.06"), 2, date(2025, 1, 1), date(2028, 1, 1), DayCountConvention.THIRTY_360)
    res = price_bond(bond, date(2026, 4, 1), Decimal("0.05"))
    assert res.dirty_price == res.clean_price + res.accrued_interest
    assert res.accrued_interest > Decimal("0")

def test_zero_coupon_macaulay_duration_equals_maturity():
    bond = BondSpec("ZERO-COUPON", Decimal("1000"), Decimal("0.0"), 0, date(2025, 1, 1), date(2030, 1, 1), DayCountConvention.THIRTY_360)
    res = price_bond(bond, date(2026, 1, 1), Decimal("0.05"))
    assert abs(res.macaulay_duration - Decimal("4.000000")) < Decimal("0.001")
    assert res.accrued_interest == Decimal("0")

def test_price_yield_monotonicity_and_negative_yield():
    bond = BondSpec("MONO-TEST", Decimal("100"), Decimal("0.04"), 2, date(2025, 1, 1), date(2029, 1, 1))
    p_neg = price_bond(bond, date(2026, 6, 1), Decimal("-0.005")).dirty_price
    p_low = price_bond(bond, date(2026, 6, 1), Decimal("0.030")).dirty_price
    p_high = price_bond(bond, date(2026, 6, 1), Decimal("0.090")).dirty_price
    assert p_neg > p_low > p_high

def test_invalid_settlement_raises():
    bond = BondSpec("EXPIRED", Decimal("100"), Decimal("0.05"), 1, date(2020, 1, 1), date(2025, 1, 1))
    with pytest.raises(ValueError):
        price_bond(bond, date(2025, 1, 1), Decimal("0.05"))