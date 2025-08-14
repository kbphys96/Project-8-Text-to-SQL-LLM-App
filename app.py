from dotenv import load_dotenv
load_dotenv()

import os
import sqlite3
import pandas as pd
import streamlit as st

# LangChain + Gemini
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.utilities import SQLDatabase
from langchain.chains import create_sql_query_chain
from langchain.prompts import PromptTemplate

# ---------- Streamlit UI ----------
st.set_page_config(page_title="Text → SQL (SQLite) • Gemini", page_icon="🗄️", layout="wide")
st.title("🗄️ Text → SQL with Gemini (SQLite)")
st.caption("Ask a question in plain English. Gemini writes SQL, we run it on SQLite and show the results.")

# ---------- Choose / build the SQLite DB ----------
st.sidebar.header("Database")
uploaded_db = st.sidebar.file_uploader("Upload a SQLite .db file", type=["db", "sqlite", "sqlite3"])

def init_demo_db(path: str):
    """Create a tiny demo DB if the user doesn't upload one."""
    con = sqlite3.connect(path)
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer TEXT,
            item TEXT,
            quantity INTEGER,
            price REAL,
            order_date TEXT
        )
    """)
    cur.execute("SELECT COUNT(*) FROM orders")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO orders (customer, item, quantity, price, order_date) VALUES (?,?,?,?,?)",
            [
                ("Asha", "Notebook", 3, 60.0, "2025-07-01"),
                ("Ravi", "Pen", 10, 15.0, "2025-07-02"),
                ("Meera", "Bag", 1, 800.0, "2025-07-03"),
                ("Ravi", "Notebook", 2, 40.0, "2025-07-05"),
                ("Asha", "Bag", 1, 780.0, "2025-07-06"),
            ],
        )
    con.commit()
    con.close()

# Decide DB path
os.makedirs("data", exist_ok=True)
db_path = os.path.join("data", "app.db")

if uploaded_db is not None:
    db_path = os.path.join("data", uploaded_db.name)
    with open(db_path, "wb") as f:
        f.write(uploaded_db.read())
    st.sidebar.success(f"Loaded: {uploaded_db.name}")
else:
    init_demo_db(db_path)
    st.sidebar.info("Using demo DB: `orders` table")

# ---------- Connect LangChain SQLDatabase ----------
db_uri = f"sqlite:///{db_path}"
lc_db = SQLDatabase.from_uri(db_uri)

with st.expander("📑 Inspect schema / tables"):
    st.code(lc_db.get_table_info(), language="sql")

# ---------- LLM (Gemini 1.5 Flash) ----------
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)

# ✅ FIX: Prompt now includes all required variables
SYSTEM_SQL_RULES = """
You are a senior data engineer generating SQL for a SQLite database.
- Only generate a single SQL SELECT statement.
- Use SQLite syntax.
- Absolutely DO NOT write to the database: only SELECT is allowed.
- If the question cannot be answered from the available tables/columns, say: SELECT 'No' AS answer;
- Limit the number of results to {top_k} as a default, unless the user specifies otherwise.

Database schema:
{table_info}

-- Natural language question:
{input}
-- SQL (SQLite):
"""

tmpl = PromptTemplate(
    input_variables=["input", "table_info", "top_k"],
    template=SYSTEM_SQL_RULES
)

sql_chain = create_sql_query_chain(llm, lc_db, prompt=tmpl)

# ---------- NL → SQL → Result ----------
# The 'question' variable is defined here by st.text_input.
# A NameError on 'question' suggests this line might not be running in your local environment.
question = st.text_input("🔎 Ask a question (e.g., “Total revenue by customer?”)")
run = st.button("Generate & Run SQL")

def is_select_only(sql: str) -> bool:
    s = sql.strip().lower()
    return s.startswith("select") or s.startswith("with")

if run and question.strip():
    with st.spinner("Thinking…"):
        try:
            # ✅ Pass 'input', 'table_info', 'top_k'
            generated_sql = sql_chain.invoke({
                "input": question,
                "table_info": lc_db.get_table_info(),
                "top_k": 5
            }).strip()

            if not is_select_only(generated_sql):
                st.error("Blocked a non-SELECT statement for safety.")
            else:
                conn = sqlite3.connect(db_path)
                try:
                    df = pd.read_sql_query(generated_sql, conn)
                finally:
                    conn.close()

                st.subheader("🧠 Generated SQL")
                st.code(generated_sql, language="sql")

                st.subheader("📊 Query Result")
                if df.empty:
                    st.info("No rows returned.")
                else:
                    st.dataframe(df, use_container_width=True)
        except Exception as e:
            st.error(f"Error: {e}")
else:
    st.caption("Tip: Try “Show total revenue per customer sorted descending.”")

st.markdown("---")
st.caption("Model: Gemini 1.5 Flash • Stack: Streamlit + LangChain + SQLite")
