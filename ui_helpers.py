"""Reusable presentation helpers for the AlgoMentor Streamlit app."""

import streamlit as st


def apply_app_styles():
    """Apply a consistent, lightweight visual theme."""
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1450px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        [data-testid="stSidebar"] {
            border-right: 1px solid rgba(128, 128, 128, 0.20);
        }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1 {
            font-size: 1.45rem;
            padding-bottom: 0.25rem;
        }
        [data-testid="stMetric"] {
            background: rgba(128, 128, 128, 0.07);
            border: 1px solid rgba(128, 128, 128, 0.16);
            padding: 1rem;
            border-radius: 0.8rem;
        }
        div[data-testid="stForm"] {
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 0.8rem;
            padding: 1.2rem;
        }
        div.stButton > button, div.stDownloadButton > button {
            border-radius: 0.55rem;
            font-weight: 600;
        }
        h1, h2, h3 { letter-spacing: -0.02em; }
        [data-testid="stDataFrame"] {
            border: 1px solid rgba(128, 128, 128, 0.16);
            border-radius: 0.65rem;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title, description=None, icon=None):
    """Render a consistent page heading and optional description."""
    heading = f"{icon} {title}" if icon else title
    st.title(heading)
    if description:
        st.caption(description)


def section_heading(title, description=None):
    """Render a section heading with optional supporting text."""
    st.subheader(title)
    if description:
        st.caption(description)


def empty_state(message, action_hint=None):
    """Display a consistent empty-state message."""
    st.info(message)
    if action_hint:
        st.caption(action_hint)
