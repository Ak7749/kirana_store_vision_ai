"""app.py
Streamlit UI for the Kirana AI Income Estimator.
"""

from __future__ import annotations

import cv2
import streamlit as st
from typing import cast

from auth import get_user_info, is_authenticated, is_oauth_configured, login, logout
from database import get_predictions_by_user, init_db, save_prediction, save_user
from model import predict_sales
from vision import extract_features, load_image


st.set_page_config(page_title="Kirana AI Income Estimator", page_icon="🛒")

init_db()

THEME_OPTIONS = ["Light Mode", "Dark Mode", "System Default"]


def get_theme_choice() -> str:
    """Return the selected theme and store it in session state."""
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "System Default"

    st.sidebar.subheader("Appearance")
    return st.sidebar.selectbox(
        "Theme",
        THEME_OPTIONS,
        key="theme_mode",
    )


def apply_theme(theme_choice: str) -> None:
    """Inject theme-specific CSS for a simple, modern UI."""
    if theme_choice == "Light Mode":
        theme_vars = """
        :root {
            --app-bg: linear-gradient(180deg, #eff6ff 0%, #f8fafc 100%);
            --panel-bg: rgba(255, 255, 255, 0.94);
            --panel-border: #dbeafe;
            --hero-bg: linear-gradient(120deg, #e0f2fe 0%, #f8fafc 100%);
            --hero-text: #0f172a;
            --hero-muted: #475569;
            --body-text: #0f172a;
            --muted-text: #64748b;
            --card-bg: #ffffff;
            --card-shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
            --input-bg: #ffffff;
            --button-bg: linear-gradient(135deg, #2563eb 0%, #0891b2 100%);
            --button-text: #eff6ff;
        }
        """
    elif theme_choice == "Dark Mode":
        theme_vars = """
        :root {
            --app-bg: linear-gradient(180deg, #020617 0%, #111827 100%);
            --panel-bg: rgba(15, 23, 42, 0.88);
            --panel-border: #334155;
            --hero-bg: linear-gradient(135deg, #111827 0%, #172554 100%);
            --hero-text: #e2e8f0;
            --hero-muted: #cbd5e1;
            --body-text: #e5e7eb;
            --muted-text: #94a3b8;
            --card-bg: rgba(15, 23, 42, 0.92);
            --card-shadow: 0 10px 30px rgba(2, 6, 23, 0.35);
            --input-bg: #0f172a;
            --button-bg: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
            --button-text: #eff6ff;
        }
        """
    else:
        theme_vars = """
        :root {
            --app-bg: transparent;
            --panel-bg: transparent;
            --panel-border: #e5e7eb;
            --hero-bg: linear-gradient(120deg, #f0f9ff 0%, #f8fafc 100%);
            --hero-text: inherit;
            --hero-muted: inherit;
            --body-text: inherit;
            --muted-text: #64748b;
            --card-bg: transparent;
            --card-shadow: 0 1px 2px rgba(15, 23, 42, 0.06);
            --input-bg: transparent;
            --button-bg: none;
            --button-text: inherit;
        }
        """

    st.markdown(
        f"""
        <style>
        {theme_vars}
        [data-testid="stAppViewContainer"] {{
            background: var(--app-bg);
            color: var(--body-text);
        }}
        [data-testid="stSidebar"] {{
            border-right: 1px solid var(--panel-border);
        }}
        .block-container {{
            padding-top: 1.6rem;
            padding-bottom: 2rem;
        }}
        .app-hero {{
            background: var(--hero-bg);
            border: 1px solid var(--panel-border);
            border-radius: 16px;
            padding: 1rem 1.1rem;
            margin-bottom: 1rem;
            box-shadow: var(--card-shadow);
        }}
        .app-hero h2 {{
            color: var(--hero-text);
        }}
        .app-hero p {{
            color: var(--hero-muted) !important;
        }}
        .section-card {{
            border: 1px solid var(--panel-border);
            border-radius: 14px;
            padding: 0.8rem 0.9rem;
            background: var(--panel-bg);
            margin-top: 0.8rem;
            box-shadow: var(--card-shadow);
        }}
        .result-card {{
            border: 1px solid var(--panel-border);
            border-radius: 14px;
            padding: 0.9rem 1rem;
            background: var(--card-bg);
            box-shadow: var(--card-shadow);
            min-height: 112px;
        }}
        .result-label {{
            color: var(--muted-text);
            font-size: 0.82rem;
            margin-bottom: 0.28rem;
        }}
        .result-value {{
            color: var(--body-text);
            font-size: 1.42rem;
            font-weight: 700;
            line-height: 1.2;
        }}
        .result-pill {{
            display: inline-block;
            margin-top: 0.42rem;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }}
        [data-testid="stTextInput"] input,
        [data-testid="stFileUploader"] section,
        [data-testid="stDataFrame"] {{
            background: var(--input-bg);
        }}
        .stButton > button,
        div[data-testid="stFormSubmitButton"] > button {{
            border-radius: 10px;
            border: 1px solid var(--panel-border);
            min-height: 2.65rem;
            box-shadow: var(--card-shadow);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    if theme_choice != "System Default":
        st.markdown(
            """
            <style>
            .stButton > button,
            div[data-testid="stFormSubmitButton"] > button {
                background: var(--button-bg);
                color: var(--button-text);
                border: none;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )


selected_theme = get_theme_choice()
apply_theme(selected_theme)

st.markdown(
    """
    <div class="app-hero">
        <h2 style="margin:0;">🛒 Kirana AI Income Estimator</h2>
        <p style="margin:0.35rem 0 0 0;">Sign in, upload a store image, and get a quick sales estimate.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if is_oauth_configured():
    st.success("Google OAuth is configured.")
else:
    st.info("Google OAuth is not configured yet. Add your Google credentials in Streamlit secrets.")

if not is_authenticated():
    login()
else:
    user = get_user_info()
    save_user(user["name"], user["email"])
    st.success(f"👤 Logged in as {user['name']} ({user['email']})")

    if st.button("Logout"):
        logout()
        st.rerun()

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    with st.form("estimate_sales_form"):
        uploaded_file = st.file_uploader("🖼 Upload store image", type=["jpg", "jpeg", "png"])
        location = st.text_input("📍 Enter location", placeholder="e.g., Delhi")
        estimate_clicked = st.form_submit_button("Estimate Sales")
    st.markdown("</div>", unsafe_allow_html=True)

    if estimate_clicked:
        errors = []
        if uploaded_file is None:
            errors.append("Upload a store image.")
        if not location.strip():
            errors.append("Enter a location.")

        if errors:
            st.warning("Please complete the following before estimating:\n- " + "\n- ".join(errors))
        else:
            try:
                with st.spinner("Analyzing image and estimating sales..."):
                    # 1) Read uploaded image.
                    image = load_image(uploaded_file)

                    # 2) Extract features from vision.py.
                    features = extract_features(image)

                    # 3) Pass features + location to model.py.
                    result = predict_sales(
                        brightness=features["brightness"],
                        edge_density=features["edge_density"],
                        location=location.strip(),
                    )
            except ValueError as exc:
                st.error(str(exc))
                st.stop()
            except Exception:
                st.error("Something went wrong while estimating sales. Please try again.")
                st.stop()
            else:
                # Show image preview.
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                st.image(image_rgb, caption="Uploaded Store Image", use_container_width=True)

                # 4) Display results in a clean, professional card layout.
                st.subheader("📊 Estimated Sales")

                daily_sales = cast(float, result["daily_sales"])
                monthly_sales = cast(float, result["monthly_sales"])
                confidence_value = float(cast(float, result["confidence_score"]))
                risk_flag = str(cast(str, result["risk_flag"]))
                is_low_risk = risk_flag.lower() == "low"

                save_prediction(
                    user_email=user["email"],
                    location=location.strip(),
                    daily_sales=f"{daily_sales:.2f}",
                    monthly_sales=f"{monthly_sales:.2f}",
                    confidence=confidence_value,
                )

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(
                        (
                            "<div class='result-card'>"
                            "<div class='result-label'>Daily Sales</div>"
                            f"<div class='result-value'>Rs. {daily_sales:,.2f}</div>"
                            "<div class='result-pill' style='background:#e2e8f0;color:#334155;'>Per Day</div>"
                            "</div>"
                        ),
                        unsafe_allow_html=True,
                    )
                with col2:
                    st.markdown(
                        (
                            "<div class='result-card'>"
                            "<div class='result-label'>Monthly Sales</div>"
                            f"<div class='result-value'>Rs. {monthly_sales:,.2f}</div>"
                            "<div class='result-pill' style='background:#e2e8f0;color:#334155;'>Per Month</div>"
                            "</div>"
                        ),
                        unsafe_allow_html=True,
                    )

                confidence_percent = int(round(max(0.0, min(confidence_value, 100.0))))
                risk_bg = "#dcfce7" if is_low_risk else "#fee2e2"
                risk_text = "#166534" if is_low_risk else "#991b1b"
                risk_border = "#86efac" if is_low_risk else "#fca5a5"

                col3, col4 = st.columns(2)
                with col3:
                    st.markdown("<div class='result-card'>", unsafe_allow_html=True)
                    st.markdown(
                        (
                            "<div class='result-label'>Confidence</div>"
                            f"<div class='result-value'>{confidence_value:.2f}%</div>"
                        ),
                        unsafe_allow_html=True,
                    )
                    st.progress(confidence_percent)
                    st.markdown("</div>", unsafe_allow_html=True)

                with col4:
                    st.markdown(
                        (
                            "<div class='result-card'>"
                            "<div class='result-label'>Risk Flag</div>"
                            f"<div class='result-value' style='color:{risk_text};'>{risk_flag}</div>"
                            f"<div class='result-pill' style='background:{risk_bg};color:{risk_text};border:1px solid {risk_border};'>"
                            f"{'Healthy Outlook' if is_low_risk else 'Needs Attention'}"
                            "</div>"
                            "</div>"
                        ),
                        unsafe_allow_html=True,
                    )

                with st.expander("See extracted image features"):
                    st.json(features)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("\U0001F4CA Previous Predictions")
    previous_predictions = get_predictions_by_user(user["email"])

    if previous_predictions:
        history_rows = []
        for prediction in previous_predictions:
            history_rows.append(
                {
                    "Location": prediction["location"],
                    "Daily Sales": f"Rs. {float(prediction['daily_sales']):,.2f}",
                    "Monthly Sales": f"Rs. {float(prediction['monthly_sales']):,.2f}",
                    "Confidence": f"{float(prediction['confidence']):.2f}%",
                    "Time": prediction["timestamp"],
                }
            )

        st.dataframe(history_rows, use_container_width=True, hide_index=True)
    else:
        st.caption("No previous predictions yet. Your saved estimates will appear here.")
    st.markdown("</div>", unsafe_allow_html=True)

