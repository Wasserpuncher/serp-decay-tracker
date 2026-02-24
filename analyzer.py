import json
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time

# 1. Unsere Test-Keywords
KEYWORDS = [
    "Bester Toaster 2026",
    "Husten Hausmittel schnell",
    "Geld anlegen für Anfänger"
]

# 2. Bekannte Affiliate-Muster
AFFILIATE_PATTERNS = [
    r"amazon\.de/dp/", r"amzn\.to", r"awin1\.com", 
    r"adcell\.de", r"digistore24\.com", r"financeads\.net"
]

# 3. KI-Slop Heuristiken (Wörter, die LLMs übermäßig oft nutzen)
AI_BUZZWORDS = [
    "delve", "tapestry", "in conclusion", "testament to", 
    "crucial", "zusammenfassend lässt sich sagen", "tauchen wir ein"
]

def analyze_page(url):
    try:
        # Fake-User-Agent, damit wir nicht sofort blockiert werden
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        text_content = soup.get_text().lower()
        links = [a.get('href', '') for a in soup.find_all('a', href=True)]
        
        # Metrik 1: Affiliate-Dichte
        affiliate_links = sum(1 for link in links if any(re.search(p, link) for p in AFFILIATE_PATTERNS))
        total_links = len(links) if len(links) > 0 else 1
        affiliate_ratio = round((affiliate_links / total_links) * 100, 2)
        
        # Metrik 2: KI-Wahrscheinlichkeit (Heuristik)
        ai_score = sum(1 for word in AI_BUZZWORDS if word in text_content)
        
        # Metrik 3: "Time to Content" (Wie viele Zeichen Müll kommen vor dem ersten <p>-Tag mit echtem Inhalt?)
        paragraphs = soup.find_all('p')
        chars_before_content = 0
        if paragraphs:
            # Wir suchen das erste <p>, das mehr als 100 Zeichen hat (der echte Artikel-Start)
            for p in paragraphs:
                if len(p.get_text()) > 100:
                    # Finde die Position dieses Textes im gesamten HTML
                    chars_before_content = response.text.find(p.get_text()[:50])
                    break

        return {
            "url": url,
            "affiliate_ratio_percent": affiliate_ratio,
            "ai_buzzword_count": ai_score,
            "html_chars_before_real_content": chars_before_content if chars_before_content > 0 else "N/A"
        }
    except Exception as e:
        return {"url": url, "error": str(e)}

def search_google(query):
    # FAKTEN-CHECK: Google blockiert einfache Scraper schnell. 
    # Für ein stabiles "Show HN" Projekt nutzt man hier idealerweise eine API wie SerpApi.
    # Für dieses Script nutzen wir die DuckDuckGo HTML-Suche als stabileren Fallback ohne API-Key.
    search_url = f"https://html.duckduckgo.com/html/?q={query}"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    res = requests.get(search_url, headers=headers)
    soup = BeautifulSoup(res.text, 'html.parser')
    results = []
    for a in soup.find_all('a', class_='result__snippet'):
        results.append(a.get('href'))
        if len(results) >= 5: # Top 5 Ergebnisse
            break
    return results

def main():
    dashboard_data = {
        "last_updated": datetime.now().isoformat(),
        "keywords": {}
    }

    for keyword in KEYWORDS:
        print(f"Analysiere Keyword: {keyword}")
        urls = search_google(keyword)
        page_results = []
        
        for url in urls:
            time.sleep(2) # Respektvoll scrapen, um Banns zu vermeiden
            data = analyze_page(url)
            page_results.append(data)
            
        dashboard_data["keywords"][keyword] = page_results

    # Speichere die rohen Fakten als JSON
    with open('data.json', 'w', encoding='utf-8') as f:
        json.dump(dashboard_data, f, indent=4, ensure_ascii=False)
    print("Analyse abgeschlossen. data.json erstellt.")

if __name__ == "__main__":
    main()
