Shopping Cart – Testing, Refactoring, and New Features
1. Creating Tests
At the beginning of the work, the primary goal was to create tests for the existing promotion logic in order to achieve the highest possible test coverage before making any changes to the implementation.
The following basic test cases were added:
Shopping cart without any promotions
Ten percent discount
Three-for-two promotion
Two-for-amount promotion
Five-for-amount promotion
Shopping cart containing more than one promotion
These tests established a safety net that allowed confident refactoring and feature development later in the process.
2. Code Refactoring
After the test suite was in place, the codebase was refactored incrementally, with all existing tests executed after each change.
Key Improvements
Discount Representation
Changed the logic that represented discounts as negative numbers.
This significantly improved code clarity and readability.
Refactoring ShoppingCart.handle_offers
The method was identified as a Long Method responsible for:
Detecting promotions
Processing promotion logic
Calculating discounts
The method relied heavily on if / elif statements, which:
Increased complexity
Made the code harder to maintain
Blocked further extension with new promotion types
Strategy Pattern Introduction
To resolve these issues, the Strategy Pattern was introduced:
Each promotion is implemented as a separate strategy.
All strategies are registered in an offers catalog.
A common strategy interface ensures that all promotions are executed uniformly.
Each promotion has a single responsibility and can be tested independently.
The shopping cart no longer contains promotion-specific logic.
The cart is now easier to read and maintain, without large conditional blocks.
Responsibility Separation
Register and Teller are responsible for configuring which promotions are active.
ShoppingCart only coordinates execution and aggregation of results.
Removed smaller issues such as multiple sources of truth inside the shopping cart.
All refactoring changes passed the original test suite without regressions.
3. Introducing New Features
After refactoring, new promotion types were introduced.
Bundle Offer
The Bundle offer applies a percentage discount when a specific set of products is present in the cart.
Characteristics
Requires access to the entire shopping cart.
Validates that all required bundle products exist in sufficient quantities.
Determines the number of complete bundles by dividing available quantities by required quantities.
Calculates:
Total bundle price
Total discount based on the number of full bundles
Test Coverage
Single bundle
Multiple bundles
Incomplete bundle
Cart containing additional items outside the bundle
Different product quantities
Coupon Offer
The Coupon offer applies a discount if the coupon is valid and cart conditions are met.
Characteristics
Validates coupon expiration
Validates required product quantities
Applies the associated discount if all conditions are satisfied
Test Coverage
Valid coupon
Expired coupon
Coupon applied to a cart that does not meet quantity requirements
Loyalty Program
The Loyalty Program is executed at the end of the promotion chain.
Characteristics
Uses client data from a database:
Client identifier
Loyalty points
Supports client choice to redeem points or not
Applies a discount based on a predefined points-to-discount rate
Adds loyalty points after purchase
Test Coverage
Redeeming points
Not redeeming points
No client assigned
Client with no loyalty points
