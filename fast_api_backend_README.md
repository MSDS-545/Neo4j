# FastAPI Backend with Neo4j

This guide covers running the FastAPI backend used to load Food Access Research Atlas data into Neo4j.

## Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Install Dependencies

```bash
pip install "uvicorn[standard]" fastapi neo4j pandas python-dotenv
```

## Configure Environment Variables

Create a `.env` file in the project directory:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=<YOUR_PASSWORD>
NEO4J_DATABASE=neo4j
CSV_PATH=/absolute/path/to/FoodAccessResearchAtlas.csv
```

Update the password and CSV path for your local environment.

## Start the API

```bash
uvicorn app:app --reload --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## Load the Dataset

Trigger the default import:

```bash
curl -X POST "http://127.0.0.1:8000/load"
```

To provide a CSV path and batch size explicitly:

```bash
curl -X POST   "http://127.0.0.1:8000/load?csv_path=/abs/path/FoodAccessResearchAtlas.csv&batch=10000"
```

## Verify the Import in Neo4j

Open Neo4j Browser at:

```text
http://localhost:7474
```

Run:

```cypher
MATCH (t:Tract)-[:IN_COUNTY]->(:County)-[:IN_STATE]->(:State)
RETURN count(t);
```

## Reset the Local Neo4j Password

If Neo4j was installed with Homebrew:

```bash
brew services stop neo4j
/opt/homebrew/opt/neo4j/bin/neo4j-admin dbms set-initial-password 'MyNewStrongPwd!123'
brew services start neo4j
```

Verify the connection:

```bash
cypher-shell   -a bolt://localhost:7687   -u neo4j   -p 'MyNewStrongPwd!123'   -d neo4j   "RETURN 1;"
```

Then update `.env` to use the same credentials:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=MyNewStrongPwd!123
NEO4J_DATABASE=neo4j
```
