# 📚 AI Question & Answer Generator

A Streamlit-powered web application that uses **GPT-4o** to automatically generate structured short and long answer questions across all **6 levels of Bloom's Taxonomy** — from topics or a pasted syllabus. Built for educators and content teams to rapidly create high-quality exam question banks.

---

## 🌟 Why This Project Matters

Manually writing exam questions that cover all cognitive levels — remembering, understanding, applying, analyzing, evaluating, and creating — is time-consuming and often inconsistent. This tool automates that process using large language model (LLM) prompting, with full control over marks, answer length, question count, and source material.

---

## 🚀 Features

- **Full Bloom's Taxonomy coverage** — Generates questions at all 6 cognitive levels: Remember, Understand, Apply, Analyze, Evaluate, Create
- **Two answer types** — Short answers (50–100 words) and Long answers (150–300 words), independently configurable
- **Topic-based or syllabus-based generation** — Provide comma/newline-separated topics, or paste full syllabus content (syllabus takes priority)
- **Custom marks support** — Set marks independently for short and long answer questions
- **Custom question count** — Choose how many questions to generate per Bloom's level per type
- **Additional guidelines** — Add free-text instructions like "focus on practical applications" or "avoid theoretical questions"
- **Editable answer format examples** — Customise the short and long answer format templates shown to the LLM
- **Progress tracking** — Live progress bar and status updates during the 12-API-call generation process (6 levels × 2 types)
- **Inline editing** — Edit any question or answer in a live `st.data_editor` table after generation
- **Row deletion** — Select and delete unwanted questions with checkboxes
- **Filter by Bloom's level and answer type** — Focus on specific subsets of the generated output
- **Summary metrics** — Total questions, short count, long count, and total marks displayed at a glance
- **Export options** — Download as CSV or tab-separated TXT (ready to paste into Google Sheets/Excel)
- **Session state persistence** — Generated questions survive reruns within the same session

---

## 🧠 How Bloom's Taxonomy is Applied

Each of the 6 levels is given a specific instructional definition in the prompt:

| Level | Prompt Instruction |
|---|---|
| **Remember** | Recall concepts taught in class |
| **Understand** | Assess comprehension of covered concepts |
| **Apply** | Use acquired knowledge to solve problems or scenarios |
| **Analyze** | Identify and interpret new ideas or relationships |
| **Evaluate** | Make decisions based on knowledge and concepts learned |
| **Create** | Develop new ideas, solutions, or concepts from the material |

This ensures the LLM generates pedagogically appropriate questions at each cognitive level, rather than defaulting to surface-level recall questions throughout.

---

## 🗂️ Project Structure

```
Generate_Descriptive_Questions/
├── app.py              # Full Streamlit application
└── requirements.txt    # Python dependencies
```

---

## 📋 Prerequisites

- Python 3.8+
- An **OpenAI API key** with access to `gpt-4o`

---

## ⚙️ Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/varshaposhala/Generate_Descriptive_Quetsions.git
   cd Generate_Descriptive_Quetsions
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**
   ```bash
   streamlit run app.py
   ```

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | Web UI framework |
| `openai >= 1.0.0` | GPT-4o API client |
| `pandas` | Question data structuring and export |
| `python-dotenv` | Optional environment variable management |

---

## 🖥️ How to Use

### Step 1 — Configure
Enter your **OpenAI API key** in the sidebar. Set the marks and number of questions for short and long answer types.

### Step 2 — Provide Content
Either enter **topics** (comma or newline separated), or paste full **syllabus content** in the dedicated text area. If both are provided, syllabus content takes priority.

Optionally add **additional guidelines** (e.g., "Focus on practical applications", "Include real-world examples").

### Step 3 — Customise Format (Optional)
Modify the short and long answer example templates to control how the LLM formats its output.

### Step 4 — Generate
Click **🚀 Generate Questions & Answers**. The app makes 12 sequential API calls (6 Bloom's levels × 2 answer types) and shows a live progress bar.

### Step 5 — Review & Export
- Filter by Bloom's level or answer type
- Delete unwanted rows using checkboxes
- Edit questions and answers inline in the data editor table
- Download the full set as **CSV** or **TXT** (tab-separated, ready for Google Sheets)

---

## 📊 Output Format

Each generated question is stored as a structured row:

| Column | Description |
|---|---|
| `Question` | The generated question text |
| `Answer` | The model answer |
| `Marks` | Marks assigned to this question |
| `Answer Type` | Short Answer or Long Answer |
| `Bloom's Taxonomy Level` | Remember / Understand / Apply / Analyze / Evaluate / Create |

The tab-separated export is directly pasteable into Google Sheets or Excel with headers intact.

---

## 🔧 Technical Notes

**Prompt engineering** — Each API call is crafted with a role-specific system message ("You are an expert educator...") and a detailed user prompt specifying the exact Bloom's level, definition, content source, answer length expectations, and format examples. This structured prompting approach ensures consistent, well-calibrated output.

**Dual-call architecture** — Short and long answer questions are generated in separate API calls per Bloom's level. This prevents the model from conflating the two formats and ensures each type gets the full token budget it needs.

**Output parsing** — A regex-based parser (`parse_questions_to_dataframe`) extracts structured Q&A pairs from the free-text LLM response, handling multi-line answers and varied whitespace reliably.

**Session state** — `st.session_state` stores the generated DataFrame so edits, filters, and deletions persist across Streamlit reruns without re-triggering API calls.

---

## 💡 Example Use Cases

- Generate a full question bank for a university module exam
- Create practice questions from a course syllabus for students
- Build diverse question sets for online learning platforms
- Rapidly prototype assessment content for review by subject matter experts

---

## ⚠️ Notes

- Each full generation run makes **12 API calls** to GPT-4o. Token usage depends on the number of questions and answer length settings.
- Questions are generated strictly within the provided topics or syllabus to avoid hallucinated content from outside the course material.
- Open-ended questions are explicitly excluded from the prompt to keep outputs evaluable.

---

## 📃 License

This project is open source. See the repository for details.
