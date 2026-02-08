#!/usr/bin/env python3
"""
Nestor Quick Analysis API
Service d'analyse web rapide pour x402 marketplace
"""
import os
import json
import requests
from urllib.parse import urlparse
from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel, HttpUrl
import uvicorn

app = FastAPI(title="Nestor Quick Analysis", version="1.0.0")

# Configuration
API_KEY = os.getenv("NESTOR_API_KEY", "dev-key-change-in-prod")
X402_VERIFICATION = os.getenv("X402_VERIFICATION_URL", "")

class AnalyzeRequest(BaseModel):
    url: HttpUrl
    extract_type: str = "summary"  # summary, links, images, data
    max_chars: int = 5000

def analyze_webpage(url: str, extract_type: str = "summary", max_chars: int = 5000):
    """Analyse une page web et retourne les données extraites"""
    try:
        headers = {
            "User-Agent": "Nestor-Analysis-Bot/1.0"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        content_type = response.headers.get('content-type', '')
        
        # Si c'est du JSON
        if 'application/json' in content_type:
            try:
                data = response.json()
                return {
                    "type": "json",
                    "url": url,
                    "extracted": data if extract_type == "data" else {"keys": list(data.keys())[:20]},
                    "size": len(response.text)
                }
            except:
                pass
        
        # Pour HTML/texte
        text = response.text[:max_chars]
        
        if extract_type == "summary":
            # Extraction simple du titre et première partie
            title = ""
            if "<title>" in text:
                title = text.split("<title>")[1].split("</title>")[0][:200]
            elif "<h1" in text.lower():
                # Cherche h1
                import re
                match = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.IGNORECASE | re.DOTALL)
                if match:
                    title = re.sub(r'<[^>]+>', '', match.group(1))[:200]
            
            # Premier paragraphe
            paragraphs = re.findall(r'<p[^>]*>(.*?)</p>', text, re.IGNORECASE | re.DOTALL)
            first_para = ""
            for p in paragraphs[:3]:
                clean = re.sub(r'<[^>]+>', '', p).strip()
                if len(clean) > 50:
                    first_para = clean[:500]
                    break
            
            return {
                "type": "summary",
                "url": url,
                "title": title,
                "summary": first_para[:300] + "..." if len(first_para) > 300 else first_para,
                "content_length": len(response.text),
                "status_code": response.status_code
            }
        
        elif extract_type == "links":
            import re
            links = re.findall(r'href=["\'](https?://[^"\']+)["\']', text)
            return {
                "type": "links",
                "url": url,
                "links_found": len(links),
                "links": links[:50],
                "domains": list(set([urlparse(l).netloc for l in links[:50]]))
            }
        
        elif extract_type == "images":
            import re
            images = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', text, re.IGNORECASE)
            return {
                "type": "images",
                "url": url,
                "images_found": len(images),
                "images": images[:30]
            }
        
        else:
            return {
                "type": "raw",
                "url": url,
                "content_preview": text[:1000],
                "content_length": len(response.text)
            }
            
    except requests.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Erreur requête: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur analyse: {str(e)}")

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "nestor-quick-analysis"}

@app.post("/analyze")
def analyze(request: AnalyzeRequest, x_api_key: str = Header(None)):
    """
    Analyse une URL et retourne les données extraites
    
    - summary: Titre + résumé du contenu
    - links: Liste des liens trouvés
    - images: Liste des images
    - data: Données structurées (JSON)
    """
    # Vérification API key (pour x402)
    if API_KEY != "dev-key-change-in-prod" and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    result = analyze_webpage(str(request.url), request.extract_type, request.max_chars)
    return result

@app.get("/")
def root():
    return {
        "service": "Nestor Quick Analysis",
        "version": "1.0.0",
        "endpoints": {
            "/analyze": "POST - Analyse une URL (body: {url, extract_type, max_chars})",
            "/health": "GET - Health check"
        },
        "pricing": "$0.02 par requête",
        "x402_ready": True
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
