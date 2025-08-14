# 🗄️ Text → SQL (SQLite) with Gemini (Streamlit + LangChain)

Ask questions in plain English. Gemini writes SQL. We run it on your SQLite database and show the results—plus the generated SQL so you can review it.

https://github.com/kbphys96/Project-8-Text-to-SQL-LLM-App (replace with your repo URL)

---

## ✨ Features

- Natural language → SQL (SQLite) using Gemini 1.5 Flash via LangChain
- Upload any `.db / .sqlite / .sqlite3` file, or use the built-in demo DB
- Safe by design: only SELECT queries are generated and executed
- One-click schema inspection
- Shows both the generated SQL and the result table

---

## 🧱 Stack

- UI: Streamlit
- LLM: Google Gemini 1.5 Flash (via `langchain-google-genai`)
- Orchestration: LangChain
- DB: SQLite (local file)
- Data: pandas

---

## 🚀 Quickstart

### 1) Prerequisites
- Python 3.10+
- A Google Generative AI API key (create one in Google AI Studio)
  - Docs: https://ai.google.dev/gemini-api/docs/api-key

### 2) Clone and install

```bash
git clone <your-repo-url>
cd <your-repo-folder>

# (Recommended) create a virtual env
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

If you don’t have a requirements file yet, this will work for most setups:

```bash
pip install streamlit python-dotenv pandas \
            langchain langchain-community langchain-google-genai \
            SQLAlchemy google-generativeai
```

### 3) Configure your API key

Create a `.env` file in the project root:

```
GOOGLE_API_KEY="your_google_genai_api_key"
```

The app loads this with `dotenv` at startup.

### 4) Run the app

```bash
streamlit run app.py
```

Open the URL Streamlit prints (usually http://localhost:8501).

---

## 🧭 Using the app

1) Upload a SQLite database in the sidebar (optional).  
   - If you don’t upload anything, a demo DB is created with a single table `orders`:
     - Columns: id, customer, item, quantity, price, order_date
     - Sample rows for Asha, Ravi, Meera (July 2025)
2) Expand “📑 Inspect schema / tables” to see the exact schema Gemini sees.
3) Ask a question like:
   - “Show total revenue per customer sorted descending.”
   - “List orders in July 2025.”
   - “Average price by item.”
4) Click “Generate & Run SQL.”  
   - The app:
     - Prompts Gemini to write a single SQLite SELECT query
     - Blocks non-SELECT statements for safety
     - Executes the SQL on your SQLite DB
     - Displays the generated SQL and the results

---

## 🔐 Safety and constraints

- Prompted to generate only a single SQLite SELECT statement.
- Hard-check: blocks anything not starting with SELECT or WITH.
- If Gemini can’t answer from available tables/columns, it must output:
  - `SELECT 'No' AS answer;`
- The SQL is shown before/alongside results so you can review it.

Note: The “starts with SELECT/WITH” check is a simple guard. You should still review generated SQL, especially for production or sensitive data.

---

## 🧩 How it works (high level)

- We introspect the DB schema with `SQLDatabase.from_uri(...)` and pass it into the prompt.
- We use `create_sql_query_chain` from LangChain with `ChatGoogleGenerativeAI`.
- A custom prompt enforces SQLite syntax and SELECT-only behavior.
- The app runs the SQL and displays a pandas DataFrame.

Gotcha: `create_sql_query_chain` expects a `top_k` input variable. We pass it in the chain and include it in `PromptTemplate` inputs to avoid a mismatch, even though the current prompt text doesn’t use it.

---

## ⚙️ Configuration

- Model: `gemini-1.5-flash` (fast, cost-efficient). You can switch to `gemini-1.5-pro` for more complex schemas:
  ```python
  llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", temperature=0)
  ```
- Temperature is set to 0 for deterministic SQL.
- You can further constrain or extend the prompt for your schema conventions.

---

## 📦 Demo table details

If no DB is uploaded, the app builds a small `orders` table with sample data like:

- Asha, Ravi, Meera
- Items: Notebook, Pen, Bag
- order_date in July 2025

This lets you try questions like:
- “Total revenue by customer?”
- “Top items by revenue”
- “Orders for Ravi after July 3rd, 2025”

Tip: Revenue is typically `quantity * price`.

---

## 🛠️ Troubleshooting

- API key issues:
  - 401/403/404: Ensure the key is valid and you have access to the selected model.
  - Double-check `.env` is loaded and `GOOGLE_API_KEY` is set.
- Missing packages:
  - Install: `pip install langchain langchain-community langchain-google-genai SQLAlchemy google-generativeai`
- “PromptTemplate input variable mismatch”:
  - Ensure the template `input_variables` include `["input", "table_info", "top_k"]` and you invoke with those keys.
- “Database is locked” (rare on local SQLite):
  - Restart the app; ensure no other process is holding the file.
- Large schemas:
  - Consider limiting introspection via `SQLDatabase.from_uri(..., include_tables=[...])`.

---

## 📁 Suggested requirements.txt

```
streamlit
python-dotenv
pandas
langchain
langchain-community
langchain-google-genai
SQLAlchemy
google-generativeai
```

---

## 🙏 Acknowledgements

- Google Gemini API
- LangChain community
- Streamlit

---

## 🔒 Privacy

Your data is processed locally against your SQLite file. The schema and your natural-language question are sent to the Gemini API to generate SQL. Do not use this app with sensitive data unless you understand and accept the data flow and your provider’s policies.