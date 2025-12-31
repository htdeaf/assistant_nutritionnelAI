from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from .routers import (
    auth, users, profiles, tdee,
    recipes, medical, meal_plan, history, feedback, diet, recommendation, shopping_list
)

app = FastAPI(
    title="Assistant Nutritionnel API",
    version="1.0.0",
    description="API nutritionnel complet.",
    docs_url="/docs"
)

# ----------------------------------------
# CORS
# ----------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------------
# STATIC FILES
# ----------------------------------------
# Mount static images directory
static_images_path = os.path.join(os.path.dirname(__file__), "..", "static", "images")
if os.path.exists(static_images_path):
    app.mount("/static/images", StaticFiles(directory=static_images_path), name="static_images")

# ----------------------------------------
# ROUTERS
# ----------------------------------------
app.include_router(auth.router, prefix="/auth")
app.include_router(users.router)
app.include_router(profiles.router)
app.include_router(tdee.router)
app.include_router(meal_plan.router)
app.include_router(recipes.router)
app.include_router(medical.router)
app.include_router(history.router)
app.include_router(feedback.router)
app.include_router(diet.router)
app.include_router(recommendation.router)
app.include_router(shopping_list.router)

# ----------------------------------------
# FRONTEND REACT SERVING
# ----------------------------------------
frontend_path = os.path.join(os.path.dirname(__file__), "../static")

if os.path.exists(frontend_path):
    print("Frontend détecté : chargement du build Vite…")

    # Sert les fichiers JS/CSS/Vite
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_path, "assets")), name="assets")

    # SPA fallback -> index.html (exclude API routes)
    @app.get("/{path:path}")
    async def serve_spa(path: str):
        # Exclude API routes from SPA fallback
        api_prefixes = ("auth", "users", "profiles", "tdee", "meal_plan", "recipes", "medical", "history", "feedback", "recommendation", "diet", "docs", "static", "shopping-list")
        if path.startswith(api_prefixes):
            return {"error": "API route not found"}
        return FileResponse(os.path.join(frontend_path, "index.html"))
else:
    print("❌ Aucun build détecté (static/ introuvable). Exécute : npm run build")

    @app.get("/")
    async def no_build():
        return {"error": "Frontend non trouvé. Génère static/ avec 'npm run build'."}
