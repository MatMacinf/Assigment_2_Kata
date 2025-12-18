from abc import ABC, abstractmethod

# strategy pattern to apply various discounts
class OfferStrategy(ABC):
    @abstractmethod
    def calculate(self, product, quantity, unit_price, argument):
        pass