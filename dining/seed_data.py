"""Starter data for the dashboard.

Our caf doesn't post nutrition info (that's the whole problem this project is solving!),
so these numbers are ESTIMATES based on typical serving sizes and standard nutrition
references. I tried to keep them realistic (calories ~= 4*protein + 4*carbs + 9*fat).
Prices are what an a la carte / guest price would roughly be.

Dietary tags are sample values too. In real life the dining staff would confirm these,
especially halal and gluten-free.
"""

# columns:
# name, description, emoji, station, category, serving_size,
# calories, protein_g, carbs_g, fat_g, sugar_g, fiber_g, sodium_mg, price,
# vegan, vegetarian, gluten_free, halal, allergens
FOODS = [
    # ---------------- Breakfast Bar ----------------
    ("Scrambled Eggs", "Fluffy scrambled eggs made fresh every morning.", "🍳",
     "Breakfast Bar", "Breakfast", "1 cup", 200, 14, 2, 15, 1, 0, 340, 2.50, 0, 1, 1, 1, "eggs,milk"),
    ("Turkey Sausage Links", "Seasoned turkey sausage links.", "🌭",
     "Breakfast Bar", "Breakfast", "2 links", 140, 12, 2, 9, 1, 0, 480, 2.25, 0, 0, 1, 1, ""),
    ("Buttermilk Pancakes", "Stack of three buttermilk pancakes. Syrup on the side.", "🥞",
     "Breakfast Bar", "Breakfast", "3 pancakes", 350, 9, 58, 9, 14, 2, 690, 3.00, 0, 1, 0, 1, "milk,eggs,wheat"),
    ("Cheese Grits", "Creamy stone-ground grits with cheddar. A Southern must.", "🥣",
     "Breakfast Bar", "Breakfast", "1 cup", 230, 8, 30, 9, 1, 2, 520, 2.00, 0, 1, 1, 1, "milk"),
    ("Biscuits & Gravy", "Buttermilk biscuit smothered in sausage gravy.", "🍞",
     "Breakfast Bar", "Breakfast", "1 biscuit + gravy", 450, 10, 42, 27, 4, 1, 1150, 3.50, 0, 0, 0, 0, "milk,wheat"),
    ("Steel-Cut Oatmeal", "Plain oatmeal with brown sugar and raisins on the side.", "🥣",
     "Breakfast Bar", "Breakfast", "1 cup", 170, 6, 30, 3, 1, 4, 10, 2.00, 1, 1, 1, 1, ""),
    ("Fresh Fruit Cup", "Melon, pineapple, grapes, and strawberries.", "🍓",
     "Breakfast Bar", "Breakfast", "1 cup", 80, 1, 20, 0, 16, 2, 5, 2.50, 1, 1, 1, 1, ""),
    ("Belgian Waffle", "Golden waffle made to order at the waffle station.", "🧇",
     "Breakfast Bar", "Breakfast", "1 waffle", 310, 7, 40, 14, 8, 1, 560, 3.00, 0, 1, 0, 1, "milk,eggs,wheat"),
    ("Veggie Egg-White Omelet", "Egg whites with spinach, peppers, onions, and tomato.", "🥚",
     "Breakfast Bar", "Breakfast", "1 omelet", 150, 20, 6, 5, 3, 1, 330, 4.25, 0, 1, 1, 1, "eggs"),

    # ---------------- Home Style (meat-and-three) ----------------
    ("Nashville Hot Chicken", "Our take on Nashville's famous hot chicken. Spicy and crispy, served with pickles.", "🌶️",
     "Home Style", "Entree", "2 pieces", 560, 38, 22, 36, 2, 1, 1380, 7.50, 0, 0, 0, 1, "wheat,eggs,milk"),
    ("Fried Catfish", "Cornmeal-crusted Southern catfish with lemon and tartar sauce.", "🐟",
     "Home Style", "Entree", "2 fillets", 420, 26, 20, 26, 0, 1, 640, 7.00, 0, 0, 0, 1, "fish,wheat"),
    ("Herb Baked Chicken", "Oven-baked chicken breast with rosemary and garlic.", "🍗",
     "Home Style", "Entree", "5 oz", 250, 42, 1, 8, 0, 0, 420, 6.50, 0, 0, 1, 1, ""),
    ("Smoked BBQ Pulled Pork", "Slow-smoked pork with Tennessee-style BBQ sauce.", "🍖",
     "Home Style", "Entree", "5 oz", 380, 30, 22, 19, 18, 0, 920, 7.00, 0, 0, 1, 0, ""),
    ("Grilled Salmon", "Grilled Atlantic salmon with lemon and dill.", "🐟",
     "Home Style", "Entree", "5 oz", 290, 34, 0, 17, 0, 0, 350, 8.50, 0, 0, 1, 1, "fish"),
    ("Baked Mac & Cheese", "Baked macaroni with a crispy cheddar top. Fan favorite.", "🧀",
     "Home Style", "Side", "1 cup", 420, 17, 40, 21, 5, 2, 780, 3.25, 0, 1, 0, 1, "milk,wheat,eggs"),
    ("Collard Greens", "Slow-cooked collards with smoked turkey.", "🥬",
     "Home Style", "Side", "1 cup", 110, 8, 10, 4, 1, 5, 560, 2.50, 0, 0, 1, 1, ""),
    ("Candied Yams", "Sweet potatoes baked with butter, brown sugar, and cinnamon.", "🍠",
     "Home Style", "Side", "3/4 cup", 260, 2, 54, 5, 32, 4, 90, 2.50, 0, 1, 1, 1, "milk"),
    ("Skillet Cornbread", "Southern cornbread baked in a cast iron skillet.", "🌽",
     "Home Style", "Side", "1 square", 200, 4, 30, 7, 9, 1, 360, 1.50, 0, 1, 0, 1, "milk,eggs,wheat"),
    ("Black-Eyed Peas", "Seasoned black-eyed peas, made vegan.", "🫘",
     "Home Style", "Side", "1 cup", 190, 12, 34, 1, 5, 8, 420, 2.25, 1, 1, 1, 1, ""),
    ("Mashed Potatoes & Gravy", "Creamy mashed potatoes with brown gravy.", "🥔",
     "Home Style", "Side", "1 cup", 240, 4, 34, 10, 2, 3, 640, 2.50, 0, 0, 0, 1, "milk,wheat"),
    ("Green Beans", "Steamed green beans with garlic.", "🫛",
     "Home Style", "Side", "1 cup", 60, 2, 9, 2, 3, 4, 290, 2.00, 1, 1, 1, 1, ""),

    # ---------------- Grill ----------------
    ("Hot Chicken Sandwich", "Nashville hot chicken on a brioche bun with slaw and pickles.", "🍔",
     "Grill", "Entree", "1 sandwich", 650, 36, 52, 33, 8, 2, 1520, 8.00, 0, 0, 0, 1, "wheat,eggs,milk"),
    ("Classic Cheeseburger", "Quarter-pound beef patty with American cheese, lettuce, and tomato.", "🍔",
     "Grill", "Entree", "1 burger", 620, 32, 40, 36, 8, 2, 980, 7.50, 0, 0, 0, 0, "milk,wheat,sesame"),
    ("Black Bean Burger", "House black bean patty with avocado and pico.", "🌱",
     "Grill", "Entree", "1 burger", 420, 18, 56, 14, 7, 11, 760, 7.00, 1, 1, 0, 1, "wheat,soy"),
    ("Grilled Turkey Burger", "Lean turkey patty on a wheat bun.", "🦃",
     "Grill", "Entree", "1 burger", 450, 32, 36, 19, 6, 2, 720, 7.25, 0, 0, 0, 1, "wheat"),
    ("Grilled Chicken Wrap", "Grilled chicken, romaine, tomato, and ranch in a flour tortilla.", "🌯",
     "Grill", "Entree", "1 wrap", 480, 34, 42, 19, 4, 3, 1050, 7.50, 0, 0, 0, 1, "wheat,milk"),
    ("Cheese Pizza", "Hand-tossed cheese pizza.", "🍕",
     "Grill", "Entree", "1 slice", 290, 12, 34, 11, 4, 2, 640, 3.00, 0, 1, 0, 1, "milk,wheat"),
    ("Pepperoni Pizza", "Hand-tossed pepperoni pizza.", "🍕",
     "Grill", "Entree", "1 slice", 320, 13, 34, 14, 4, 2, 760, 3.25, 0, 0, 0, 0, "milk,wheat"),
    ("Seasoned Fries", "Crispy seasoned fries.", "🍟",
     "Grill", "Side", "medium", 360, 4, 46, 18, 0, 4, 540, 2.75, 1, 1, 1, 1, ""),
    ("Sweet Potato Fries", "Crispy sweet potato fries.", "🍠",
     "Grill", "Side", "medium", 330, 3, 44, 16, 9, 5, 320, 3.00, 1, 1, 1, 1, ""),

    # ---------------- Global Eats ----------------
    ("Orange Chicken", "Crispy chicken tossed in a sweet orange glaze.", "🍊",
     "Global Eats", "Entree", "1 cup", 490, 22, 52, 21, 24, 1, 820, 6.75, 0, 0, 0, 1, "wheat,soy,eggs"),
    ("Vegetable Potstickers", "Pan-fried dumplings with cabbage and carrots. Soy dipping sauce.", "🥟",
     "Global Eats", "Entree", "6 pieces", 280, 8, 40, 9, 3, 3, 610, 4.50, 1, 1, 0, 1, "wheat,soy"),
    ("Steamed White Rice", "Plain steamed jasmine rice.", "🍚",
     "Global Eats", "Side", "1 cup", 205, 4, 45, 0, 0, 1, 2, 1.75, 1, 1, 1, 1, ""),
    ("Brown Rice", "Steamed whole-grain brown rice.", "🍚",
     "Global Eats", "Side", "1 cup", 220, 5, 46, 2, 1, 4, 10, 2.00, 1, 1, 1, 1, ""),
    ("Steamed Broccoli", "Lightly steamed broccoli florets.", "🥦",
     "Global Eats", "Side", "1 cup", 60, 4, 11, 0.5, 2, 5, 60, 2.00, 1, 1, 1, 1, ""),
    ("Vegetable Lo Mein", "Stir-fried noodles with cabbage, carrots, and peppers.", "🍜",
     "Global Eats", "Entree", "1.5 cups", 380, 11, 60, 11, 8, 4, 1100, 6.00, 1, 1, 0, 1, "wheat,soy"),
    ("Chicken Tikka Masala", "Chicken in a creamy spiced tomato sauce.", "🍛",
     "Global Eats", "Entree", "1 cup", 360, 28, 14, 21, 7, 2, 820, 7.25, 0, 0, 1, 1, "milk"),
    ("Chicken Burrito Bowl", "Cilantro-lime rice, black beans, grilled chicken, salsa, and cheese.", "🥙",
     "Global Eats", "Entree", "1 bowl", 620, 38, 72, 18, 5, 12, 1240, 8.25, 0, 0, 1, 1, "milk"),
    ("Teriyaki Tofu Stir-Fry", "Crispy tofu with veggies in teriyaki sauce.", "🥡",
     "Global Eats", "Entree", "1.5 cups", 310, 17, 30, 14, 12, 4, 890, 6.50, 1, 1, 0, 1, "soy,wheat"),

    # ---------------- Fresh Greens ----------------
    ("Garden Salad", "Mixed greens, tomato, cucumber, carrots. Dressing not included.", "🥗",
     "Fresh Greens", "Side", "2 cups", 70, 3, 12, 1, 5, 4, 40, 3.50, 1, 1, 1, 1, ""),
    ("Grilled Chicken Caesar", "Romaine, grilled chicken, parmesan, croutons, and Caesar dressing.", "🥗",
     "Fresh Greens", "Entree", "1 bowl", 470, 38, 16, 28, 3, 3, 1020, 7.75, 0, 0, 0, 1, "milk,eggs,wheat,fish"),
    ("Quinoa Power Bowl", "Quinoa, chickpeas, avocado, roasted veggies, and lemon tahini.", "🥑",
     "Fresh Greens", "Entree", "1 bowl", 450, 14, 52, 21, 6, 10, 480, 7.50, 1, 1, 1, 1, "sesame"),
    ("Hummus & Veggie Cup", "Classic hummus with carrots, celery, and cucumber.", "🥕",
     "Fresh Greens", "Side", "1 cup", 180, 6, 18, 10, 3, 6, 320, 3.25, 1, 1, 1, 1, "sesame"),

    # ---------------- Bakery & Sweets ----------------
    ("Banana Pudding", "Southern banana pudding with vanilla wafers.", "🍌",
     "Bakery & Sweets", "Dessert", "3/4 cup", 330, 5, 52, 12, 34, 1, 220, 3.00, 0, 1, 0, 1, "milk,eggs,wheat"),
    ("Peach Cobbler", "Warm peach cobbler with a buttery crust.", "🍑",
     "Bakery & Sweets", "Dessert", "1/2 cup", 300, 3, 50, 10, 32, 2, 210, 3.00, 0, 1, 0, 1, "milk,wheat"),
    ("Chocolate Chip Cookie", "Big soft-baked chocolate chip cookie.", "🍪",
     "Bakery & Sweets", "Dessert", "1 cookie", 210, 2, 28, 10, 16, 1, 150, 1.50, 0, 1, 0, 1, "milk,eggs,wheat"),

    # ---------------- Drinks ----------------
    ("Sweet Tea", "Southern sweet tea. Very sweet.", "🧋",
     "Drinks", "Drink", "16 oz", 180, 0, 45, 0, 44, 0, 15, 1.75, 1, 1, 1, 1, ""),
    ("Unsweetened Iced Tea", "Fresh brewed black tea, no sugar.", "🍵",
     "Drinks", "Drink", "16 oz", 0, 0, 0, 0, 0, 0, 10, 1.50, 1, 1, 1, 1, ""),
    ("Lemonade", "Classic lemonade.", "🍋",
     "Drinks", "Drink", "16 oz", 200, 0, 52, 0, 50, 0, 20, 1.75, 1, 1, 1, 1, ""),
    ("2% Milk", "Cold 2% milk.", "🥛",
     "Drinks", "Drink", "8 oz", 120, 8, 12, 5, 12, 0, 115, 1.25, 0, 1, 1, 1, "milk"),
    ("Bottled Water", "16.9 oz bottled water.", "💧",
     "Drinks", "Drink", "1 bottle", 0, 0, 0, 0, 0, 0, 0, 1.25, 1, 1, 1, 1, ""),
]

