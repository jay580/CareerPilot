import re
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from src.state import JobSearchState
from src.schemas import StructuredResume
from src.utils.pdf_loader import extract_text_from_pdf

def strip_pii(text: str) -> str:
    """Removes email addresses and phone numbers to protect privacy and save tokens."""
    # Remove emails
    text = re.sub(r'\S+@\S+\.\S+', '[EMAIL_REDACTED]', text)
    # Remove phone numbers (handles +91, standard 10-digit, dashes, spaces)
    text = re.sub(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', '[PHONE_REDACTED]', text)
    return text

def resume_parser_node(state: JobSearchState) -> dict:
    """
    LangGraph Node 1: Extracts text from PDF and parses it into a structured Pydantic schema.
    """
    pdf_path = state.get("pdf_path")
    if not pdf_path:
        return {"error": "No PDF path provided in state."}

    try:
        # 1. Extract raw text
        raw_text = extract_text_from_pdf(pdf_path)
        if not raw_text:
            return {"error": "Could not extract text from the uploaded PDF. It might be a scanned image."}

        # 2. Strip sensitive PII before LLM call
        sanitized_text = strip_pii(raw_text)

        # 3. Initialize LLM with structured output
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.8-flash",
            temperature=0  # Deterministic extraction
        )
        structured_llm = llm.with_structured_output(StructuredResume)

        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are an expert technical recruiter and resume parser. "
                "Extract key information from the provided resume text accurately. "
                "Normalize skill names (e.g., 'React.js' -> 'React', 'Postgres' -> 'PostgreSQL'). "
                "Do not invent or hallucinate experience or skills not present in the text."
                "While listing skills, list them in order of relevance and frequency. "
            )),
            ("human", "Parse the following resume:\n\n{resume_text}")
        ])

        chain = prompt | structured_llm
        parsed_data: StructuredResume = chain.invoke({"resume_text": sanitized_text})

        # 4. Return updates to LangGraph state
        return {
            "raw_resume_text": sanitized_text,
            "structured_resume": parsed_data.model_dump(),
            "error": None
        }

    except Exception as e:
        return {"error": f"Resume parsing failed: {str(e)}"}


    