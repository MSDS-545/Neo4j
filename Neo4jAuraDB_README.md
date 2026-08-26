# Neo4j AuraDB Setup

This guide covers loading Food Access Research Atlas data into Neo4j AuraDB.

## Create an AuraDB Instance

Go to the Neo4j Aura console and create an Aura Free instance.

After the instance is provisioned, save the connection details:

- Connection URI
- Username
- Password

Then open the database in Neo4j Browser.

## Host the CSV File

AuraDB cannot read files directly from your local machine. The CSV must be available through a reachable HTTPS URL.

A GitHub raw file URL can be used, for example:

```text
https://raw.githubusercontent.com/<username>/<repo>/main/FoodAccessResearchAtlas.csv
```

## Test the Connection

In Neo4j Browser, run:

```cypher
RETURN "Aura is ready!" AS message;
```

## Load Tract Data

Replace the URL with the location of your CSV file:

```cypher
LOAD CSV WITH HEADERS FROM
'https://raw.githubusercontent.com/<username>/<repo>/main/FoodAccessResearchAtlas.csv'
AS row
WITH row
WHERE row.CensusTract IS NOT NULL
  AND row.CensusTract <> ''
MERGE (t:Tract {id: row.CensusTract})
SET t.State = row.State,
    t.County = row.County,
    t.Pop2010 = toInteger(row.Pop2010),
    t.HUNVFlag = toInteger(row.HUNVFlag),
    t.LILATracts_1And10 = toInteger(row.LILATracts_1And10);
```

Verify the import:

```cypher
MATCH (t:Tract)
RETURN t
LIMIT 10;
```

## Create County and State Relationships

```cypher
LOAD CSV WITH HEADERS FROM
'https://raw.githubusercontent.com/<username>/<repo>/main/FoodAccessResearchAtlas.csv'
AS row
WITH
  trim(row.CensusTract) AS tractId,
  trim(row.County) AS countyName,
  trim(row.State) AS stateName
WHERE tractId <> ''
  AND countyName <> ''
  AND stateName <> ''
MATCH (t:Tract {id: tractId})
MERGE (s:State {name: stateName})
MERGE (c:County {name: countyName, state: stateName})
MERGE (c)-[:IN_STATE]->(s)
MERGE (t)-[:IN_COUNTY]->(c);
```

## Visualize the Graph

```cypher
MATCH p=(t:Tract)-[:IN_COUNTY]->(:County)-[:IN_STATE]->(:State)
RETURN p
LIMIT 50;
```

Switch the result view to **Graph** in Neo4j Browser to inspect the nodes and relationships.

## Loading Other CSV Files

For smaller datasets, the same approach can be used for other node and relationship files:

```cypher
LOAD CSV WITH HEADERS FROM
'https://raw.githubusercontent.com/<you>/<repo>/main/people.csv'
AS row
MERGE (p:Person {id: row.id})
SET p.name = row.name;
```

```cypher
LOAD CSV WITH HEADERS FROM
'https://raw.githubusercontent.com/<you>/<repo>/main/follows.csv'
AS row
MATCH (a:Person {id: row.person_id}),
      (b:Person {id: row.follows_id})
MERGE (a)-[:FOLLOWS]->(b);
```

## Neo4j Data Importer

Neo4j Data Importer can also be used as a visual alternative to writing `LOAD CSV` statements manually.

Upload the CSV, define the node labels and relationships, and run the import against the AuraDB instance.
