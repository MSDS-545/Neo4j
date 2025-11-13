a Python CLI script (quickest: run once to load),

a tiny FastAPI backend (hit an endpoint to (re)load anytime).

Neo4j doesn’t use SQL tables; you’ll define labels (e.g., :Tract, :County, :State) and constraints (unique keys). The code below creates those and ingests your CSV in batches.

Prereqs (macOS, Homebrew install)
# Make sure Neo4j is running
brew services start neo4j

# Set/know your password (first run often forces a change)
cypher-shell -u neo4j -p neo4j --change-password
# …then reconnect once with the new password to confirm
cypher-shell -u neo4j -p '<YOUR_PASSWORD>' "RETURN 1;"


Python deps:

python3 -m venv .venv && source .venv/bin/activate
pip install neo4j pandas fastapi uvicorn python-dotenv


Create a .env in your project folder:

NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=<YOUR_PASSWORD>
NEO4J_DATABASE=neo4j
CSV_PATH=/absolute/path/to/FoodAccessResearchAtlas.csv

Run: 
python import_food_access.py
