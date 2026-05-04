# 🏥 NHS Letter & Test Result Explainer
### An AI-Powered Real-Time Application using Claude API

---

## 📌 The Problem

> **43% of UK adults have low health literacy.**

Every day, millions of NHS patients receive letters, test results, discharge summaries and referral letters filled with medical jargon they simply cannot understand. They turn to Google, get overwhelmed or scared, and still don't know what to do next.

There was no focused, NHS-aware AI tool built specifically for this problem.

So I built one.

---

## 💡 What It Does

The **NHS Letter & Test Result Explainer** takes any NHS document - pasted as text, uploaded as a PDF, or photographed - and returns a warm, structured, plain-English explanation.

Every response is structured into five clear sections:

| Section | Purpose |
|---|---|
| 📋 What your letter/results say | Plain English summary of the document |
| 🔍 What this means for you | What the findings mean in everyday terms |
| ✅ What you should do next | Clear, actionable next steps |
| ❓ Questions to ask your doctor | Prompts to make the most of appointments |
| 💙 A note from your NHS companion | Warm, reassuring closing message |

---

## 🎥 Demo

> Select a sample NHS document → Click **Explain This in Plain English** → Get an instant plain-English explanation → Ask follow-up questions conversationally.

**Supported input types:**
- 📋 Paste text directly from any NHS letter
- 📄 Upload a PDF document
- 🖼️ Upload a photo or image of a letter (JPG/PNG)
- 🧪 Load built-in sample documents for demo

---

## 🏗️ Architecture

```
User Input (text / PDF / image)
         │
         ▼
┌─────────────────────┐
│  Step 1: Validate   │  Is the input real text?
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Step 2: Detect     │  Blood test? Referral? Discharge?
│  Document Type      │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Step 3: Urgency    │  Any urgent keywords detected?
│  Check              │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Step 4: Claude API │  Plain-English explanation
│  Explanation        │  generated using prompt engineering
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Step 5: Quality    │  Second Claude call checks safety
│  Evaluation         │  and appropriateness
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Step 6: Display    │  Output shown with urgency banner
│  to User            │  and medical disclaimer
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Multi-Turn         │  Follow-up questions with full
│  Conversation       │  conversation memory
└─────────────────────┘
```

---

## 🔑 Key Technical Features

| Feature | Implementation |
|---|---|
| **Claude API Integration** | Anthropic Python SDK, `claude-haiku-4-5-20251001` |
| **Prompt Engineering** | Structured system prompt with role, rules and output format |
| **Multi-Turn Conversation** | Full message history passed on each API call |
| **Quality Gate** | Second Claude call evaluates response for safety |
| **Document Classification** | Keyword-based type detection before API call |
| **Urgency Detection** | Pre-API keyword scan with visual warning banner |
| **File Upload Support** | PDF and image reading via Claude's vision capability |
| **Modular Code** | All logic in `utils.py`, notebook stays clean and readable |
| **Interactive UI** | Panel widgets with callbacks — runs as a web app |

---

## 📁 Project Structure

```
Real-time-application-with-Claude-API/
│
├── medical_reports_letter_explainer.ipynb   ← Main end-to-end notebook
│                                              Step-by-step pipeline
│                                              Interactive Panel dashboard
│
├── utils.py                                 ← Helper functions library
│                                              11 clean, documented functions
│                                              Reusable and testable
│
└── README.md                                ← This file
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.10+
- Anaconda or virtualenv recommended
- Anthropic API key

---

## 🧠 How to Use

**Option 1 - Load a sample document (for demo)**
1. Select a sample from the dropdown (Blood Test / Referral / Discharge)
2. Click **📥 Load Sample**
3. Click **🔵 Explain This in Plain English**

**Option 2 - Paste your own NHS text**
1. Copy text from your NHS letter
2. Paste directly into the text box
3. Click **🔵 Explain This in Plain English**

**Option 3 - Upload a file**
1. Click **Choose File**
2. Select a PDF or image of your letter
3. Click **🔵 Explain This in Plain English**

**Follow-up questions**
After getting an explanation, type any question in the follow-up box - the AI remembers the full context of the document.

---

## 📦 utils.py - Function Reference

| Function | Purpose |
|---|---|
| `get_client()` | Creates authenticated Claude API client |
| `get_system_prompt()` | Returns the engineered NHS-aware system prompt |
| `validate_input()` | Checks input before wasting an API call |
| `detect_urgency()` | Scans for urgent keywords - triggers warning banner |
| `detect_letter_type()` | Classifies document type for better context |
| `get_type_label()` | Converts type code to friendly display label |
| `get_explanation()` | Core function - sends document to Claude, gets explanation |
| `get_followup_answer()` | Handles multi-turn conversation with history |
| `evaluate_response_quality()` | Quality gate - second Claude call checks safety |
| `build_initial_history()` | Packages conversation history for follow-up questions |
| `clear_conversation()` | Resets session for a new document |

---

## 🔒 Safety & Ethics

This tool is designed with clear ethical boundaries:

- ✅ **Explains** - translates medical language into plain English
- ✅ **Signposts** - tells users what action to take and what to ask their doctor
- ✅ **Warns** - automatically flags urgent language with a prominent banner
- ❌ **Never diagnoses** - the system prompt explicitly prevents medical diagnosis
- ❌ **Never dismisses** - always encourages professional consultation
- ⚠️ **Disclaimer shown** on every single response

---

## 💭 Key Learnings

**Prompt Engineering is a real engineering skill**
The difference between a generic chatbot and a safe, focused, healthcare-aware tool is entirely in how the model is instructed. The system prompt is the product.

**Quality evaluation matters in production AI**
A second model call checking the first model's output is a real-world production technique - not over-engineering. In healthcare, this is non-negotiable.

**Separation of concerns applies to AI projects too**
Keeping all helper functions in `utils.py` made the system cleaner, easier to debug, and far easier to explain to others.

---

## ⚠️ Disclaimer

This tool provides plain-English explanations only. It is **not** a substitute for professional medical advice. Always consult your GP, nurse, or specialist with any concerns about your health.


---

This is a portfolio project — an experiment in applying Generative AI to a real-world NHS problem.


*If you found this useful or have feedback, feel free to open an issue or connect on LinkedIn.*
