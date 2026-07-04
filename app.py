import streamlit as st

from dashboard_helpers import load_ranked_data, apply_mode_filter_and_rank
from dashboard_ui import render_dashboard


st.set_page_config(
    page_title="لوحة مراقبة السوق",
    page_icon="📈",
    layout="wide"
)


@st.cache_data
def get_data():
    return load_ranked_data()


def main():
    st.sidebar.title("الإعدادات")
    mode = st.sidebar.radio(
        "اختر الوضع",
        options=["strict", "balanced", "aggressive"],
        index=1,
        format_func=lambda x: {
            "strict": "Strict",
            "balanced": "Balanced",
            "aggressive": "Aggressive",
        }[x]
    )

    raw_df = get_data()
    ranked_df = apply_mode_filter_and_rank(raw_df, mode)
    render_dashboard(ranked_df, mode)


if __name__ == "__main__":
    main()
