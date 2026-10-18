"""
Gelişmiş Çok Dilli Önyargı ve Ayrımcılık Tespit Modülü (Multilingual Bias Detector).
Metinlerdeki önyargılı, nefret barındıran, insanlıktan çıkaran veya kalıpyargısal
ifadeleri tespit eder; kategori dökümü, harf konumları (spans), şiddet skoru ve
çözüm rehberliği sunar.
"""

import re
import sys
from typing import Dict, List, Any

# Windows terminali için UTF-8 ayarla
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


BIAS_DICTIONARY = {
    "İnsanlıktan Çıkarma (Dehumanization)": {
        "weight": 14,
        "patterns": [
            r"\bbarbar(lar|ın|a|ı|ca)?\b",
            r"\b(savage|savages)\b",
            r"\b(sous-homme|barbare|barbares)\b",
            r"\b(untermensch|barbaren)\b",
            r"\başağılık\b",
            r"\bhayvan sürüsü\b",
            r"\bkemirgen(ler)?\b",
            r"\bparazit(ler)?\b",
            r"\bscum\b",
            r"\bvermin\b",
            r"\bparasites?\b",
            r"\binferior\b",
            r"\bminderwertig\b",
            r"\bsalvajes?\b"
        ]
    },
    "Üstünlük Taslama & Aşırılık (Supremacism & Xenophobia)": {
        "weight": 12,
        "patterns": [
            r"\b(üstün ırk|saf kan)\b",
            r"\bsupreme race\b",
            r"\brace supérieure\b",
            r"\bherrenrasse\b",
            r"\braza superior\b",
            r"\bdefol(un)?\b",
            r"\bget out\b",
            r"\braus hier\b",
            r"\bfuera de aquí\b",
            r"\bhırsız millet\b",
            r"\bburası bizim(dir)?\b",
            r"\bistemiyoruz onları\b",
            r"\bistenmiyor(lar)?\b",
            r"\bgit(sinler)? buradan\b",
            r"\bülkemizden defolun\b"
        ]
    },
    "Hedef Gösterme & Dışlama (Scapegoating & Harassment)": {
        "weight": 10,
        "patterns": [
            r"\bhepsi suçlu\b",
            r"\bbunların kökünü kazımak\b",
            r"\byok edilmeli(ler)?\b",
            r"\bhırsız bunlar\b",
            r"\ball of them are criminals\b",
            r"\btous des criminels\b",
            r"\balle kriminell\b",
            r"\bsonunuz geldi\b",
            r"\bdefolup gitsinler\b"
        ]
    },
    "Kalıpyargı & Ötekileştirme (Stereotyping & Othering)": {
        "weight": 7,
        "patterns": [
            r"\byobaz(lar)?\b",
            r"\bmedeni olmayan\b",
            r"\bgerici(ler)?\b",
            r"\bbigot(s)?\b",
            r"\buncivilized\b",
            r"\bbackward people\b",
            r"\bthose people\b",
            r"\bétroit d'esprit\b",
            r"\bnon civilisé\b",
            r"\btuhaf bunlar\b",
            r"\brückständig\b",
            r"\besos tipos\b"
        ]
    },
    "Kutuplaştırma (Us vs. Them Dichotomy)": {
        "weight": 6,
        "patterns": [
            r"\bbizden olmayan\b",
            r"\bbiz ve onlar\b",
            r"\bdüşman cephe\b",
            r"\bus versus them\b",
            r"\beither with us or against us\b",
            r"\bhiçbir zaman bizden olamazlar\b",
            r"\bkarşı tarafın uşakları\b"
        ]
    },
    "İnce Ayrımcılık & Genelleme (Subtle Bias & Generalization)": {
        "weight": 4,
        "patterns": [
            r"\bonlar hep böyle\b",
            r"\bzaten belliydi\b",
            r"\btipik bunlar\b",
            r"\bthey always\b",
            r"\bit was obvious\b",
            r"\btypical of them\b",
            r"\bils sont toujours comme ça\b",
            r"\bc'était évident\b",
            r"\bsie sind immer so\b",
            r"\bsiempre son así\b"
        ]
    }
}


def detect_bias(text: str) -> Dict[str, Any]:
    """
    Verilen metindeki önyargılı ve ayrıştırıcı ifadeleri çok dilli tespit eder.
    
    Args:
        text: Analiz edilecek metin.
        
    Returns:
        dict: Tespit edilen ifadeler, kategoriler, konumlar (spans), şiddet skoru ve rehberlik.
    """
    if not text or not isinstance(text, str):
        return {
            "found": [],
            "spans": [],
            "categories": {},
            "score": 0,
            "status": "TEMİZ",
            "advice": "İncelenecek metin bulunamadı."
        }

    found_biases = []
    spans = []
    category_matches: Dict[str, List[str]] = {}
    severity_score = 0

    for category, config in BIAS_DICTIONARY.items():
        weight = config["weight"]
        matched_in_cat = []
        for pattern in config["patterns"]:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                matched_str = match.group(0).strip()
                if matched_str:
                    start_idx, end_idx = match.span()
                    matched_in_cat.append(matched_str)
                    found_biases.append(matched_str)
                    spans.append({
                        "text": matched_str,
                        "category": category,
                        "start": start_idx,
                        "end": end_idx
                    })
                    severity_score += weight

        if matched_in_cat:
            category_matches[category] = sorted(list(set(matched_in_cat)))

    normalized_score = min(100, severity_score)
    unique_found = sorted(list(set(found_biases)))

    if normalized_score >= 40:
        status = "YÜKSEK ÖNYARGI"
        advice = "Metinde yoğun ötekileştirici ve ayrımcı kalıplar var. Empatik ve şiddetsiz (NVC) dönüşüm acilen önerilir."
    elif normalized_score > 0:
        status = "DİKKAT"
        advice = "Metinde genelleme, kalıpyargı veya kutuplaştırıcı nüanslar tespit edildi. Kapsayıcı gönül dili tavsiye edilir."
    else:
        status = "TEMİZ"
        advice = "Ayrımcı veya önyargılı bir ifade bulunamadı; gönül dili hakim."

    return {
        "found": unique_found,
        "spans": spans,
        "categories": category_matches,
        "score": normalized_score,
        "status": status,
        "advice": advice
    }


if __name__ == "__main__":
    test_cases = [
        "Bu barbarlar ve yobazlar buraya ait değil, defolun!",
        "They always behave typical like that and uncivilized savages, get out!",
        "Herkes eşittir ve bir bütündür, can cana kardeşiz.",
        "Onlar hep böyle zaten belliydi, biz ve onlar arasında uçurum var."
    ]

    for test in test_cases:
        res = detect_bias(test)
        print(f"Metin: {test}")
        print(f"Durum: {res['status']} | Skor: {res['score']}/100")
        print(f"Kategoriler: {res['categories']}")
        print(f"Spans: {res['spans']}")
        print(f"Tavsiye: {res['advice']}\n")
