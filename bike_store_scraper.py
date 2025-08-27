import pandas as pd
import requests
from bs4 import BeautifulSoup
from googlesearch import search

MAX_RESULTS = 3

# Load Excel file from Downloads folder
input_path = '/Users/vanna/Downloads/aus doc.xlsx'
df = pd.read_excel(input_path)

# Ensure columns exist
for col in ['Workshop', 'Rentals', 'Feedback']:
    if col not in df.columns:
        df[col] = ''

def fetch_store_website(query):
    try:
        for url in search(query + " site:.au", num_results=MAX_RESULTS, lang='en'):
            return url
    except Exception as e:
        print(f"Search error for '{query}': {e}")
        return None

def scrape_site_for_keywords(url, keywords):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(r.text, 'html.parser')
        text = soup.get_text().lower()
        found = {}
        for key in keywords:
            found[key] = 'Yes' if key.lower() in text else 'No'
        return found
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return {k: 'Unknown' for k in keywords}

keywords = ['rental', 'bike hire', 'workshop', 'repair', 'guided tour']

for idx, row in df.iterrows():
    store = row.get('Store Name') or row.get('Store Name ')
    region = row.get('Region', '')
    if not store:
        print(f"Row {idx} missing store name, skipping.")
        continue

    query = f"{store} {region} bike shop"
    print(f"Processing ({idx}): {query}")

    url = fetch_store_website(query)
    if url:
        print(f"Found website: {url}")
        found = scrape_site_for_keywords(url, keywords)

        df.at[idx, 'Workshop'] = 'Yes' if found.get('workshop', 'No') == 'Yes' or found.get('repair', 'No') == 'Yes' else 'No'
        df.at[idx, 'Rentals'] = 'Yes' if found.get('rental', 'No') == 'Yes' or found.get('bike hire', 'No') == 'Yes' else 'No'

        found_keys = [k for k, v in found.items() if v == 'Yes']
        df.at[idx, 'Feedback'] = f"Keywords found: {', '.join(found_keys)}" if found_keys else "No relevant keywords found"
    else:
        print(f"No website found for {store}")
        df.at[idx, 'Workshop'] = 'Unknown'
        df.at[idx, 'Rentals'] = 'Unknown'
        df.at[idx, 'Feedback'] = 'No website found'

# Save the updated DataFrame to Documents
output_path = '/Users/vanna/Documents/aus_doc_updated.xlsx'
df.to_excel(output_path, index=False)

print(f"Done! Updated file saved at {output_path}")
