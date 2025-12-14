# # import streamlit as st
# # import pandas as pd
# # import matplotlib.pyplot as plt
# # from dotenv import load_dotenv
# # import os
# # import io
# # import re

# # from langchain.chat_models import AzureChatOpenAI
# # from langchain_experimental.agents import create_pandas_dataframe_agent
# # from langchain.agents.agent_types import AgentType

# # load_dotenv()

# # st.set_page_config(page_title="📊 LLM Sales Agent", layout="wide")
# # st.title("📊 LLM-Powered Sales Assistant")
# # st.markdown("Upload your sales data and ask natural language questions. Charts will be shown when applicable.")

# # uploaded_file = st.file_uploader("📁 Upload your Excel file", type=["xlsx"])

# # @st.cache_data
# # def load_data(uploaded_file):
# #     df = pd.read_excel(uploaded_file)
# #     df.columns = df.columns.str.strip().str.lower()
# #     required_columns = ['invoice id', 'product', 'invoice date', 'quantity', 'unit price']
# #     missing = [col for col in required_columns if col not in df.columns]
# #     if missing:
# #         raise ValueError(f"Missing required columns: {', '.join(missing)}")
# #     df.dropna(subset=required_columns, inplace=True)
# #     df['invoice date'] = pd.to_datetime(df['invoice date'])
# #     df['invoice value'] = df['quantity'] * df['unit price']
# #     df['month'] = df['invoice date'].dt.month
# #     df['year'] = df['invoice date'].dt.year
# #     return df

# # @st.cache_resource
# # def get_agent(df):
# #     llm = AzureChatOpenAI(
# #         openai_api_key=os.getenv("AZURE_OPENAI_API_KEY"),
# #         azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
# #         openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2023-05-15"),
# #         deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
# #         temperature=0
# #     )
# #     return create_pandas_dataframe_agent(
# #         llm, df,
# #         agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
# #         handle_parsing_errors=True,
# #         return_intermediate_steps=False,
# #         allow_dangerous_code=True,
# #         verbose=False
# #     )

# # def parse_markdown_table(response):
# #     try:
# #         lines = [l.strip() for l in response.split("\n") if "|" in l]
# #         table_str = "\n".join(lines)

# #         # Remove markdown formatting lines like |------|------|
# #         table_str = "\n".join(
# #             line for line in table_str.splitlines()
# #             if not re.match(r'^\s*\|?\s*-+\s*\|', line)
# #         )

# #         df = pd.read_csv(io.StringIO(table_str), sep='|')
# #         df = df.dropna(axis=1, how='all').dropna(how='all')
# #         df.columns = [col.strip().lower() for col in df.columns]
# #         df = df.loc[:, ~df.columns.str.contains('^unnamed')]
# #         df = df[df[df.columns[0]].astype(str).str.strip() != '']

# #         # Try numeric conversion for all columns
# #         for col in df.columns:
# #             df[col] = pd.to_numeric(df[col], errors='ignore')

# #         return df.reset_index(drop=True)

# #     except Exception as e:
# #         st.warning(f"⚠️ Failed to clean table: {e}")
# #         return None


# # system_msg = """
# # You are a precise sales data analyst bot. Follow these strict instructions:

# # 1. Always return answers as markdown tables using `df.to_markdown(index=False)`.
# # 2. Do NOT include summaries or explanations unless the user explicitly asks.
# # 3. Always return complete results unless user says "top N".
# # 4. If a chart is requested, structure the output so one column is numeric and another categorical.
# # 5. When grouping by time, always return numeric 'month' and 'year' columns.
# # 6. Also include a 'date' column in YYYY-MM format if grouped by both month and year.
# # 7. Use full month names only for display purposes — use numeric values in data.
# # 8. Do not show Python code — only final markdown output.
# # """

# # if uploaded_file:
# #     try:
# #         df = load_data(uploaded_file)
# #         st.success("✅ Data successfully loaded.")
# #         st.dataframe(df.head())

# #         agent = get_agent(df)

# #         if "chat_history" not in st.session_state:
# #             st.session_state.chat_history = []

# #         st.subheader("💬 Chat with Sales Agent")
# #         user_input = st.chat_input("Ask a question about your sales data...")

