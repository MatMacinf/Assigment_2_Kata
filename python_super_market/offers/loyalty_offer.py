# offers/loyalty_offer.py
from python_super_market.model_objects import Discount
from .offers_strategy import OfferStrategy


class LoyaltyOfferStrategy(OfferStrategy):
    """
    Uproszczony program lojalnościowy.
    Działa jak zwykła oferta przez teller.add_special_offer()
    """

    def calculate(self, product, quantity, unit_price, argument=None):
        if not argument or not isinstance(argument, dict):
            return None


        customer_id = argument.get('customer_id')
        points_available = argument.get('points_available', 0)
        wants_to_redeem = argument.get('wants_to_redeem', False)

        points_per_unit = argument.get('points_per_unit', 1.0)
        redemption_rate = argument.get('redemption_rate', 100.0)

        if not customer_id or not wants_to_redeem or points_available <= 0:
            return None

        max_discount_points = min(points_available, int(quantity * unit_price * redemption_rate))

        points_to_use = max_discount_points
        discount_amount = points_to_use / redemption_rate

        if discount_amount <= 0:
            return None

        return Discount(
            product=product,
            description=f"Loyalty points ({points_to_use} pts)",
            amount=discount_amount
        )