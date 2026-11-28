import streamlit as st
import requests
import json
import time

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Synapse - AI Adaptive Learning",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS ---
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #4F46E5, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .node-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e2e8f0;
        margin-bottom: 0.75rem;
    }
    .status-locked { background-color: #f1f5f9; color: #64748b; }
    .status-active { background-color: #eff6ff; border-left: 4px solid #3b82f6; }
    .status-mastered { background-color: #f0fdf4; border-left: 4px solid #22c55e; }
</style>
""", unsafe_allow_html=True)

# --- BACKEND API CONFIGURATION ---
# Reads from Streamlit Secrets, then session state, falling back to local or Render default
DEFAULT_API = st.secrets.get("API_BASE_URL", "http://localhost:8000")

with st.sidebar:
    st.title("⚙️ Settings")
    api_url = st.text_input("Backend API URL", value=DEFAULT_API, help="Enter your deployed Render backend URL")
    st.session_state["api_url"] = api_url.rstrip("/")

    # Health check button
    if st.button("🩺 Check Backend Health"):
        try:
            r = requests.get(f"{st.session_state['api_url']}/health", timeout=6)
            if r.status_code == 200:
                data = r.json()
                st.success(f"Backend Online! (Groq: {'Configured ✅' if data.get('groq_configured') else 'Missing ❌'})")
            else:
                st.error(f"Backend returned status {r.status_code}")
        except Exception as e:
            st.error(f"Cannot reach backend: {str(e)}")

    st.markdown("---")
    st.markdown("### 📚 How it works")
    st.markdown("""
    1. **Generate Tree**: Enter a topic or upload a syllabus PDF.
    2. **Active Nodes**: Click active nodes to view 150-word micro-lessons.
    3. **Active Recall**: Answer the MCQ and explain your reasoning.
    4. **Adaptivity**: 3 failures spawn an automated **Bridge Node** to rebuild foundations!
    """)

BASE_URL = st.session_state.get("api_url", DEFAULT_API).rstrip("/")

# --- SESSION STATE INITIALIZATION ---
if "tree" not in st.session_state:
    st.session_state.tree = None
if "current_lesson" not in st.session_state:
    st.session_state.current_lesson = None
if "selected_node_id" not in st.session_state:
    st.session_state.selected_node_id = None
if "eval_result" not in st.session_state:
    st.session_state.eval_result = None

# --- APP HEADER ---
st.markdown("<div class='main-header'>🧠 Synapse: Adaptive Learning Engine</div>", unsafe_allow_html=True)
st.caption("AI-Powered Directed Acyclic Graph (DAG) for rapid concept mastery")

# --- TAB 1: GENERATE TREE ---
tab_tree, tab_learn, tab_progress = st.tabs(["🌳 Skill Tree", "📖 Interactive Lesson", "📊 Journey Progress"])

with tab_tree:
    col_input1, col_input2 = st.columns([1, 1])
    
    with col_input1:
        st.subheader("💡 Generate from Topic")
        topic_input = st.text_input("What do you want to master?", placeholder="e.g. Quantum Computing, Docker, System Design")
        if st.button("🚀 Generate Skill Tree", type="primary", use_container_width=True):
            if not topic_input.strip():
                st.warning("Please enter a topic.")
            else:
                with st.spinner("Analyzing topic and creating adaptive knowledge DAG..."):
                    try:
                        res = requests.post(f"{BASE_URL}/tree/generate", json={"topic": topic_input.strip()}, timeout=60)
                        if res.status_code == 200:
                            st.session_state.tree = res.json()
                            st.session_state.current_lesson = None
                            st.session_state.selected_node_id = None
                            st.session_state.eval_result = None
                            st.success(f"Skill tree generated for **{topic_input}**!")
                        else:
                            st.error(f"Generation failed ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Connection error: {e}")

    with col_input2:
        st.subheader("📄 Generate from Syllabus PDF")
        pdf_file = st.file_uploader("Upload course syllabus or textbook chapter", type=["pdf"])
        if st.button("📑 Generate from PDF", use_container_width=True):
            if not pdf_file:
                st.warning("Please upload a PDF file.")
            else:
                with st.spinner("Extracting text and generating skill tree..."):
                    try:
                        files = {"file": (pdf_file.name, pdf_file.getvalue(), "application/pdf")}
                        res = requests.post(f"{BASE_URL}/tree/generate-from-pdf", files=files, timeout=90)
                        if res.status_code == 200:
                            st.session_state.tree = res.json()
                            st.session_state.current_lesson = None
                            st.session_state.selected_node_id = None
                            st.session_state.eval_result = None
                            st.success(f"Skill tree generated from **{pdf_file.name}**!")
                        else:
                            st.error(f"PDF extraction failed ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Connection error: {e}")

    st.markdown("---")

    # Render Skill Tree Nodes
    if st.session_state.tree:
        tree = st.session_state.tree
        st.subheader(f"🗺️ Roadmap: {tree.get('topic', 'Learning Path')}")

        nodes = tree.get("nodes", [])
        
        # Split nodes into 3 columns by state
        c_act, c_mast, c_lock = st.columns(3)
        
        with c_act:
            st.markdown("### 🟢 Active Concepts")
            active_nodes = [n for n in nodes if n.get("state") == "ACTIVE"]
            if not active_nodes:
                st.info("No active nodes right now.")
            for node in active_nodes:
                with st.container(border=True):
                    is_bridge = node.get("is_bridge", False)
                    badge = "🌉 Foundation Bridge: " if is_bridge else ""
                    st.markdown(f"**{badge}{node.get('label')}**")
                    st.caption(node.get("description"))
                    if st.button(f"Start Lesson", key=f"btn_{node.get('id')}", use_container_width=True):
                        st.session_state.selected_node_id = node.get("id")
                        # Fetch Lesson
                        with st.spinner("Loading micro-lesson..."):
                            l_res = requests.get(f"{BASE_URL}/node/{tree['session_id']}/{node['id']}/lesson", timeout=30)
                            if l_res.status_code == 200:
                                st.session_state.current_lesson = l_res.json()
                                st.session_state.eval_result = None
                                st.rerun()
                            else:
                                st.error(f"Failed to fetch lesson: {l_res.text}")

        with c_mast:
            st.markdown("### ✅ Mastered Concepts")
            mastered_nodes = [n for n in nodes if n.get("state") == "MASTERED"]
            if not mastered_nodes:
                st.info("Complete active nodes to master concepts.")
            for node in mastered_nodes:
                with st.container(border=True):
                    st.markdown(f"**{node.get('label')}**")
                    st.caption("Mastered ✅")

        with c_lock:
            st.markdown("### 🔒 Locked Concepts")
            locked_nodes = [n for n in nodes if n.get("state") == "LOCKED"]
            if not locked_nodes:
                st.info("No locked nodes left!")
            for node in locked_nodes:
                with st.container(border=True):
                    st.markdown(f"**{node.get('label')}**")
                    st.caption(f"Prerequisites: {', '.join(node.get('prerequisites', [])) or 'None'}")
    else:
        st.info("👋 Enter a topic or upload a syllabus above to generate your dynamic skill tree!")

# --- TAB 2: INTERACTIVE LESSON ---
with tab_learn:
    if st.session_state.current_lesson and st.session_state.tree:
        lesson = st.session_state.current_lesson
        st.subheader(f"📖 {lesson.get('title')}")
        
        # Micro lesson content
        st.markdown(lesson.get("content"))
        
        st.markdown("---")
        st.subheader("🎯 Active Recall Quiz")
        quiz = lesson.get("quiz", {})
        st.markdown(f"**Question:** {quiz.get('question')}")
        
        options = quiz.get("options", [])
        opt_dict = {f"{opt['id']}: {opt['text']}": opt['id'] for opt in options}
        
        selected_label = st.radio("Choose the correct option:", list(opt_dict.keys()))
        selected_id = opt_dict.get(selected_label)
        
        user_reasoning = st.text_area(
            "✍️ Explain your reasoning (required for AI scoring):",
            placeholder="Explain why you chose this answer in at least 10 characters..."
        )
        
        if st.button("Submit Answer & Reasoning", type="primary"):
            if not user_reasoning or len(user_reasoning.strip()) < 10:
                st.warning("Please provide an explanation of at least 10 characters.")
            else:
                with st.spinner("Evaluating your response and reasoning..."):
                    payload = {
                        "session_id": st.session_state.tree["session_id"],
                        "node_id": st.session_state.selected_node_id,
                        "selected_option_id": selected_id,
                        "correct_option_id": quiz.get("correct_option_id"),
                        "question": quiz.get("question"),
                        "node_label": lesson.get("title"),
                        "reasoning": user_reasoning.strip()
                    }
                    try:
                        eval_res = requests.post(
                            f"{BASE_URL}/node/{st.session_state.tree['session_id']}/{st.session_state.selected_node_id}/evaluate",
                            json=payload,
                            timeout=30
                        )
                        if eval_res.status_code == 200:
                            st.session_state.eval_result = eval_res.json()
                            # Refresh Tree State
                            t_res = requests.get(f"{BASE_URL}/tree/{st.session_state.tree['session_id']}")
                            if t_res.status_code == 200:
                                st.session_state.tree = t_res.json()
                            st.rerun()
                        else:
                            st.error(f"Evaluation error ({eval_res.status_code}): {eval_res.text}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # Show evaluation result
        if st.session_state.eval_result:
            result = st.session_state.eval_result
            if result.get("correct"):
                st.success(f"🎉 **Correct!** {result.get('message')}")
            else:
                st.error(f"❌ **Incorrect.** {result.get('message')}")
            
            st.info(f"🧠 **AI Reasoning Score ({result.get('reasoning_score')}/5):** {result.get('reasoning_feedback')}")
            st.markdown(f"**Explanation:** {quiz.get('explanation')}")
            
            if result.get("nodes_unlocked"):
                st.balloons()
                st.success(f"🔓 **Newly Unlocked Concepts:** {', '.join(result.get('nodes_unlocked'))}")
            if result.get("bridge_node_created"):
                st.warning("⚠️ High difficulty detected. A foundational Bridge Node was added to your roadmap!")
    else:
        st.info("Select an active concept from the 'Skill Tree' tab to start learning!")

# --- TAB 3: PROGRESS TRACKING ---
with tab_progress:
    if st.session_state.tree:
        try:
            p_res = requests.get(f"{BASE_URL}/session/{st.session_state.tree['session_id']}/progress", timeout=10)
            if p_res.status_code == 200:
                prog = p_res.json()
                st.subheader(f"📈 Progress for {prog.get('topic')}")
                
                pct = prog.get("completion_percentage", 0.0)
                st.progress(pct / 100.0, text=f"{pct}% Completed")
                
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Total Nodes", prog.get("total_nodes", 0))
                col2.metric("Mastered ✅", prog.get("mastered", 0))
                col3.metric("Active 🟢", prog.get("active", 0))
                col4.metric("Locked 🔒", prog.get("locked", 0))
            else:
                st.error("Failed to load progress.")
        except Exception as e:
            st.error(f"Error connecting to progress endpoint: {e}")
    else:
        st.info("Generate a skill tree to track your journey progress!")
