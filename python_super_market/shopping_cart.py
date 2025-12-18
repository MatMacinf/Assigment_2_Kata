from model_objects import ProductQuantity, SpecialOfferType
from offers.registry import get_strategy


class ShoppingCart:
    def __init__(self):
        self._product_quantities = {}

    @property
    def items(self):
        return [
            ProductQuantity(product, quantity)
            for product, quantity in self._product_quantities.items()
        ]

    def add_item(self, product):
        self.add_item_quantity(product, 1.0)

    def add_item_quantity(self, product, quantity):
        self._product_quantities[product] = (
                self._product_quantities.get(product, 0.0) + quantity
        )

    def handle_offers(self, receipt, offers, catalog):
        for product, quantity in self._product_quantities.items():
            offer = offers.get(product)
            if not offer:
                continue

            strategy = get_strategy(offer.offer_type, offer.argument)
            if not strategy:
                continue

            unit_price = catalog.unit_price(product)

            if offer.offer_type.value == SpecialOfferType.BUNDLE.value:
                discount = strategy.calculate(
                    product=product,
                    quantity=quantity,
                    unit_price=unit_price,
                    argument={
                        'product_quantities': self._product_quantities,
                        'catalog': catalog,
                        'offer_argument': offer.argument
                    }
                )
            elif offer.offer_type.value == SpecialOfferType.COUPON.value:
                discount = strategy.calculate(
                    product=product,
                    quantity=quantity,
                    unit_price=unit_price,
                    argument={
                        'product_quantities': self._product_quantities,
                        'catalog': catalog,
                        'offer_argument': offer.argument
                    }
                )
            else:
                discount = strategy.calculate(
                    product=product,
                    quantity=quantity,
                    unit_price=unit_price,
                    argument=offer.argument
                )

            if discount:
                receipt.add_discount(discount)