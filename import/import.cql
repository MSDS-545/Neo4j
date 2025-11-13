// Make ID unique for Person nodes
CREATE CONSTRAINT person_id IF NOT EXISTS
FOR (p:Person) REQUIRE p.id IS UNIQUE;

// Load people
CALL {
  LOAD CSV WITH HEADERS FROM 'file:///dataset/nodes/persons.csv' AS row
  WITH toInteger(row.`id`) AS id, row.`name` AS name
  MERGE (p:Person {id:id})
  SET p.name = name
} IN TRANSACTIONS OF 1000 ROWS;

// Load follows relationships
CALL {
  LOAD CSV WITH HEADERS FROM 'file:///dataset/edges/follows.csv' AS row
  WITH toInteger(row.`person_id`) AS a_id, toInteger(row.`follows_id`) AS b_id
  MATCH (a:Person {id:a_id})
  MATCH (b:Person {id:b_id})
  MERGE (a)-[:FOLLOWS]->(b)
} IN TRANSACTIONS OF 10000 ROWS;