# Items that are out every day for that meal (salad bar, drinks, grill basics, etc.)
EVERY_DAY = {
    "breakfast": [
        "Scrambled Eggs", "Steel-Cut Oatmeal", "Fresh Fruit Cup",
        "2% Milk", "Bottled Water", "Unsweetened Iced Tea",
    ],
    "lunch": [
        "Garden Salad", "Hummus & Veggie Cup", "Quinoa Power Bowl",
        "Classic Cheeseburger", "Black Bean Burger", "Cheese Pizza", "Seasoned Fries",
        "Steamed White Rice", "Chocolate Chip Cookie",
        "Sweet Tea", "Unsweetened Iced Tea", "Lemonade", "2% Milk", "Bottled Water",
    ],
    "dinner": [
        "Garden Salad", "Hummus & Veggie Cup",
        "Classic Cheeseburger", "Black Bean Burger", "Cheese Pizza", "Seasoned Fries",
        "Steamed White Rice", "Chocolate Chip Cookie",
        "Sweet Tea", "Unsweetened Iced Tea", "Lemonade", "2% Milk", "Bottled Water",
    ],
}

# Weekly rotation (0 = Monday ... 6 = Sunday). Staff can change any of this on the staff page.
ROTATION = {
    "breakfast": {
        0: ["Buttermilk Pancakes", "Turkey Sausage Links", "Cheese Grits"],
        1: ["Belgian Waffle", "Veggie Egg-White Omelet", "Turkey Sausage Links"],
        2: ["Biscuits & Gravy", "Cheese Grits", "Veggie Egg-White Omelet"],
        3: ["Buttermilk Pancakes", "Turkey Sausage Links", "Cheese Grits"],
        4: ["Belgian Waffle", "Biscuits & Gravy", "Veggie Egg-White Omelet"],
        5: ["Buttermilk Pancakes", "Biscuits & Gravy", "Cheese Grits"],
        6: ["Belgian Waffle", "Turkey Sausage Links", "Cheese Grits"],
    },
    "lunch": {
        0: ["Orange Chicken", "Vegetable Potstickers", "Steamed Broccoli", "Hot Chicken Sandwich"],
        1: ["Chicken Burrito Bowl", "Teriyaki Tofu Stir-Fry", "Brown Rice", "Grilled Turkey Burger", "Sweet Potato Fries"],
        2: ["Nashville Hot Chicken", "Baked Mac & Cheese", "Collard Greens", "Skillet Cornbread", "Black-Eyed Peas", "Banana Pudding"],
        3: ["Chicken Tikka Masala", "Vegetable Lo Mein", "Steamed Broccoli", "Grilled Chicken Wrap", "Pepperoni Pizza"],
        4: ["Fried Catfish", "Baked Mac & Cheese", "Green Beans", "Skillet Cornbread", "Peach Cobbler", "Hot Chicken Sandwich"],
        5: ["Grilled Chicken Caesar", "Orange Chicken", "Vegetable Lo Mein", "Grilled Turkey Burger"],
        6: ["Herb Baked Chicken", "Mashed Potatoes & Gravy", "Green Beans", "Candied Yams", "Banana Pudding"],
    },
    "dinner": {
        0: ["Smoked BBQ Pulled Pork", "Baked Mac & Cheese", "Green Beans", "Skillet Cornbread", "Grilled Salmon", "Brown Rice"],
        1: ["Nashville Hot Chicken", "Candied Yams", "Collard Greens", "Mashed Potatoes & Gravy", "Peach Cobbler"],
        2: ["Grilled Salmon", "Steamed Broccoli", "Brown Rice", "Teriyaki Tofu Stir-Fry", "Orange Chicken"],
        3: ["Fried Catfish", "Black-Eyed Peas", "Collard Greens", "Skillet Cornbread", "Banana Pudding"],
        4: ["Chicken Burrito Bowl", "Vegetable Potstickers", "Pepperoni Pizza", "Sweet Potato Fries"],
        5: ["Herb Baked Chicken", "Mashed Potatoes & Gravy", "Vegetable Lo Mein", "Chicken Tikka Masala"],
        6: ["Grilled Salmon", "Candied Yams", "Green Beans", "Baked Mac & Cheese", "Peach Cobbler"],
    },
}

# Default logins for the demo. CHANGE THESE (or set STAFF_PASSWORD) before using it for real.
DEFAULT_STAFF = [
    # username, display name, role
    ("manager", "Dining Manager", "manager"),
    ("worker", "Student Worker", "student_worker"),
]
DEFAULT_PASSWORD = "fisk2026"
