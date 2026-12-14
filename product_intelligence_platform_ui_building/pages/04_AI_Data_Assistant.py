# # This page uses Streamlit's chat components and keeps the conversation in the current Streamlit session. 
# # The assistant does not retain chat history across separate sessions, 
# # and each question currently runs as a separate SQL request.

# import streamlit as st
# import pandas as pd
# import requests
# from components.assistant_charts import render_assistant_chart
# from api_client import APIClient

# st.set_page_config(
#     page_title="AI Data Assistant",
#     page_icon=None,
#     layout="wide",
# )

# st.title("AI data assistant")

# st.write(
#     "Ask questions about customer behaviour, product performance, "
#     "recommendations and demand."
# )

# api = APIClient()

# # Initialise chat history
# if "assistant_messages" not in st.session_state:
#     st.session_state.assistant_messages = []

# # Display previous messages
# for message in st.session_state.assistant_messages:

#     with st.chat_message(message["role"]):

#         st.markdown(message["content"])

#         if message["role"] == "assistant" and message.get("data"):

#             result = message["data"]

#             with st.expander("View generated SQL"):
#                 st.code(
#                     result.get("sql", ""),
#                     language="sql",
#                 )

#             rows = result.get("rows", [])

#             if rows:
#                 result_df = pd.DataFrame(rows)

#                 st.dataframe(
#                     result_df,
#                     use_container_width=True,
#                     hide_index=True,
#                 )

#                 # st.caption(
#                 #     f"Rows returned: {response.get('row_count', len(rows))}"
#                 # )

#                 with st.expander("View chart", expanded=True):
#                     render_assistant_chart(result_df)
#             else:
#                 st.info("No chart is available because the query returned no rows.")

#         else:
#             st.info("The query returned no rows.")

# # User input
# question = st.chat_input(
#     "Ask a question about your retail data..."
# )

# if question:

#     # Store and display user question
#     st.session_state.assistant_messages.append(
#         {
#             "role": "user",
#             "content": question,
#         }
#     )

#     with st.chat_message("user"):
#         st.markdown(question)

#     # Call backend
#     with st.chat_message("assistant"):

#         with st.spinner("Analysing your question..."):

#             try:
#                 response = api.ask_assistant(question)

#                 answer = response.get(
#                     "message",
#                     "The query completed, but no explanation was returned.",
#                 )

#                 st.markdown(answer)

#                 # Display generated SQL
#                 with st.expander("View generated SQL"):
#                     st.code(
#                         response.get("sql", ""),
#                         language="sql",
#                     )

#                 # Display query results
#                 rows = response.get("rows", [])

#                 if rows:
#                     result_df = pd.DataFrame(rows)

#                     st.dataframe(
#                         result_df,
#                         use_container_width=True,
#                         hide_index=True,
#                     )

#                     st.caption(
#                         f"Rows returned: {response.get('row_count', len(rows))}"
#                     )

#                 else:
#                     st.info("The query returned no rows.")

#                 # Save response for chat history
#                 st.session_state.assistant_messages.append(
#                     {
#                         "role": "assistant",
#                         "content": answer,
#                         "data": response,
#                     }
#                 )

#             except requests.exceptions.HTTPError as error:

#                 detail = "The API rejected the request."

#                 if error.response is not None:
#                     try:
#                         detail = error.response.json().get(
#                             "detail",
#                             detail,
#                         )
#                     except ValueError:
#                         pass

#                 st.error(f"Request failed: {detail}")

#             except requests.exceptions.ConnectionError:
#                 st.error(
#                     "Cannot connect to FastAPI. "
#                     "Check whether the backend is running."
#                 )

#             except requests.exceptions.Timeout:
#                 st.error(
#                     "The request timed out. Try a simpler question."
#                 )

#             except requests.exceptions.RequestException as error:
#                 st.error(f"API request failed: {error}")

#             except Exception:
#                 st.error(
#                     "Something went wrong while processing the question."
#                 )