# #         if user_input:
# #             st.session_state.chat_history.append({"role": "user", "content": user_input})
# #             full_prompt = f"{system_msg}\n\nQuestion: {user_input.strip()}\n\n[Reminder: Use df.to_markdown(index=False)]"
# #             with st.spinner("Processing..."):
# #                 try:
# #                     response = agent.run(full_prompt)
# #                     st.session_state.chat_history.append({"role": "assistant", "content": response, "user_query": user_input})
# #                 except Exception as e:
# #                     st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {e}", "user_query": user_input})

# #         for chat in st.session_state.chat_history:
# #             if chat["role"] == "user":
# #                 st.chat_message("user").markdown(chat["content"])
# #             else:
# #                 with st.chat_message("assistant"):
# #                     df_response = parse_markdown_table(chat["content"])
# #                     if df_response is not None and not df_response.empty:
# #                         st.dataframe(df_response)

# #                         num_cols = df_response.select_dtypes(include='number').columns.tolist()
# #                         cat_cols = df_response.select_dtypes(exclude='number').columns.tolist()

# #                         y_col = None
# #                         x_col = None

# #                         preferred_y_cols = ["invoice value", "sales", "revenue", "amount", "quantity"]
# #                         preferred_x_cols = ["country", "product", "month", "year", "date"]

# #                         for col in preferred_y_cols:
# #                             for c in num_cols:
# #                                 if col in c.lower():
# #                                     y_col = c
# #                                     break
# #                             if y_col:
# #                                 break

# #                         for col in preferred_x_cols:
# #                             for c in cat_cols:
# #                                 if col in c.lower():
# #                                     x_col = c
# #                                     break
# #                             if x_col:
# #                                 break

# #                         if not y_col or not x_col:
# #                             st.info("⚠️ Could not determine appropriate columns to generate a chart.")
# #                         else:
# #                             df_response[y_col] = pd.to_numeric(df_response[y_col], errors='coerce')
# #                             df_response = df_response.dropna(subset=[y_col])

# #                             grouped = df_response.groupby(x_col, as_index=False)[y_col].sum()

# #                             chart_query = chat.get("user_query", "").lower()
# #                             chart_type = "bar"
# #                             if "pie" in chart_query:
# #                                 chart_type = "pie"
# #                             elif "line" in chart_query:
# #                                 chart_type = "line"

# #                             fig, ax = plt.subplots(figsize=(10, 6))

# #                             try:
# #                                 if chart_type == "bar":
# #                                     ax.bar(grouped[x_col], grouped[y_col], color='skyblue')
# #                                     ax.set_ylabel(y_col.replace('_', ' ').capitalize())
# #                                     ax.set_title(f"{y_col.replace('_', ' ').capitalize()} by {x_col.capitalize()}")

# #                                 elif chart_type == "pie":
# #                                     ax.pie(grouped[y_col], labels=grouped[x_col], autopct='%1.1f%%', startangle=90)
# #                                     ax.set_title(f"{y_col.replace('_', ' ').capitalize()} distribution by {x_col.capitalize()}")

# #                                 elif chart_type == "line":
# #                                     ax.plot(grouped[x_col], grouped[y_col], marker='o')
# #                                     ax.set_ylabel(y_col.replace('_', ' ').capitalize())
# #                                     ax.set_title(f"{y_col.replace('_', ' ').capitalize()} trend by {x_col.capitalize()}")

# #                                 st.pyplot(fig)

# #                             except Exception as e:
# #                                 st.warning(f"⚠️ Chart generation failed: {e}")
# #                     else:
# #                         st.text(chat["content"])

# #     except Exception as e:
# #         st.error(f"❌ Error processing file: {e}")


# import streamlit as st
# import pandas as pd
# import matplotlib.pyplot as plt
# from dotenv import load_dotenv
# import os
# import io
# import re
# from datetime import datetime
# from langchain.chat_models import AzureChatOpenAI
# from langchain_experimental.agents import create_pandas_dataframe_agent
# from langchain.agents.agent_types import AgentType

# load_dotenv()

# st.set_page_config(page_title="📊 LLM Sales Agent", layout="wide")
# st.title("📊 LLM-Powered Sales Assistant")
# st.markdown("Upload your sales data and ask natural language questions. Charts will be shown when applicable.")

# uploaded_file = st.file_uploader("📁 Upload your Excel file", type=["xlsx"])

