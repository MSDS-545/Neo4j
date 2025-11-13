# app.py
import os
from typing import Optional

import pandas as pd
from fastapi import FastAPI, HTTPException
from neo4j import GraphDatabase, basic_auth
from dotenv import load_dotenv

load_dotenv()

URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
USER = os.getenv("NEO4J_USER", "neo4j")
PWD  = os.getenv("NEO4J_PASSWORD", "MyNewStrongPwd!123")
DB   = os.getenv("NEO4J_DATABASE", "neo4j")
CSV_DEFAULT = os.getenv("CSV_PATH")  # optional

app = FastAPI(title="Neo4j CSV Loader (Py3.9)")

SCHEMA = """
CREATE CONSTRAINT tract_id IF NOT EXISTS FOR (t:Tract) REQUIRE t.id IS UNIQUE;
CREATE CONSTRAINT county_key IF NOT EXISTS FOR (c:County) REQUIRE (c.name, c.state) IS UNIQUE;
CREATE CONSTRAINT state_name IF NOT EXISTS FOR (s:State) REQUIRE s.name IS UNIQUE;
"""

UPSERT = """
UNWIND $rows AS r
WITH trim(r.CensusTract) AS tractId,
     trim(coalesce(r.State,''))  AS stateName,
     trim(coalesce(r.County,'')) AS countyName,
     r
WHERE tractId <> ''
MERGE (t:Tract {id: tractId})
SET t.pop2010 = CASE WHEN r.Pop2010 IS NULL OR r.Pop2010='' THEN NULL ELSE toInteger(r.Pop2010) END
FOREACH (_ IN CASE WHEN stateName<>'' THEN [1] ELSE [] END |
  MERGE (s:State {name: stateName})
  FOREACH (__ IN CASE WHEN countyName<>'' THEN [1] ELSE [] END |
    MERGE (c:County {name: countyName, state: stateName})
    MERGE (c)-[:IN_STATE]->(s)
    MERGE (t)-[:IN_COUNTY]->(c)
  )
)
"""

def ingest(csv_path: str, batch: int = 5000):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(csv_path)
    driver = GraphDatabase.driver(URI, auth=basic_auth(USER, PWD))
    try:
        with driver.session(database=DB) as s:
            s.run(SCHEMA).consume()
            for chunk in pd.read_csv(csv_path, dtype=str, chunksize=batch):
                rows = chunk.where(pd.notnull(chunk), None).to_dict("records")
                s.run(UPSERT, rows=rows).consume()
    finally:
        driver.close()

@app.post("/load")
def load(csv_path: Optional[str] = None, batch: int = 5000):
    path = csv_path or CSV_DEFAULT
    if not path:
        raise HTTPException(status_code=400, detail="Provide csv_path query param or set CSV_PATH in .env")
    try:
        ingest(path, batch)
        return {"status": "ok", "csv": path, "batch": batch}
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=f"CSV not found: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
