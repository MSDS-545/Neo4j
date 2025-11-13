Neo4j Desktop (local app, no Docker)

Install Neo4j Desktop and create/start a database.

Open Manage → Open Folder → Import; drop your CSVs there.

Open Neo4j Browser (from Desktop) and run:

// File is in the DB's Import folder
LOAD CSV WITH HEADERS FROM 'file:///people.csv' AS row
MERGE (p:Person {id: row.id}) SET p.name = row.name;

LOAD CSV WITH HEADERS FROM 'file:///follows.csv' AS row
MATCH (a:Person {id: row.person_id}), (b:Person {id: row.follows_id})
MERGE (a)-[:FOLLOWS]->(b);


Tip: In Browser, run :play import for a quick guided flow (drag-and-drop supported in Desktop).

3. Launch Neo4j Desktop

Open from Applications → Neo4j Desktop.
If prompted for permissions, click Open.

4. Sign in or skip

You’ll be asked to sign in with a Neo4j account (you can skip for local use or create a free account).

5. Create a project and database

Click “+ New Project”

Inside it → “Add Database” → “Local DBMS”

Give it a name, e.g. FoodAccessResearchAtlas

Choose a password (you’ll use this for Cypher queries)

Click Start

Neo4j Desktop will spin up a full local DB.
You’ll see a “Manage” button to open Neo4j Browser.

 6. Import your CSV data

Click the small gear ⚙️ beside your database → “Open Folder → Import”

Copy your FoodAccessResearchAtlas.csv file there

In Browser (which opens automatically), run:

LOAD CSV WITH HEADERS FROM 'file:///FoodAccessResearchAtlas.csv' AS row
WITH row WHERE row.CensusTract <> ''
MERGE (t:Tract {id: row.CensusTract})
SET t.State = row.State, t.County = row.County, t.Pop2010 = toInteger(row.Pop2010);


Run:

MATCH (t:Tract) RETURN t LIMIT 25;


Switch to Graph View to visualize nodes and relationships.

Neo4j Desktop → DB Manage → Open Folder → Import (drop CSV) → open Browser and run LOAD CSV from file:///....