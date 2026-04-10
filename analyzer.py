# # # analyzer.py
# # import re
# # import requests
# # from bs4 import BeautifulSoup
# # from langdetect import detect
# # from urllib.parse import urlparse
# # from datetime import datetime
# # import whois
# # import spacy
# # from transformers import pipeline
# # import numpy as np

# # nlp = spacy.load("en_core_web_sm")
# # sentiment = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

# # CLICKBAIT_WORDS = {"shocking", "unbelievable", "secret", "exposed", "miracle", "you won’t believe"}

# # def fetch_html(url: str) -> str:
# #     resp = requests.get(url, timeout=10, headers={"User-Agent": "TrustAnalyzer/1.0"})
# #     resp.raise_for_status()
# #     return resp.text

# # def parse_html(html: str) -> dict:
# #     soup = BeautifulSoup(html, "html.parser")
# #     title = soup.title.string if soup.title else ""
# #     paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
# #     text = "\n".join(paragraphs)
# #     return {"title": title, "text": text}

# # def canonical_url(url: str) -> str:
# #     parsed = urlparse(url)
# #     return f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/")

# # def ingest_url(url: str) -> dict:
# #     html = fetch_html(url)
# #     parsed = parse_html(html)
# #     lang = detect(parsed["text"]) if parsed["text"] else "unknown"
# #     return {
# #         "url": canonical_url(url),
# #         "title": parsed["title"],
# #         "text": parsed["text"],
# #         "language": lang
# #     }

# # # ---------- Features ----------
# # def emotion_intensity(text: str) -> float:
# #     if not text.strip():
# #         return 0.0
# #     res = sentiment(text[:2000])
# #     return float(res[0]["score"])

# # def clickbait_score(text: str) -> float:
# #     t = text.lower()
# #     hits = sum(1 for w in CLICKBAIT_WORDS if w in t)
# #     exclam = t.count("!")
# #     caps = sum(1 for w in re.findall(r"\b[A-Z]{4,}\b", text))
# #     return min(1.0, (hits*0.3 + exclam*0.1 + caps*0.1))

# # def readability(text: str) -> float:
# #     if not text.strip():
# #         return 50.0
# #     doc = nlp(text)
# #     words = sum(1 for t in doc if t.is_alpha)
# #     sents = max(1, len(list(doc.sents)))
# #     syllables = sum(len(re.findall(r"[aeiouy]+", t.text.lower())) for t in doc if t.is_alpha)
# #     flesch = 206.835 - 1.015*(words/sents) - 84.6*(syllables/max(1, words))
# #     return max(0, min(100, flesch))

# # def hedging_ratio(text: str) -> float:
# #     hedges = {"might", "could", "possibly", "reportedly", "allegedly", "suggests", "appears"}
# #     tokens = re.findall(r"\b\w+\b", text.lower())
# #     count = sum(1 for t in tokens if t in hedges)
# #     return count / max(1, len(tokens))

# # def domain_age_days(url: str | None) -> int:
# #     if not url: return -1
# #     try:
# #         d = urlparse(url).netloc
# #         w = whois.whois(d)
# #         created = w.creation_date
# #         if isinstance(created, list): created = created[0]
# #         if not created: return -1
# #         return (datetime.utcnow() - created).days
# #     except Exception:
# #         return -1

# # def byline_present(text: str) -> bool:
# #     return bool(re.search(r"\bBy\s+[A-Z][a-z]+", text))

# # def citation_count(text: str) -> int:
# #     return len(re.findall(r"https?://", text))

# # def extract_features(article: dict) -> dict:
# #     text = article["text"]
# #     return {
# #         "linguistic_emotion_score": emotion_intensity(text),
# #         "clickbait_score": clickbait_score(text),
# #         "readability": readability(text),
# #         "hedging_ratio": hedging_ratio(text),
# #         "domain_age_days": domain_age_days(article.get("url")),
# #         "byline_present": byline_present(text),
# #         "citation_count": citation_count(text),
# #         "https": bool(article.get("url") and article["url"].startswith("https")),
# #         "language": article["language"]
# #     }