# @st.cache_data
# def load_data(uploaded_file):
#     df = pd.read_excel(uploaded_file)
#     df.columns = df.columns.str.strip().str.lower()
#     required_columns = ['invoice id', 'product', 'invoice date', 'quantity', 'unit price']
#     missing = [col for col in required_columns if col not in df.columns]
#     if missing:
#         raise ValueError(f"Missing required columns: {', '.join(missing)}")
#     df.dropna(subset=required_columns, inplace=True)
#     df['invoice date'] = pd.to_datetime(df['invoice date'])
#     df['invoice value'] = df['quantity'] * df['unit price']
#     df['month'] = df['invoice date'].dt.month
#     df['year'] = df['invoice date'].dt.year
#     return df

# @st.cache_resource
# def get_agent(df):
#     llm = AzureChatOpenAI(
#         openai_api_key=os.getenv("AZURE_OPENAI_API_KEY"),
#         azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
#         openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2023-05-15"),
#         deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
#         temperature=0
#     )
#     return create_pandas_dataframe_agent(
#         llm, df,
#         agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
#         handle_parsing_errors=True,
#         return_intermediate_steps=False,
#         allow_dangerous_code=True,
#         verbose=False
#     )
# def parse_markdown_table(response):
#     try:
#         # Step 1: Only take lines that look like table rows
#         lines = [line.strip() for line in response.strip().splitlines() if "|" in line]
#         if len(lines) < 2:
#             return None

#         # Step 2: Drop markdown separator lines (e.g., |----|----|)
#         clean_lines = []
#         for line in lines:
#             if re.fullmatch(r"\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?\s*", line):
#                 continue  # skip separator lines like |----|----|
#             clean_lines.append(line)

#         if len(clean_lines) < 2:
#             return None

#         table_str = "\n".join(clean_lines)
#         df = pd.read_csv(io.StringIO(table_str), sep="|")

#         # Step 3: Clean columns and data
#         df = df.dropna(axis=1, how="all").dropna(how="all")
#         df.columns = [col.strip().lower() for col in df.columns]
#         df = df.loc[:, ~df.columns.str.contains("^unnamed")]
#         df = df[df[df.columns[0]].astype(str).str.strip() != '']
#         df = df[~df.apply(lambda row: row.astype(str).str.fullmatch("-+").any(), axis=1)]
#         df = df.reset_index(drop=True)

#         for col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="ignore")

#         return df if not df.empty else None

#     except Exception as e:
#         st.warning(f"⚠️ Failed to clean table: {e}")
#         return None



# system_msg = """
# You are a precise sales data analyst bot. Follow these strict instructions:

# 1. Always return answers as markdown tables using df.to_markdown(index=False).
# 2. Do NOT include summaries or explanations unless the user explicitly asks.
# 3. Always return complete results unless user says "top N".
# 4. If a chart is requested, structure the output so one column is numeric and another categorical.
# 5. When grouping by time, always return numeric 'month' and 'year' columns.
# 6. Also include a 'date' column in YYYY-MM format if grouped by both month and year.
# 7. Use full month names only for display purposes — use numeric values in data.
# 8. Do not show Python code — only final markdown output.
# """

# if uploaded_file:  #main streamlit app logic
#     try:
#         df = load_data(uploaded_file)
#         st.success("✅ Data successfully loaded.")
#         st.dataframe(df.head())

#         agent = get_agent(df)

#         if "chat_history" not in st.session_state:
#             st.session_state.chat_history = []

#         st.subheader("💬 Chat with Sales Agent")
#         user_input = st.chat_input("Ask a question about your sales data...")

#         if user_input:
#             start_time = datetime.now()
#             st.info(f"🕒 Query started at: {start_time.strftime('%H:%M:%S')}")
#             st.session_state.chat_history.append({"role": "user", "content": user_input})
#             full_prompt = f"{system_msg}\n\nQuestion: {user_input.strip()}\n\n[Reminder: Use df.to_markdown(index=False)]"
#             with st.spinner("Processing..."):
#                 try:
#                     response = agent.run(full_prompt)
#                     end_time = datetime.now()
#                     st.success(f"✅ Response generated at: {end_time.strftime('%H:%M:%S')}")
#                     st.info(f"⏱️ Time taken: {(end_time - start_time).total_seconds():.2f} seconds")
#                     st.session_state.chat_history.append({"role": "assistant", "content": response, "user_query": user_input,"start_time": start_time,"end_time": end_time})
#                 except Exception as e:
#                     end_time = datetime.now()
#                     st.error(f"❌ Error occurred at: {end_time.strftime('%H:%M:%S')}")
#                     st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {e}", "user_query": user_input,"start_time": start_time,"end_time": end_time})

