"""
deploy_to_fabric.py
Deploys the exact 5-stage branching BDS2203 Project Architecture to Microsoft Fabric:
  1_Data_Sources_to_Raw_Data (NB_00_Raw_Data_Acquisition)
      -> 2_ETL_Pipeline_1_Reconciled (NB_01_ETL_Reconciled)
      -> 3_ETL_Pipeline_2_Analytical (NB_02_ETL_Analytical)
      -> [PARALLEL FORK]
           |-- 4A_SQL_Analysis (NB_03_SQL_Analysis)
           |-- 4B_Visualization_and_Findings (NB_04_Visualizations_Findings)
"""

import base64
import json
import os
import time
import requests
from azure.identity import DeviceCodeCredential, TokenCachePersistenceOptions

WORKSPACE_ID = "a76c93f3-5512-4161-99eb-1befa2e6b405"
LH_RECONCILED_ID = "69d92052-effb-49b2-9992-58740aa5672d"
LH_ANALYTICAL_ID = "94db9323-f7ab-431d-b4b3-abcf0050ec11"
PIPELINE_ID = "cf76c9ce-8951-4083-ad46-4b6cab0ccf5e"
FABRIC_API = "https://api.fabric.microsoft.com/v1"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_DIR = os.path.join(BASE_DIR, "code")


def log(msg):
    print(msg, flush=True)


def get_fabric_headers():
    def on_prompt(verification_uri, user_code, expires_on):
        log("============================================================")
        log(f"SIGN IN AT: {verification_uri}")
        log(f"ENTER CODE: {user_code}")
        log("============================================================")

    cred = DeviceCodeCredential(
        client_id="04b07795-8ddb-461a-bbee-02f9e1bf7b46",
        prompt_callback=on_prompt,
        cache_persistence_options=TokenCachePersistenceOptions(name="bds2203_fabric_cache"),
    )
    token = cred.get_token("https://api.fabric.microsoft.com/.default")
    log("Authentication succeeded!")
    return {"Authorization": f"Bearer {token.token}", "Content-Type": "application/json"}


def poll_lro(resp, headers, label="Operation"):
    if resp.status_code in (200, 201):
        return resp.json() if resp.text.strip() else {}
    if resp.status_code == 202:
        op_url = resp.headers.get("Location") or resp.headers.get("Operation-Location")
        retry_after = int(resp.headers.get("Retry-After", "3"))
        if not op_url:
            time.sleep(retry_after)
            return {}
        for _ in range(60):
            time.sleep(max(2, min(retry_after, 5)))
            r = requests.get(op_url, headers=headers, timeout=30)
            if r.status_code == 200:
                body = r.json()
                status = body.get("status", "")
                if status in ("Succeeded", "Completed"):
                    rr = requests.get(op_url.rstrip("/") + "/result", headers=headers, timeout=30)
                    return rr.json() if rr.status_code == 200 and rr.text.strip() else body
                if status in ("Failed", "Cancelled"):
                    raise RuntimeError(f"{label} failed: {body}")
        raise TimeoutError(f"{label} timed out")
    raise RuntimeError(f"{label} failed ({resp.status_code}): {resp.text}")


def attach_lakehouse_metadata(nb_path, default_lh_id, default_lh_name, known_lhs):
    with open(nb_path, "r", encoding="utf-8") as f:
        nb = json.load(f)
    nb.setdefault("metadata", {})
    nb["metadata"]["dependencies"] = {
        "lakehouse": {
            "default_lakehouse": default_lh_id,
            "default_lakehouse_name": default_lh_name,
            "default_lakehouse_workspace_id": WORKSPACE_ID,
            "known_lakehouses": [{"id": lh_id} for lh_id in known_lhs],
        }
    }
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)


def list_items(headers):
    r = requests.get(f"{FABRIC_API}/workspaces/{WORKSPACE_ID}/items", headers=headers, timeout=30)
    r.raise_for_status()
    return r.json().get("value", [])


