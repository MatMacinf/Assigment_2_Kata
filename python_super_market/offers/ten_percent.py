from python_super_market.model_objects import Discount
from .offers_strategy import OfferStrategy


class TenPercentDiscountStrategy(OfferStrategy):

    def calculate(self, product, quantity, unit_price, argument):
        discount_amount = quantity * unit_price * argument / 100.0

        return Discount(
            product,
            f"{argument}% off",
            discount_amount
        )
