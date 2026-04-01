"""
Day 15: Content Research Crew - Streamlit UI
4-agent pipeline: Researcher -> Writer -> Editor -> SEO Optimizer
"""

import time
from datetime import datetime

import streamlit as st

from src.agent import ContentResearchCrew
from src.models import ArticleTopic


st.set_page_config(
    page_title="Content Research Crew | Day 15",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .metric-card {
        background: #0f172a;
        border-radius: 8px;
        padding: 12px;
        text-align: center;
    }
</style>
""",
    unsafe_allow_html=True,
)


with st.sidebar:
    st.title("Content Crew")
    st.caption("Day 15 | 4-Agent Pipeline")
    st.divider()

    st.subheader("Configuration")

    llm_provider = st.selectbox(
        "Choose Model Provider",
        options=["gemini", "ollama"],
        index=0,
        format_func=lambda value: "Gemini" if value == "gemini" else "Ollama",
        help="Choose Gemini or Ollama for the full crew run.",
    )

    selected_model = (
        "Gemini 3.1 Flash Lite Preview"
        if llm_provider == "gemini"
        else "qwen2.5:7b"
    )
    st.caption(f"Selected model: {selected_model}")

    verbose = st.toggle(
        "Verbose Logging",
        value=True,
        help="Show agent execution details in the terminal.",
    )

    st.divider()

    st.subheader("Pipeline")
    pipeline_steps = [
        ("Researcher", "Tavily + web search"),
        ("Writer", "Drafts the article"),
        ("Editor", "Refines and improves"),
        ("SEO Optimizer", "Keyword and meta optimization"),
    ]
    for name, desc in pipeline_steps:
        st.markdown(f"**{name}** - {desc}")

    st.divider()
    st.caption("Available models: Gemini 3.1 Flash Lite Preview and Ollama qwen2.5:7b")
    st.caption("Search: Tavily API")


st.title("Content Research Crew")
st.markdown(
    "**4 AI agents working together**: Research -> Write -> Edit -> SEO Optimize. "
    "Enter a topic and the crew will produce a publication-ready article."
)

with st.form("topic_form"):
    col1, col2 = st.columns([2, 1])

    with col1:
        topic = st.text_input(
            "Article Topic",
            placeholder="e.g. How autonomous vehicles are reshaping urban mobility in 2025",
            help="More specific topics usually produce better articles.",
        )

    with col2:
        audience = st.selectbox(
            "Target Audience",
            [
                "general public",
                "tech professionals",
                "business executives",
                "students",
                "industry experts",
                "developers",
            ],
        )

    col3, col4 = st.columns(2)
    with col3:
        length = st.select_slider(
            "Article Length",
            options=["short", "medium", "long"],
            value="medium",
            help="Short is about 500 words, medium about 800, long about 1200.",
        )
    with col4:
        keywords_input = st.text_input(
            "Focus Keywords (optional)",
            placeholder="e.g. autonomous vehicles, self-driving cars",
            help="Comma-separated. Leave blank to let the SEO agent decide.",
        )

    submitted = st.form_submit_button(
        "Launch Content Crew",
        use_container_width=True,
        type="primary",
    )


if submitted:
    if not topic.strip():
        st.error("Please enter a topic before launching the crew.")
        st.stop()

    focus_keywords = (
        [keyword.strip() for keyword in keywords_input.split(",") if keyword.strip()]
        if keywords_input
        else None
    )

    topic_config = ArticleTopic(
        topic=topic.strip(),
        target_audience=audience,
        article_length=length,
        focus_keywords=focus_keywords,
    )

    st.divider()
    st.subheader("Crew in Progress")

    progress_bar = st.progress(0, text="Initializing crew...")
    status_col1, status_col2, status_col3, status_col4 = st.columns(4)

    with status_col1:
        r_status = st.empty()
        r_status.info("Researcher\n\nWaiting...")
    with status_col2:
        w_status = st.empty()
        w_status.info("Writer\n\nWaiting...")
    with status_col3:
        e_status = st.empty()
        e_status.info("Editor\n\nWaiting...")
    with status_col4:
        s_status = st.empty()
        s_status.info("SEO\n\nWaiting...")

    start_time = time.time()

    try:
        with st.spinner("Setting up agents..."):
            progress_bar.progress(5, text="Initializing agents and tools...")
            crew = ContentResearchCrew(
                llm_provider=llm_provider,
                verbose=verbose,
            )

        r_status.warning("Researcher\n\nWorking...")
        progress_bar.progress(15, text="Researcher gathering data...")

        result = crew.run(topic_config)

        r_status.success("Researcher\n\nDone")
        progress_bar.progress(40, text="Writer drafting article...")
        w_status.warning("Writer\n\nDrafting...")

        time.sleep(0.5)
        w_status.success("Writer\n\nDone")
        progress_bar.progress(65, text="Editor reviewing...")
        e_status.warning("Editor\n\nReviewing...")

        time.sleep(0.5)
        e_status.success("Editor\n\nDone")
        progress_bar.progress(85, text="SEO Optimizer working...")
        s_status.warning("SEO\n\nOptimizing...")

        time.sleep(0.5)
        s_status.success("SEO\n\nDone")
        progress_bar.progress(100, text="All agents complete")

        elapsed = round(time.time() - start_time, 1)

        st.divider()
        st.subheader("Crew Complete")
        st.caption(f"Completed in {elapsed}s with {selected_model}")

        if result.get("task_outputs"):
            tabs = st.tabs(
                [
                    "Final Article",
                    "Research",
                    "Draft",
                    "Edited",
                    "SEO Report",
                ]
            )

            with tabs[0]:
                st.markdown("### Publication-Ready Article")
                final_output = result["final_output"]
                st.markdown(final_output)
                st.download_button(
                    "Download Article (Markdown)",
                    data=final_output,
                    file_name=f"article_{datetime.now().strftime('%Y%m%d_%H%M')}.md",
                    mime="text/markdown",
                )

            for idx, task_output in enumerate(result["task_outputs"][:4]):
                with tabs[idx + 1]:
                    st.markdown(f"### {task_output['agent']}")
                    st.markdown(task_output["output"])
        else:
            st.markdown("### Final Article")
            st.markdown(result["final_output"])

        st.divider()
        st.subheader("Run Metrics")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Time", f"{elapsed}s")
        m2.metric("Agents", "4")
        m3.metric("Tasks", "4")
        m4.metric("Process", "Sequential")

    except Exception as exc:
        progress_bar.empty()
        st.error(f"Crew failed: {exc}")
        with st.expander("Error Details"):
            import traceback

            st.code(traceback.format_exc())
        st.info(
            "**Common fixes:**\n"
            "- Check TAVILY_API_KEY is set in `.env`\n"
            "- Check GOOGLE_API_KEY is set if you selected Gemini\n"
            "- If you selected Ollama, ensure it is running: `ollama serve`\n"
            "- If you selected Ollama, pull the model: `ollama pull qwen2.5:7b`\n"
            "- Reinstall dependencies after updates: `pip install -r requirements.txt`"
        )
else:
    st.divider()
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown("**Researcher**")
        st.markdown(
            "Searches the web with Tavily, finds statistics and sources, "
            "and builds the factual backbone."
        )
    with col_b:
        st.markdown("**Writer -> Editor**")
        st.markdown(
            "The Writer drafts from the research and the Editor improves "
            "clarity, flow, and grammar."
        )
    with col_c:
        st.markdown("**SEO Optimizer**")
        st.markdown(
            "Selects keywords, writes meta description, and improves search visibility."
        )

    st.caption(
        "Day 15 | 84-Day Agentic AI Blueprint | CrewAI sequential pipeline | "
        "4 agents | Tavily + Gemini/Ollama"
    )
