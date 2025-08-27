import re
import dns.resolver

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

# Step 3: Check disposable domains (domains only)
disposable_domains = {
    'mailinator.com',
    '10minutemail.com',
    'tempmail.com',
    'guerrillamail.com',
    'trashmail.com',
    # Add more disposable domains here
}

# Step 4: Whitelisted legit emails (will override other checks)
trusted_emails = {
    'giovanna@hubtiger.com',
    'adelice@hubtiger.com'
}

def is_disposable_email(email):
    domain = email.split('@')[1].lower()
    return domain in disposable_domains

# Step 5: Validate email with all logic
def validate_email(email):
    email_lower = email.lower()
    
    # Always allow trusted emails
    if email_lower in trusted_emails:
        return "Email is trusted"
    
    if not is_valid_email_format(email):
        return "Invalid email format"
    
    domain = email.split('@')[1]
    
    if not domain_has_mx_record(domain):
        return "Domain does not have MX records"
    
    if is_disposable_email(email):
        return "Disposable email detected"
    
    return "Email looks good!"

# Step 6: Test emails
emails_to_test = [
    "validuser@gmail.com",
    "bademail@.com",
    "temp@tempmail.com",
    "nonexistent@somefakedomain12345.com",
    "giovanna@hubtiger.com"
    "meganb@hubtiger.com",
    "adelice@hubtiger.com"
]

for email in emails_to_test:
    result = validate_email(email)
    print(f"{email}: {result}")
