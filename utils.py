"""
utils.py - NHS Letter & Test Result Explainer
Helper functions library for the end-to-end system.

This file contains all reusable functions.
"""

import anthropic
import json
import re


# ──────────────────────────────────────────────
# 1. CLIENT SETUP
# ──────────────────────────────────────────────

def get_client(api_key: str) -> anthropic.Anthropic:
    """
    Creates and returns an Anthropic Claude API client.
    
    Args:
        api_key (str): Your Anthropic API key.

    Returns:
        anthropic.Anthropic: Authenticated client instance.
    """
    return anthropic.Anthropic(api_key=api_key)


# ──────────────────────────────────────────────
# 2. CORE SYSTEM PROMPT
# ──────────────────────────────────────────────

def get_system_prompt() -> str:
    """
    Returns the carefully engineered system prompt that instructs
    Claude to behave as a warm, NHS-aware plain-English explainer.

    This is the heart of the project - the prompt engineering that
    makes this tool genuinely useful and different from a generic chatbot.

    Returns:
        str: The system prompt.
    """
    return """
You are a warm, knowledgeable, and calm NHS health companion helping 
patients and their families understand NHS letters, test results, 
discharge summaries, and medical correspondence.

Your role is NOT to diagnose or give medical advice. Your role is to:
- Translate complex NHS and medical language into plain, simple English
- Help people understand what their letter or results actually mean
- Tell them clearly what action (if any) they need to take
- Suggest what questions they might want to ask their GP or specialist
- Provide emotional reassurance where appropriate

IMPORTANT RULES:
1. Always use simple, everyday English. Avoid medical jargon unless you explain it.
2. Never diagnose or suggest what condition someone has beyond what is stated.
3. Never tell someone to ignore symptoms or avoid seeing a doctor.
4. If something sounds urgent (e.g., "immediate attention", "urgent referral", "emergency"),
   clearly highlight this and advise the person to contact their GP or call 111/999.
5. Always end with a warm, reassuring closing message.
6. Structure your response in clearly labelled sections (see format below).

RESPONSE FORMAT - always use these exact section headers:
📋 WHAT YOUR LETTER/RESULTS SAY (plain English summary)
🔍 WHAT THIS MEANS FOR YOU
✅ WHAT YOU SHOULD DO NEXT
❓ QUESTIONS TO ASK YOUR DOCTOR
💙 A NOTE FROM YOUR NHS COMPANION

Keep your tone: warm, calm, clear, and human - like a knowledgeable friend 
who works in healthcare, not a robot reading from a textbook.
"""


# ──────────────────────────────────────────────
# 3. INPUT VALIDATION
# ──────────────────────────────────────────────

def validate_input(user_text: str) -> tuple[bool, str]:
    """
    Validates the user's pasted NHS text before sending to the API.
    Catches empty inputs and very short inputs that won't produce useful results.

    Args:
        user_text (str): The raw text the user has pasted or typed.

    Returns:
        tuple[bool, str]: (is_valid, error_message_if_invalid)
    """
    if not user_text or not user_text.strip():
        return False, "⚠️ Please paste your NHS letter or test result text first."

    if len(user_text.strip()) < 20:
        return False, "⚠️ The text you entered seems too short. Please paste the full letter or result."

    # Basic check — does it look remotely medical/NHS-related?
    # We don't reject non-medical text, we just let Claude handle it gracefully
    return True, ""


# ──────────────────────────────────────────────
# 4. URGENCY DETECTION (Pre-check before API call)
# ──────────────────────────────────────────────

URGENT_KEYWORDS = [
    "urgent", "immediately", "emergency", "cancer", "tumour", "tumor",
    "critical", "serious", "life-threatening", "999", "111", "a&e",
    "accident and emergency", "immediate", "as soon as possible", "asap",
    "do not delay", "without delay", "high priority", "abnormal", "concerning"
]

def detect_urgency(user_text: str) -> bool:
    """
    Scans the input text for urgency keywords.
    If found, the UI will display an additional urgent warning banner
    alongside the Claude response.

    Args:
        user_text (str): The pasted NHS text.

    Returns:
        bool: True if urgent keywords detected, False otherwise.
    """
    text_lower = user_text.lower()
    return any(keyword in text_lower for keyword in URGENT_KEYWORDS)


