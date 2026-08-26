# Food Access Data Application

This repository contains a set of Python applications and utilities for working with the USDA Food Access Research Atlas dataset.

The project includes:

- A Flask application for exploring food-access data and generating Plotly visualizations
- Unit tests for the Flask application and plotting utilities
- A FastAPI service for loading Food Access Research Atlas data into Neo4j
- A standalone Python import script for loading the dataset into Neo4j
- Docker support for running Neo4j locally
- Setup instructions for Neo4j Desktop and Neo4j AuraDB

## Project Structure

A typical repository layout is:

```text
.
├── FlaskTest.py
├── plot_utils.py
├── test_flasktest.py
├── import_food_access.py
├── app.py
├── requirements.txt
├── docker-compose.yml
├── FoodAccessResearchAtlas.csv
├── templates/
│   └── index.html
└── docs/
    ├── Dockerfile_README.md
    ├── fast_api_backend_README.md
    ├── Neo4jAuraDB_README.md
    ├── Neo4jDesktop_README.md
    └── PythonScript_README.md
```

File names and locations may vary slightly depending on how the repository is organized.

## Requirements

- Python 3.10 or later
- `pip`
- USDA Food Access Research Atlas dataset
- Neo4j, if using the graph database components
- Docker and Docker Compose, if using the containerized Neo4j setup

## Python Environment

Create a virtual environment from the repository root:

```bash
python3 -m venv .venv
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The project uses packages including Flask, Pandas, Plotly, Neo4j, FastAPI, Uvicorn, python-dotenv, and testing libraries.

## Dataset

The applications use the USDA Food Access Research Atlas dataset.

Place the dataset in the location expected by the application or update the configured path.

Example:

```text
FoodAccessResearchAtlas.csv
```

For Neo4j import scripts, the dataset path can be configured through a `.env` file.

## Flask Application

The Flask application provides a browser-based interface for working with the food-access dataset.

It uses:

- Flask for the web application
- Pandas for data handling
- Plotly for interactive visualizations
- `plot_utils.py` for generating plots and tables

Run the application with:

```bash
python FlaskTest.py
```

By default, open:

```text
http://127.0.0.1:5000
```

The application accepts a state selection, generates a Plotly visualization, and displays tabular data from the Food Access Research Atlas.

## Running Tests

The Flask application includes Python unit tests.

Run:

```bash
python -m unittest test_flasktest.py
```

For verbose output:

```bash
python -m unittest -v test_flasktest.py
```

The tests verify:

- The Flask home page returns a successful response
- Form submission works for a selected state
- Plot output is generated
- The selected state appears in the plot output
- Table output is generated
- Expected census-tract columns are present

## Neo4j Configuration

The repository supports several ways to work with Neo4j:

1. Local Neo4j installation
2. Neo4j Desktop
3. Neo4j with Docker
4. Neo4j AuraDB

### Environment Variables

For local Python or FastAPI imports, create a `.env` file:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=<YOUR_PASSWORD>
NEO4J_DATABASE=neo4j
CSV_PATH=/absolute/path/to/FoodAccessResearchAtlas.csv
```

Update the password and CSV path for your environment.

## Python Neo4j Import

The standalone import script loads the Food Access Research Atlas into Neo4j.

Run:

```bash
python import_food_access.py
```

The script connects to Neo4j using the values in `.env`.

The graph can include entities such as:

```text
(:Tract)-[:IN_COUNTY]->(:County)-[:IN_STATE]->(:State)
```

## FastAPI Neo4j Loader

The FastAPI service provides an endpoint for loading or reloading the Food Access Research Atlas into Neo4j.

Start the API:

```bash
uvicorn app:app --reload --port 8000
```

The service will run at:

```text
http://127.0.0.1:8000
```

Trigger the default import:

```bash
curl -X POST "http://127.0.0.1:8000/load"
```

To specify a CSV path and batch size:

```bash
curl -X POST   "http://127.0.0.1:8000/load?csv_path=/abs/path/FoodAccessResearchAtlas.csv&batch=10000"
```

## Neo4j with Docker

From the directory containing `docker-compose.yml`:

```bash
docker compose up -d
```

Confirm Neo4j is running:

```bash
docker ps | grep neo4j
```

If import files are mounted into `/import`, verify them with:

```bash
docker exec -it neo4j bash -lc 'ls -R /import'
```

If the configuration or import volume changes, recreate the container:

```bash
docker compose down
docker compose up -d --force-recreate
```

To run a Cypher import script stored in the container:

```bash
docker exec -it neo4j cypher-shell   -u neo4j   -p '<YOUR_PASSWORD>'   -f /import/import.cql
```

## Neo4j Desktop

For a local graphical Neo4j setup:

1. Open Neo4j Desktop.
2. Create a project.
3. Add and start a local DBMS.
4. Open the database import folder.
5. Copy `FoodAccessResearchAtlas.csv` into the import directory.
6. Open Neo4j Browser.

Example import:

```cypher
LOAD CSV WITH HEADERS FROM 'file:///FoodAccessResearchAtlas.csv' AS row
WITH row
WHERE row.CensusTract <> ''
MERGE (t:Tract {id: row.CensusTract})
SET t.State = row.State,
    t.County = row.County,
    t.Pop2010 = toInteger(row.Pop2010);
```

Verify:

```cypher
MATCH (t:Tract)
RETURN t
LIMIT 25;
```

## Neo4j AuraDB

Neo4j AuraDB can be used without installing Neo4j locally.

Because AuraDB cannot read files directly from a local machine, the CSV must be available through a reachable HTTPS URL.

Example:

```text
https://raw.githubusercontent.com/<username>/<repo>/main/FoodAccessResearchAtlas.csv
```

Load the dataset in Neo4j Browser:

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

Create county and state relationships:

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

Visualize the graph:

```cypher
MATCH p=(t:Tract)-[:IN_COUNTY]->(:County)-[:IN_STATE]->(:State)
RETURN p
LIMIT 50;
```

## Verify Neo4j Data

For a local Neo4j instance, open Neo4j Browser at:

```text
http://localhost:7474
```

A basic verification query is:

```cypher
MATCH (t:Tract)
RETURN count(t);
```

To verify the graph structure:

```cypher
MATCH (t:Tract)-[:IN_COUNTY]->(:County)-[:IN_STATE]->(:State)
RETURN count(t);
```

## Troubleshooting

### Missing Python package

If Python reports a `ModuleNotFoundError`, activate the virtual environment and reinstall the dependencies:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### Flask template not found

Confirm that the template is located at:

```text
templates/index.html
```

### Dataset not found

Check the path used by the Flask application, `plot_utils.py`, the import script, or `.env`.

### Neo4j connection failure

Confirm:

- Neo4j is running
- The Bolt URI is correct
- The username and password match the database
- The `.env` values match the active Neo4j instance

### Docker import files not visible

Confirm the volume mapping in `docker-compose.yml` and verify the files inside the container:

```bash
docker exec -it neo4j bash -lc 'ls -R /import'
```

## Additional Documentation

More detailed setup instructions are available in the repository-specific README files for:

- Docker and Neo4j
- FastAPI backend
- Neo4j AuraDB
- Neo4j Desktop
- Python import script
