# src/gui/streamlit/shared_streamlit_utils.py

import streamlit as st

SIGN_IN_BUTTON_KEY: str = "authentication_sign_in_button"

GREEN_DARK: str = "#2e7d32"
GREEN_LIGHT: str = "#f4fbf5"
GREEN_SAGE: str = "#e3f2e6"
GREEN_BRIGHT: str = "#4caf50"

WHITE: str = "#ffffff"

BUTTON_FONT_SIZE = 1.15


# --- BUTTONS

def format_button_auth_sign_in(
        button_key: str = SIGN_IN_BUTTON_KEY,
) -> None:
    if (
            not isinstance(button_key, str)
            or not button_key
            or not all(
                character.isalnum() or character in "_-"
                for character in button_key
            )
    ):
        raise ValueError("button_key contains unsupported characters.")

    st.html(
        f"""
        <style>
        .st-key-{button_key} button {{
            background-color: {GREEN_DARK};
            color: {WHITE};
            border-color: {GREEN_DARK};
        }}

        .st-key-{button_key} button p {{
            font-size: {BUTTON_FONT_SIZE}rem;
            font-weight: 600;
            color: {WHITE};
        }}
        </style>
        """
    )
