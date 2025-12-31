from airflow.decorators import dag, task
from airflow.models import Variable
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime
import psycopg2
import os
import requests
import statistics
 # alternative à numpy si tu veux éviter numpy

@dag(
    dag_id="ml_monitoring_pipeline",
    start_date=datetime(2025, 11, 20),
    schedule="0 */6 * * *",  # toutes les 6 heures
    catchup=False,
    tags=["monitoring", "ml", "edamam"],
)
def ml_monitoring():

    @task
    def check_model_drift():
        hook = PostgresHook(postgres_conn_id='nutrition_postgres')
        conn = hook.get_conn()
        cur = conn.cursor()
        cur.execute(
            "SELECT tdee_value FROM tdee_records WHERE date_calculated >= CURRENT_DATE - INTERVAL '7 days'"
        )
        rows = [float(r[0]) for r in cur.fetchall()]
        cur.close()
        conn.close()

        if len(rows) < 10:
            return {"status": "insufficient_data", "drift_score": None}

        mean_recent = statistics.mean(rows)
        std_recent = statistics.stdev(rows) if len(rows) > 1 else 0.0

        conn = hook.get_conn()
        cur = conn.cursor()
        cur.execute("SELECT tdee_value FROM tdee_records")
        all_vals = [float(r[0]) for r in cur.fetchall()]
        cur.close()
        conn.close()

        historical_mean = statistics.mean(all_vals) if all_vals else mean_recent
        historical_std = statistics.stdev(all_vals) if len(all_vals) > 1 else std_recent

        drift_score = (
            abs(mean_recent - historical_mean) / historical_std if historical_std > 0 else 0.0
        )
        status = "ok" if drift_score < 2.0 else "drift_detected"
        return {"status": status, "drift_score": float(drift_score)}

    @task
    def detect_calorie_anomalies():
        hook = PostgresHook(postgres_conn_id='nutrition_postgres')
        conn = hook.get_conn()
        cur = conn.cursor()
        cur.execute(
            "SELECT calories FROM recipes WHERE updated_at >= CURRENT_DATE - INTERVAL '7 days'"
        )
        calories = [float(r[0]) for r in cur.fetchall()]
        cur.close()
        conn.close()

        if len(calories) < 10:
            return {"status": "insufficient_data", "anomaly_count": 0}

        q1 = statistics.quantiles(calories, n=4)[0]
        q3 = statistics.quantiles(calories, n=4)[2]
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        anomalies = [c for c in calories if c < lower or c > upper]

        return {
            "status": "ok" if len(anomalies) / len(calories) < 0.05 else "anomalies_detected",
            "anomaly_count": len(anomalies),
        }

    @task
    def check_missing_values():
        hook = PostgresHook(postgres_conn_id='nutrition_postgres')
        conn = hook.get_conn()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM recipes WHERE image_url IS NULL")
        missing_images = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM recipes")
        total = cur.fetchone()[0]
        cur.close()
        conn.close()
        return {"missing_images": missing_images, "total_recipes": total}

    @task
    def check_edamam_api_status():
        try:
            app_id = Variable.get("EDAMAM_APP_ID", default_var="")
            app_key = Variable.get("EDAMAM_APP_KEY", default_var="")
            account_user = Variable.get("Edamam_Account_User", default_var="")
            if not app_id or not app_key:
                return {"status": "error", "message": "Clés API non configurées"}
            url = "https://api.edamam.com/api/recipes/v2"
            params = {"type": "public", "q": "test", "app_id": app_id, "app_key": app_key, "to": 1}
            headers = {"Edamam-Account-User": account_user}
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            resp.raise_for_status()
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @task
    def send_alerts(drift, anomalies, missing, api_status):
        alerts = []
        if drift.get("status") == "drift_detected":
            alerts.append({"level": "warning", "message": "Drift detected"})
        if anomalies.get("status") == "anomalies_detected":
            alerts.append(
                {"level": "warning", "message": f"{anomalies.get('anomaly_count')} anomalies"}
            )
        if missing.get("missing_images", 0) > 0:
            alerts.append(
                {"level": "info", "message": f"{missing.get('missing_images')} recipes missing images"}
            )
        if api_status.get("status") == "error":
            alerts.append({"level": "error", "message": api_status.get("message")})
        return {"alerts_sent": len(alerts), "alerts": alerts}

    # Orchestration
    drift = check_model_drift()
    anomalies = detect_calorie_anomalies()
    missing = check_missing_values()
    api_status = check_edamam_api_status()
    send_alerts(drift, anomalies, missing, api_status)


ml_monitoring_dag = ml_monitoring()
