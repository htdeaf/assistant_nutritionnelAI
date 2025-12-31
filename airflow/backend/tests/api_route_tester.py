"""
Script de test automatique des routes FastAPI locales.

Usage:
    python backend/tests/api_route_tester.py

Le script suppose que l'API tourne déjà sur http://localhost:8000
et que la base de données est pré-remplie avec des recettes.
"""

import json
import os
import time
from typing import Any, Dict, List, Optional, Union

import requests


class FastAPIRouteTester:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.results: List[Dict[str, Any]] = []
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
        timestamp = int(time.time())
        self.test_email = f"qa_{timestamp}@example.com"
        self.password = "TestPass123!"
        self.recipe_id: Optional[int] = None
        self.report_path = os.path.join(
            os.path.dirname(__file__), "api_route_report.json"
        )

    # --------------------
    # Public orchestrator
    # --------------------
    def run(self) -> None:
        self.test_auth_routes()
        self.test_user_and_profile_routes()
        self.test_tdee_routes()
        self.test_diet_and_recommendation_routes()
        self.test_recipe_routes()
        self.test_medical_routes()
        self.test_history_and_feedback_routes()
        self.save_report()
        self.print_summary()

    # ---------------
    # Helper methods
    # ---------------
    def api_call(
        self,
        method: str,
        path: str,
        description: str,
        expected_status: Union[int, List[int]],
        auth: bool = False,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        expected = (
            [expected_status]
            if isinstance(expected_status, int)
            else list(expected_status)
        )
        headers = kwargs.pop("headers", {})
        if auth:
            if not self.access_token:
                result = self._build_result(
                    description=description,
                    method=method,
                    url=url,
                    expected=expected,
                    actual=None,
                    success=False,
                    error="Token d'accès indisponible",
                    payload=kwargs.get("json") or kwargs.get("data"),
                )
                self.results.append(result)
                return result
            headers["Authorization"] = f"Bearer {self.access_token}"

        try:
            response = self.session.request(
                method=method,
                url=url,
                headers=headers,
                timeout=30,
                **kwargs,
            )
            body = self._safe_body(response)
            success = response.status_code in expected
            error = None if success else "Statut inattendu"
            result = self._build_result(
                description=description,
                method=method,
                url=url,
                expected=expected,
                actual=response.status_code,
                success=success,
                error=error,
                payload=kwargs.get("json") or kwargs.get("data") or kwargs.get("params"),
                response_body=body,
            )
        except requests.RequestException as exc:
            result = self._build_result(
                description=description,
                method=method,
                url=url,
                expected=expected,
                actual=None,
                success=False,
                error=str(exc),
                payload=kwargs.get("json") or kwargs.get("data"),
            )

        self.results.append(result)
        return result

    def _safe_body(self, response: requests.Response) -> Union[Dict[str, Any], str, None]:
        if response is None:
            return None
        content_type = response.headers.get("content-type", "")
        if "application/json" in content_type.lower():
            try:
                return response.json()
            except ValueError:
                return response.text[:500]
        if "application/pdf" in content_type.lower():
            return "PDF binaire"
        if "application/vnd" in content_type.lower():
            return "Binaire (Excel)"
        text = response.text or ""
        return text[:500]

    def _build_result(
        self,
        description: str,
        method: str,
        url: str,
        expected: List[int],
        actual: Optional[int],
        success: bool,
        error: Optional[str] = None,
        payload: Any = None,
        response_body: Any = None,
    ) -> Dict[str, Any]:
        return {
            "description": description,
            "method": method,
            "url": url,
            "expected_status": expected,
            "actual_status": actual,
            "success": success,
            "error": error,
            "payload": payload,
            "response": response_body,
        }

    def save_report(self) -> None:
        report = {
            "base_url": self.base_url,
            "email_used": self.test_email,
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "results": self.results,
        }
        os.makedirs(os.path.dirname(self.report_path), exist_ok=True)
        with open(self.report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    def print_summary(self) -> None:
        total = len(self.results)
        success = len([r for r in self.results if r["success"]])
        print(f"[Résumé] {success}/{total} requêtes ont retourné le statut attendu.")
        print(f"Rapport JSON: {self.report_path}")

    # ----------------------
    # Test suites par thème
    # ----------------------
    def test_auth_routes(self) -> None:
        register_payload = {
            "email": self.test_email,
            "password": self.password,
        }
        self.api_call(
            "POST",
            "/auth/register",
            "Inscription utilisateur valide",
            expected_status=201,
            json=register_payload,
        )
        self.api_call(
            "POST",
            "/auth/register",
            "Inscription email dupliqué",
            expected_status=400,
            json=register_payload,
        )
        invalid_payload = {"email": "bad-email", "password": "123"}
        self.api_call(
            "POST",
            "/auth/register",
            "Inscription payload invalide",
            expected_status=422,
            json=invalid_payload,
        )

        login_payload = {
            "email": self.test_email,
            "password": self.password,
        }
        login_result = self.api_call(
            "POST",
            "/auth/login",
            "Connexion valide",
            expected_status=200,
            json=login_payload,
        )
        body = login_result.get("response") or {}
        if isinstance(body, dict):
            self.access_token = body.get("access_token")
            self.refresh_token = body.get("refresh_token")

        wrong_login = {
            "email": self.test_email,
            "password": "BadPassword!",
        }
        self.api_call(
            "POST",
            "/auth/login",
            "Connexion mot de passe invalide",
            expected_status=401,
            json=wrong_login,
        )

        self.api_call(
            "POST",
            "/auth/refresh",
            "Refresh token valide",
            expected_status=200,
            json={"refresh_token": self.refresh_token},
        )
        self.api_call(
            "POST",
            "/auth/refresh",
            "Refresh token invalide",
            expected_status=401,
            json={"refresh_token": "invalid"},
        )

    def test_user_and_profile_routes(self) -> None:
        self.api_call(
            "GET",
            "/users/me",
            "Profil utilisateur sans token",
            expected_status=401,
        )
        self.api_call(
            "GET",
            "/users/me",
            "Profil utilisateur authentifié",
            expected_status=200,
            auth=True,
        )
        self.api_call(
            "GET",
            "/profiles/me",
            "Profil nutritionnel initial",
            expected_status=200,
            auth=True,
        )
        profile_payload = {
            "age": 32,
            "gender": "male",
            "weight": 80.5,
            "height": 182.0,
            "activity_level": "moderate",
            "goal": "loss",
            "allergies": "nuts",
            "dietary_restrictions": "vegan",
        }
        self.api_call(
            "PUT",
            "/profiles/me",
            "Mise à jour profil valide",
            expected_status=200,
            auth=True,
            json=profile_payload,
        )
        invalid_profile = dict(profile_payload)
        invalid_profile["age"] = 15
        self.api_call(
            "PUT",
            "/profiles/me",
            "Mise à jour profil invalide",
            expected_status=422,
            auth=True,
            json=invalid_profile,
        )

    def test_tdee_routes(self) -> None:
        tdee_payload = {
            "age": 32,
            "gender": "male",
            "weight": 80.5,
            "height": 182,
            "activity_level": "moderate",
        }
        self.api_call(
            "POST",
            "/tdee/predict",
            "Calcul TDEE valide",
            expected_status=200,
            auth=True,
            json=tdee_payload,
        )
        invalid_payload = dict(tdee_payload)
        invalid_payload["age"] = 12
        self.api_call(
            "POST",
            "/tdee/predict",
            "Calcul TDEE invalide",
            expected_status=422,
            auth=True,
            json=invalid_payload,
        )

    def test_diet_and_recommendation_routes(self) -> None:
        self.api_call(
            "POST",
            "/diet/classify",
            "Classification régime",
            expected_status=200,
            auth=True,
        )
        plan_result = self.api_call(
            "POST",
            "/meal_plan/generate",
            "Génération plan alimentaire",
            expected_status=200,
            auth=True,
        )
        plan_ok = plan_result.get("success")
        if plan_ok:
            self.api_call(
                "GET",
                "/shopping-list/",
                "Liste de courses",
                expected_status=200,
                auth=True,
            )
            self.api_call(
                "GET",
                "/shopping-list/export/pdf",
                "Export liste PDF",
                expected_status=200,
                auth=True,
            )
            self.api_call(
                "GET",
                "/shopping-list/export/excel",
                "Export liste Excel",
                expected_status=200,
                auth=True,
            )
        else:
            self.results.append(
                {
                    "description": "Tests liste de course",
                    "method": "GET",
                    "url": f"{self.base_url}/shopping-list/*",
                    "expected_status": [200],
                    "actual_status": None,
                    "success": False,
                    "error": "Plan alimentaire non généré",
                    "payload": None,
                    "response": None,
                }
            )

    def test_recipe_routes(self) -> None:
        list_result = self.api_call(
            "GET",
            "/recipes/",
            "Liste des recettes publique",
            expected_status=200,
            params={"limit": 5},
        )
        body = list_result.get("response")
        if isinstance(body, dict):
            recipes = body.get("recipes") or []
            if recipes:
                first = recipes[0]
                self.recipe_id = first.get("id")
        if self.recipe_id:
            self.api_call(
                "GET",
                f"/recipes/{self.recipe_id}",
                "Détail recette existante",
                expected_status=200,
            )
        self.api_call(
            "GET",
            "/recipes/999999",
            "Détail recette inexistante",
            expected_status=404,
        )

    def test_medical_routes(self) -> None:
        medical_payload = {
            "blood_sugar": 1.12,
            "cholesterol_ldl": 1.3,
            "cholesterol_hdl": 0.55,
            "vitamin_d": 32.1,
            "blood_pressure_systolic": 118,
            "blood_pressure_diastolic": 76,
            "triglycerides": 0.9,
        }
        self.api_call(
            "POST",
            "/medical/records",
            "Création analyse médicale",
            expected_status=200,
            auth=True,
            json=medical_payload,
        )
        self.api_call(
            "GET",
            "/medical/records",
            "Liste analyses médicales",
            expected_status=200,
            auth=True,
        )

    def test_history_and_feedback_routes(self) -> None:
        if not self.recipe_id:
            self.results.append(
                {
                    "description": "Feedback sans recette",
                    "method": "POST",
                    "url": f"{self.base_url}/feedback/",
                    "expected_status": [200],
                    "actual_status": None,
                    "success": False,
                    "error": "Impossible de déterminer un recipe_id",
                    "payload": None,
                    "response": None,
                }
            )
            return
        feedback_payload = {
            "recipe_id": self.recipe_id,
            "rating": 4,
            "is_liked": True,
            "comment": "Recette test automatique",
        }
        self.api_call(
            "POST",
            "/feedback/",
            "Feedback valide",
            expected_status=200,
            auth=True,
            json=feedback_payload,
        )
        invalid_feedback = dict(feedback_payload)
        invalid_feedback["rating"] = 10
        self.api_call(
            "POST",
            "/feedback/",
            "Feedback invalide",
            expected_status=422,
            auth=True,
            json=invalid_feedback,
        )
        self.api_call(
            "GET",
            "/history/",
            "Historique utilisateur",
            expected_status=200,
            auth=True,
        )
        self.api_call(
            "GET",
            "/history/",
            "Historique sans token",
            expected_status=401,
        )


if __name__ == "__main__":
    base_url = os.getenv("API_BASE_URL", "http://localhost:8000")
    tester = FastAPIRouteTester(base_url=base_url)
    tester.run()