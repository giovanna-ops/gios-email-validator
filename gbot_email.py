import streamlit as st
import re
import requests
import openai

# Load API keys from Streamlit secrets
api_key = st.secrets["REVERSECONTACT_API_KEY"]
openai_api_key = st.secrets["OPENAI_API_KEY"]

openai.api_key = openai_api_key

st.set_page_config(page_title="Gio's Email Validator 💌", page_icon="✅")

st.title("💫 Gio's Email Validator App with GPT 💫")
st.write(
    "Enter one or more emails below (comma or new line separated), and I'll tell you if they're "
    "**real**, **trusted**, or a little sus. Plus, GPT gives you an expert analysis! 😏"
)

# Input box for emails
email_input = st.text_area("📥 Paste Emails Here:", height=200)

# Trusted and disposable email sets
trusted_emails = {
    "giovanna@hubtiger.com",
    "adelice@hubtiger.com",
}

disposable_domains = {
    "mailinator.com",
    "10minutemail.com",
    "tempmail.com",
    "guerrillamail.com",
    "trashmail.com",
}

def is_valid_email_format(email):
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None

def is_disposable_email(email):
    domain = email.split("@")[1].lower()
    return domain in disposable_domains

def check_email_reversecontact(email, api_key):
    try:
        response = requests.get(
            f"https://api.reversecontact.com/enrichment?email={email}&smtp=0",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10,
        )
        if response.status_code == 200:
            return True
        return False
    except Exception:
        return False

def validate_email(email, api_key):
    email = email.strip().lower()
    if not is_valid_email_format(email):
        return ("❌ Invalid Format", "#6c757d")
    if email in trusted_emails:
        return ("✅ Trusted Email", "#28a745")
    if is_disposable_email(email):
        return ("⚠️ Disposable Email", "#fd7e14")
    if check_email_reversecontact(email, api_key):
        return ("✅ Valid & Reachable", "#17a2b8")
    return ("❌ Unreachable or Not Found", "#dc3545")

def analyze_email_with_gpt(email):
    prompt = f"Analyze this email address for legitimacy, trustworthiness, and potential risks: {email}"
    try:
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert email security assistant."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=100,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"GPT analysis error: {str(e)}"

# Main execution
if st.button("🚀 Validate Emails"):
    if not email_input.strip():
        st.warning("Please enter at least one email.")
    else:
        emails = [e.strip() for e in email_input.replace(",", "\n").split("\n") if e.strip()]
        st.subheader("🔍 Results")
        for email in emails:
            result, color = validate_email(email, api_key)
            gpt_analysis = analyze_email_with_gpt(email)
            st.markdown(
                f"""
                <div style='padding:8px; border-radius:8px; background-color:{color}; color:white; margin-bottom:6px; animation: fadeIn 1s ease-out;'>
                    <b>{email}</b>: {result}
                </div>
                <div style='margin-bottom:20px; font-style: italic; color:#333;'>
                    💬 GPT Analysis: {gpt_analysis}
                </div>
                """,
                unsafe_allow_html=True,
            )

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align:center; font-size: 16px;'>
        ✨ Made with ❤️ by <b>Giovanna</b> ✨
    </div>
    <style>
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
    </style>
    """,
    unsafe_allow_html=True,
)
