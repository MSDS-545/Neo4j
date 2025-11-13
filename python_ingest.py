#Runs from your laptop against Aura or Desktop—no special Neo4j config required.

# pip install neo4j pandas
from neo4j import GraphDatabase
import pandas as pd

CSV = "FoodAccessResearchAtlas.csv"  # local file path
URI = "bolt://localhost:7687"        # Aura: bolt+s://<host>:7687
AUTH = ("neo4j", "YOUR_PASSWORD")

df = pd.read_csv(CSV, dtype=str)  # keep strings (preserve leading zeros)
df = df.dropna(subset=["CensusTract"])

driver = GraphDatabase.driver(URI, auth=AUTH)

def setup(tx):
    tx.run("""
    CREATE CONSTRAINT tract_id IF NOT EXISTS
    FOR (t:Tract) REQUIRE t.id IS UNIQUE;
    CREATE CONSTRAINT county_key IF NOT EXISTS
    FOR (c:County) REQUIRE (c.name, c.state) IS UNIQUE;
    CREATE CONSTRAINT state_name IF NOT EXISTS
    FOR (s:State) REQUIRE s.name IS UNIQUE;
    """)

def upsert_batch(tx, rows):
    tx.run("""
    UNWIND $rows AS r
    WITH trim(r.CensusTract) AS tractId,
         trim(coalesce(r.State,'')) AS stateName,
         trim(coalesce(r.County,'')) AS countyName,
         r
    WHERE tractId <> ''
    MERGE (t:Tract {id: tractId})
    SET t.pop2010 = CASE WHEN r.Pop2010 IS NULL OR r.Pop2010='' THEN NULL ELSE toInteger(r.Pop2010) END,
        t.hunvFlag = CASE WHEN r.HUNVFlag IS NULL OR r.HUNVFlag='' THEN NULL ELSE toInteger(r.HUNVFlag) END
    FOREACH (_ IN CASE WHEN stateName<>'' THEN [1] ELSE [] END |
      MERGE (s:State {name: stateName})
      FOREACH (__ IN CASE WHEN countyName<>'' THEN [1] ELSE [] END |
        MERGE (c:County {name: countyName, state: stateName})
        MERGE (c)-[:IN_STATE]->(s)
        MERGE (t)-[:IN_COUNTY]->(c)
      )
    )
    """, rows=rows)

with driver.session(database="neo4j") as sess:
    sess.execute_write(setup)
    batch = []
    for _, row in df.iterrows():
        batch.append(row.to_dict())
        if len(batch) == 5000:
            sess.execute_write(upsert_batch, batch)
            batch = []
    if batch:
        sess.execute_write(upsert_batch, batch)

driver.close()