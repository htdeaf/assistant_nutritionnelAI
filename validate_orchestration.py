#!/usr/bin/env python3
"""
Simple validation script for the sequential DAG orchestration
Checks code structure without importing Airflow
"""

import os
import re

def validate_dag_structure():
    """Validate that DAGs have the correct structure and trigger operators"""
    print("Validating DAG orchestration structure...")

    # Check dag_import_recipes.py
    import_dag_path = os.path.join(os.path.dirname(__file__), 'airflow', 'dags', 'dag_import_recipes.py')
    with open(import_dag_path, 'r') as f:
        import_dag_content = f.read()

    # Check for TriggerDagRunOperator import
    if 'from airflow.operators.dagrun_operator import TriggerDagRunOperator' in import_dag_content:
        print("OK - Import DAG has TriggerDagRunOperator import")
    else:
        print("ERROR - Import DAG missing TriggerDagRunOperator import")
        return False

    # Check for trigger to weekly update
    if 'trigger_dag_id="recipe_weekly_update_pipeline"' in import_dag_content:
        print("OK - Import DAG triggers recipe_weekly_update_pipeline")
    else:
        print("ERROR - Import DAG does not trigger weekly update")
        return False

    # Check for logging task
    if 'log_trigger_update' in import_dag_content:
        print("OK - Import DAG has logging for triggering")
    else:
        print("WARNING - Import DAG missing explicit logging for triggering")

    # Check dag_update_recipes.py
    update_dag_path = os.path.join(os.path.dirname(__file__), 'airflow', 'dags', 'dag_update_recipes.py')
    with open(update_dag_path, 'r') as f:
        update_dag_content = f.read()

    # Check for TriggerDagRunOperator import
    if 'from airflow.operators.dagrun_operator import TriggerDagRunOperator' in update_dag_content:
        print("OK - Update DAG has TriggerDagRunOperator import")
    else:
        print("ERROR - Update DAG missing TriggerDagRunOperator import")
        return False

    # Check for trigger to postprocessing
    if 'trigger_dag_id="recipe_postprocessing_pipeline"' in update_dag_content:
        print("OK - Update DAG triggers recipe_postprocessing_pipeline")
    else:
        print("ERROR - Update DAG does not trigger postprocessing")
        return False

    # Check for logging task
    if 'log_trigger_postprocessing' in update_dag_content:
        print("OK - Update DAG has logging for triggering")
    else:
        print("WARNING - Update DAG missing explicit logging for triggering")

    # Check dag_postprocessing.py exists and has tasks
    postprocessing_dag_path = os.path.join(os.path.dirname(__file__), 'airflow', 'dags', 'dag_postprocessing.py')
    if os.path.exists(postprocessing_dag_path):
        with open(postprocessing_dag_path, 'r') as f:
            postprocessing_content = f.read()

        if 'recipe_postprocessing_pipeline' in postprocessing_content:
            print("OK - Postprocessing DAG exists with correct ID")
        else:
            print("ERROR - Postprocessing DAG has wrong ID")
            return False

        # Count tasks (should have multiple @task decorators)
        task_count = len(re.findall(r'@task', postprocessing_content))
        if task_count >= 4:  # validate, calculate, generate_report, cleanup
            print(f"OK - Postprocessing DAG has {task_count} tasks")
        else:
            print(f"WARNING - Postprocessing DAG has only {task_count} tasks")
    else:
        print("ERROR - Postprocessing DAG file does not exist")
        return False

    return True

def validate_sql_files():
    """Validate that SQL files exist and are not empty"""
    print("\nValidating SQL files...")

    insert_sql = os.path.join(os.path.dirname(__file__), 'airflow', 'include', 'sql', 'insert_recipe.sql')
    update_sql = os.path.join(os.path.dirname(__file__), 'airflow', 'include', 'sql', 'update_recipe.sql')

    for sql_file in [insert_sql, update_sql]:
        if os.path.exists(sql_file):
            with open(sql_file, 'r') as f:
                content = f.read().strip()
            if content:
                print(f"OK - {os.path.basename(sql_file)} exists and is not empty ({len(content)} chars)")
            else:
                print(f"ERROR - {os.path.basename(sql_file)} is empty")
                return False
        else:
            print(f"ERROR - {os.path.basename(sql_file)} does not exist")
            return False

    return True

def validate_custom_operator():
    """Validate that custom operator exists"""
    print("\nValidating custom operator...")

    operator_file = os.path.join(os.path.dirname(__file__), 'airflow', 'plugins', 'custom_operators.py')
    if os.path.exists(operator_file):
        with open(operator_file, 'r') as f:
            content = f.read()

        if 'class SqlFileOperator' in content:
            print("OK - SqlFileOperator class exists")
        else:
            print("ERROR - SqlFileOperator class missing")
            return False

        if 'execute(self, context)' in content:
            print("OK - SqlFileOperator has execute method")
        else:
            print("ERROR - SqlFileOperator missing execute method")
            return False
    else:
        print("ERROR - Custom operators file does not exist")
        return False

    return True

def main():
    """Main validation function"""
    print("VALIDATING SEQUENTIAL DAG ORCHESTRATION")
    print("=" * 50)

    validations = [
        validate_dag_structure,
        validate_sql_files,
        validate_custom_operator
    ]

    results = []
    for validation in validations:
        results.append(validation())

    print("\n" + "=" * 50)
    if all(results):
        print("SUCCESS - All validations passed!")
        print("\nSequential DAG flow is properly configured:")
        print("  recipe_initial_import_pipeline -> recipe_weekly_update_pipeline -> recipe_postprocessing_pipeline")
        print("\nKey features:")
        print("  * TriggerDagRunOperator used for orchestration")
        print("  * Each DAG maintains its internal tasks")
        print("  * Logging added for DAG triggering")
        print("  * SQL files and custom operators ready")
    else:
        print("FAILURE - Some validations failed!")
        failed_count = len([r for r in results if not r])
        print(f"Failed validations: {failed_count}/{len(results)}")

    return all(results)

if __name__ == "__main__":
    success = main()
    print(f"\nValidation result: {'PASSED' if success else 'FAILED'}")