# # # ---------- Scoring ----------
# # def simple_trust_score(features: dict) -> int:
# #     # Start at 100, subtract risk, add credibility
# #     score = 100
# #     score -= features["clickbait_score"] * 30
# #     score -= features["linguistic_emotion_score"] * 20
# #     score -= features["hedging_ratio"] * 200
# #     score += min(20, features["citation_count"] * 5)
# #     if features["domain_age_days"] != -1 and features["domain_age_days"] < 180:
# #         score -= 10
# #     if not features["byline_present"]:
# #         score -= 5
# #     if not features["https"]:
# #         score -= 5
# #     score += (features["readability"] - 50) * 0.2
# #     return max(0, min(100, int(score)))

# # def confidence_band(features: dict) -> int:
# #     missing = 1 if features["domain_age_days"] == -1 else 0
# #     band = 6 + missing*3
# #     return min(15, band)

# # def explain(features: dict) -> list[dict]:
# #     reasons = []
# #     if features["clickbait_score"] > 0.5:
# #         reasons.append({"label": "Clickbait cues", "impact": "+10 risk"})
# #     if features["linguistic_emotion_score"] > 0.7:
# #         reasons.append({"label": "Highly emotional language", "impact": "+12 risk"})
# #     if features["hedging_ratio"] > 0.02:
# #         reasons.append({"label": "Hedging/uncertain phrasing", "impact": "+8 risk"})
# #     if features["domain_age_days"] != -1 and features["domain_age_days"] < 180:
# #         reasons.append({"label": "Newly registered domain", "impact": "+10 risk"})
# #     if features["citation_count"] < 2:
# #         reasons.append({"label": "Few citations", "impact": "+6 risk"})
# #     if not features["byline_present"]:
# #         reasons.append({"label": "No byline", "impact": "+4 risk"})
# #     if not features["https"]:
# #         reasons.append({"label": "Non-HTTPS", "impact": "+4 risk"})
# #     return reasons[:5]

# # def verdict(trust_score: int, threshold: int = 60) -> str:
# #     return "Likely Real" if trust_score >= threshold else "Likely Fake"




# # analyzer.py (no spaCy)
# import re
# import requests
# from bs4 import BeautifulSoup
# from langdetect import detect
# from urllib.parse import urlparse
# from datetime import datetime
# import whois
# import textstat
# from transformers import pipeline

# sentiment = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
# CLICKBAIT_WORDS = {"shocking", "unbelievable", "secret", "exposed", "miracle", "you won’t believe"}

# def fetch_html(url: str) -> str:
#     resp = requests.get(url, timeout=10, headers={"User-Agent": "TrustAnalyzer/1.0"})
#     resp.raise_for_status()
#     return resp.text

# def parse_html(html: str) -> dict:
#     soup = BeautifulSoup(html, "html.parser")
#     title = soup.title.string if soup.title else ""
#     paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
#     text = "\n".join(paragraphs)
#     return {"title": title, "text": text}

# def canonical_url(url: str) -> str:
#     parsed = urlparse(url)
#     return f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/")

# def ingest_url(url: str) -> dict:
#     html = fetch_html(url)
#     parsed = parse_html(html)
#     lang = detect(parsed["text"]) if parsed["text"] else "unknown"
#     return {"url": canonical_url(url), "title": parsed["title"], "text": parsed["text"], "language": lang}

# def emotion_intensity(text: str) -> float:
#     if not text.strip():
#         return 0.0
#     res = sentiment(text[:2000])
#     return float(res[0]["score"])

# def clickbait_score(text: str) -> float:
#     t = text.lower()
#     hits = sum(1 for w in CLICKBAIT_WORDS if w in t)
#     exclam = t.count("!")
#     caps = sum(1 for w in re.findall(r"\b[A-Z]{4,}\b", text))
#     return min(1.0, (hits*0.3 + exclam*0.1 + caps*0.1))

