import importlib
import os
import subprocess
import sys


def _ensure_packages(packages: list[tuple[str, str]]) -> None:
    for import_name, pip_name in packages:
        try:
            importlib.import_module(import_name)
        except ImportError:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", pip_name],
                check=False,
            )


_ensure_packages([("google.genai", "google-genai")])

from google import genai  # noqa: E402

PERSONAS = {
    "MELCHIOR-1": "Pure logic, efficiency, empirical probability, and practical trade-offs.",
    "BALTHASAR-2": "Protection, safety, risk aversion, and human well-being.",
    "CASPER-3": "Personal ambition, authentic desire, and bold instinct.",
}


def run_magi_deliberation(question: str, model: str = "gemini-2.5-flash") -> str:
    """Runs a 3-persona MAGI evaluation and returns a readable summary."""
    question = (question or "").strip()
    if not question:
        return "Please provide a question or decision for MAGI to evaluate."

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return "Missing GEMINI_API_KEY environment variable."

    client = genai.Client(api_key=api_key)
    lines = [f"MAGI Deliberation: {question}"]

    for unit, trait in PERSONAS.items():
        prompt = (
            f"You are {unit} in the MAGI system. Your perspective: {trait}\n"
            f"Evaluate this question concisely in 2-3 sentences and end with "
            f"VOTE: APPROVE, VOTE: DENY, or VOTE: CONDITIONAL.\n\nQuestion: {question}"
        )
        try:
            response = client.models.generate_content(model=model, contents=prompt)
            reply = (response.text or "No response.").strip()
        except Exception as exc:
            reply = f"Error on {unit}: {exc}"
        lines.append(f"\n[{unit}]\n{reply}")

    return "\n".join(lines)


def run(question: str = "") -> str:
    return run_magi_deliberation(question)
