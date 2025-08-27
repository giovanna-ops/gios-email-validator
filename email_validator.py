import re
import dns.resolver
import requests
from bs4 import BeautifulSoup

# Your Mailboxlayer API key
MAILBOXLAYER_API_KEY = "67e0c328d891efb264c66d16950e9823"

# Step 1: Validate email format
def is_valid_email_format(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

# Step 2: Check MX records for domain
def domain_has_mx_record(domain):
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        return len(answers) > 0
    except Exception:
        return False

# Step 3: Check disposable domains
disposable_domains = {
    'mailinator.com',
    '10minutemail.com',
    'tempmail.com',
    'guerrillamail.com',
    'trashmail.com',
    # Add more here
}

# Step 4: Whitelist
trusted_emails = {
    'giovanna@hubtiger.com',
    'adelice@hubtiger.com'
}

def is_disposable_email(email):
    domain = email.split('@')[1].lower()
    return domain in disposable_domains

# Step 5: Mailboxlayer API
def validate_with_mailboxlayer(email):
    url = f"http://apilayer.net/api/check?access_key={MAILBOXLAYER_API_KEY}&email={email}&smtp=1&format=1"
    try:
        response = requests.get(url)
        data = response.json()
        return data
    except Exception as e:
        return {"success": False, "error": str(e)}

# Step 6: Main validation function
def validate_email(email):
    email = email.lower()

    if email in trusted_emails:
        return f"{email}: ✅ Trusted Email"

    if not is_valid_email_format(email):
        return f"{email}: ❌ Invalid format"

    domain = email.split('@')[1]
    if not domain_has_mx_record(domain):
        return f"{email}: ❌ No MX records"

    if is_disposable_email(email):
        return f"{email}: ⚠️ Disposable email"

    api_result = validate_with_mailboxlayer(email)

    if not api_result.get("format_valid", False):
        return f"{email}: ❌ Mailboxlayer: Invalid format"
    if not api_result.get("mx_found", False):
        return f"{email}: ❌ Mailboxlayer: No MX"
    if api_result.get("disposable", False):
        return f"{email}: ⚠️ Mailboxlayer: Disposable email"
    if api_result.get("smtp_check", False):
        return f"{email}: ✅ Valid and reachable"
    else:
        return f"{email}: ⚠️ May be unreachable (SMTP check failed)"

# Step 7: Scrape emails from a URL (optional)
def extract_emails_from_url(url):
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        text = soup.get_text()
        emails = set(re.findall(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text))
        return list(emails)
    except Exception as e:
        print(f"❌ Failed to scrape {url}: {e}")
        return []

# Step 8: Prompt for emails from user
def prompt_for_emails():
    print("\n🔹 Enter one or more emails, separated by commas (e.g. user@gmail.com, test@hubtiger.com):")
    input_emails = input("> ")
    return [email.strip() for email in input_emails.split(",") if email.strip()]

# Step 9: Run the script
if __name__ == "__main__":
    emails_to_test = prompt_for_emails()
    
    print("\n🔍 Validation Results:\n")
    for email in emails_to_test:
        result = validate_email(email)
        print(result)
