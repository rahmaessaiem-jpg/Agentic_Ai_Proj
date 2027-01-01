
import uuid
import threading
import time
import uuid
import asyncio
import streamlit as st
import streamlit as st

from agent.graph import graph

def run_agent(question, graph_config):
    try:
        response = asyncio.run(
            graph.ainvoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": question
                        }
                    ],
                    "reflection_count": 0,
                    "reflection_status": "",
                    "verification_feedback": ""
                },
                config=graph_config
            )
        )

        return response

    except Exception as error:
        raise error


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="BrainFocus AI",
    page_icon="🧠",
    layout="wide"
)


# ==========================================
# 2. CUSTOM CSS - BURGUNDY & BEIGE
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F5EBDD;
    color: #3B2028;
}

/* Main content */
.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1100px;
}

/* Titles */
h1 {
    color: #800020 !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #800020 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #E8DCC8;
    border-right: 1px solid #D8C5B5;
}

/* Sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #3B2028;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background-color: #FBF7F0;
    border: 1px solid #E1D2C0;
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 12px;
}

/* Chat input */
[data-testid="stChatInput"] {
    background-color: #FBF7F0;
    border: 1px solid #800020;
    border-radius: 12px;
}

/* Buttons */
.stButton button {
    background-color: #800020;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    padding: 8px 16px;
}

.stButton button:hover {
    background-color: #5C0018;
    color: white;
    border: none;
}

/* Expanders */
[data-testid="stExpander"] {
    background-color: #FBF7F0;
    border: 1px solid #D8C5B5;
    border-radius: 10px;
}

/* Dividers */
hr {
    border-color: #D8C5B5;
}

/* Links */
a {
    color: #800020 !important;
}