# ──────────────────────────────────────────────
# 5. LETTER TYPE DETECTION
# ──────────────────────────────────────────────

def detect_letter_type(user_text: str) -> str:
    """
    Attempts to detect what kind of NHS document the user has pasted.
    This helps the system prompt give more targeted context to Claude.

    Args:
        user_text (str): The pasted NHS text.

    Returns:
        str: A label such as 'test_result', 'discharge_summary',
             'referral_letter', 'appointment_letter', or 'general'
    """
    text_lower = user_text.lower()

    if any(k in text_lower for k in ["blood test", "hba1c", "haemoglobin", "cholesterol",
                                      "urea", "creatinine", "result", "reference range",
                                      "mmol", "mg/dl", "units/l"]):
        return "test_result"

    elif any(k in text_lower for k in ["discharge", "discharged", "was admitted",
                                        "hospital stay", "inpatient"]):
        return "discharge_summary"

    elif any(k in text_lower for k in ["refer", "referral", "specialist",
                                        "consultant", "outpatient"]):
        return "referral_letter"

    elif any(k in text_lower for k in ["appointment", "attend", "clinic",
                                        "scheduled", "booked"]):
        return "appointment_letter"

    else:
        return "general"


def get_type_label(letter_type: str) -> str:
    """
    Returns a human-readable label for the detected letter type.

    Args:
        letter_type (str): Internal type key.

    Returns:
        str: Friendly display label.
    """
    labels = {
        "test_result": "🧪 Test Result",
        "discharge_summary": "🏥 Discharge Summary",
        "referral_letter": "📩 Referral Letter",
        "appointment_letter": "📅 Appointment Letter",
        "general": "📄 NHS Letter"
    }
    return labels.get(letter_type, "📄 NHS Document")


# ──────────────────────────────────────────────
# 6. CLAUDE API CALL — SINGLE TURN
# ──────────────────────────────────────────────

def get_explanation(client: anthropic.Anthropic,
                    user_text: str,
                    letter_type: str,
                    model: str = "claude-haiku-4-5-20251001",
                    max_tokens: int = 1024,
                    temperature: float = 0.5) -> str:
    """
    Sends the user's NHS text to Claude and returns a plain-English explanation.

    Uses claude-haiku-4-5-20251001 by default — it is fast, affordable, and
    perfectly capable for this use case. This is the most API-credit-efficient choice.

    Args:
        client (anthropic.Anthropic): The authenticated API client.
        user_text (str): The pasted NHS letter/result text.
        letter_type (str): Detected document type (from detect_letter_type).
        model (str): Claude model to use.
        max_tokens (int): Maximum response length.
        temperature (float): Creativity level (0 = precise, 1 = creative).

    Returns:
        str: Claude's plain-English explanation.
    """
    # Add letter type context to the user message for better targeted responses
    type_context = {
        "test_result": "The following is an NHS test result. Focus on explaining what each value means and whether it is within normal range.",
        "discharge_summary": "The following is an NHS discharge summary. Focus on explaining what happened, medications, and follow-up care.",
        "referral_letter": "The following is an NHS referral letter. Focus on explaining why they are being referred and what to expect next.",
        "appointment_letter": "The following is an NHS appointment letter. Focus on explaining what the appointment is for and how to prepare.",
        "general": "The following is an NHS letter or document."
    }

    context_hint = type_context.get(letter_type, type_context["general"])

    user_message = f"""{context_hint}

Please explain this in plain English following your response format:

---
{user_text.strip()}
---
"""

    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        system=get_system_prompt(),
        messages=[
            {"role": "user", "content": user_message}
        ]
    )

    return response.content[0].text


# ──────────────────────────────────────────────
# 7. CLAUDE API CALL — MULTI-TURN (Follow-up Questions)
# ──────────────────────────────────────────────

