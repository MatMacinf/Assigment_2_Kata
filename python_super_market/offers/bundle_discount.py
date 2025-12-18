from python_super_market.model_objects import Discount
from .offers_strategy import OfferStrategy

class BundleDiscountStrategy(OfferStrategy):
    def __init__(self, bundle_products=None, percent_discount=10.0):
        self.bundle_products = bundle_products or {}
        self.percent_discount = percent_discount

    def calculate(self, product, quantity, unit_price, argument=None):

        if not argument or not isinstance(argument, dict):
            return None
        product_quantities = argument.get('product_quantities', {})
        catalog = argument.get('catalog')
        offer_argument = argument.get('offer_argument', {})

        if not self.bundle_products:
            print("ERROR: No bundle products defined")
            return None

        if not catalog:
            print("ERROR: No catalog provided")
            return None

        bundle_counts = []
        for bundle_product, required_qty in self.bundle_products.items():
            qty_in_cart = product_quantities.get(bundle_product, 0)
            print(f"  {bundle_product.name}: {qty_in_cart} in cart, {required_qty} required")

            if required_qty > 0:
                qty_in_cart_int = int(float(qty_in_cart))
                required_qty_int = int(float(required_qty))
                available_bundles = qty_in_cart_int // required_qty_int
                bundle_counts.append(available_bundles)
                print(f"    -> {available_bundles} complete bundles possible")

        print(f"Bundle counts: {bundle_counts}")

        if not bundle_counts:
            return None

        num_bundles = min(bundle_counts)

        if num_bundles == 0:
            return None

        total_bundle_price = 0.0
        for bundle_product, required_qty in self.bundle_products.items():
            try:
                product_price = catalog.unit_price(bundle_product)
                total_bundle_price += product_price * float(required_qty)
            except Exception as e:
                return None

        discount_amount = total_bundle_price * self.percent_discount / 100.0 * num_bundles
        bundle_names = " + ".join([p.name for p in self.bundle_products.keys()])

        return Discount(
            product=None,
            description=f"{bundle_names} bundle {self.percent_discount}% off",
            amount=discount_amount
        )