#         for chat in st.session_state.chat_history:
#             if chat["role"] == "user":
#                 st.chat_message("user").markdown(chat["content"])
#             else:
#                 with st.chat_message("assistant"):
#                     df_response = parse_markdown_table(chat["content"])
#                     if df_response is not None and not df_response.empty:
#                         st.dataframe(df_response)

#                         chart_query = chat.get("user_query", "").lower()
#                         chart_keywords = ["chart", "plot", "trend", "line", "bar", "pie", "graph", "visual"]
#                         chart_requested = any(k in chart_query for k in chart_keywords)

#                         if chart_requested and len(df_response) > 1:
#                             num_cols = df_response.select_dtypes(include='number').columns.tolist()
#                             cat_cols = df_response.select_dtypes(exclude='number').columns.tolist()
#                             y_col = None
#                             x_col = None
#                             preferred_y_cols = ["invoice value", "sales", "revenue", "amount", "quantity"]
#                             preferred_x_cols = ["country", "product", "month", "year", "date"]

#                             for col in preferred_y_cols:
#                                 for c in num_cols:
#                                     if col in c.lower():
#                                         y_col = c
#                                         break
#                                 if y_col:
#                                     break

#                             for col in preferred_x_cols:
#                                 for c in cat_cols:
#                                     if col in c.lower():
#                                         x_col = c
#                                         break
#                                 if x_col:
#                                     break

#                             if y_col and x_col:
#                                 df_response[y_col] = pd.to_numeric(df_response[y_col], errors='coerce')
#                                 df_response = df_response.dropna(subset=[y_col])
#                                 grouped = df_response.groupby(x_col, as_index=False)[y_col].sum()

#                                 chart_type = "bar"
#                                 if "pie" in chart_query:
#                                     chart_type = "pie"
#                                 elif "line" in chart_query:
#                                     chart_type = "line"

#                                 fig, ax = plt.subplots(figsize=(10, 6))
#                                 try:
#                                     if chart_type == "bar":
#                                         ax.bar(grouped[x_col], grouped[y_col], color='skyblue')
#                                         ax.set_ylabel(y_col.replace('_', ' ').capitalize())
#                                         ax.set_title(f"{y_col.replace('_', ' ').capitalize()} by {x_col.capitalize()}")
#                                         ax.set_xticklabels(grouped[x_col], rotation=45, ha='right')
#                                         fig.tight_layout() 
#                                     elif chart_type == "pie":
#                                         ax.pie(grouped[y_col], labels=grouped[x_col], autopct='%1.1f%%', startangle=90)
#                                         ax.set_title(f"{y_col.replace('_', ' ').capitalize()} distribution by {x_col.capitalize()}")
#                                     elif chart_type == "line":
#                                         ax.plot(grouped[x_col], grouped[y_col], marker='o')
#                                         ax.set_ylabel(y_col.replace('_', ' ').capitalize())
#                                         ax.set_title(f"{y_col.replace('_', ' ').capitalize()} trend by {x_col.capitalize()}")
#                                     st.pyplot(fig)
#                                 except Exception as e:
#                                     st.warning(f"⚠️ Chart generation failed: {e}")
#                             else:
#                                 st.info("ℹ️ Chart requested but could not identify suitable columns.")
#                         else:
#                             if not chart_requested:
#                                 st.info("✅ Answer displayed.")                  
                            
#                     else:
#                         st.text(chat["content"])
#     except Exception as e:
#         st.error(f"❌ Error processing file: {e}")


import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os
import io
import re
from datetime import datetime
from langchain.chat_models import AzureChatOpenAI
from langchain_experimental.agents import create_pandas_dataframe_agent
from langchain.agents.agent_types import AgentType
from langchain.callbacks.base import BaseCallbackHandler

# ✅ Callback to capture LLM prompts
class DebugLLMHandler(BaseCallbackHandler):
    def on_llm_start(self, serialized, prompts, **kwargs):
        for prompt in prompts:
            print("🔍 Prompt sent to LLM:\n", prompt)
            with open("llm_debug_log.txt", "a", encoding="utf-8") as f:
                f.write("\n\n======= PROMPT SENT TO LLM =======\n")
                f.write(prompt + "\n")

