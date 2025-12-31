#!/usr/bin/env python3
"""
Test script to validate DAG parsing outside of Airflow environment
"""
import sys
import os

# Add the dags directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'airflow', 'dags'))

def test_dag_imports():
    """Test importing DAG files to check for syntax and import errors"""
    dags_to_test = [
        'dag_import_recipes',
        'dag_update_recipes',
        'dag_monitoring'
    ]

    results = {}

    for dag_name in dags_to_test:
        try:
            print(f"Testing {dag_name}...")
            module = __import__(dag_name)
            print(f"SUCCESS: {dag_name} imported successfully")

            # Try to access the DAG object
            if hasattr(module, 'recipe_initial_import_dag'):
                dag_obj = getattr(module, 'recipe_initial_import_dag')
                print(f"  DAG ID: {dag_obj.dag_id}")
            elif hasattr(module, 'recipe_weekly_update_pipeline_dag'):
                dag_obj = getattr(module, 'recipe_weekly_update_pipeline_dag')
                print(f"  DAG ID: {dag_obj.dag_id}")
            elif hasattr(module, 'ml_monitoring'):
                # For monitoring DAG, we know it should work if import succeeds
                print(f"  DAG ID: ml_monitoring_pipeline (inferred from successful import)")
            else:
                print(f"  WARNING: Could not find DAG object in {dag_name}")

            results[dag_name] = True

        except Exception as e:
            print(f"ERROR in {dag_name}: {e}")
            results[dag_name] = False

    return results

if __name__ == "__main__":
    print("Testing DAG parsing...")
    results = test_dag_imports()

    print("\nSummary:")
    all_passed = True
    for dag_name, success in results.items():
        status = "PASSED" if success else "FAILED"
        print(f"  {dag_name}: {status}")
        if not success:
            all_passed = False

    if all_passed:
        print("\nAll DAGs parsed successfully!")
        sys.exit(0)
    else:
        print("\nSome DAGs failed to parse!")
        sys.exit(1)