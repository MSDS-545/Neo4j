# Food Access Neo4j Import Script

This guide covers loading the Food Access Research Atlas dataset into a local Neo4j database with a Python script.

The import creates graph entities such as `Tract`, `County`, and `State` and loads the CSV data into Neo4j.

## Prerequisites

Make sure Neo4j is running locally.

If Neo4j was installed with Homebrew:

```bash
brew services start neo4j
```

If needed, change the default Neo4j password:

```bash
cypher-shell -u neo4j -p neo4j --change-password
```

Verify the new credentials:

```bash
cypher-shell   -u neo4j   -p '<YOUR_PASSWORD>'   "RETURN 1;"
```

## Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Install Dependencies

```bash
pip install neo4j pandas fastapi uvicorn python-dotenv
```

## Configure the Environment

Create a `.env` file in the project directory:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=<YOUR_PASSWORD>
NEO4J_DATABASE=neo4j
CSV_PATH=/absolute/path/to/FoodAccessResearchAtlas.csv
```

Update `NEO4J_PASSWORD` and `CSV_PATH` for your local setup.

## Run the Import

```bash
python import_food_access.py
```

The script connects to Neo4j using the values in `.env` and loads the Food Access Research Atlas data into the graph.
