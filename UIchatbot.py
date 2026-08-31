import os

import streamlit as st
from dotenv import load_dotenv

from gamebot import Game, analyze_game

load_dotenv()

st.set_page_config(page_title="GameSage", page_icon=":material/sports_esports:")

API_KEY_PRESENT = bool(os.getenv("MISTRAL_API_KEY"))
EXAMPLE_DESCRIPTION = (
    "Hades is a fast-paced roguelike action game from Supergiant Games. "
    "It was released in 2020 for PC, Nintendo Switch, PlayStation, and Xbox. "
    "Players fight through the Greek underworld alone, with each escape attempt "
    "offering new weapons and abilities."
)


def clear_results() -> None:
    st.session_state.analysis = None
    st.session_state.game_description = ""


def use_example() -> None:
    st.session_state.game_description = EXAMPLE_DESCRIPTION


st.session_state.setdefault("analysis", None)
st.session_state.setdefault("game_description", "")

st.title("GameSage")
st.caption("Turn any game description into clean, structured game data.")

with st.sidebar:
    st.subheader("How it works")
    st.markdown("1. Paste a game description\n2. Analyze it with GameSage\n3. Copy the structured JSON")
    st.button(
        "Clear result",
        icon=":material/delete_sweep:",
        on_click=clear_results,
        disabled=st.session_state.analysis is None,
    )

if not API_KEY_PRESENT:
    st.error("Add a valid `MISTRAL_API_KEY` to your `.env` file, then restart the app.")

with st.container(border=True):
    st.subheader("Describe a game")
    st.caption("Include any details you know—title, genre, platforms, developer, release year, play style, or price.")
    with st.form("game-analysis-form"):
        game_description = st.text_area(
            "Game description",
            key="game_description",
            height=180,
            placeholder="Paste a paragraph about a game here...",
        )
        submitted = st.form_submit_button(
            "Analyze game",
            icon=":material/auto_awesome:",
            type="primary",
            disabled=not API_KEY_PRESENT,
        )

    st.button("Use an example", icon=":material/lightbulb:", on_click=use_example)

if submitted:
    if not game_description.strip():
        st.warning("Enter a game description before analyzing it.")
    else:
        with st.status("Analyzing game details...", expanded=False) as status:
            try:
                result: Game = analyze_game(game_description.strip())
                st.session_state.analysis = result.model_dump()
                status.update(label="Analysis complete", state="complete")
            except Exception as error:
                status.update(label="Analysis failed", state="error")
                st.error(f"I couldn't analyze that game: {error}")

if st.session_state.analysis:
    result = st.session_state.analysis
    st.subheader("Structured game profile")
    top_left, top_right = st.columns(2)
    top_left.metric("Title", result["title"])
    top_right.metric("Release year", result.get("release_year") or "Not provided")

    with st.container(border=True):
        st.json(result, expanded=True)