# # Sidebar controls
# with st.sidebar:

#     st.subheader("Assistant controls")

#     if st.button("Clear conversation", use_container_width=True):
#         st.session_state.assistant_messages = []
#         st.rerun()

#     st.divider()

#     st.caption("Example questions")

#     examples = [
#         "Which 10 products have the highest transaction count?",
#         "Show customer segment sizes.",
#         "Which products have the highest average daily demand?",
#         "Compare actual and predicted demand.",
#     ]

#     for example in examples:
#         st.markdown(f"- {example}")

# New 
# This page uses Streamlit's chat components and keeps the conversation in the current Streamlit session.
# The assistant does not retain chat history across separate sessions,
# and each question currently runs as a separate SQL request.

import pandas as pd
import streamlit as st

from api_client import api
from components.assistant_charts import render_assistant_chart

st.set_page_config(
    page_title="AI Data Assistant",
    page_icon=None,
    layout="wide",
)

st.title("AI data assistant")

st.write(
    "Ask questions about customer behaviour, product performance, "
    "recommendations and demand."
)

# Initialise chat history
if "assistant_messages" not in st.session_state:
    st.session_state.assistant_messages = []

# Display previous messages
for message in st.session_state.assistant_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant" and message.get("data"):
            result = message["data"]

            with st.expander("View generated SQL"):
                st.code(
                    result.get("sql", ""),
                    language="sql",
                )

            rows = result.get("rows", [])

            if rows:
                result_df = pd.DataFrame(rows)

                st.dataframe(
                    result_df,
                    use_container_width=True,
                    hide_index=True,
                )

                st.caption(
                    f"Rows returned: {result.get('row_count', len(rows))}"
                )

                with st.expander("View chart", expanded=True):
                    render_assistant_chart(result_df)
            else:
                st.info("No chart is available because the query returned no rows.")

# User input
question = st.chat_input(
    "Ask a question about your retail data..."
)

if question:

    # Prepare previous messages before adding the current question.
    history = [
        {
            "role": message["role"],
            "content": message["content"],
        }
        for message in st.session_state.assistant_messages[-6:]
        if message["role"] in ("user", "assistant")
    ]

    # Add current question to the visible chat history.
    st.session_state.assistant_messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    # Call backend
    with st.chat_message("assistant"):
        with st.spinner("Analysing your question..."):
            try:
                response = api.ask_assistant( question=question, history=history,)

                explanation = response.get(
                    "answer",
                    "The query completed, but no explanation was returned.",
                )

                st.markdown(explanation)

                # Display generated SQL
                with st.expander("View generated SQL"):
                    st.code(
                        response.get("sql", ""),
                        language="sql",
                    )

                # Display query results
                rows = response.get("rows", [])

                if rows:
                    result_df = pd.DataFrame(rows)

                    st.dataframe(
                        result_df,
                        use_container_width=True,
                        hide_index=True,
                    )

                    st.caption(
                        f"Rows returned: {response.get('row_count', len(rows))}"
                    )

                    with st.expander("View chart", expanded=True):
                        render_assistant_chart(result_df)
                else:
                    st.info("The query returned no rows.")

                # Save response for chat history
                st.session_state.assistant_messages.append(
                    {
                        "role": "assistant",
                        "content": explanation,
                        "data": response,
                    }
                )

            except RuntimeError as error:
                st.error(str(error))

            except Exception:
                st.error(
                    "Something went wrong while processing the question."
                )

# Sidebar controls
with st.sidebar:
    st.subheader("Assistant controls")

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.assistant_messages = []
        st.rerun()

    st.divider()

    st.caption("Example questions")

    examples = [
        "Which 10 products have the highest transaction count?",
        "Show customer segment sizes.",
        "Which products have the highest average daily demand?",
        "Compare actual and predicted demand.",
    ]

    for example in examples:
        st.markdown(f"- {example}")