def upsert_notebook(headers, existing_nbs, display_name, nb_path):
    with open(nb_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    definition = {
        "format": "ipynb",
        "parts": [{"path": "notebook-content.ipynb", "payload": b64, "payloadType": "InlineBase64"}],
    }
    if display_name in existing_nbs:
        nb_id = existing_nbs[display_name]
        log(f"Updating {display_name} ({nb_id})...")
        r = requests.post(
            f"{FABRIC_API}/workspaces/{WORKSPACE_ID}/items/{nb_id}/updateDefinition",
            headers=headers, json={"definition": definition}, timeout=60,
        )
        poll_lro(r, headers, f"Update {display_name}")
        return nb_id
    else:
        log(f"Creating {display_name}...")
        r = requests.post(
            f"{FABRIC_API}/workspaces/{WORKSPACE_ID}/items",
            headers=headers, json={"displayName": display_name, "type": "Notebook", "definition": definition}, timeout=60,
        )
        res = poll_lro(r, headers, f"Create {display_name}")
        nb_id = res.get("id")
        if not nb_id:
            for it in list_items(headers):
                if it.get("type") == "Notebook" and it.get("displayName") == display_name:
                    nb_id = it["id"]
                    break
        log(f"Created {display_name}: {nb_id}")
        return nb_id


def main():
    headers = get_fabric_headers()

    nb_specs = [
        ("NB_00_Raw_Data_Acquisition", os.path.join(CODE_DIR, "NB_00_Raw_Data_Acquisition.ipynb"), LH_RECONCILED_ID, "LH_Reconciled_Weather", [LH_RECONCILED_ID]),
        ("NB_01_ETL_Reconciled", os.path.join(CODE_DIR, "NB_01_ETL_Reconciled.ipynb"), LH_RECONCILED_ID, "LH_Reconciled_Weather", [LH_RECONCILED_ID]),
        ("NB_02_ETL_Analytical", os.path.join(CODE_DIR, "NB_02_ETL_Analytical.ipynb"), LH_ANALYTICAL_ID, "LH_Analytical_Weather", [LH_ANALYTICAL_ID, LH_RECONCILED_ID]),
        ("NB_03_SQL_Analysis", os.path.join(CODE_DIR, "NB_03_SQL_Analysis.ipynb"), LH_ANALYTICAL_ID, "LH_Analytical_Weather", [LH_ANALYTICAL_ID]),
        ("NB_04_Visualizations_Findings", os.path.join(CODE_DIR, "NB_04_Visualizations_Findings.ipynb"), LH_ANALYTICAL_ID, "LH_Analytical_Weather", [LH_ANALYTICAL_ID]),
    ]

    for name, path, lh_id, lh_name, known in nb_specs:
        attach_lakehouse_metadata(path, lh_id, lh_name, known)

    items = list_items(headers)
    existing_nbs = {it["displayName"]: it["id"] for it in items if it.get("type") == "Notebook"}

    nb_ids = {}
    for name, path, *_ in nb_specs:
        nb_ids[name] = upsert_notebook(headers, existing_nbs, name, path)

    # Exact 5-node branching pipeline matching the BDS2203 Project Architecture diagram!
    pipeline_content = {
        "properties": {
            "description": "BDS2203 End-to-End Architecture: Data Sources -> Raw Data -> ETL Pipeline 1 (Reconciled) -> ETL Pipeline 2 (Analytical) -> [SQL Analysis || Visualization & Findings]",
            "activities": [
                {
                    "name": "1_Data_Sources_to_Raw_Data",
                    "description": "Data Acquisition: Ingest CSV/JSON/REST APIs (Open-Meteo Weather & Air Quality, World Bank API, WMO JSON) -> Raw Data in OneLake",
                    "type": "TridentNotebook",
                    "dependsOn": [],
                    "policy": {"timeout": "0.12:00:00", "retry": 1, "retryIntervalInSeconds": 30, "secureOutput": False, "secureInput": False},
                    "typeProperties": {"notebookId": nb_ids["NB_00_Raw_Data_Acquisition"], "workspaceId": WORKSPACE_ID},
                },
                {
                    "name": "2_ETL_Pipeline_1_Reconciled",
                    "description": "ETL Pipeline 1: Clean, Standardize, Integrate, Validate Raw Data -> Reconciled Database (LH_Reconciled_Weather)",
                    "type": "TridentNotebook",
                    "dependsOn": [{"activity": "1_Data_Sources_to_Raw_Data", "dependencyConditions": ["Succeeded"]}],
                    "policy": {"timeout": "0.12:00:00", "retry": 1, "retryIntervalInSeconds": 30, "secureOutput": False, "secureInput": False},
                    "typeProperties": {"notebookId": nb_ids["NB_01_ETL_Reconciled"], "workspaceId": WORKSPACE_ID},
                },
                {
                    "name": "3_ETL_Pipeline_2_Analytical",
                    "description": "ETL Pipeline 2: Join, Transform, Aggregate Reconciled Data -> Analytical Database (LH_Analytical_Weather)",
                    "type": "TridentNotebook",
                    "dependsOn": [{"activity": "2_ETL_Pipeline_1_Reconciled", "dependencyConditions": ["Succeeded"]}],
                    "policy": {"timeout": "0.12:00:00", "retry": 1, "retryIntervalInSeconds": 30, "secureOutput": False, "secureInput": False},
                    "typeProperties": {"notebookId": nb_ids["NB_02_ETL_Analytical"], "workspaceId": WORKSPACE_ID},
                },
                {
                    "name": "4A_SQL_Analysis",
                    "description": "SQL Analysis: Execute 7 research questions (JOIN, GROUP BY, HAVING, CTE, Window Functions) on Analytical Database",
                    "type": "TridentNotebook",
                    "dependsOn": [{"activity": "3_ETL_Pipeline_2_Analytical", "dependencyConditions": ["Succeeded"]}],
                    "policy": {"timeout": "0.12:00:00", "retry": 0, "retryIntervalInSeconds": 30, "secureOutput": False, "secureInput": False},
                    "typeProperties": {"notebookId": nb_ids["NB_03_SQL_Analysis"], "workspaceId": WORKSPACE_ID},
                },
                {
                    "name": "4B_Visualization_and_Findings",
                    "description": "Visualization & Findings: Generate analytical charts in OneLake & executive findings summary from Analytical Database",
                    "type": "TridentNotebook",
                    "dependsOn": [{"activity": "3_ETL_Pipeline_2_Analytical", "dependencyConditions": ["Succeeded"]}],
                    "policy": {"timeout": "0.12:00:00", "retry": 0, "retryIntervalInSeconds": 30, "secureOutput": False, "secureInput": False},
                    "typeProperties": {"notebookId": nb_ids["NB_04_Visualizations_Findings"], "workspaceId": WORKSPACE_ID},
                },
            ],
            "annotations": ["BDS2203", "Weather", "EndToEndArchitecture"],
        }
    }

    b64_pipe = base64.b64encode(json.dumps(pipeline_content).encode("utf-8")).decode("utf-8")
    log(f"Updating PL_Weather_EndToEnd_ETL ({PIPELINE_ID}) with exact 5-stage branching architecture...")
    r = requests.post(
        f"{FABRIC_API}/workspaces/{WORKSPACE_ID}/items/{PIPELINE_ID}/updateDefinition",
        headers=headers,
        json={"definition": {"parts": [{"path": "pipeline-content.json", "payload": b64_pipe, "payloadType": "InlineBase64"}]}},
        timeout=60,
    )
    poll_lro(r, headers, "Update PL_Weather_EndToEnd_ETL")
    log("PL_Weather_EndToEnd_ETL updated with all 5 stages (including parallel SQL + Visualization fork)!")

    log("Triggering live execution of updated PL_Weather_EndToEnd_ETL...")
    r_run = requests.post(
        f"{FABRIC_API}/workspaces/{WORKSPACE_ID}/items/{PIPELINE_ID}/jobs/instances?jobType=Pipeline",
        headers=headers, timeout=60,
    )
    if r_run.status_code not in (200, 202):
        raise RuntimeError(f"Failed to trigger pipeline ({r_run.status_code}): {r_run.text}")
    job_url = r_run.headers.get("Location")
    log(f"Pipeline triggered! Monitoring: {job_url}")

    if job_url:
        for attempt in range(90):
            time.sleep(10)
            rj = requests.get(job_url, headers=headers, timeout=30)
            if rj.status_code == 200:
                jb = rj.json()
                st = jb.get("status", "Unknown")
                log(f"  [+{10*(attempt+1)}s] Pipeline Status: {st}")
                if st in ("Completed", "Succeeded"):
                    log("SUCCESS: 5-stage branching PL_Weather_EndToEnd_ETL completed in Microsoft Fabric!")
                    return
                if st in ("Failed", "Cancelled"):
                    raise RuntimeError(f"Pipeline run ended with status {st}: {jb}")


if __name__ == "__main__":
    main()
