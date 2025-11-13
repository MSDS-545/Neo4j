For Docker
Start Neo4j
docker compose up -d

docker ps | grep neo4j

docker exec -it neo4j bash -lc 'ls -R /import'

Recreate the container
# from the folder with docker-compose.yml
docker compose down
docker compose up -d --force-recreate


(If Docker Desktop is on Mac/Windows, ensure Settings → Resources → File Sharing includes your project path.)

Verify files are visible in the container
docker exec -it neo4j bash -lc '
  ls -la /import
  ls -la /import/nodes /import/edges
  head -n2 /import/nodes/people.csv || true
  head -n2 /import/edges/follows.csv || true
'


docker exec -it neo4j bash -lc 'ls -l /import/nodes /import/edges'


/import/nodes/people.csv
/import/edges/follows.csv


docker exec -it neo4j cypher-shell -u neo4j -p 'neo4j123' -f /import/import.cql


"medium article" 
https://medium.com/@matthewghannoum/simple-graph-database-setup-with-neo4j-and-docker-compose-061253593b5a

https://medium.com/@matthewghannoum/import-your-csv-data-into-a-neo4j-graph-database-d019b95115b1