# def readability(text: str) -> float:
#     if not text.strip():
#         return 50.0
#     score = textstat.flesch_reading_ease(text)
#     return max(0, min(100, float(score)))

# def hedging_ratio(text: str) -> float:
#     hedges = {"might", "could", "possibly", "reportedly", "allegedly", "suggests", "appears"}
#     tokens = re.findall(r"\b\w+\b", text.lower())
#     count = sum(1 for t in tokens if t in hedges)
#     return count / max(1, len(tokens))

# def domain_age_days(url: str | None) -> int:
#     if not url: return -1
#     try:
#         d = urlparse(url).netloc
#         w = whois.whois(d)
#         created = w.creation_date
#         if isinstance(created, list): created = created[0]
#         if not created: return -1
#         return (datetime.utcnow() - created).days
#     except Exception:
#         return -1

# def byline_present(text: str) -> bool:
#     return bool(re.search(r"\bBy\s+[A-Z][a-z]+", text))

# def citation_count(text: str) -> int:
#     return len(re.findall(r"https?://", text))

# def extract_features(article: dict) -> dict:
#     text = article["text"]
#     return {
#         "linguistic_emotion_score": emotion_intensity(text),
#         "clickbait_score": clickbait_score(text),
#         "readability": readability(text),
#         "hedging_ratio": hedging_ratio(text),
#         "domain_age_days": domain_age_days(article.get("url")),
#         "byline_present": byline_present(text),
#         "citation_count": citation_count(text),
#         "https": bool(article.get("url") and article["url"].startswith("https")),
#         "language": article["language"]
#     }

# def simple_trust_score(features: dict) -> int:
#     score = 100
#     score -= features["clickbait_score"] * 30
#     score -= features["linguistic_emotion_score"] * 20
#     score -= features["hedging_ratio"] * 200
#     score += min(20, features["citation_count"] * 5)
#     if features["domain_age_days"] != -1 and features["domain_age_days"] < 180:
#         score -= 10
#     if not features["byline_present"]:
#         score -= 5
#     if not features["https"]:
#         score -= 5
#     score += (features["readability"] - 50) * 0.2
#     return max(0, min(100, int(score)))

# def confidence_band(features: dict) -> int:
#     missing = 1 if features["domain_age_days"] == -1 else 0
#     band = 6 + missing*3
#     return min(15, band)

# def explain(features: dict) -> list[dict]:
#     reasons = []
#     if features["clickbait_score"] > 0.5:
#         reasons.append({"label": "Clickbait cues", "impact": "+10 risk"})
#     if features["linguistic_emotion_score"] > 0.7:
#         reasons.append({"label": "Highly emotional language", "impact": "+12 risk"})
#     if features["hedging_ratio"] > 0.02:
#         reasons.append({"label": "Hedging/uncertain phrasing", "impact": "+8 risk"})
#     if features["domain_age_days"] != -1 and features["domain_age_days"] < 180:
#         reasons.append({"label": "Newly registered domain", "impact": "+10 risk"})
#     if features["citation_count"] < 2:
#         reasons.append({"label": "Few citations", "impact": "+6 risk"})
#     if not features["byline_present"]:
#         reasons.append({"label": "No byline", "impact": "+4 risk"})
#     if not features["https"]:
#         reasons.append({"label": "Non-HTTPS", "impact": "+4 risk"})
#     return reasons[:5]

# def verdict(trust_score: int, threshold: int = 60) -> str:
#     return "Likely Real" if trust_score >= threshold else "Likely Fake"









# shi chal rha tha 




# import re
# from urllib.parse import urlparse
# from datetime import datetime
# import whois
# import textstat
# from langdetect import detect
# from newspaper import Article
# from transformers import pipeline

# # Sentiment pipeline (Hugging Face)
# sentiment = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

# # Clickbait keywords
# CLICKBAIT_WORDS = {"shocking", "unbelievable", "secret", "exposed", "miracle", "you won’t believe"}

