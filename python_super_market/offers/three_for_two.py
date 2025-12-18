from python_super_market.model_objects import Discount
from .offers_strategy import OfferStrategy

class ThreeForTwoStrategy(OfferStrategy):
    def calculate(self, product, quantity, unit_price, argument):
        quantity_int = int(quantity)
        if quantity_int < 3:
            return None

        groups = quantity_int // 3
        discount_amount = groups * unit_price

        return Discount(product, "3 for 2", discount_amount)
