import glob
import os

for f in glob.glob("*.py"):
    with open(f, 'r') as file:
        content = file.read()
    
    # Replacements
    content = content.replace("import sys\n\n# Add root directory to python path\nsys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\n", "")
    content = content.replace("from core.db import engine", "from db import engine")
    content = content.replace("from api.schemas import", "from schemas import")
    content = content.replace("uvicorn api.main:app", "uvicorn api_main:app")
    
    with open(f, 'w') as file:
        file.write(content)

# Update Dockerfile
with open("Dockerfile", "r") as file:
    docker_req = file.read()
docker_req = docker_req.replace("api.main:app", "api_main:app")
with open("Dockerfile", "w") as file:
    file.write(docker_req)

# Update GitHub actions
with open(".github/workflows/main.yml", "r") as file:
    gh_actions = file.read()
gh_actions = gh_actions.replace("pytest tests/", "pytest")
with open(".github/workflows/main.yml", "w") as file:
    file.write(gh_actions)

print("Refactored imports!")
