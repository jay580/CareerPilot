import json
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.nodes.resume_parser import resume_parser_node

load_dotenv()

if __name__ == "__main__":
    # Mock initial LangGraph state
    initial_state = {
        "pdf_path": "C:\\Users\\jnark\\Downloads\\WhatsApp Image 2026-12-12 at 16.52.54.pdf",  # Place a test PDF in your root folder
        "user_preferences": {"target_role": "AI/ML Intern", "location": "Remote"}
    }

    result = resume_parser_node(initial_state)

    if result.get("error"):
        print("Error:", result["error"])
    else:
        print("=== PARSED STRUCTURED RESUME ===")
        print(json.dumps(result["structured_resume"], indent=2))