

# 1) Use a virtualenv (recommended)
python3 -m venv .venv
source .venv/bin/activate

# 2) Install deps (works on Py3.9)
pip install "uvicorn[standard]" fastapi neo4j pandas python-dotenv

# 3) Create .env (edit values)
cat > .env <<'EOF'
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=<YOUR_PASSWORD>
NEO4J_DATABASE=neo4j
CSV_PATH=/absolute/path/to/FoodAccessResearchAtlas.csv
EOF

# 4) Start the API
uvicorn app:app --reload --port 8000



Trigger import (Terminal):

curl -X POST "http://127.0.0.1:8000/load"
# or specify a file explicitly:
curl -X POST "http://127.0.0.1:8000/load?csv_path=/abs/path/FoodAccessResearchAtlas.csv&batch=10000"



Then, in Browser (http://localhost:7474), try:

MATCH (t:Tract)-[:IN_COUNTY]->(:County)-[:IN_STATE]->(:State)
RETURN count(t);

brew services stop neo4j
# Find neo4j-admin; adjust if your path differs
/opt/homebrew/opt/neo4j/bin/neo4j-admin dbms set-initial-password 'MyNewStrongPwd!123'
brew services start neo4j

# sanity check
cypher-shell -a bolt://localhost:7687 -u neo4j -p 'MyNewStrongPwd!123' -d neo4j "RETURN 1;"

Step 3 — Make your app use the same creds

Open your .env (or however you pass config) and set:

NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=MyNewStrongPwd!123
NEO4J_DATABASE=neo4j