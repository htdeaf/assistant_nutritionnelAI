UPDATE recipes
SET calories=%s, protein=%s, fat=%s, carbs=%s, fiber=%s, sugar=%s, sodium=%s, instructions=%s, image_url=%s, is_vegan=%s, is_gluten_free=%s, is_halal=%s, is_diabetic_friendly=%s, cuisine_type=%s, meal_type=%s, updated_at=CURRENT_TIMESTAMP
WHERE api_id=%s;
