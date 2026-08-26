# Neo4j Desktop Setup

This guide covers loading Food Access Research Atlas data into a local Neo4j database using Neo4j Desktop.

## Create a Local Database

Open Neo4j Desktop and create a new project.

Inside the project:

1. Add a local DBMS.
2. Give the database a name, such as `FoodAccessResearchAtlas`.
3. Set a password.
4. Start the database.

## Add the CSV File

Open the database import directory:

**Manage → Open Folder → Import**

Copy `FoodAccessResearchAtlas.csv` into that folder.

Neo4j Desktop reads local CSV files from the database import directory.

## Load the Food Access Dataset

Open Neo4j Browser and run:

```cypher
LOAD CSV WITH HEADERS FROM 'file:///FoodAccessResearchAtlas.csv' AS row
WITH row
WHERE row.CensusTract <> ''
MERGE (t:Tract {id: row.CensusTract})
SET t.State = row.State,
    t.County = row.County,
    t.Pop2010 = toInteger(row.Pop2010);
```

Verify the imported data:

```cypher
MATCH (t:Tract)
RETURN t
LIMIT 25;
```

Switch to **Graph View** to visualize the resulting nodes.

## Loading Other CSV Files

For a node file:

```cypher
LOAD CSV WITH HEADERS FROM 'file:///people.csv' AS row
MERGE (p:Person {id: row.id})
SET p.name = row.name;
```

For a relationship file:

```cypher
LOAD CSV WITH HEADERS FROM 'file:///follows.csv' AS row
MATCH (a:Person {id: row.person_id}),
      (b:Person {id: row.follows_id})
MERGE (a)-[:FOLLOWS]->(b);
```

Neo4j Browser also includes an import walkthrough:

```text
:play import
```