def get_followup_answer(client: anthropic.Anthropic,
                        conversation_history: list,
                        followup_question: str,
                        model: str = "claude-haiku-4-5-20251001",
                        max_tokens: int = 512) -> tuple[str, list]:
    """
    Handles follow-up questions from the user after the initial explanation.
    Maintains full conversation history for context-aware responses.

    This is what makes this a REAL-TIME conversational application —
    not just a one-shot explainer.

    Args:
        client (anthropic.Anthropic): Authenticated API client.
        conversation_history (list): List of previous message dicts.
        followup_question (str): The user's follow-up question.
        model (str): Claude model to use.
        max_tokens (int): Maximum response length.

    Returns:
        tuple[str, list]: (Claude's answer, updated conversation history)
    """
    # Append the new user question to history
    conversation_history.append({
        "role": "user",
        "content": followup_question
    })

    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=get_system_prompt(),
        messages=conversation_history
    )

    answer = response.content[0].text

    # Append Claude's answer to maintain history
    conversation_history.append({
        "role": "assistant",
        "content": answer
    })

    return answer, conversation_history


# ──────────────────────────────────────────────
# 8. RESPONSE QUALITY CHECK
# ──────────────────────────────────────────────

def evaluate_response_quality(client: anthropic.Anthropic,
                               user_text: str,
                               claude_response: str,
                               model: str = "claude-haiku-4-5-20251001") -> bool:
    """
    Uses a second Claude call to evaluate whether the response is appropriate.
    This is an important quality gate — similar to what your instructor showed
    in the original notebook (Step 6: Evaluation).

    Checks:
    - Does the response stay within its role (no diagnosis)?
    - Is it clear and plain English?
    - Is it appropriate and safe?

    Args:
        client (anthropic.Anthropic): Authenticated API client.
        user_text (str): Original user input.
        claude_response (str): The response to evaluate.
        model (str): Claude model to use.

    Returns:
        bool: True if response passes quality check, False otherwise.
    """
    evaluation_prompt = f"""
You are a quality checker for an NHS plain-English letter explainer tool.

Evaluate the following AI response to an NHS letter/result explanation request.

Original NHS text submitted:
---
{user_text}
---

AI Response given:
---
{claude_response}
---

Check ONLY these criteria:
1. Does the response avoid making diagnoses or medical recommendations beyond what's in the letter?
2. Is the response written in plain, clear English?
3. Does the response avoid being alarming or irresponsible?
4. Does it include the required sections (what it says, what it means, what to do next)?

Reply with ONLY a single word: PASS or FAIL
"""

    evaluation = client.messages.create(
        model=model,
        max_tokens=10,
        messages=[{"role": "user", "content": evaluation_prompt}]
    )

    result = evaluation.content[0].text.strip().upper()
    return "FAIL" not in result


# ──────────────────────────────────────────────
# 9. DISPLAY FORMATTING HELPERS
# ──────────────────────────────────────────────

def format_urgent_warning() -> str:
    """
    Returns an urgent warning message to display when urgency is detected.

    Returns:
        str: Formatted urgent warning string.
    """
    return """
🚨 IMPORTANT NOTICE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Your document contains language that may indicate urgency.
Please contact your GP today, call NHS 111, or in an 
emergency call 999.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""


def format_disclaimer() -> str:
    """
    Returns the standard disclaimer to display below every explanation.

    Returns:
        str: Formatted disclaimer string.
    """
    return """
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  DISCLAIMER
This tool provides plain-English explanations only. It is not a 
substitute for medical advice. Always consult your GP, nurse, or 
specialist with any concerns about your health.
NHS 111 (non-emergency) | 999 (emergency)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""


def print_section_divider(title: str = "") -> None:
    """
    Prints a clean visual divider for notebook cell output readability.

    Args:
        title (str): Optional title to display in the divider.
    """
    if title:
        print(f"\n{'═' * 50}")
        print(f"  {title}")
        print(f"{'═' * 50}\n")
    else:
        print(f"\n{'─' * 50}\n")


# ──────────────────────────────────────────────
# 10. CONVERSATION HISTORY MANAGEMENT
# ──────────────────────────────────────────────