/* Chat input text */
[data-testid="stChatInput"] textarea {
    color: #3B2028;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = f"conversation_{uuid.uuid4().hex}"


# ==========================================
# 4. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        """
        <h1 style="text-align:center;">🧠 BrainFocus AI</h1>

        <p style="text-align:center; color:#5C0018;">
            Your intelligent research assistant
        </p>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("About BrainFocus AI")

    st.write(
        "BrainFocus AI explores the impact of short-form "
        "videos on the brain, particularly attention and memory."
    )

    st.divider()

    st.subheader("Information Sources")

    st.markdown("""
    📄 **Scientific Documents**

    Search indexed research PDFs through MCP.

    🗄️ **SQL Database**

    Analyze synthetic video-viewing records.

    🌐 **Web Search**

    Retrieve external and recent information.
    """)

    st.divider()

    st.subheader("AI Architecture")

    st.markdown("""
    - **Main Agent:** LangGraph
    - **MCP:** Document retrieval server
    - **Scientific Verification:** Evidence auditing agent
    - **Memory:** Conversation persistence
    """)

    st.divider()

    if st.button("＋ New Conversation", use_container_width=True):

        st.session_state.messages = []
        st.session_state.thread_id = f"conversation_{uuid.uuid4().hex}"

        st.rerun()

    st.divider()

    st.caption("BrainFocus AI | Agentic RAG")


# ==========================================
# 5. MAIN HEADER
# ==========================================

st.title("🧠 BrainFocus AI")

st.markdown("""
**Understanding how short-form videos influence attention and memory.**

Ask a question and let the AI select the appropriate
information sources to build its answer.
""")

st.divider()


# ==========================================
# 6. WELCOME SECTION
# ==========================================

if not st.session_state.messages:

    st.markdown("### Welcome!")

    st.write(
        "Explore scientific documents, analyze viewing data, "
        "or investigate recent research through the web."
    )

    st.markdown("#### Example questions")

    st.markdown("""
    - What does my document collection say about short-form videos and memory?
    - What is the average viewing duration by video category?
    - What are the latest findings about short-form videos and attention?
    - Compare the findings in my PDFs with recent online research.
    """)


# ==========================================
# 7. DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            # Tool execution trace
            with st.expander("🔍 View tool execution trace"):

                executed_tools = message.get("tools", [])

                if executed_tools:

                    for item in executed_tools:

                        st.markdown(
                            f"**Tool:** `{item['tool']}`"
                        )

                        st.text(item["observation"][:2000])

                        st.divider()

                else:
                    st.write("No tools were executed.")

            # Scientific verification
            with st.expander("🧪 Scientific Verification"):

                status = message.get(
                    "verification_status",
                    "UNKNOWN"
                )

                feedback = message.get(
                    "verification_feedback",
                    ""
                )

                if status == "PASS":

                    st.success(
                        "Answer passed scientific evidence verification."
                    )

                elif status == "REVISE":

                    st.warning(
                        "Answer required scientific corrections."
                    )

                elif status == "SKIPPED":

                    st.info(
                        "Verification was skipped because the "
                        "LLM service was unavailable."
                    )

                else:

                    st.info(
                        "Verification status is unavailable."
                    )

                if feedback:
                    st.markdown("**Verification report:**")
                    st.markdown(feedback)


# ==========================================
# 8. CHAT INPUT
# ==========================================

question = st.chat_input(
    "Ask your research question about attention or memory..."
)


# ==========================================
# 9. PROCESS USER QUESTION
# ==========================================

if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate assistant response
    with st.chat_message("assistant"):

        with st.spinner("🧠 BrainFocus AI is researching..."):

            try:

                graph_config = {
                    "configurable": {
                        "thread_id": st.session_state.thread_id
                    }
                }

                # Run asynchronous LangGraph workflow
                response = run_agent(question, graph_config)

                # ==================================
                # EXTRACT FINAL ANSWER
                # ==================================

                ai_messages = [
                    message
                    for message in response["messages"]
                    if getattr(message, "type", "") == "ai"
                    and message.content
                    and not getattr(message, "tool_calls", None)
                ]

                if ai_messages:

                    answer = ai_messages[-1].content

                else:

                    answer = (
                        "I couldn't generate a final answer. "
                        "Please try again."
                    )

                # ==================================
                # EXTRACT TOOL EXECUTION TRACE
                # ==================================

                executed_tools = []

                for message in response["messages"]:

                    if getattr(message, "type", "") == "tool":

                        executed_tools.append({
                            "tool": message.name,
                            "observation": message.content
                        })

                # ==================================
                # EXTRACT VERIFICATION RESULT
                # ==================================

                verification_status = response.get(
                    "reflection_status",
                    "UNKNOWN"
                )

                verification_feedback = response.get(
                    "verification_feedback",
                    ""
                )

                # ==================================
                # DISPLAY ANSWER
                # ==================================

                st.markdown(answer)

                # ==================================
                # DISPLAY TOOL TRACE
                # ==================================

                with st.expander("🔍 View tool execution trace"):

                    if executed_tools:

                        for item in executed_tools:

                            st.markdown(
                                f"**Tool:** `{item['tool']}`"
                            )

                            st.text(item["observation"][:2000])

                            st.divider()

                    else:

                        st.write("No tools were executed.")

                # ==================================
                # DISPLAY SCIENTIFIC VERIFICATION
                # ==================================

                with st.expander("🧪 Scientific Verification"):

                    if verification_status == "PASS":

                        st.success(
                            "Answer passed scientific evidence verification."
                        )

                    elif verification_status == "REVISE":

                        st.warning(
                            "Answer required scientific corrections."
                        )

                    elif verification_status == "SKIPPED":

                        st.info(
                            "Verification was skipped because the "
                            "LLM service was unavailable."
                        )

                    else:

                        st.info(
                            "Verification status is unavailable."
                        )

                    if verification_feedback:

                        st.markdown("**Verification report:**")

                        st.markdown(verification_feedback)

                # ==================================
                # SAVE ASSISTANT RESPONSE
                # ==================================

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": answer,

                    "tools": executed_tools,

                    "verification_status": verification_status,

                    "verification_feedback": verification_feedback
                })

            # ======================================
            # ERROR HANDLING
            # ======================================

            except Exception as error:

                error_message = str(error).lower()

                if (
                    "rate_limit" in error_message
                    or "429" in error_message
                ):

                    st.warning(
                        "⏳ The AI service has reached its request limit."
                    )

                    st.info(
                        "Please wait for your Groq quota to reset, "
                        "then try again."
                    )

                else:

                    st.error(
                        "An error occurred while processing your question."
                    )

                    st.exception(error)

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": (
                        "I couldn't process this question because "
                        "the AI service is temporarily unavailable. "
                        "Please try again later."
                    ),

                    "tools": [],

                    "verification_status": "SKIPPED",

                    "verification_feedback": (
                        "The workflow did not complete successfully."
                    )
                })
