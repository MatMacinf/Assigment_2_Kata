from python_super_market.model_objects import Discount
from .offers_strategy import OfferStrategy


class FiveForAmountStrategy(OfferStrategy):

    def calculate(self, product, quantity, unit_price, argument):
        quantity_int = int(quantity)
        if quantity_int < 5:
            return None

        groups = quantity_int // 5
        remainder = quantity_int % 5

        normal_price = quantity * unit_price
        discounted_price = groups * argument + remainder * unit_price

        return Discount(
            product,
            f"5 for {argument}",
            normal_price - discounted_price
        )
