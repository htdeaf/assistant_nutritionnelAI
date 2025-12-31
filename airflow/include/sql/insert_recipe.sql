INSERT INTO recipes
(api_id, title, calories, protein, fat, carbs, fiber, sugar, sodium, instructions, image_url, is_vegan, is_gluten_free, is_halal, is_diabetic_friendly, cuisine_type, meal_type, created_at, updated_at)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
ON CONFLICT (api_id) DO UPDATE SET
    title = EXCLUDED.title,
    calories = EXCLUDED.calories,
    protein = EXCLUDED.protein,
    fat = EXCLUDED.fat,
    carbs = EXCLUDED.carbs,
    fiber = EXCLUDED.fiber,
    sugar = EXCLUDED.sugar,
    sodium = EXCLUDED.sodium,
    instructions = EXCLUDED.instructions,
    image_url = EXCLUDED.image_url,
    is_vegan = EXCLUDED.is_vegan,
    is_gluten_free = EXCLUDED.is_gluten_free,
    is_halal = EXCLUDED.is_halal,
    is_diabetic_friendly = EXCLUDED.is_diabetic_friendly,
    cuisine_type = EXCLUDED.cuisine_type,
    meal_type = EXCLUDED.meal_type,
    updated_at = CURRENT_TIMESTAMP;
