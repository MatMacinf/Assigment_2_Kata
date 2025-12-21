#1 Creating test
In the begginging I aimed to create test for existing functions (promotions) so i have highest possible coverage. So I added Basic test for cart without any offers, ten percent discount, three for two, two for amount, five for amount and cart consisting more than one offers. 
#2 Code refactoring 
Secondly I began to refactor the code testing each change with existing test, I changed the logic that keeps discount as negative numbers to clear the code and improve readability.
Biggest probelm was ShoppingCart.hanle_offesr being a Long Method that handles detecting offer, processing offer and calculating discount. MOreover it was basedf on if and elif statemets rising more issues with this code and blocking further develop of new offers.
I used strategy pattern, each new offer is new strategy in offers catalogue, each with its own separate logic. I have common strategy interface so each strategy can be executed in a uniform way.
Each offer have one responsibility and can be tested independently, and thus shopping cart is easier to read without more if elif statements. Shopping cart doesnt have offer logic.
Register and teller is responisble for configuring which promotion are active. All of that passes the test that was placed before. Also changed some smaller things like two sources of truth in shopping cart.
#3 Introducing new ferature
Lastly I introduced new offer types bundle and cupons. Bundle requires passing all the cart so if the shopping cart detercts bundle offer it passing whole cart.
Bundle requires products and percent discount. Bundle takes entire cart via argument, and validate bundle products are in the cart, chcecking how many of each product we have, divided by required quantity, and calculating how many full bundles we have.
Then calculating price of the bundle and total discount. Test cases for this offer covers one bundle, multiple bundle, incomplete bundle, differnt items tah bundle in cart and differnet qunatities.
Coupon offer is implmented validity of the coupon and offer that coupon has. Test covers coupon, coupon expired, and coupon with the cart that dont meets required quantity.
Loyality program acts like end of the chai, takes database entry of the client and his points and client choice to reedem poiints or not, then adding points and giving discount if client wants at set discount point rate.
Test covers redeem, not redeem, no client, no points.
