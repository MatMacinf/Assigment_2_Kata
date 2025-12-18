# coupon.py
from datetime import datetime
from python_super_market.model_objects import Discount
from .offers_strategy import OfferStrategy


class CouponStrategy(OfferStrategy):
    def __init__(self, product, required_qty, discounted_qty, percent_discount, valid_from, valid_to):
        self.product = product
        self.required_qty = required_qty
        self.discounted_qty = discounted_qty
        self.percent_discount = percent_discount
        self.valid_from = valid_from
        self.valid_to = valid_to
        self.redeemed = False

    def calculate(self, product, quantity, unit_price, argument=None):
        if self.redeemed:
            return None

        now = datetime.now()
        if not (self.valid_from <= now <= self.valid_to):
            return None

        if argument and isinstance(argument, dict) and 'product_quantities' in argument:
            product_quantities = argument.get('product_quantities', {})
            catalog = argument.get('catalog')

            if not catalog:
                return None

            qty_in_cart = product_quantities.get(self.product, 0)
            actual_unit_price = catalog.unit_price(self.product)
        else:
            qty_in_cart = quantity if product == self.product else 0
            actual_unit_price = unit_price

        if qty_in_cart < self.required_qty:
            return None

        discount_qty = min(self.discounted_qty, qty_in_cart - self.required_qty)
        if discount_qty <= 0:
            return None

        discount_amount = discount_qty * actual_unit_price * self.percent_discount / 100.0
        self.redeemed = True

        return Discount(
            self.product,
            f"Coupon {self.percent_discount}% off",
            discount_amount
        )