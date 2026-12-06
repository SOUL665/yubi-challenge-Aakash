import calendar
from datetime import date
from decimal import Decimal, getcontext
from typing import List, Tuple
from src.models import BondSpec, DayCountConvention, PricingResult

getcontext().prec = 28

def _add_months(start_date: date, months: int) -> date:
    month = start_date.month - 1 + months
    year = start_date.year + month // 12
    month = month % 12 + 1
    day = min(start_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)

def year_fraction(d1: date, d2: date, convention: DayCountConvention) -> Decimal:
    if d2 <= d1:
        return Decimal("0")
    if convention == DayCountConvention.THIRTY_360:
        d1_day = min(d1.day, 30)
        d2_day = 30 if (d2.day == 31 and d1_day == 30) else d2.day
        days = (360 * (d2.year - d1.year)) + (30 * (d2.month - d1.month)) + (d2_day - d1_day)
        return Decimal(days) / Decimal("360")
    actual_days = Decimal((d2 - d1).days)
    if convention == DayCountConvention.ACT_360:
        return actual_days / Decimal("360")
    if convention == DayCountConvention.ACT_365:
        return actual_days / Decimal("365")
    if convention == DayCountConvention.ACT_ACT:
        days_in_year = Decimal("366") if calendar.isleap(d1.year) else Decimal("365")
        return actual_days / days_in_year
    raise ValueError(f"Unsupported day count convention: {convention}")

def generate_cash_flows(bond: BondSpec, settlement_date: date) -> Tuple[List[Tuple[date, Decimal]], Decimal]:
    if settlement_date >= bond.maturity_date:
        return [], Decimal("0")
    if bond.frequency == 0 or bond.coupon_rate == Decimal("0"):
        return [(bond.maturity_date, bond.face_value)], Decimal("0")
    months_step = 12 // bond.frequency
    schedule: List[date] = []
    current = bond.maturity_date
    while current > bond.issue_date:
        schedule.append(current)
        current = _add_months(current, -months_step)
    schedule.reverse()
    prev_coupon_date = bond.issue_date
    future_flows: List[Tuple[date, Decimal]] = []
    for pay_date in schedule:
        if pay_date <= settlement_date:
            prev_coupon_date = pay_date
        else:
            period_start = prev_coupon_date if not future_flows else future_flows[-1][0]
            alpha = year_fraction(period_start, pay_date, bond.day_count)
            coupon_amt = bond.face_value * bond.coupon_rate * alpha
            if pay_date == bond.maturity_date:
                coupon_amt += bond.face_value
            future_flows.append((pay_date, coupon_amt))
    accrued_alpha = year_fraction(prev_coupon_date, settlement_date, bond.day_count)
    accrued_interest = bond.face_value * bond.coupon_rate * accrued_alpha
    return future_flows, accrued_interest

def price_bond(bond: BondSpec, settlement_date: date, ytm: Decimal) -> PricingResult:
    if settlement_date >= bond.maturity_date:
        raise ValueError("Settlement date must be strictly prior to maturity date.")
    flows, accrued = generate_cash_flows(bond, settlement_date)
    freq = Decimal(bond.frequency if bond.frequency > 0 else 1)
    if Decimal("1") + (ytm / freq) <= Decimal("0"):
        raise ValueError("Yield leads to non-positive discount base.")
    dirty_price = Decimal("0")
    weighted_pv = Decimal("0")
    for pay_date, cf in flows:
        t_years = year_fraction(settlement_date, pay_date, bond.day_count)
        periods = t_years * freq
        discount_factor = Decimal(str((float(Decimal("1") + ytm / freq)) ** (-float(periods))))
        pv = cf * discount_factor
        dirty_price += pv
        weighted_pv += t_years * pv
    clean_price = dirty_price - accrued
    macaulay_dur = weighted_pv / dirty_price if dirty_price > 0 else Decimal("0")
    modified_dur = macaulay_dur / (Decimal("1") + (ytm / freq))
    dv01 = dirty_price * modified_dur * Decimal("0.0001")
    elasticity = -modified_dur * ytm
    quant = Decimal("0.000001")
    return PricingResult(
        bond_id=bond.bond_id,
        clean_price=clean_price.quantize(quant),
        dirty_price=dirty_price.quantize(quant),
        accrued_interest=accrued.quantize(quant),
        macaulay_duration=macaulay_dur.quantize(quant),
        modified_duration=modified_dur.quantize(quant),
        dv01=dv01.quantize(quant),
        price_elasticity=elasticity.quantize(quant),
    )