load_dotenv()

st.set_page_config(page_title="📊 LLM Sales Agent", layout="wide", initial_sidebar_state="expanded")

# Sidebar for multiple file upload
with st.sidebar:
    st.header("📂 Upload Multiple Excel Files")
    uploaded_files = st.file_uploader("Upload Excel Sales Files", type=["xlsx"], accept_multiple_files=True)
    st.markdown("---")
    selected_file = st.selectbox("Choose a file to analyze", [f.name for f in uploaded_files] if uploaded_files else [])
    st.caption("💡 Ask things like:\n- Total sales by product in File A\n- Compare revenue between File A and B")

@st.cache_data
def load_multiple_files(files):
    dataframes = {}
    for file in files:
        df = pd.read_excel(file)
        df.columns = df.columns.str.strip().str.lower()
        required_columns = ['invoice id', 'product', 'invoice date', 'quantity', 'unit price']
        missing = [col for col in required_columns if col not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns in {file.name}: {', '.join(missing)}")
        df.dropna(subset=required_columns, inplace=True)
        df['invoice date'] = pd.to_datetime(df['invoice date'])
        df['invoice value'] = df['quantity'] * df['unit price']
        df['month'] = df['invoice date'].dt.month
        df['year'] = df['invoice date'].dt.year
        dataframes[file.name] = df
    return dataframes

@st.cache_resource
def get_agent(df):
    llm = AzureChatOpenAI(
        openai_api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2023-05-15"),
        deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
        temperature=0,
        callbacks=[DebugLLMHandler()]
    )
    return create_pandas_dataframe_agent(
        llm, df,
        agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        handle_parsing_errors=True,
        return_intermediate_steps=False,
        allow_dangerous_code=True,
        verbose=False
    )

def parse_markdown_table(response):
    try:
        lines = [line.strip() for line in response.strip().splitlines() if "|" in line]
        if len(lines) < 2:
            return None
        clean_lines = []
        for line in lines:
            if re.fullmatch(r"\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?\s*", line):
                continue
            clean_lines.append(line)
        if len(clean_lines) < 2:
            return None
        table_str = "\n".join(clean_lines)
        df = pd.read_csv(io.StringIO(table_str), sep="|")
        df = df.dropna(axis=1, how="all").dropna(how="all")
        df.columns = [col.strip().lower() for col in df.columns]
        df = df.loc[:, ~df.columns.str.contains("^unnamed")]
        df = df[df[df.columns[0]].astype(str).str.strip() != '']
        df = df[~df.apply(lambda row: row.astype(str).str.fullmatch("-+").any(), axis=1)]
        df = df.reset_index(drop=True)
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="ignore")
        return df if not df.empty else None
    except Exception as e:
        st.warning(f"⚠️ Failed to clean table: {e}")
        return None

system_msg = """
You are a precise sales data analyst bot. Follow these strict instructions:
1. Always return answers as markdown tables using df.to_markdown(index=False).
2. Do NOT include summaries or explanations unless the user explicitly asks.
3. Always return complete results unless user says "top N".
4. If a chart is requested, structure the output so one column is numeric and another categorical.
5. When grouping by time, always return numeric 'month' and 'year' columns.
6. Also include a 'date' column in YYYY-MM format if grouped by both month and year.
7. Use full month names only for display purposes — use numeric values in data.
8. Do not show Python code — only final markdown output.
"""