# # -------------------------------
# # Article ingestion using newspaper3k
# # -------------------------------
# def ingest_url(url: str) -> dict:
#     try:
#         article = Article(url)
#         article.download()
#         article.parse()
#         text = article.text
#         title = article.title
#         lang = detect(text) if text else "unknown"
#         return {
#             "url": url,
#             "title": title,
#             "text": text,
#             "language": lang
#         }
#     except Exception as e:
#         raise ValueError(f"Failed to fetch article: {e}")

# # -------------------------------
# # Feature extraction functions
# # -------------------------------
# def emotion_intensity(text: str) -> float:
#     if not text.strip():
#         return 0.0
#     res = sentiment(text[:2000])
#     return float(res[0]["score"])

# def clickbait_score(text: str) -> float:
#     t = text.lower()
#     hits = sum(1 for w in CLICKBAIT_WORDS if w in t)
#     exclam = t.count("!")
#     caps = sum(1 for w in re.findall(r"\b[A-Z]{4,}\b", text))
#     return min(1.0, (hits*0.3 + exclam*0.1 + caps*0.1))

# def readability(text: str) -> float:
#     if not text.strip():
#         return 50.0
#     score = textstat.flesch_reading_ease(text)
#     return max(0, min(100, float(score)))

# def hedging_ratio(text: str) -> float:
#     hedges = {"might", "could", "possibly", "reportedly", "allegedly", "suggests", "appears"}
#     tokens = re.findall(r"\b\w+\b", text.lower())
#     count = sum(1 for t in tokens if t in hedges)
#     return count / max(1, len(tokens))

# def domain_age_days(url: str | None) -> int:
#     if not url: return -1
#     try:
#         d = urlparse(url).netloc
#         w = whois.whois(d)
#         created = w.creation_date
#         if isinstance(created, list): created = created[0]
#         if not created: return -1
#         return (datetime.utcnow() - created).days
#     except Exception:
#         return -1

# def byline_present(text: str) -> bool:
#     return bool(re.search(r"\bBy\s+[A-Z][a-z]+", text))

# def citation_count(text: str) -> int:
#     return len(re.findall(r"https?://", text))

# # -------------------------------
# # Feature aggregation
# # -------------------------------
# def extract_features(article: dict) -> dict:
#     text = article["text"]
#     return {
#         "linguistic_emotion_score": emotion_intensity(text),
#         "clickbait_score": clickbait_score(text),
#         "readability": readability(text),
#         "hedging_ratio": hedging_ratio(text),
#         "domain_age_days": domain_age_days(article.get("url")),
#         "byline_present": byline_present(text),
#         "citation_count": citation_count(text),
#         "https": bool(article.get("url") and article["url"].startswith("https")),
#         "language": article["language"]
#     }

# # -------------------------------
# # Trust scoring
# # -------------------------------
# def simple_trust_score(features: dict) -> int:
#     score = 100
#     score -= features["clickbait_score"] * 30
#     score -= features["linguistic_emotion_score"] * 20
#     score -= features["hedging_ratio"] * 200
#     score += min(20, features["citation_count"] * 5)
#     if features["domain_age_days"] != -1 and features["domain_age_days"] < 180:
#         score -= 10
#     if not features["byline_present"]:
#         score -= 5
#     if not features["https"]:
#         score -= 5
#     score += (features["readability"] - 50) * 0.2
#     return max(0, min(100, int(score)))

# def confidence_band(features: dict) -> int:
#     missing = 1 if features["domain_age_days"] == -1 else 0
#     band = 6 + missing*3
#     return min(15, band)

