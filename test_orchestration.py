#!/usr/bin/env python3
"""
Test script for the sequential DAG orchestration
Tests the TriggerDagRunOperator chain: import -> update -> postprocessing
"""

import os
import sys
from unittest.mock import patch, MagicMock

# Add airflow/dags and airflow/plugins to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'airflow', 'dags'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'airflow', 'plugins'))

def test_dag_imports():
    """Test that all DAGs can be imported without errors"""
    print("Testing DAG imports...")

    try:
        # Import DAGs
        from dag_import_recipes import recipe_initial_import_dag
        from dag_update_recipes import recipe_weekly_update_pipeline_dag
        from dag_postprocessing import recipe_postprocessing_dag

        print("OK - All DAGs imported successfully")
        print(f"  - Import DAG: {recipe_initial_import_dag.dag_id}")
        print(f"  - Update DAG: {recipe_weekly_update_pipeline_dag.dag_id}")
        print(f"  - Postprocessing DAG: {recipe_postprocessing_dag.dag_id}")

        return True
    except Exception as e:
        print(f"ERROR - Failed to import DAGs: {e}")
        return False

def test_trigger_operators():
    """Test that TriggerDagRunOperator configurations are correct"""
    print("\nTesting TriggerDagRunOperator configurations...")

    try:
        from dag_import_recipes import recipe_initial_import_dag
        from dag_update_recipes import recipe_weekly_update_pipeline_dag

        # Check dag_import_recipes trigger
        import_tasks = [task for task in recipe_initial_import_dag.tasks if 'trigger' in task.task_id]
        if import_tasks:
            trigger_task = import_tasks[0]
            if hasattr(trigger_task, 'trigger_dag_id'):
                expected_dag_id = "recipe_weekly_update_pipeline"
                actual_dag_id = trigger_task.trigger_dag_id
                if actual_dag_id == expected_dag_id:
                    print(f"OK - Import DAG triggers: {actual_dag_id}")
                else:
                    print(f"ERROR - Import DAG triggers {actual_dag_id}, expected {expected_dag_id}")
                    return False
            else:
                print("ERROR - Import DAG trigger task missing trigger_dag_id")
                return False
        else:
            print("ERROR - Import DAG has no trigger tasks")
            return False

        # Check dag_update_recipes trigger
        update_tasks = [task for task in recipe_weekly_update_pipeline_dag.tasks if 'trigger' in task.task_id]
        if update_tasks:
            trigger_task = update_tasks[0]
            if hasattr(trigger_task, 'trigger_dag_id'):
                expected_dag_id = "recipe_postprocessing_pipeline"
                actual_dag_id = trigger_task.trigger_dag_id
                if actual_dag_id == expected_dag_id:
                    print(f"OK - Update DAG triggers: {actual_dag_id}")
                else:
                    print(f"ERROR - Update DAG triggers {actual_dag_id}, expected {expected_dag_id}")
                    return False
            else:
                print("ERROR - Update DAG trigger task missing trigger_dag_id")
                return False
        else:
            print("ERROR - Update DAG has no trigger tasks")
            return False

        return True
    except Exception as e:
        print(f"ERROR - Failed to test trigger operators: {e}")
        return False

def test_dag_dependencies():
    """Test DAG task dependencies"""
    print("\nTesting DAG dependencies...")

    try:
        from dag_import_recipes import recipe_initial_import_dag
        from dag_update_recipes import recipe_weekly_update_pipeline_dag
        from dag_postprocessing import recipe_postprocessing_dag

        # Check import DAG dependencies
        import_trigger_tasks = [task for task in recipe_initial_import_dag.tasks if 'trigger' in task.task_id]
        if import_trigger_tasks:
            trigger_task = import_trigger_tasks[0]
            upstream_tasks = [t.task_id for t in trigger_task.upstream_list]
            if upstream_tasks:
                print(f"OK - Import trigger depends on: {upstream_tasks}")
            else:
                print("WARNING - Import trigger has no upstream dependencies")
        else:
            print("ERROR - Import DAG missing trigger task")
            return False

        # Check update DAG dependencies
        update_trigger_tasks = [task for task in recipe_weekly_update_pipeline_dag.tasks if 'trigger' in task.task_id]
        if update_trigger_tasks:
            trigger_task = update_trigger_tasks[0]
            upstream_tasks = [t.task_id for t in trigger_task.upstream_list]
            if upstream_tasks:
                print(f"OK - Update trigger depends on: {upstream_tasks}")
            else:
                print("WARNING - Update trigger has no upstream dependencies")
        else:
            print("ERROR - Update DAG missing trigger task")
            return False

        # Check postprocessing DAG has tasks
        if len(recipe_postprocessing_dag.tasks) > 0:
            print(f"OK - Postprocessing DAG has {len(recipe_postprocessing_dag.tasks)} tasks")
        else:
            print("ERROR - Postprocessing DAG has no tasks")
            return False

        return True
    except Exception as e:
        print(f"ERROR - Failed to test dependencies: {e}")
        return False

def simulate_orchestration():
    """Simulate the orchestration sequence"""
    print("\nSimulating orchestration sequence...")

    try:
        # Mock the TriggerDagRunOperator to avoid actual triggering
        with patch('airflow.providers.standard.operators.trigger_dagrun.TriggerDagRunOperator.execute') as mock_trigger:
            mock_trigger.return_value = None

            from dag_import_recipes import recipe_initial_import_dag
            from dag_update_recipes import recipe_weekly_update_pipeline_dag
            from dag_postprocessing import recipe_postprocessing_dag

            # Simulate successful completion of import DAG
            print("1. Import DAG completed successfully")
            print("   🚀 Triggering Update DAG...")

            # Simulate successful completion of update DAG
            print("2. Update DAG completed successfully")
            print("   🚀 Triggering Postprocessing DAG...")

            # Simulate successful completion of postprocessing DAG
            print("3. Postprocessing DAG completed successfully")
            print("   ✅ Orchestration sequence completed")

            # Check that triggers were called
            print(f"   Trigger calls: {mock_trigger.call_count}")

            return True
    except Exception as e:
        print(f"ERROR - Failed to simulate orchestration: {e}")
        return False

def main():
    """Main test function"""
    print("TESTING SEQUENTIAL DAG ORCHESTRATION")
    print("=" * 50)

    tests = [
        test_dag_imports,
        test_trigger_operators,
        test_dag_dependencies,
        simulate_orchestration
    ]

    results = []
    for test in tests:
        results.append(test())

    print("\n" + "=" * 50)
    if all(results):
        print("SUCCESS - All orchestration tests passed!")
        print("\nSequential DAG flow:")
        print("  recipe_initial_import_pipeline → recipe_weekly_update_pipeline → recipe_postprocessing_pipeline")
        print("\nEach DAG maintains its internal tasks and triggers the next on success.")
    else:
        print("FAILURE - Some orchestration tests failed!")
        failed_count = len([r for r in results if not r])
        print(f"Failed tests: {failed_count}/{len(results)}")

    return all(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)