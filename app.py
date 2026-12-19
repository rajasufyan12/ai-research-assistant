
import streamlit as st

from agents import (
    research_agent,
    validate_citations,
    create_correction_prompt,
    check_source_support,
    create_support_correction_prompt
)

from gemini import create_client, ask_gemini


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="ResearchAI",
    page_icon="🔎",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #0b1120, #111c31);
    color: #e5e7eb;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1100px;
    padding-top: 3rem;
    padding-bottom: 4rem;
}

.hero {
    text-align: center;
    padding: 35px 15px 25px 15px;
}

.hero h1 {
    font-size: 48px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -1.5px;
}

.hero p {
    color: #9caec5;
    font-size: 17px;
}

.eyebrow {
    color: #60a5fa;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 3px;
    text-transform: uppercase;
}

.section-title {
    color: #ffffff;
    font-size: 22px;
    font-weight: 700;
    margin-bottom: 12px;
}

div[data-testid="stTextInput"] input {
    background-color: #17243a;
    color: white;
    border: 1px solid #34445e;
    border-radius: 12px;
    padding: 15px;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #60a5fa;
    box-shadow: 0 0 0 1px #60a5fa;
}

.stButton > button {
    background: linear-gradient(90deg, #2563eb, #4f46e5);
    color: white !important;
    border: none;
    border-radius: 10px;
    min-height: 48px;
    font-weight: 700;
    width: 100%;
    transition: 0.2s;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #1d4ed8, #4338ca);
    color: white !important;
    border: none;
}

div[data-testid="stExpander"] {
    background-color: #17243a;
    border: 1px solid #34445e;
    border-radius: 12px;
}

.footer {
    text-align: center;
    color: #718096;
    font-size: 13px;
    padding-top: 40px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# RESEARCH WORKFLOW
# --------------------------------------------------

def generate_report(question):

    client = create_client()

    prompt, valid_source_ids, sources = research_agent(question)

    if not sources:
        return None, [], "No relevant sources were found."

    response = ask_gemini(client, prompt)

    if response is None:
        return None, sources, "Gemini could not generate a report."

    max_attempts = 3
    attempts = 0

    while attempts <= max_attempts:

        # Validate citations

        is_valid, invalid_citations = validate_citations(
            response,
            valid_source_ids
        )

        if not is_valid:

            if attempts == max_attempts:
                break

            correction_prompt = create_correction_prompt(
                response,
                valid_source_ids,
                invalid_citations,
                sources
            )

            response = ask_gemini(client, correction_prompt)

            attempts += 1

            if response is None:
                break

            continue

        # Evaluate source support

        evaluation = check_source_support(
            client,
            response,
            sources
        )

        if evaluation is None:
            break

        unsupported = evaluation["unsupported_claims"]
        contradicted = evaluation["contradicted_claims"]

        if unsupported or contradicted:

            if attempts == max_attempts:
                break

            correction_prompt = create_support_correction_prompt(
                response,
                sources,
                evaluation
            )

            response = ask_gemini(client, correction_prompt)

            attempts += 1

            if response is None:
                break

            continue

        # Both validations passed

        return response, sources, None

    return (
        None,
        sources,
        "The report could not pass validation after correction attempts."
    )


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "report" not in st.session_state:
    st.session_state.report = None

if "sources" not in st.session_state:
    st.session_state.sources = []

if "question" not in st.session_state:
    st.session_state.question = ""


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="eyebrow">AI POWERED RESEARCH</div>
    <h1>ResearchAI</h1>
    <p>
        Turn your questions into structured,
        source-backed research reports.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# RESEARCH INPUT
# --------------------------------------------------

st.markdown(
    '<div class="section-title">What would you like to research?</div>',
    unsafe_allow_html=True
)

question = st.text_input(
    "Research question",
    placeholder="e.g. How is Agentic AI transforming businesses?",
    label_visibility="collapsed"
)

generate = st.button("✦ Generate Research Report")


# --------------------------------------------------
# GENERATE REPORT
# --------------------------------------------------

if generate:

    if not question.strip():

        st.warning("Please enter a research question.")

    else:

        # Clear previous report

        st.session_state.report = None
        st.session_state.sources = []
        st.session_state.question = question.strip()

        try:

            with st.spinner(
                "Searching the web, analyzing sources and preparing your report..."
            ):

                report, sources, error = generate_report(
                    question.strip()
                )

                if report is not None:

                    st.session_state.report = report
                    st.session_state.sources = sources

                else:

                    st.error(error)

        except Exception as e:

            st.error(f"An unexpected error occurred: {e}")


# --------------------------------------------------
# DISPLAY RESEARCH REPORT
# --------------------------------------------------

if st.session_state.report:

    st.divider()

    st.success("Research report generated successfully!")

    st.markdown(
        '<div class="section-title">Research Report</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown(st.session_state.report)

    # --------------------------------------------------
    # RESEARCH SOURCES
    # --------------------------------------------------

    st.markdown("")

    st.markdown(
        '<div class="section-title">Research Sources</div>',
        unsafe_allow_html=True
    )

    with st.expander(
        f"View all {len(st.session_state.sources)} sources"
    ):

        for source in st.session_state.sources:

            st.markdown(
                f"**[{source['source_id']}] {source['title']}**"
            )

            st.markdown(
                f"[Visit original source]({source['url']})"
            )

            st.divider()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
    Built with Python · Google Gemini · Tavily · Streamlit
    <br/>
    AI Research Assistant | Portfolio Project
</div>
""", unsafe_allow_html=True)
