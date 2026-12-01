
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Read Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")

# Connect to Gemini
client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-2.5-flash"


def summarize_ticket(description):
    """
    Generate a short summary of a customer support ticket.
    """

    if not description or not description.strip():
        raise ValueError("Ticket description cannot be empty.")

    prompt = f"""
    You are an assistant helping customer support agents.

    Summarize the following customer complaint in 2-3
    short sentences.

    Preserve the important facts and the customer's issue.
    Do not invent information.

    Customer complaint:
    {description}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()

def suggest_ticket_category(description):
    """
    Recommend a support ticket category using Gemini.
    """

    if not description or not description.strip():
        raise ValueError("Ticket description cannot be empty.")

    allowed_categories = [
        "Payment",
        "Account",
        "Technical",
        "Delivery",
        "Other"
    ]

    prompt = f"""
    You are a customer support classification assistant.

    Read the customer complaint and select exactly ONE
    category from this list:

    Payment
    Account
    Technical
    Delivery
    Other

    Return only the category name.
    Do not provide explanations.
    Do not invent information.

    Customer complaint:
    {description}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    category = response.text.strip()

    if category not in allowed_categories:
        return "Other"

    return category

def suggest_ticket_priority(description):
    """
    Recommend a support ticket priority using Gemini.
    """

    if not description or not description.strip():
        raise ValueError("Ticket description cannot be empty.")

    allowed_priorities = ["Low", "Medium", "High"]

    prompt = f"""
    You are a customer support priority classification assistant.

    Analyze the customer complaint and recommend exactly
    ONE priority:

    Low: Minor issue with limited impact.
    Medium: Issue requiring attention but not urgent.
    High: Urgent issue involving significant customer impact,
    such as payment problems, missing paid orders, or critical
    service failures.

    Return only one word: Low, Medium, or High.
    Do not invent information.

    Customer complaint:
    {description}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    priority = response.text.strip()

    if priority not in allowed_priorities:
        return "Medium"

    return priority

def generate_support_response(title, description, category, priority):
    """Generate a draft response for a support agent."""

    if not description or not description.strip():
        raise ValueError("Ticket description cannot be empty.")

    prompt = f"""
    You are a professional customer support assistant.

    Write a polite, empathetic and concise response to the
    customer based on this ticket.

    Ticket title: {title}
    Category: {category}
    Priority: {priority}
    Customer complaint: {description}

    Requirements:
    - Acknowledge the customer's issue.
    - Use professional and friendly language.
    - Explain that the support team will investigate.
    - Do not claim that a refund, replacement or resolution
      has already happened.
    - Do not invent company policies or timelines.
    - End by offering further assistance.

    Return only the suggested response.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()
