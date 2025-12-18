from python_super_market.model_objects import Discount
from .offers_strategy import OfferStrategy


class TwoForAmountStrategy(OfferStrategy):

    def calculate(self, product, quantity, unit_price, argument):
        quantity_int = int(quantity)
        if quantity_int < 2:
            return None

        groups = quantity_int // 2
        remainder = quantity_int % 2

        normal_price = quantity * unit_price
        discounted_price = groups * argument + remainder * unit_price

        return Discount(
            product,
            f"2 for {argument}",
            normal_price - discounted_price
        )
