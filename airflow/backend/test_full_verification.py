#!/usr/bin/env python3
"""
Full Technical Verification Script for AI Nutrition Assistant
Tests all components end-to-end and validates compliance with specifications.
"""

import requests
import json
import os
import sys
from typing import Dict, List, Any
import joblib
import numpy as np

# Configuration
BASE_URL = "http://localhost:8000"
TEST_USER = {
    "email": "test@example.com",
    "password": "testpass123",
    "username": "testuser"
}

class NutritionAssistantVerifier:
    def __init__(self):
        self.session = requests.Session()
        self.access_token = None
        self.test_results = []

    def log_result(self, test_name: str, success: bool, message: str, details: Any = None):
        """Log test result"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "details": details
        }
        self.test_results.append(result)
        status = "[PASS]" if success else "[FAIL]"
        print(f"{status} {test_name}: {message}")
        if details and not success:
            print(f"   Details: {details}")

    def test_ml_model_loading(self):
        """Test 3: ML MODEL INTEGRATION CHECK"""
        try:
            # Check model file exists
            model_path = os.path.join(os.path.dirname(__file__), "app", "ml_models", "best_model_Ridge.joblib")
            if not os.path.exists(model_path):
                self.log_result("ML Model Loading", False, "Model file not found", model_path)
                return

            # Load model
            model = joblib.load(model_path)
            self.log_result("ML Model Loading", True, "Model loaded successfully")

            # Test prediction with 12 features
            test_input = [30, 0, 70, 175, 8, 2.0, 5, 3, 50, 2, 3, 1]  # 12 features
            prediction = model.predict([test_input])

            if len(prediction) == 1 and isinstance(prediction[0], (int, float)):
                self.log_result("ML Model Prediction", True, f"Prediction successful: {prediction[0]}")
            else:
                self.log_result("ML Model Prediction", False, "Invalid prediction output", prediction)

        except Exception as e:
            self.log_result("ML Model Integration", False, f"ML model error: {str(e)}", str(e))

    def test_recommendation_rules(self):
        """Test 4: RECOMMENDATION LOGIC CHECK"""
        from app.services.nutrition_rules import generate_recommendations

        test_cases = [
            # Hydration rule
            {"water_intake": 1.5, "sleep_hours": 8, "sugar_intake": 30, "sport_per_week": 5, "goal": "loss", "weight": 70},
            # Sleep rule
            {"water_intake": 3.0, "sleep_hours": 5, "sugar_intake": 30, "sport_per_week": 5, "goal": "loss", "weight": 70},
            # Sugar rule
            {"water_intake": 3.0, "sleep_hours": 8, "sugar_intake": 60, "sport_per_week": 5, "goal": "loss", "weight": 70},
            # Sport rule
            {"water_intake": 3.0, "sleep_hours": 8, "sugar_intake": 30, "sport_per_week": 1, "goal": "loss", "weight": 70},
            # Stress rule
            {"water_intake": 3.0, "sleep_hours": 8, "sugar_intake": 30, "sport_per_week": 5, "goal": "loss", "weight": 70, "stress_level": 8},
        ]

        rules_to_check = [
            ("hydration", "Drink 2.5 L/day"),
            ("sleep", "Increase sleep to 7-9 hours/night"),
            ("sugar", "Reduce sugar intake to <50g/day"),
            ("sport", "Increase cardio 3x/week"),
            ("protein", "1.2 g/kg protein"),
            ("stress", "Practice stress management techniques")
        ]

        for i, test_data in enumerate(test_cases):
            try:
                recommendations = generate_recommendations(test_data, 2000, 5.0)

                for rule_name, expected_text in rules_to_check:
                    if rule_name in ["hydration", "sleep", "sugar", "sport", "stress"]:
                        found = any(expected_text in rec for rec in recommendations)
                        if (rule_name == "hydration" and test_data.get("water_intake", 3) < 2.5) or \
                           (rule_name == "sleep" and test_data.get("sleep_hours", 8) < 7) or \
                           (rule_name == "sugar" and test_data.get("sugar_intake", 30) > 50) or \
                           (rule_name == "sport" and test_data.get("sport_per_week", 5) < 3) or \
                           (rule_name == "stress" and test_data.get("stress_level", 5) > 7):
                            if found:
                                self.log_result(f"Rule {rule_name} Test {i+1}", True, f"{rule_name} rule triggered correctly")
                            else:
                                self.log_result(f"Rule {rule_name} Test {i+1}", False, f"{rule_name} rule should trigger but didn't")
                        elif not found:
                            self.log_result(f"Rule {rule_name} Test {i+1}", True, f"{rule_name} rule correctly not triggered")
                        else:
                            self.log_result(f"Rule {rule_name} Test {i+1}", False, f"{rule_name} rule triggered when it shouldn't")

                # Check protein rule (always present)
                protein_found = any("1.2 g/kg protein" in rec for rec in recommendations)
                if protein_found:
                    self.log_result(f"Protein Rule Test {i+1}", True, "Protein recommendation present")
                else:
                    self.log_result(f"Protein Rule Test {i+1}", False, "Protein recommendation missing")

            except Exception as e:
                self.log_result(f"Recommendation Rules Test {i+1}", False, f"Error testing rules: {str(e)}")

    def test_database_schema(self):
        """Test 5: DATABASE CHECK"""
        try:
            from app.database.db import engine
            from sqlalchemy import inspect

            inspector = inspect(engine)
            tables = inspector.get_table_names()

            required_tables = ['users', 'profiles', 'recipes', 'medical_records', 'meal_plans', 'feedback', 'tdee_records']
            missing_tables = [t for t in required_tables if t not in tables]

            if missing_tables:
                self.log_result("Database Tables", False, f"Missing tables: {missing_tables}")
            else:
                self.log_result("Database Tables", True, "All required tables present")

            # Check profiles table columns
            if 'profiles' in tables:
                columns = [col['name'] for col in inspector.get_columns('profiles')]
                required_cols = ['id', 'user_id', 'age', 'gender', 'weight', 'height', 'activity_level',
                               'sleep_hours', 'water_intake', 'stress_level', 'meals_per_day',
                               'sugar_intake', 'fast_food_frequency', 'sport_per_week', 'goal']
                missing_cols = [c for c in required_cols if c not in columns]
                if missing_cols:
                    self.log_result("Database Schema", False, f"Missing profile columns: {missing_cols}")
                else:
                    self.log_result("Database Schema", True, "Profile table schema correct")

        except Exception as e:
            self.log_result("Database Check", False, f"Database error: {str(e)}")

    def test_api_routes(self):
        """Test 1 & 2: Verify all FastAPI routes"""
        routes_to_test = [
            ("GET", "/docs", "API Documentation"),
            ("POST", "/auth/register", "User Registration"),
            ("POST", "/auth/login", "User Login"),
            ("GET", "/users/me", "Get Current User"),
            ("PUT", "/profiles/me", "Update Profile"),
            ("POST", "/tdee/calc", "TDEE Calculation"),
            ("POST", "/recommendation/generate_plan", "Generate Meal Plan"),
            ("GET", "/recipes/search", "Recipe Search"),
            ("GET", "/history/", "User History"),
            ("POST", "/feedback/", "Add Feedback"),
        ]

        for method, endpoint, description in routes_to_test:
            try:
                url = f"{BASE_URL}{endpoint}"

                # For protected routes, we expect 401 without token
                if endpoint not in ["/docs", "/auth/register", "/auth/login"]:
                    response = self.session.request(method, url)
                    if response.status_code == 401:
                        self.log_result(f"Route {endpoint}", True, f"Protected route correctly requires auth")
                    else:
                        self.log_result(f"Route {endpoint}", False, f"Expected 401 for protected route, got {response.status_code}")
                else:
                    response = self.session.request(method, url)
                    if response.status_code in [200, 422]:  # 422 is validation error, which is expected for missing data
                        self.log_result(f"Route {endpoint}", True, f"{description} accessible")
                    else:
                        self.log_result(f"Route {endpoint}", False, f"{description} failed: {response.status_code}")

            except Exception as e:
                self.log_result(f"Route {endpoint}", False, f"Request failed: {str(e)}")

    def test_end_to_end_flow(self):
        """Test 7: END-TO-END TEST"""
        try:
            # Step 1: Try to register user (might fail if already exists)
            register_data = TEST_USER.copy()
            response = self.session.post(f"{BASE_URL}/auth/register", json=register_data)
            if response.status_code in [200, 201]:
                self.log_result("E2E Register", True, "User registration successful")
            elif response.status_code == 400 and "email" in response.text.lower():
                self.log_result("E2E Register", True, "User already exists, proceeding with login")
            else:
                self.log_result("E2E Register", False, f"Registration failed: {response.status_code} - {response.text}")
                return

            # Step 2: Login
            login_data = {"email": TEST_USER["email"], "password": TEST_USER["password"]}
            response = self.session.post(f"{BASE_URL}/auth/login", json=login_data)
            if response.status_code != 200:
                error_detail = response.json() if response.content else response.text
                self.log_result("E2E Login", False, f"Login failed: {response.status_code} - {error_detail}")
                return

            token_data = response.json()
            self.access_token = token_data.get("access_token")
            self.session.headers.update({"Authorization": f"Bearer {self.access_token}"})
            self.log_result("E2E Login", True, "User login successful")

            # Step 3: Update profile with full data
            profile_data = {
                "age": 30,
                "gender": "male",
                "weight": 70,
                "height": 175,
                "activity_level": "moderate",
                "sleep_hours": 7,
                "water_intake": 2.0,
                "stress_level": 6,
                "meals_per_day": 3,
                "sugar_intake": 40,
                "fast_food_frequency": 2,
                "sport_per_week": 3,
                "goal": "maintenance",
                "allergies": "",
                "dietary_restrictions": ""
            }

            response = self.session.put(f"{BASE_URL}/profiles/me", json=profile_data)
            if response.status_code not in [200, 201]:
                self.log_result("E2E Profile Update", False, f"Profile update failed: {response.status_code}")
                return
            self.log_result("E2E Profile Update", True, "Profile update successful")

            # Step 4: Calculate TDEE
            tdee_data = profile_data.copy()
            response = self.session.post(f"{BASE_URL}/tdee/calc", json=tdee_data)
            if response.status_code != 200:
                self.log_result("E2E TDEE Calc", False, f"TDEE calculation failed: {response.status_code}")
                return

            tdee_result = response.json()
            required_fields = ["tdee", "lifestyle_score", "recommendations"]

            if all(field in tdee_result for field in required_fields):
                self.log_result("E2E TDEE Calc", True, f"TDEE calculation successful: {tdee_result['tdee']} kcal, Score: {tdee_result['lifestyle_score']}")
            else:
                self.log_result("E2E TDEE Calc", False, f"Missing fields in TDEE response: {list(tdee_result.keys())}")

            # Step 5: Generate meal plan
            plan_data = {"duration": "daily", "target_calories": tdee_result["tdee"]}
            response = self.session.post(f"{BASE_URL}/recommendation/generate_plan", json=plan_data)
            if response.status_code == 200:
                self.log_result("E2E Meal Plan", True, "Meal plan generation successful")
            else:
                self.log_result("E2E Meal Plan", False, f"Meal plan failed: {response.status_code}")

            # Step 6: Search recipes
            response = self.session.get(f"{BASE_URL}/recipes/search?query=poulet")
            if response.status_code == 200:
                self.log_result("E2E Recipe Search", True, "Recipe search successful")
            else:
                self.log_result("E2E Recipe Search", False, f"Recipe search failed: {response.status_code}")

        except Exception as e:
            self.log_result("E2E Flow", False, f"End-to-end test failed: {str(e)}")

    def run_all_tests(self):
        """Run all verification tests"""
        print("Starting Full Technical Verification of AI Nutrition Assistant")
        print("=" * 70)

        # Test components
        self.test_ml_model_loading()
        self.test_recommendation_rules()
        self.test_database_schema()
        self.test_api_routes()
        self.test_end_to_end_flow()

        # Generate summary
        self.generate_summary()

    def generate_summary(self):
        """Generate verification summary"""
        print("\n" + "=" * 70)
        print("VERIFICATION SUMMARY")
        print("=" * 70)

        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["success"])
        failed_tests = total_tests - passed_tests

        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(".1f")

        if failed_tests > 0:
            print("\nFAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  • {result['test']}: {result['message']}")

        print("\nRECOMMENDATIONS:")
        if failed_tests == 0:
            print("  All systems operational! Project is production-ready.")
        else:
            print("  Address failed tests before deployment.")

        # Save detailed results
        with open("verification_results.json", "w") as f:
            json.dump(self.test_results, f, indent=2, default=str)
        print("  📄 Detailed results saved to verification_results.json")


if __name__ == "__main__":
    verifier = NutritionAssistantVerifier()
    verifier.run_all_tests()