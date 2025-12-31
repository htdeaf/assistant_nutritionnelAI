#!/usr/bin/env python3
"""
Script de test complet pour toutes les routes de l'API Assistant Nutritionnel

Ce script teste systématiquement tous les endpoints de l'API en simulant
un workflow complet utilisateur.

Usage: python test_all_routes.py
"""

import requests
import json
import time
from typing import Dict, Any, Optional

# Configuration
BASE_URL = "http://127.0.0.1:8000"
HEADERS = {"Content-Type": "application/json"}

class APITester:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.auth_token = None
        self.user_id = None
        self.test_results = []

    def log(self, message: str, status: str = "INFO"):
        """Log un message avec timestamp"""
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] {status}: {message}")

    def test_endpoint(self, method: str, endpoint: str, data: Optional[Dict] = None,
                     expected_status: int = 200, auth_required: bool = False,
                     description: str = "") -> Dict[str, Any]:
        """Test un endpoint spécifique"""
        url = f"{self.base_url}{endpoint}"

        # Ajouter token d'authentification si requis
        headers = HEADERS.copy()
        if auth_required and self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"

        try:
            if method.upper() == "GET":
                response = self.session.get(url, headers=headers)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, headers=headers)
            elif method.upper() == "PUT":
                response = self.session.put(url, json=data, headers=headers)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, headers=headers)
            else:
                raise ValueError(f"Méthode HTTP non supportée: {method}")

            result = {
                "endpoint": endpoint,
                "method": method,
                "expected_status": expected_status,
                "actual_status": response.status_code,
                "success": response.status_code == expected_status,
                "description": description,
                "response_data": response.json() if response.content else None,
                "error": None
            }

            if result["success"]:
                self.log(f"[OK] {method} {endpoint} - {description}", "SUCCESS")
            else:
                self.log(f"[FAIL] {method} {endpoint} - Status: {response.status_code} (attendu: {expected_status})", "ERROR")
                if response.content:
                    try:
                        error_data = response.json()
                        self.log(f"   Détails: {error_data}", "ERROR")
                    except:
                        self.log(f"   Réponse: {response.text[:200]}...", "ERROR")

        except requests.exceptions.RequestException as e:
            result = {
                "endpoint": endpoint,
                "method": method,
                "expected_status": expected_status,
                "actual_status": None,
                "success": False,
                "description": description,
                "response_data": None,
                "error": str(e)
            }
            self.log(f"[ERROR] {method} {endpoint} - Erreur de connexion: {e}", "ERROR")

        self.test_results.append(result)
        return result

    def run_all_tests(self):
        """Exécute tous les tests de l'API"""
        self.log("START - Démarrage des tests complets de l'API", "START")

        # ==========================================
        # TESTS SANS AUTHENTIFICATION
        # ==========================================

        self.log("SECTION - Test des routes publiques", "SECTION")

        # Test inscription (peut échouer si utilisateur existe déjà)
        register_data = {
            "email": "test@example.com",
            "password": "testpassword123",
            "first_name": "Test",
            "last_name": "User"
        }
        register_result = self.test_endpoint(
            "POST", "/auth/register", register_data, 400,
            description="Inscription utilisateur (déjà existant)"
        )

        if register_result["success"]:
            self.user_id = register_result["response_data"].get("user_id")

        # Test connexion
        login_data = {
            "email": "test@example.com",
            "password": "testpassword123"
        }
        login_result = self.test_endpoint(
            "POST", "/auth/login", login_data, 200,
            description="Connexion utilisateur"
        )

        if login_result["success"]:
            self.auth_token = login_result["response_data"]["access_token"]
            self.log(f"TOKEN - Token obtenu: {self.auth_token[:20]}...", "INFO")

        # Test connexion avec mauvais credentials
        bad_login_data = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }
        self.test_endpoint(
            "POST", "/auth/login", bad_login_data, 401,
            description="Connexion avec mauvais mot de passe"
        )

        # ==========================================
        # TESTS AVEC AUTHENTIFICATION
        # ==========================================

        if not self.auth_token:
            self.log("ERROR - Impossible de continuer - authentification échouée", "ERROR")
            return

        self.log("SECTION - Test des routes authentifiées", "SECTION")

        # Test récupération utilisateur
        self.test_endpoint(
            "GET", "/users/me", None, 200, True,
            description="Récupération profil utilisateur"
        )

        # Test récupération profil (peut réussir si déjà créé)
        profile_result = self.test_endpoint(
            "GET", "/profiles/me", None, 200, True,
            description="Récupération profil"
        )

        # Test création/mise à jour profil
        profile_data = {
            "age": 30,
            "weight": 70.0,
            "height": 175.0,
            "gender": "male",
            "activity_level": "moderate",
            "goal": "maintenance",
            "diet_type": "balanced"
        }
        self.test_endpoint(
            "PUT", "/profiles/me", profile_data, 200, True,
            description="Création profil utilisateur"
        )

        # Test récupération profil (devrait réussir maintenant)
        self.test_endpoint(
            "GET", "/profiles/me", None, 200, True,
            description="Récupération profil (existant)"
        )

        # Test calcul TDEE
        tdee_data = {
            "age": 30,
            "weight": 70.0,
            "height": 175.0,
            "gender": "male",
            "activity_level": "moderate"
        }
        self.test_endpoint(
            "POST", "/tdee/calc", tdee_data, 200, True,
            description="Calcul TDEE avec IA"
        )

        # Test génération plan alimentaire
        self.test_endpoint(
            "POST", "/meal_plan/generate", None, 200, True,
            description="Génération plan alimentaire IA"
        )

        # Test génération plan avec données directes (recommendation) - removed as endpoint changed

        # ==========================================
        # TESTS RECETTES
        # ==========================================

        self.log("SECTION - Test des routes recettes", "SECTION")

        # Test récupération recettes (sans auth)
        self.test_endpoint(
            "GET", "/recipes?limit=5", None, 200, False,
            description="Récupération liste recettes"
        )

        # Test récupération recette spécifique
        self.test_endpoint(
            "GET", "/recipes/1", None, 200, False,
            description="Récupération recette spécifique"
        )

        # Test recherche recettes
        self.test_endpoint(
            "GET", "/recipes?query=poulet&limit=3", None, 200, False,
            description="Recherche recettes par mot-clé"
        )

        # ==========================================
        # TESTS AUTRES ROUTES
        # ==========================================

        self.log("SECTION - Test des autres routes", "SECTION")

        # Test données médicales (GET - devrait échouer si pas créé)
        self.test_endpoint(
            "GET", "/medical/records", None, 200, True,
            description="Récupération données médicales (liste vide)"
        )

        # Test historique (devrait être vide)
        self.test_endpoint(
            "GET", "/history/", None, 200, True,
            description="Récupération historique"
        )

        # Test liste courses (devrait réussir si plan existe)
        self.test_endpoint(
            "GET", "/shopping-list/", None, 200, True,
            description="Récupération liste de courses"
        )

        # ==========================================
        # RÉSUMÉ FINAL
        # ==========================================

        self.print_summary()

    def print_summary(self):
        """Affiche un résumé des résultats"""
        total_tests = len(self.test_results)
        successful_tests = len([r for r in self.test_results if r["success"]])
        failed_tests = total_tests - successful_tests

        self.log("=" * 60, "SUMMARY")
        self.log(f"SUMMARY - RÉSULTATS FINAUX", "SUMMARY")
        self.log(f"   Total des tests: {total_tests}", "SUMMARY")
        self.log(f"   [OK] Réussis: {successful_tests}", "SUCCESS")
        self.log(f"   [FAIL] Échoués: {failed_tests}", "ERROR")

        if failed_tests > 0:
            self.log("\nFAILED TESTS:", "ERROR")
            for result in self.test_results:
                if not result["success"]:
                    status = result["actual_status"] or "ERREUR"
                    self.log(f"   - {result['method']} {result['endpoint']} ({status})", "ERROR")

        self.log("=" * 60, "SUMMARY")

        # Sauvegarder les résultats détaillés
        with open("test_results.json", "w", encoding="utf-8") as f:
            json.dump(self.test_results, f, indent=2, ensure_ascii=False)
        self.log("SAVE - Résultats détaillés sauvegardés dans test_results.json", "INFO")


def main():
    """Fonction principale"""
    print("TESTEUR AUTOMATIQUE DES ROUTES API ASSISTANT NUTRITIONNEL")
    print("=" * 60)

    # Vérifier que le serveur est accessible
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        if response.status_code != 200:
            print("ERROR - Serveur non accessible. Démarrez d'abord le serveur avec:")
            print("   cd assistant_nutritionnelA/assistant_nutritionnelAI/backend")
            print("   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
            return
    except requests.exceptions.RequestException:
        print("ERROR - Impossible de contacter le serveur. Vérifiez qu'il est démarré.")
        return

    print("OK - Serveur détecté, démarrage des tests...")

    # Lancer les tests
    tester = APITester()
    tester.run_all_tests()


if __name__ == "__main__":
    main()