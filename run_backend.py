import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath("backend"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
