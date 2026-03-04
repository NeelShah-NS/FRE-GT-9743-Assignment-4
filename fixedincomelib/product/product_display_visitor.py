from __future__ import annotations
from atexit import register
from typing import Any, Dict, List, Tuple
import pandas as pd
from functools import singledispatchmethod
from fixedincomelib.product.product_interfaces import Product, ProductVisitor
from fixedincomelib.product.product_portfolio import ProductPortfolio
from fixedincomelib.product.linear_products import (
    ProductBulletCashflow,
    ProductFixedAccrued,
    ProductOvernightIndexCashflow,
    ProductRFRSwap,
)


class ProductDisplayVisitor(ProductVisitor):

    def __init__(self) -> None:
        super().__init__()
        self.nvps_ = []

    @singledispatchmethod
    def visit(self, product: Product):
        raise NotImplementedError(f"No visitor for {Product._product_type}")

    def display(self) -> pd.DataFrame:
        return pd.DataFrame(self.nvps_, columns=["Name", "Value"])

    @visit.register
    def _(self, product: ProductBulletCashflow):
        self.nvps_.append(("TYPE", product.product_type))
        self.nvps_.append(("CURRENCY", product.currency.value_str))
        self.nvps_.append(("NOTIONAL", product.notional))
        self.nvps_.append(("LONG_OR_SHORT", product.long_or_short.to_string()))
        self.nvps_.append(("TERMINATION_DATE", product.termination_date.ISO()))
        self.nvps_.append(("PAYMENT_DATE", product.payment_date.ISO()))
        return None

    @visit.register
    def _(self, product: ProductFixedAccrued):
        self.nvps_.append(("TYPE", product.product_type))
        self.nvps_.append(("CURRENCY", product.currency.value_str))
        self.nvps_.append(("NOTIONAL", product.notional))
        self.nvps_.append(("LONG_OR_SHORT", product.long_or_short.to_string()))
        self.nvps_.append(("EFFECTIVE_DATE", product.effective_date.ISO()))
        self.nvps_.append(("TERMINATION_DATE", product.termination_date.ISO()))
        self.nvps_.append(("PAYMENT_DATE", product.payment_date.ISO()))
        self.nvps_.append(("ACCRUAL_BASIS", product.accrual_basis.value_str))
        self.nvps_.append(("BUSINESS_DAY_CONVENTION", product.business_day_convention.value_str))
        self.nvps_.append(("HOLIDAY_CONVENTION", product.holiday_convention.value_str))
        self.nvps_.append(("ACCRUED", product.accrued))
        return None

    @visit.register
    def _(self, product: ProductOvernightIndexCashflow):
        self.nvps_.append(("TYPE", product.product_type))
        self.nvps_.append(("CURRENCY", product.currency.value_str))
        self.nvps_.append(("NOTIONAL", product.notional))
        self.nvps_.append(("LONG_OR_SHORT", product.long_or_short.to_string()))
        self.nvps_.append(("EFFECTIVE_DATE", product.effective_date.ISO()))
        self.nvps_.append(("TERMINATION_DATE", product.termination_date.ISO()))
        self.nvps_.append(("PAYMENT_DATE", product.payment_date.ISO()))
        self.nvps_.append(("ON_INDEX", getattr(product, "on_index_str_", product.on_index.name())))
        self.nvps_.append(("SPREAD", product.spread))
        self.nvps_.append(("COMPOUNDING_METHOD", product.compounding_method.to_string()))
        return None

    @visit.register
    def _(self, product: ProductRFRSwap):
        self.nvps_.append(("TYPE", product.product_type))
        self.nvps_.append(("CURRENCY", product.currency.value_str))
        self.nvps_.append(("NOTIONAL", product.notional))
        self.nvps_.append(("LONG_OR_SHORT", product.long_or_short.to_string()))
        self.nvps_.append(("EFFECTIVE_DATE", product.effective_date.ISO()))
        self.nvps_.append(("TERMINATION_DATE", product.termination_date.ISO()))

        tt = product.term_or_termination_date
        if hasattr(tt, "is_term") and tt.is_term():
            self.nvps_.append(("TERM_OR_TERMINATION_DATE", str(tt.get_term())))
        else:
            self.nvps_.append(("TERM_OR_TERMINATION_DATE", tt.get_date().ISO() if hasattr(tt, "get_date") else str(tt)))

        self.nvps_.append(("PAYMENT_OFFSET", str(product.pay_offset)))
        self.nvps_.append(("ON_INDEX", getattr(product, "on_index_str_", product.on_index.name())))
        self.nvps_.append(("FIXED_RATE", product.fixed_rate))
        self.nvps_.append(("SPREAD", product.spread))
        self.nvps_.append(("PAY_OR_REC", product.pay_or_rec.to_string()))
        self.nvps_.append(("ACCRUAL_PERIOD", str(product.accrual_period)))
        self.nvps_.append(("FLOATING_LEG_ACCRUAL_PERIOD", str(product.floating_leg_accrual_period)))
        self.nvps_.append(("ACCRUAL_BASIS", product.accrual_basis.value_str))
        self.nvps_.append(("PAY_BUSINESS_DAY_CONVENTION", product.pay_business_day_convention.value_str))
        self.nvps_.append(("PAY_HOLIDAY_CONVENTION", product.pay_holiday_convention.value_str))
        self.nvps_.append(("COMPOUNDING_METHOD", product.compounding_method.to_string()))
        self.nvps_.append(("NUM_FLOATING_CASHFLOWS", product.floating_leg_.num_cashflows()))
        self.nvps_.append(("NUM_FIXED_CASHFLOWS", product.fixed_leg_.num_cashflows()))
        self.nvps_.append(("FLOATING_LEG_CF0_NOTIONAL", product.floating_leg_cash_flow(0).notional))
        self.nvps_.append(("FIXED_LEG_CF0_NOTIONAL", product.fixed_leg_cash_flow(0).notional))
        return None
