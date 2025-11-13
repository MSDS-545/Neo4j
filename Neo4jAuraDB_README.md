Neo4j Aura (cloud, zero install)

Create a free instance at Aura (Neo4j Aura Free).

Open its Neo4j Browser (built-in).

If your CSV is public on the web (e.g., GitHub “raw” URL, S3, Gist), you can load directly:

// Example: load people + follows straight from HTTPS
LOAD CSV WITH HEADERS FROM 'https://raw.githubusercontent.com/<you>/<repo>/main/people.csv' AS row
MERGE (p:Person {id: row.id}) SET p.name = row.name;

LOAD CSV WITH HEADERS FROM 'https://raw.githubusercontent.com/<you>/<repo>/main/follows.csv' AS row
MATCH (a:Person {id: row.person_id}), (b:Person {id: row.follows_id})
MERGE (a)-[:FOLLOWS]->(b);


If you can host your CSV temporarily (GitHub raw, Gist, S3 with public read), you can load from any Neo4j Browser (Aura, Desktop, local):

// replace URL with your real CSV link
LOAD CSV WITH HEADERS FROM 'https://<your-url>/FoodAccessResearchAtlas.csv' AS row
WITH row WHERE row.CensusTract IS NOT NULL AND row.CensusTract <> ''
MERGE (t:Tract {id: row.CensusTract})
SET t.State = row.State, t.County = row.County;  // add more properties as needed

. Create / open your Aura database

https://console.neo4j.io

Log in (or create a free account).

Click “+ New Instance” → “Aura Free”.

Name it (e.g. FoodAccessAtlasDB).

Wait for it to finish provisioning (takes ~1–2 min).

Once ready, you’ll see:

Connection URI (bolt+s://…)

Username (always neo4j)

Password (click “copy password” or set one)

Then click “Open with Browser” — it launches Neo4j Browser online.

2. Host your CSV file where Aura can reach it

Aura cannot access your local computer’s files.
It can only read from a public URL (like GitHub Raw, Google Drive direct link, Dropbox, or an S3 object with “public-read”).

Option A — easiest: use GitHub

Go to https://github.com

Create a new repo (can be private or public)

Upload your FoodAccessResearchAtlas.csv

Click the file → click “Raw”

Copy that URL — it should look like:

https://raw.githubusercontent.com/<username>/<repo>/main/FoodAccessResearchAtlas.csv

Option B — Google Drive or Dropbox

Google Drive: right-click file → “Share” → “Anyone with the link” → copy direct download link (not the preview link).

Dropbox: share link → change dl=0 → to dl=1.

3. Load your data in Neo4j Aura Browser

Once your Aura DB is running and you’re in the Browser:

Test connectivity:

RETURN "Aura is ready!" AS message;


Load the CSV via its public HTTPS URL:

LOAD CSV WITH HEADERS FROM 'https://raw.githubusercontent.com/<username>/<repo>/main/FoodAccessResearchAtlas.csv' AS row
WITH row
WHERE row.CensusTract IS NOT NULL AND row.CensusTract <> ''
MERGE (t:Tract {id: row.CensusTract})
SET t.State = row.State,
    t.County = row.County,
    t.Pop2010 = toInteger(row.Pop2010),
    t.HUNVFlag = toInteger(row.HUNVFlag),
    t.LILATracts_1And10 = toInteger(row.LILATracts_1And10);


Check the results:

MATCH (t:Tract) RETURN t LIMIT 10;


Create relationships (if applicable, e.g. IN_COUNTY, IN_STATE):

LOAD CSV WITH HEADERS FROM 'https://raw.githubusercontent.com/<username>/<repo>/main/FoodAccessResearchAtlas.csv' AS row
WITH trim(row.CensusTract) AS tractId, trim(row.County) AS countyName, trim(row.State) AS stateName
WHERE tractId <> '' AND countyName <> '' AND stateName <> ''
MATCH (t:Tract {id: tractId})
MERGE (s:State {name: stateName})
MERGE (c:County {name: countyName, state: stateName})
MERGE (c)-[:IN_STATE]->(s)
MERGE (t)-[:IN_COUNTY]->(c);


Visualize:

MATCH p=(t:Tract)-[:IN_COUNTY]->(:County)-[:IN_STATE]->(:State)
RETURN p LIMIT 50;


Switch the result view in the Browser to Graph mode to see nodes and relationships.

Optional – using the Neo4j Data Importer

If you prefer a visual import tool:

Visit https://data-importer.neo4j.io

Log in with your Neo4j Aura credentials (same as console.neo4j.io)

Upload the CSV

Draw node types and relationships visually

Click “Run in Neo4j Aura” — it sends the data directly to your database.