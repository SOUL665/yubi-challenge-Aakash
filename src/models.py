from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum

class DayCountConvention(str, Enum):
    THIRTY_360 = "30/360"
    ACT_360 = "ACT/360"
    ACT_365 = "ACT/365"
    ACT_ACT = "ACT/ACT"

@dataclass(frozen=True)
class BondSpec:
    bond_id: str
    face_value: Decimal
    coupon_rate: Decimal
    frequency: int
    issue_date: date
    maturity_date: date
    day_count: DayCountConvention = DayCountConvention.THIRTY_360

@dataclass(frozen=True)
class PricingResult:
    bond_id: str
    clean_price: Decimal
    dirty_price: Decimal
    accrued_interest: Decimal
    macaulay_duration: Decimal
    modified_duration: Decimal
    dv01: Decimal
    price_elasticity: Decimal