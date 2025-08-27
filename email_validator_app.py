import re
import dns.resolver
import requests
import streamlit as st
import pandas as pd

# Your Mailboxlayer API key
MAILBOXLAYER_API_KEY = "67e0c328d891efb264c66d16950e9823"

# Validate email format
def is_valid_email_format(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

# Check MX record
def domain_has_mx_record(domain):
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        return len(answers) > 0
    except Exception:
        return False

# Disposable domains
disposable_domains = {
    'mailinator.com',
    '10minutemail.com',
    'tempmail.com',
    'guerrillamail.com',
    'trashmail.com',
}

# Trusted emails
trusted_emails = {
    'giovanna@hubtiger.com',
    'adelice@hubtiger.com'
}

def is_disposable_email(email):
    domain = email.split('@')[1].lower()
    return domain in disposable_domains

# Mailboxlayer API validation
def validate_with_mailboxlayer(email):
    url = f"http://apilayer.net/api/check?access_key={MAILBOXLAYER_API_KEY}&email={email}&smtp=1&format=1"
    try:
        response = requests.get(url)
        return response.json()
    except:
        return {"success": False}

# Final validation logic
def validate_email(email):
    email = email.lower()

    if email in trusted_emails:
        return "✅ Trusted Email"

    if not is_valid_email_format(email):
        return "❌ Invalid format"

    domain = email.split('@')[1]
    if not domain_has_mx_record(domain):
        return "❌ No MX records"

    if is_disposable_email(email):
        return "⚠️ Disposable email"

    api_result = validate_with_mailboxlayer(email)

    if not api_result.get("format_valid", False):
        return "❌ Mailboxlayer: Invalid format"
    if not api_result.get("mx_found", False):
        return "❌ Mailboxlayer: No MX"
    if api_result.get("disposable", False):
        return "⚠️ Mailboxlayer: Disposable email"
    if api_result.get("smtp_check", False):
        return "✅ Valid and reachable"
    else:
        return "⚠️ May be unreachable (SMTP check failed)"

# App UI
st.title("📬 Gio's Email Validator App")
st.write("Paste emails below or upload a .txt/.csv file to validate.")

# Text input
emails_input = st.text_area("Enter emails (separated by commas or new lines):")

# File upload
uploaded_file = st.file_uploader("Or upload a .txt or .csv file with emails", type=["txt", "csv"])

emails = []

if emails_input:
    lines = re.split(r"[\n,]+", emails_input)
    emails.extend([email.strip() for email in lines if email.strip()])

if uploaded_file:
    if uploaded_file.type == "text/plain":
        content = uploaded_file.read().decode("utf-8")
        lines = content.splitlines()
        emails.extend([email.strip() for email in lines if email.strip()])
    elif uploaded_file.type == "text/csv":
        df = pd.read_csv(uploaded_file)
        for col in df.columns:
            emails.extend(df[col].dropna().astype(str).tolist())

emails = list(set(emails))  # Remove duplicates

if st.button("✅ Validate Emails"):
    if not emails:
        st.warning("Please enter or upload at least one email.")
    else:
        results = []
        with st.spinner("Validating emails..."):
            for email in emails:
                result = validate_email(email)
                results.append({"Email": email, "Result": result})

        df_results = pd.DataFrame(results)
        st.success("✅ Validation complete!")
        st.dataframe(df_results)

        csv = df_results.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download Results as CSV", csv, "email_validation_results.csv", "text/csv")
