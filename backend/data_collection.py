import json
import logging
import os
import re
import requests
from bs4 import BeautifulSoup

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Define target Wikipedia URLs to retrieve structured Cricket info
WIKI_SOURCES = [
    "https://en.wikipedia.org/wiki/Cricket",
    "https://en.wikipedia.org/wiki/Laws_of_Cricket",
    "https://en.wikipedia.org/wiki/Cricket_World_Cup",
    "https://en.wikipedia.org/wiki/Indian_Premier_League",
    "https://en.wikipedia.org/wiki/Virat_Kohli",
    "https://en.wikipedia.org/wiki/Sachin_Tendulkar",
    "https://en.wikipedia.org/wiki/MS_Dhoni",
    "https://en.wikipedia.org/wiki/India_national_cricket_team",
    "https://en.wikipedia.org/wiki/Australia_national_cricket_team",
    "https://en.wikipedia.org/wiki/Twenty20_International"
]

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "data", "knowledge_base.json")

def clean_text(text: str) -> str:
    """Removes Wikipedia reference brackets like [1], [2], clean whitespaces."""
    text = re.sub(r'\[\d+\]', '', text)
    text = re.sub(r'\[\w\]', '', text)
    text = text.replace('\xa0', ' ')
    return text.strip()

def scrape_wikipedia_page(url: str) -> list:
    """Scrapes a given Wikipedia page, chunking it into structured segments by headers."""
    logging.info(f"Scraping {url}")
    try:
        headers = {'User-Agent': 'CricketBot/1.0 (local@example.com)'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Primary title
        title = soup.find('h1', id='firstHeading')
        title_text = title.text if title else "Unknown Title"
        
        content = soup.find('div', class_='mw-parser-output')
        if not content:
            return []
            
        chunks = []
        current_heading = title_text
        current_paragraphs = []
        
        # We iterate over all tags and collect text per header section
        for tag in content.find_all(['h2', 'h3', 'p', 'ul', 'li']):
            if tag.name in ['h2', 'h3']:
                # Save previous chunk
                if current_paragraphs:
                    combined_text = "\n".join(current_paragraphs)
                    if len(combined_text) > 50: # filter out very short empty sections
                        chunks.append({
                            "source": url,
                            "topic": title_text,
                            "subtopic": clean_text(current_heading),
                            "content": clean_text(combined_text)
                        })
                current_heading = tag.text.replace('[edit]', '')
                current_paragraphs = []
            elif tag.name == 'p':
                text = tag.text.strip()
                if text:
                    current_paragraphs.append(text)
            elif tag.name == 'ul':
                # Grab list items for lists (like statistics, records)
                items = []
                for li in tag.find_all('li', recursive=False):
                    items.append(li.text.strip())
                if items:
                    current_paragraphs.append(" ".join(items))
                    
        # Append the final chunk if any remains
        if current_paragraphs:
             combined_text = "\n".join(current_paragraphs)
             if len(combined_text) > 50:
                chunks.append({
                    "source": url,
                    "topic": title_text,
                    "subtopic": clean_text(current_heading),
                    "content": clean_text(combined_text)
                })
        
        return chunks

    except Exception as e:
        logging.error(f"Failed to scrape {url}: {e}")
        return []

def main():
    all_knowledge_chunks = []
    
    for url in WIKI_SOURCES:
        chunks = scrape_wikipedia_page(url)
        if chunks:
            all_knowledge_chunks.extend(chunks)
            logging.info(f"Successfully scraped {len(chunks)} sections from {url}")
            
    # Save the aggregated dataset
    if all_knowledge_chunks:
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(all_knowledge_chunks, f, ensure_ascii=False, indent=2)
        logging.info(f"Knowledge base created successfully at {OUTPUT_FILE} with {len(all_knowledge_chunks)} chunks.")
    else:
        logging.warning("No data collected!")

if __name__ == "__main__":
    main()
