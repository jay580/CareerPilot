# CareerPilot

A Streamlit scaffold for a privacy-conscious, multi-agent job search workflow.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

The workflow and integrations are scaffolding only; configure credentials in
`.env` and implement the provider-specific search and LLM calls before use.

Run the scaffold checks with `python -m unittest discover -s tests`.