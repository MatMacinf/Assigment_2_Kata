# registry.py
from python_super_market.model_objects import SpecialOfferType
from .three_for_two import ThreeForTwoStrategy
from .two_for_amount import TwoForAmountStrategy
from .five_for_amount import FiveForAmountStrategy
from .ten_percent import TenPercentDiscountStrategy
from .bundle_discount import BundleDiscountStrategy
from .coupon import CouponStrategy
from .loyalty_offer import LoyaltyOfferStrategy  # Nowy import


def create_bundle_strategy(argument=None):
    if argument and isinstance(argument, dict):
        bundle_products = argument.get("products", {})
        discount_percent = argument.get("discount_percent", 10.0)
        return BundleDiscountStrategy(bundle_products, discount_percent)
    return BundleDiscountStrategy({})


def create_coupon_strategy(argument=None):
    if not argument or not isinstance(argument, dict):
        return CouponStrategy(None, 0, 0, 0, datetime.now(), datetime.now())

    from datetime import datetime
    valid_from = datetime.strptime(argument.get('valid_from', '2000-01-01'), '%Y-%m-%d')
    valid_to = datetime.strptime(argument.get('valid_to', '2100-01-01'), '%Y-%m-%d')

    return CouponStrategy(
        product=argument.get('product'),
        required_qty=argument.get('required_qty', 0),
        discounted_qty=argument.get('discounted_qty', 0),
        percent_discount=argument.get('percent_discount', 0.0),
        valid_from=valid_from,
        valid_to=valid_to
    )


def create_loyalty_strategy(argument=None):
    return LoyaltyOfferStrategy()


STRATEGY_CREATORS = {
    SpecialOfferType.THREE_FOR_TWO: lambda arg=None: ThreeForTwoStrategy(),
    SpecialOfferType.TWO_FOR_AMOUNT: lambda arg=None: TwoForAmountStrategy(),
    SpecialOfferType.FIVE_FOR_AMOUNT: lambda arg=None: FiveForAmountStrategy(),
    SpecialOfferType.TEN_PERCENT_DISCOUNT: lambda arg=None: TenPercentDiscountStrategy(),
    SpecialOfferType.BUNDLE: create_bundle_strategy,
    SpecialOfferType.COUPON: create_coupon_strategy,
    SpecialOfferType.LOYALTY: create_loyalty_strategy,
}


def get_strategy(offer_type, argument=None):
    creator = STRATEGY_CREATORS.get(offer_type)
    result = creator(argument) if creator else None
    return result