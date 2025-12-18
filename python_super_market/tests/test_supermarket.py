import unittest

from python_super_market.model_objects import  Product, SpecialOfferType, ProductUnit
from python_super_market.offers.bundle_discount import BundleDiscountStrategy
from python_super_market.shopping_cart import ShoppingCart
from python_super_market.teller import Teller
from python_super_market.tests.fake_catalog import FakeCatalog
from datetime import datetime, timedelta


class SupermarketTest(unittest.TestCase):

    def setUp(self):
        self.catalog = FakeCatalog()
        self.teller = Teller(self.catalog)

        self.toothbrush = Product("toothbrush", ProductUnit.EACH)
        self.toothpaste = Product("toothpaste", ProductUnit.EACH)
        self.apples = Product("apples", ProductUnit.KILO)
        self.rice = Product("rice", ProductUnit.KILO)
        self.beer = Product("beer", ProductUnit.EACH)

        self.catalog.add_product(self.toothbrush, 0.99)
        self.catalog.add_product(self.toothpaste, 1.79)
        self.catalog.add_product(self.apples, 1.99)
        self.catalog.add_product(self.rice, 2.50)
        self.catalog.add_product(self.beer, 1.20)

    # ---------------- BASIC TESTS ----------------

    def test_single_item_no_offer(self):
        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 1)

        receipt = self.teller.checks_out_articles_from(cart)

        self.assertEqual(1, len(receipt.items))
        self.assertEqual(0, len(receipt.discounts))
        self.assertAlmostEqual(0.99, receipt.total_price(), places=2)

    def test_multiple_items_no_offer(self):
        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 2)
        cart.add_item_quantity(self.apples, 1.5)

        receipt = self.teller.checks_out_articles_from(cart)
        expected = 2 * 0.99 + 1.5 * 1.99
        self.assertAlmostEqual(expected, receipt.total_price(), places=2)

    # ---------------- TEN PERCENT DISCOUNT ----------------

    def test_ten_percent_discount_applied(self):
        self.teller.add_special_offer(
            SpecialOfferType.TEN_PERCENT_DISCOUNT,
            self.toothbrush,
            10.0
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 2)

        receipt = self.teller.checks_out_articles_from(cart)

        self.assertEqual(1, len(receipt.discounts))
        discount = receipt.discounts[0]
        self.assertAlmostEqual(0.198, discount.amount, places=3)

    def test_ten_percent_discount_not_applied_to_other_products(self):
        self.teller.add_special_offer(
            SpecialOfferType.TEN_PERCENT_DISCOUNT,
            self.toothbrush,
            10.0
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.apples, 2.5)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual([], receipt.discounts)

    # ---------------- THREE FOR TWO ----------------

    def test_three_for_two_exact_quantity(self):
        self.teller.add_special_offer(
            SpecialOfferType.THREE_FOR_TWO,
            self.beer,
            0
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.beer, 3)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(1, len(receipt.discounts))
        self.assertAlmostEqual(1.20, receipt.discounts[0].amount, places=2)

    def test_three_for_two_with_extra_items(self):
        self.teller.add_special_offer(
            SpecialOfferType.THREE_FOR_TWO,
            self.beer,
            0
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.beer, 4)

        receipt = self.teller.checks_out_articles_from(cart)
        expected_total = 3 * 1.20  # pay for 3
        self.assertAlmostEqual(expected_total, receipt.total_price(), places=2)

    # ---------------- TWO FOR AMOUNT ----------------

    def test_two_for_amount_applied(self):
        self.teller.add_special_offer(
            SpecialOfferType.TWO_FOR_AMOUNT,
            self.toothbrush,
            1.50
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 2)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(1, len(receipt.discounts))
        expected_total = 2 * 0.99 - 0.48  # normal price minus discount
        self.assertAlmostEqual(receipt.total_price(), expected_total, places=2)

    def test_two_for_amount_not_applied_for_one_item(self):
        self.teller.add_special_offer(
            SpecialOfferType.TWO_FOR_AMOUNT,
            self.toothbrush,
            1.50
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 1)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual([], receipt.discounts)

    # ---------------- FIVE FOR AMOUNT ----------------

    def test_five_for_amount_exact(self):
        self.teller.add_special_offer(
            SpecialOfferType.FIVE_FOR_AMOUNT,
            self.beer,
            5.00
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.beer, 5)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(1, len(receipt.discounts))
        self.assertAlmostEqual(5.00, receipt.total_price(), places=2)

    def test_five_for_amount_with_remainder(self):
        self.teller.add_special_offer(
            SpecialOfferType.FIVE_FOR_AMOUNT,
            self.beer,
            5.00
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.beer, 6)

        receipt = self.teller.checks_out_articles_from(cart)
        expected = 5.00 + 1.20
        self.assertAlmostEqual(expected, receipt.total_price(), places=2)

    # ---------------- MIXED OFFERS ----------------

    def test_mixed_cart_multiple_offers(self):
        self.teller.add_special_offer(
            SpecialOfferType.THREE_FOR_TWO,
            self.beer,
            0
        )
        self.teller.add_special_offer(
            SpecialOfferType.TEN_PERCENT_DISCOUNT,
            self.apples,
            10.0
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.beer, 3)
        cart.add_item_quantity(self.apples, 2.0)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(2, len(receipt.items))
        self.assertEqual(2, len(receipt.discounts))

    # ---------------- EDGE CASES ----------------

    def test_zero_quantity_cart(self):
        cart = ShoppingCart()
        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(0, len(receipt.items))
        self.assertEqual(0, len(receipt.discounts))
        self.assertEqual(0, receipt.total_price())

    # ---------------- BUNDLE DISCOUNT ----------------

    def test_bundle_discount_applied(self):
        self.teller.add_special_offer(
            SpecialOfferType.BUNDLE,
            self.toothbrush,
            {
                "products": {self.toothbrush: 1, self.toothpaste: 1},
                "discount_percent": 10.0
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 1)
        cart.add_item_quantity(self.toothpaste, 1)

        receipt = self.teller.checks_out_articles_from(cart)

        self.assertEqual(1, len(receipt.discounts))
        discount = receipt.discounts[0]
        self.assertAlmostEqual(0.278, discount.amount, places=3)

    def test_bundle_discount_multiple_complete_bundles(self):
        self.teller.add_special_offer(
            SpecialOfferType.BUNDLE,
            self.toothbrush,
            {
                "products": {self.toothbrush: 1, self.toothpaste: 1},
                "discount_percent": 10.0
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 3)  # 3 szczoteczki
        cart.add_item_quantity(self.toothpaste, 3)  # 3 pasty

        receipt = self.teller.checks_out_articles_from(cart)

        self.assertEqual(1, len(receipt.discounts))
        expected_discount = 0.834
        self.assertAlmostEqual(receipt.discounts[0].amount, expected_discount, places=3)

    def test_bundle_discount_incomplete_bundle(self):
        self.teller.add_special_offer(
            SpecialOfferType.BUNDLE,
            self.toothbrush,
            {
                "products": {self.toothbrush: 1, self.toothpaste: 1},
                "discount_percent": 10.0
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 1)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(0, len(receipt.discounts))

    def test_bundle_discount_with_extra_items(self):
        self.teller.add_special_offer(
            SpecialOfferType.BUNDLE,
            self.toothbrush,
            {
                "products": {self.toothbrush: 1, self.toothpaste: 1},
                "discount_percent": 10.0
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 2)
        cart.add_item_quantity(self.toothpaste, 1)
        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(1, len(receipt.discounts))

        expected_discount = 0.278
        self.assertAlmostEqual(receipt.discounts[0].amount, expected_discount, places=3)

    def test_bundle_discount_different_quantities(self):
        self.teller.add_special_offer(
            SpecialOfferType.BUNDLE,
            self.toothbrush,
            {
                "products": {self.toothbrush: 2, self.toothpaste: 1},
                "discount_percent": 20.0  #
            }
        )
        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 4)
        cart.add_item_quantity(self.toothpaste, 2)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(1, len(receipt.discounts))
        expected_discount = 1.508
        self.assertAlmostEqual(receipt.discounts[0].amount, expected_discount, places=3)

    def test_coupon_valid(self):
        valid_from = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        valid_to = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')

        self.teller.add_special_offer(
            SpecialOfferType.COUPON,
            self.toothbrush,
            {
                "product": self.toothbrush,
                "required_qty": 2,
                "discounted_qty": 1,
                "percent_discount": 50.0,
                "valid_from": valid_from,
                "valid_to": valid_to
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 3)  # Kup 2, 3-ci z 50% zniżką

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(1, len(receipt.discounts))
        self.assertAlmostEqual(receipt.discounts[0].amount, 0.495, places=3)

    def test_coupon_expired(self):
        valid_from = (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d')
        valid_to = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')

        self.teller.add_special_offer(
            SpecialOfferType.COUPON,
            self.toothbrush,
            {
                "product": self.toothbrush,
                "required_qty": 2,
                "discounted_qty": 1,
                "percent_discount": 50.0,
                "valid_from": valid_from,
                "valid_to": valid_to
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 3)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(0, len(receipt.discounts))

    def test_coupon_not_enough_quantity(self):
        """Test gdy nie ma wystarczającej ilości produktu dla kuponu"""
        valid_from = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        valid_to = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')

        self.teller.add_special_offer(
            SpecialOfferType.COUPON,
            self.toothbrush,
            {
                "product": self.toothbrush,
                "required_qty": 3,
                "discounted_qty": 1,
                "percent_discount": 50.0,
                "valid_from": valid_from,
                "valid_to": valid_to
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 2)  # Tylko 2, potrzebne 3

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(0, len(receipt.discounts))

    def test_loyalty_points_redeemed(self):
        """Test użycia punktów lojalnościowych"""
        # Dodaj ofertę lojalnościową tak jak każdą inną
        self.teller.add_special_offer(
            SpecialOfferType.LOYALTY,
            self.toothbrush,  # Produkt do którego przypisana jest oferta
            {
                'customer_id': 'customer_123',
                'points_available': 500,  # 500 punktów = 5 zł zniżki (100 pkt = 1 zł)
                'wants_to_redeem': True,
                'points_per_unit': 1.0,
                'redemption_rate': 100.0
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 10)  # 10 × 0.99 = 9.90 zł

        receipt = self.teller.checks_out_articles_from(cart)

        self.assertEqual(1, len(receipt.discounts))
        # 500 punktów / 100 = 5 zł zniżki
        self.assertAlmostEqual(receipt.discounts[0].amount, 5.0, places=2)
        self.assertEqual(receipt.discounts[0].description, "Loyalty points (500 pts)")

        # Całkowita cena: 9.90 - 5.00 = 4.90
        self.assertAlmostEqual(receipt.total_price(), 4.90, places=2)

    def test_loyalty_points_not_redeemed(self):
        """Test gdy klient nie chce używać punktów"""
        self.teller.add_special_offer(
            SpecialOfferType.LOYALTY,
            self.toothbrush,
            {
                'customer_id': 'customer_123',
                'points_available': 500,
                'wants_to_redeem': False,  # Nie chce używać punktów
                'points_per_unit': 1.0,
                'redemption_rate': 100.0
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 10)

        receipt = self.teller.checks_out_articles_from(cart)

        # Nie powinno być zniżki
        self.assertEqual(0, len(receipt.discounts))

    def test_loyalty_points_no_customer(self):
        """Test bez zdefiniowanego klienta"""
        self.teller.add_special_offer(
            SpecialOfferType.LOYALTY,
            self.toothbrush,
            {
                # Brak customer_id
                'points_available': 500,
                'wants_to_redeem': True
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 10)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(0, len(receipt.discounts))

    def test_loyalty_points_insufficient_for_purchase(self):
        """Test gdy punkty nie wystarczają na pełną zniżkę"""
        self.teller.add_special_offer(
            SpecialOfferType.LOYALTY,
            self.toothbrush,
            {
                'customer_id': 'customer_123',
                'points_available': 100,  # Tylko 100 pkt = 1 zł
                'wants_to_redeem': True,
                'redemption_rate': 100.0
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 10)  # 9.90 zł

        receipt = self.teller.checks_out_articles_from(cart)

        self.assertEqual(1, len(receipt.discounts))
        # Tylko 1 zł zniżki z 100 punktów
        self.assertAlmostEqual(receipt.discounts[0].amount, 1.0, places=2)
        self.assertEqual(receipt.discounts[0].description, "Loyalty points (100 pts)")


    def test_loyalty_points_different_redemption_rate(self):
        """Test z innym przelicznikiem punktów"""
        self.teller.add_special_offer(
            SpecialOfferType.LOYALTY,
            self.toothbrush,
            {
                'customer_id': 'customer_123',
                'points_available': 500,
                'wants_to_redeem': True,
                'redemption_rate': 50.0  # 50 pkt = 1 zł (bardziej wartościowe)
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 10)  # 9.90 zł

        receipt = self.teller.checks_out_articles_from(cart)

        # 500 punktów / 50 = 10 zł zniżki
        # Ale maksymalna zniżka to wartość zakupów (9.90 zł)
        self.assertEqual(1, len(receipt.discounts))
        self.assertAlmostEqual(receipt.discounts[0].amount, 9.90, places=2)

    def test_loyalty_points_anonymous_customer(self):
        """Test anonimowego klienta (bez ID)"""
        self.teller.add_special_offer(
            SpecialOfferType.LOYALTY,
            self.toothbrush,
            {
                'customer_id': '',  # Puste ID
                'points_available': 500,
                'wants_to_redeem': True
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 10)

        receipt = self.teller.checks_out_articles_from(cart)
        # Anonimowy klient nie dostaje zniżki
        self.assertEqual(0, len(receipt.discounts))

    def test_loyalty_points_zero_points(self):
        """Test gdy klient ma 0 punktów"""
        self.teller.add_special_offer(
            SpecialOfferType.LOYALTY,
            self.toothbrush,
            {
                'customer_id': 'customer_123',
                'points_available': 0,  # Zero punktów
                'wants_to_redeem': True
            }
        )

        cart = ShoppingCart()
        cart.add_item_quantity(self.toothbrush, 10)

        receipt = self.teller.checks_out_articles_from(cart)
        self.assertEqual(0, len(receipt.discounts))