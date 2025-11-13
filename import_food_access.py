import os
import pandas as pd
from neo4j import GraphDatabase, basic_auth
from dotenv import load_dotenv

load_dotenv()
URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
USER = os.getenv("NEO4J_USER", "neo4j")
PWD  = os.getenv("NEO4J_PASSWORD")
DB   = os.getenv("NEO4J_DATABASE", "neo4j")
CSV  = os.getenv("CSV_PATH")

BATCH = 5000  # tune for speed/memory

SCHEMA_CYPHER = """
CREATE CONSTRAINT tract_id IF NOT EXISTS
FOR (t:Tract) REQUIRE t.id IS UNIQUE;

CREATE CONSTRAINT county_key IF NOT EXISTS
FOR (c:County) REQUIRE (c.name, c.state) IS UNIQUE;

CREATE CONSTRAINT state_name IF NOT EXISTS
FOR (s:State) REQUIRE s.name IS UNIQUE;
"""

UPSERT_BATCH_CYPHER = """
UNWIND $rows AS r
WITH
  trim(r.CensusTract) AS tractId,
  trim(coalesce(r.State,''))  AS stateName,
  trim(coalesce(r.County,'')) AS countyName,
  r
WHERE tractId <> ''
MERGE (t:Tract {id: tractId})
SET
  t.pop2010        = CASE WHEN r.Pop2010        IS NULL OR r.Pop2010=''        THEN NULL ELSE toInteger(r.Pop2010)        END,
  t.urban          = CASE WHEN r.Urban          IS NULL OR r.Urban=''          THEN NULL ELSE toInteger(r.Urban)          END,
  t.hunvFlag       = CASE WHEN r.HUNVFlag       IS NULL OR r.HUNVFlag=''       THEN NULL ELSE toInteger(r.HUNVFlag)       END,
  t.lila_1and10    = CASE WHEN r.LILATracts_1And10    IS NULL OR r.LILATracts_1And10=''    THEN NULL ELSE toInteger(r.LILATracts_1And10)    END,
  t.lila_halfand10 = CASE WHEN r.LILATracts_halfAnd10 IS NULL OR r.LILATracts_halfAnd10='' THEN NULL ELSE toInteger(r.LILATracts_halfAnd10) END,
  t.lila_1and20    = CASE WHEN r.LILATracts_1And20    IS NULL OR r.LILATracts_1And20=''    THEN NULL ELSE toInteger(r.LILATracts_1And20)    END,
  t.lila_vehicle   = CASE WHEN r.LILATracts_Vehicle   IS NULL OR r.LILATracts_Vehicle=''   THEN NULL ELSE toInteger(r.LILATracts_Vehicle)   END;

FOREACH (_ IN CASE WHEN stateName<>'' THEN [1] ELSE [] END |
  MERGE (s:State {name: stateName})
  FOREACH (__ IN CASE WHEN countyName<>'' THEN [1] ELSE [] END |
    MERGE (c:County {name: countyName, state: stateName})
    MERGE (c)-[:IN_STATE]->(s)
    MERGE (t)-[:IN_COUNTY]->(c)
  )
)
"""

def main():
    if not (CSV and os.path.exists(CSV)):
        raise SystemExit(f"CSV not found: {CSV}")
    driver = GraphDatabase.driver(URI, auth=basic_auth(USER, PWD))
    with driver.session(database=DB) as s:
        s.run(SCHEMA_CYPHER).consume()
        # stream in chunks so we don't load whole CSV to memory
        for chunk in pd.read_csv(CSV, dtype=str, chunksize=BATCH):
            rows = chunk.where(pd.notnull(chunk), None).to_dict("records")
            s.run(UPSERT_BATCH_CYPHER, rows=rows).consume()
    driver.close()
    print("Import complete.")

if __name__ == "__main__":
    main()