# def explain(features: dict) -> list[dict]:
#     reasons = []
#     if features["clickbait_score"] > 0.5:
#         reasons.append({"label": "Clickbait cues", "impact": "+10 risk"})
#     if features["linguistic_emotion_score"] > 0.7:
#         reasons.append({"label": "Highly emotional language", "impact": "+12 risk"})
#     if features["hedging_ratio"] > 0.02:
#         reasons.append({"label": "Hedging/uncertain phrasing", "impact": "+8 risk"})
#     if features["domain_age_days"] != -1 and features["domain_age_days"] < 180:
#         reasons.append({"label": "Newly registered domain", "impact": "+10 risk"})
#     if features["citation_count"] < 2:
#         reasons.append({"label": "Few citations", "impact": "+6 risk"})
#     if not features["byline_present"]:
#         reasons.append({"label": "No byline", "impact": "+4 risk"})
#     if not features["https"]:
#         reasons.append({"label": "Non-HTTPS", "impact": "+4 risk"})
#     return reasons[:5]

# def verdict(trust_score: int, threshold: int = 60) -> str:
#     return "Likely Real" if trust_score >= threshold else "Likely Fake"



import re
import requests
from urllib.parse import urlparse
from datetime import datetime
import whois
import textstat
from langdetect import detect
from newspaper import Article, Config # Config ko import kiya
from transformers import pipeline

# Sentiment pipeline (Hugging Face)
sentiment = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

# Clickbait keywords
CLICKBAIT_WORDS = {"shocking", "unbelievable", "secret", "exposed", "miracle", "you won’t believe"}

# -------------------------------
# Article ingestion (With 403 Fix & Fallback)
# -------------------------------
def ingest_url(url: str) -> dict:
    # 1. Newspaper3k ki configuration set karein (User-Agent ke saath)
    user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    config = Config()
    config.browser_user_agent = user_agent
    config.request_timeout = 15

    try:
        # Pehla attempt: Standard download
        article = Article(url, config=config)
        article.download()
        
        # Agar download fail hua (403 error), to fallback use karein
        if article.download_exception_msg and "403" in article.download_exception_msg:
            raise Exception("403 Forbidden Detected")
            
        article.parse()
        
    except Exception:
        # Doosra attempt: Manual Requests fetch (Fallback)
        headers = {
            'User-Agent': user_agent,
            'Referer': 'https://www.google.com/'
        }
        try:
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            article = Article(url)
            article.set_html(response.text) # Manually HTML set kiya
            article.parse()
        except Exception as e:
            raise ValueError(f"Dono methods fail ho gaye: {e}")

    text = article.text
    title = article.title
    lang = detect(text) if text else "unknown"
    
    return {
        "url": url,
        "title": title,
        "text": text,
        "language": lang
    }

# -------------------------------
# Baki functions (Extract, Trust Score, Verdict)
# -------------------------------

def emotion_intensity(text: str) -> float:
    if not text.strip(): return 0.0
    res = sentiment(text[:2000])
    return float(res[0]["score"])

def clickbait_score(text: str) -> float:
    t = text.lower()
    hits = sum(1 for w in CLICKBAIT_WORDS if w in t)
    exclam = t.count("!")
    caps = sum(1 for w in re.findall(r"\b[A-Z]{4,}\b", text))
    return min(1.0, (hits*0.3 + exclam*0.1 + caps*0.1))

def readability(text: str) -> float:
    if not text.strip(): return 50.0
    score = textstat.flesch_reading_ease(text)
    return max(0, min(100, float(score)))

def hedging_ratio(text: str) -> float:
    hedges = {"might", "could", "possibly", "reportedly", "allegedly", "suggests", "appears"}
    tokens = re.findall(r"\b\w+\b", text.lower())
    count = sum(1 for t in tokens if t in hedges)
    return count / max(1, len(tokens))

def domain_age_days(url: str | None) -> int:
    if not url: return -1
    try:
        d = urlparse(url).netloc
        w = whois.whois(d)
        created = w.creation_date
        if isinstance(created, list): created = created[0]
        if not created: return -1
        return (datetime.utcnow() - created).days
    except Exception:
        return -1

def byline_present(text: str) -> bool:
    return bool(re.search(r"\bBy\s+[A-Z][a-z]+", text))

def citation_count(text: str) -> int:
    return len(re.findall(r"https?://", text))

