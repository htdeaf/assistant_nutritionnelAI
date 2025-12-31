import logging
import requests
from urllib.parse import urlencode
from app.config import settings
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

# URLs de base des APIs Edamam
RECIPE_SEARCH_URL = "https://api.edamam.com/api/recipes/v2"
FOOD_DATABASE_URL = "https://api.edamam.com/api/food-database/v2"

# Valeurs autorisées par Edamam pour éviter 400
VALID_DIET = {'balanced', 'high-protein', 'low-fat', 'low-carb'}
VALID_HEALTH = {
    'vegan', 'vegetarian', 'pescatarian', 'gluten-free', 'dairy-free',
    'halal', 'kosher', 'sugar-conscious', 'peanut-free', 'tree-nut-free',
    'soy-free', 'fish-free', 'shellfish-free'
}

def _mask_params(params: Dict[str, Any]) -> str:
    """Retourne une query string avec app_id/app_key masquées pour les logs"""
    p = params.copy()
    if 'app_id' in p:
        p['app_id'] = '***'
    if 'app_key' in p:
        p['app_key'] = '***'
    return urlencode(p, doseq=True)

def _make_request(url: str, params: Dict[str, Any], account_user: Optional[str] = None) -> Dict[str, Any]:
    """Fonction générique pour faire des requêtes à l'API Edamam."""
    APP_ID = settings.EDAMAM_APP_ID
    APP_KEY = settings.EDAMAM_APP_KEY

    if not APP_ID or not APP_KEY:
        raise ValueError("EDAMAM_APP_ID et EDAMAM_APP_KEY doivent être configurées dans les variables d'environnement.")

    request_params = params.copy()
    request_params['app_id'] = APP_ID
    request_params['app_key'] = APP_KEY

    headers: Dict[str, str] = {}
    acct = account_user or getattr(settings, "EDAMAM_ACCOUNT_USER", None)
    if acct:
        headers['Edamam-Account-User'] = acct

    try:
        masked_qs = _mask_params(request_params)
        logger.debug("Edamam request: %s?%s headers=%s", url, masked_qs, {'Edamam-Account-User': '***' if acct else None})
        response = requests.get(url, params=request_params, headers=headers or None, timeout=10)
    except requests.RequestException as exc:
        logger.exception("Erreur réseau lors de la requête Edamam")
        raise

    content_snippet = response.text[:1000]
    logger.debug("Edamam response status=%s body_snippet=%s", response.status_code, content_snippet)

    if response.status_code == 401:
        body_lower = response.text.lower() if response.text else ""
        if "requires userid" in body_lower or "edamam-account-user" in body_lower or "user id" in body_lower:
            logger.error("Edamam requires Edamam-Account-User header. Response: %s", response.text)
            raise ValueError(
                "Edamam API requires Edamam-Account-User header. "
                "Set settings.EDAMAM_ACCOUNT_USER (env) or pass account_user to the search call."
            )
        raise PermissionError(f"Edamam API returned 401 Unauthorized: {response.text}")

    response.raise_for_status()
    try:
        return response.json()
    except ValueError:
        logger.error("Response Edamam non-JSON. Body: %s", response.text)
        raise

def sanitize_edamam_filters(diet: Optional[List[str]], health: Optional[List[str]]) -> Dict[str, list]:
    """Filtrer uniquement les valeurs valides acceptées par Edamam."""
    diet_sanitized = [d for d in (diet or []) if d in VALID_DIET]
    health_sanitized = [h for h in (health or []) if h in VALID_HEALTH]
    return {'diet': diet_sanitized, 'health': health_sanitized}

def search_recipes(
    query: str = "healthy",
    diet: Optional[List[str]] = None,
    health: Optional[List[str]] = None,
    calories: Optional[str] = None,
    number: int = 100,
    offset: int = 0,
    account_user: Optional[str] = None
) -> List[Dict[str, Any]]:

    filters = sanitize_edamam_filters(diet, health)

    params: Dict[str, Any] = {
        'type': 'public',
        'q': query,
        'to': min(number, 100),
        'field': [
            'uri', 'label', 'image', 'source', 'url', 'yield',
            'ingredientLines', 'calories', 'totalNutrients', 'dietLabels',
            'healthLabels', 'cuisineType', 'mealType'
        ]
    }

    if filters['diet']:
        params['diet'] = filters['diet']
    if filters['health']:
        params['health'] = filters['health']
    if calories:
        params['calories'] = calories

    data = _make_request(RECIPE_SEARCH_URL, params, account_user=account_user)

    recipes: List[Dict[str, Any]] = []
    for hit in data.get('hits', []):
        recipe = hit.get('recipe', {})
        nutrients = recipe.get('totalNutrients', {})
        api_id = recipe['uri'].split('#recipe_')[1] if '#recipe_' in recipe.get('uri', '') else recipe.get('uri')

        recipes.append({
            'api_id': api_id,
            'title': recipe.get('label', ''),
            'calories': recipe.get('calories', 0.0),
            'protein': nutrients.get('PROCNT', {}).get('quantity', 0.0),
            'fat': nutrients.get('FAT', {}).get('quantity', 0.0),
            'carbs': nutrients.get('CHOCDF', {}).get('quantity', 0.0),
            'fiber': nutrients.get('FIBTG', {}).get('quantity', 0.0),
            'sugar': nutrients.get('SUGAR', {}).get('quantity', 0.0),
            'sodium': nutrients.get('NA', {}).get('quantity', 0.0),
            'image_url': recipe.get('image'),
            'instructions': recipe.get('url'),
            'ingredient_lines': recipe.get('ingredientLines', []),
            'is_vegan': 'vegan' in recipe.get('dietLabels', []),
            'is_gluten_free': 'gluten-free' in recipe.get('healthLabels', []),
            'is_halal': 'halal' in recipe.get('healthLabels', []),
            'is_diabetic_friendly': 'sugar-conscious' in recipe.get('healthLabels', []),
            'cuisine_type': recipe.get('cuisineType', [None])[0] if recipe.get('cuisineType') else None,
            'meal_type': recipe.get('mealType', [None])[0] if recipe.get('mealType') else None,
            'diet_labels': recipe.get('dietLabels', []),
            'health_labels': recipe.get('healthLabels', [])
        })

    return recipes
