from dotenv import load_dotenv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.nodes.resume_parser import resume_parser_node
from src.nodes.search_agent import search_agent_node

load_dotenv()

if __name__ == "__main__":
    state = {
        "pdf_path": "C:\\Users\\jnark\\Downloads\\WhatsApp Image 2026-12-12 at 16.52.54.pdf",  # Place a test PDF in your root folder  
        "user_preferences": {
            "target_role": "AI ML Intern",
            "location": "India"
        }
    }

    # Step 1: Parse PDF Resume
    print("1. Parsing resume...")
    state.update(resume_parser_node(state))
    if state.get("error"):
        print("Parser Error:", state["error"])
        exit(1)

    print("   Extracted Skills:", state["structured_resume"]["skills"][:10])

    # Step 2: Search Live Jobs
    print("\n2. Running Search Agent...")
    state.update(search_agent_node(state))
    if state.get("error"):
        print("Search Error:", state["error"])
        exit(1)

    print("   LLM Generated Queries:", state["search_queries"])
    print(f"   Total Unique Jobs Found: {len(state['raw_jobs'])}\n")

    for i, job in enumerate(state["raw_jobs"][:8], 1):
        print(f"   [{i}] {job['title']} — {job['company']} ({job['location']}) [{job['source']}]")
        print(f"       Link: {job['apply_link'][:70]}...")