if uploaded_files and selected_file:
    dataframes = load_multiple_files(uploaded_files)
    df = dataframes[selected_file]
    st.success(f"✅ Loaded file: {selected_file}")
    st.dataframe(df.head(), use_container_width=True)
    agent = get_agent(df)

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    st.subheader("💬 Chat with Sales Assistant")
    with st.chat_message("assistant"):
        st.markdown("Ask a question about your uploaded sales data...")

    user_input = st.chat_input("Type your question here")

    if user_input:
        start_time = datetime.now()
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        full_prompt = f"{system_msg}\n\nQuestion: {user_input.strip()}\n\n[Reminder: Use df.to_markdown(index=False)]"
        with st.spinner("Processing..."):
            try:
                response = agent.run(full_prompt)
                end_time = datetime.now()
                st.success(f"✅ Response generated at: {end_time.strftime('%H:%M:%S')}")
                with st.expander("📈 Query Performance Details", expanded=False):
                    st.markdown(f"""
                    - ⏱️ **Start Time:** {start_time.strftime('%H:%M:%S')}
                    - ✅ **End Time:** {end_time.strftime('%H:%M:%S')}
                    - 🕒 **Duration:** {(end_time - start_time).total_seconds():.2f} seconds
                    """)
                st.session_state.chat_history.append({"role": "assistant", "content": response, "user_query": user_input,"start_time": start_time,"end_time": end_time})
            except Exception as e:
                end_time = datetime.now()
                st.error(f"❌ Error occurred at: {end_time.strftime('%H:%M:%S')}")
                st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {e}", "user_query": user_input,"start_time": start_time,"end_time": end_time})

    st.subheader("🗂️ Chat History")
    for i, chat in enumerate(reversed(st.session_state.chat_history)):
        idx = len(st.session_state.chat_history) - i
        with st.expander(f"🧾 Query #{idx}: {chat.get('user_query', '')[:50]}...", expanded=False):
            if chat["role"] == "user":
                st.markdown(f"**User:** {chat['content']}")
            else:
                df_response = parse_markdown_table(chat["content"])
                if df_response is not None and not df_response.empty:
                    st.dataframe(df_response, use_container_width=True)

                    chart_query = chat.get("user_query", "").lower()
                    chart_keywords = ["chart", "plot", "trend", "line", "bar", "pie", "graph", "visual"]
                    chart_requested = any(k in chart_query for k in chart_keywords)

                    if chart_requested and len(df_response) > 1:
                        num_cols = df_response.select_dtypes(include='number').columns.tolist()
                        cat_cols = df_response.select_dtypes(exclude='number').columns.tolist()
                        y_col = None
                        x_col = None
                        preferred_y_cols = ["invoice value", "sales", "revenue", "amount", "quantity"]
                        preferred_x_cols = ["country", "product", "month", "year", "date"]

                        for col in preferred_y_cols:
                            for c in num_cols:
                                if col in c.lower():
                                    y_col = c
                                    break
                            if y_col:
                                break

                        for col in preferred_x_cols:
                            for c in cat_cols:
                                if col in c.lower():
                                    x_col = c
                                    break
                            if x_col:
                                break

                        if y_col and x_col:
                            df_response[y_col] = pd.to_numeric(df_response[y_col], errors='coerce')
                            df_response = df_response.dropna(subset=[y_col])
                            grouped = df_response.groupby(x_col, as_index=False)[y_col].sum()

                            chart_type = "bar"
                            if "pie" in chart_query:
                                chart_type = "pie"
                            elif "line" in chart_query:
                                chart_type = "line"

                            fig, ax = plt.subplots(figsize=(10, 6))
                            try:
                                if chart_type == "bar":
                                    ax.bar(grouped[x_col], grouped[y_col], color='skyblue')
                                    ax.set_ylabel(y_col.replace('_', ' ').capitalize())
                                    ax.set_title(f"{y_col.replace('_', ' ').capitalize()} by {x_col.capitalize()}")
                                    ax.set_xticklabels(grouped[x_col], rotation=45, ha='right')
                                    fig.tight_layout()
                                elif chart_type == "pie":
                                    ax.pie(grouped[y_col], labels=grouped[x_col], autopct='%1.1f%%', startangle=90)
                                    ax.set_title(f"{y_col.replace('_', ' ').capitalize()} distribution by {x_col.capitalize()}")
                                elif chart_type == "line":
                                    ax.plot(grouped[x_col], grouped[y_col], marker='o')
                                    ax.set_ylabel(y_col.replace('_', ' ').capitalize())
                                    ax.set_title(f"{y_col.replace('_', ' ').capitalize()} trend by {x_col.capitalize()}")
                                st.pyplot(fig)
                            except Exception as e:
                                st.warning(f"⚠️ Chart generation failed: {e}")
                        else:
                            st.info("ℹ️ Chart requested but could not identify suitable columns.")
                    else:
                        if not chart_requested:
                            st.info("✅ Answer displayed.")
                else:
                    st.text(chat["content"])

st.markdown("---")
st.caption("🧠 Powered by LangChain + Azure OpenAI + Streamlit")