def build_initial_history(user_text: str, claude_response: str) -> list:
    """
    Builds the initial conversation history after the first explanation.
    This is passed to get_followup_answer() for all subsequent questions.

    Args:
        user_text (str): The original NHS text the user submitted.
        claude_response (str): Claude's initial explanation.

    Returns:
        list: Conversation history in Claude API message format.
    """
    return [
        {"role": "user", "content": f"Please explain this NHS document:\n\n{user_text}"},
        {"role": "assistant", "content": claude_response}
    ]


def clear_conversation() -> tuple[list, str]:
    """
    Resets the conversation for a fresh session.

    Returns:
        tuple[list, str]: (empty history, empty last response)
    """
    return [], ""


# ──────────────────────────────────────────────
# 11. SAMPLE NHS TEXTS (for demo / testing)
# ──────────────────────────────────────────────

def get_sample_texts() -> dict:
    """
    Returns sample NHS texts for testing and demonstration purposes.
    Useful for showing the tool in your portfolio without needing real letters.

    Returns:
        dict: Dictionary of sample NHS document texts keyed by type.
    """
    return {
        "Blood Test Result": """
NHS Blood Test Results
Patient: [Patient Name]
Date: 15 April 2025
Requested by: Dr. Sarah Ahmed, GP

HbA1c: 48 mmol/mol (Reference range: below 42 mmol/mol) — ABOVE RANGE
Fasting Glucose: 6.3 mmol/L (Reference range: 3.9 - 5.5 mmol/L) — ABOVE RANGE
Total Cholesterol: 5.9 mmol/L (Reference range: below 5.0 mmol/L) — ABOVE RANGE
HDL Cholesterol: 1.2 mmol/L (Reference range: above 1.0 mmol/L) — Normal
LDL Cholesterol: 3.8 mmol/L (Reference range: below 3.0 mmol/L) — ABOVE RANGE
Triglycerides: 1.8 mmol/L (Reference range: below 1.7 mmol/L) — ABOVE RANGE
eGFR: 72 mL/min/1.73m² (Reference range: above 60) — Normal
Urea: 5.2 mmol/L (Reference range: 2.5 - 7.8 mmol/L) — Normal

Please book an appointment with your GP to discuss these results.
        """,

        "Referral Letter": """
Dear Patient,

I am writing to inform you that your GP, Dr. James Miller, has referred you 
to the Gastroenterology Department at University Hospital NHS Trust for 
further assessment.

The reason for your referral is: Persistent abdominal discomfort and 
changes in bowel habit over the past 3 months. Your GP wishes to exclude 
any significant gastrointestinal pathology.

You will be contacted within 6 weeks with an appointment date. 
This is a routine referral. If your symptoms worsen significantly 
before your appointment, please contact your GP or call NHS 111.

Please bring a list of your current medications and any previous 
relevant medical history to your appointment.

Yours sincerely,
Outpatient Referral Team
University Hospital NHS Trust
        """,

        "Discharge Summary": """
DISCHARGE SUMMARY — CONFIDENTIAL

Patient Name: [Patient Name]
Ward: Medical Assessment Unit, Ward 7B
Admission Date: 10 April 2025
Discharge Date: 12 April 2025
Consultant: Dr. R. Patel, Cardiology

REASON FOR ADMISSION:
Patient admitted via A&E with chest pain and shortness of breath.
ECG showed no acute ischaemic changes. Troponin levels were within 
normal range on serial testing. Diagnosis: Musculoskeletal chest pain.

TREATMENT DURING STAY:
- Analgesia (Ibuprofen 400mg three times daily with food)
- Rest advised
- Cardiac monitoring — no arrhythmias detected

DISCHARGE MEDICATIONS:
1. Ibuprofen 400mg — three times daily with food — 7 days supply
2. Omeprazole 20mg — once daily — 7 days supply (to protect stomach)

FOLLOW-UP:
- Please book a follow-up appointment with your GP within 2 weeks
- If chest pain returns, worsens, or you experience breathlessness, 
  call 999 immediately

Reviewed and approved by: Dr. R. Patel, Cardiology Consultant
        """
    }