def extract_features(article: dict) -> dict:
    text = article["text"]
    return {
        "linguistic_emotion_score": emotion_intensity(text),
        "clickbait_score": clickbait_score(text),
        "readability": readability(text),
        "hedging_ratio": hedging_ratio(text),
        "domain_age_days": domain_age_days(article.get("url")),
        "byline_present": byline_present(text),
        "citation_count": citation_count(text),
        "https": bool(article.get("url") and article["url"].startswith("https")),
        "language": article["language"]
    }

def simple_trust_score(features: dict) -> int:
    score = 100
    score -= features["clickbait_score"] * 30
    score -= features["linguistic_emotion_score"] * 20
    score -= features["hedging_ratio"] * 200
    score += min(20, features["citation_count"] * 5)
    if features["domain_age_days"] != -1 and features["domain_age_days"] < 180:
        score -= 10
    if not features["byline_present"]:
        score -= 5
    if not features["https"]:
        score -= 5
    score += (features["readability"] - 50) * 0.2
    return max(0, min(100, int(score)))

def confidence_band(features: dict) -> int:
    missing = 1 if features["domain_age_days"] == -1 else 0
    band = 6 + missing*3
    return min(15, band)

def explain(features: dict) -> list[dict]:
    reasons = []
    if features["clickbait_score"] > 0.5:
        reasons.append({"label": "Clickbait cues", "impact": "+10 risk"})
    if features["linguistic_emotion_score"] > 0.7:
        reasons.append({"label": "Highly emotional language", "impact": "+12 risk"})
    if features["hedging_ratio"] > 0.02:
        reasons.append({"label": "Hedging/uncertain phrasing", "impact": "+8 risk"})
    if features["domain_age_days"] != -1 and features["domain_age_days"] < 180:
        reasons.append({"label": "Newly registered domain", "impact": "+10 risk"})
    if features["citation_count"] < 2:
        reasons.append({"label": "Few citations", "impact": "+6 risk"})
    if not features["byline_present"]:
        reasons.append({"label": "No byline", "impact": "+4 risk"})
    if not features["https"]:
        reasons.append({"label": "Non-HTTPS", "impact": "+4 risk"})
    return reasons[:5]

def verdict(trust_score: int, threshold: int = 60) -> str:
    return "Likely Real" if trust_score >= threshold else "Likely Fake"

import requests
import re
from newspaper import Article, Config
from langdetect import detect

def ingest_url(url_input: str) -> dict:
    # 1. URL Cleanup: Agar input mein poora error message aa gaya hai, to sirf URL nikalein
    # Yeh regex kisi bhi string se 'https://...' wala part alag kar lega
    found_urls = re.findall(r'(https?://[^\s]+)', url_input)
    if not found_urls:
        raise ValueError(f"Valid URL nahi mila. Input tha: {url_input}")
    
    clean_url = found_urls[0].strip().rstrip('er') # Faltu 'er' ya spaces hatane ke liye

    # 2. Setup Config (Browser-like headers)
    user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    config = Config()
    config.browser_user_agent = user_agent
    config.request_timeout = 15

    try:
        # Pehla Attempt: Newspaper3k
        article = Article(clean_url, config=config)
        article.download()
        
        # Check if download actually worked
        if article.download_exception_msg and "403" in article.download_exception_msg:
            raise Exception("403 Forbidden")
            
        article.parse()
        
    except Exception:
        # Fallback Attempt: Requests (Detailed Headers)
        headers = {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Referer': 'https://www.google.com/'
        }
        try:
            # Yahan hum clean_url use kar rahe hain
            response = requests.get(clean_url, headers=headers, timeout=15, allow_redirects=True)
            response.raise_for_status()
            
            article = Article(clean_url)
            article.set_html(response.text)
            article.parse()
        except Exception as e:
            raise ValueError(f"Dono methods fail: {str(e)}")

    if not article.text:
        raise ValueError("Article fetch ho gaya par content (text) khali hai.")

    return {
        "url": clean_url,
        "title": article.title,
        "text": article.text,
        "language": detect(article.text) if article.text else "unknown"
    }