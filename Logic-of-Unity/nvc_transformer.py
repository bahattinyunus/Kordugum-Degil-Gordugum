"""
Şiddetsiz İletişim ve Onarıcı Diyalog Modülü (Nonviolent Communication - NVC Transformer).
Marshall Rosenberg'in Şiddetsiz İletişim (NVC) felsefesini temel alarak suçlayıcı,
öfkeli ve yargılayıcı dili 4 aşamalı onarıcı diyalog formatına dönüştürür:
1. Gözlem (Observation - Yargısız somut durum tespiti)
2. Duygu (Feeling - İçsel hissi dürüstçe adlandırma)
3. İhtiyaç (Need - Evrensel insani ihtiyaç)
4. Rica (Request - Somut, olumlu ve uygulanabilir işbirliği daveti)
"""

import re
from typing import Dict, List, Any, Optional

# Suçlama, mutlaklaştırma ve saldırı kalıpları
BLAME_PATTERNS = [
    (r"\b(sen hep|siz hep|sen her zaman|siz her zaman)\b", "genelleme_suclama"),
    (r"\b(asla dinlemiyorsun|hiç dinlemiyorsun|beni duymuyorsun)\b", "duyulmama"),
    (r"\b(her şeyi mahvettin(iz)?|mahvettiniz)\b", "felaketlestirme"),
    (r"\b(bencil(sin(iz)?)?|düşüncesiz(sin(iz)?)?)\b", "etiketleme"),
    (r"\b(bıktım senden|bıktık sizden|katlanamıyorum)\b", "tukenmislik"),
    (r"\b(suç senin|senin yüzünden|sizin yüzünüzden)\b", "gunah_kecisi"),
    (r"\b(hiçbir şey yapmıyorsun(uz)?|tembel(sin(iz)?)?)\b", "yetersizlik_ithami"),
    (r"\b(you always|you never|you ruined|it's your fault|selfish)\b", "english_blame"),
    (r"\b(tu es toujours|c'est ta faute|égoïste)\b", "french_blame")
]

# Temel İnsani İhtiyaçlar Sözlüğü (Universal Needs)
FEELING_NEED_MAP = {
    "genelleme_suclama": {
        "feeling": "anlaşılmamış, tedirgin ve mesafeli",
        "need": "özen, netlik ve karşılıklı dürüstlük",
        "request": "Bu konuyu genellemeler yapmadan, somut örnekler üzerinden sakince konuşabilir miyiz?",
        "en_feeling": "misunderstood and guarded",
        "en_need": "clarity, mutual respect and open-hearted dialogue",
        "en_request": "Could we discuss specific situations rather than generalizations?"
    },
    "duyulmama": {
        "feeling": "yalnız, görünmez ve yorgun",
        "need": "duyulmak, fikirlerimin önemsenmesi ve bağlantı kurmak",
        "request": "Ben cümlemi bitirene kadar beni kesmeden dinlemeye, ardından da senin bakış açını dinlememe izin verir misin?",
        "en_feeling": "unheard and disconnected",
        "en_need": "empathy, attentive listening and presence",
        "en_request": "Would you be willing to share 5 uninterrupted minutes to hear my thoughts?"
    },
    "felaketlestirme": {
        "feeling": "büyük bir hayal kırıklığı ve endişe içinde",
        "need": "güven, istikrar ve çözüm ortaklığı",
        "request": "Bozulan noktaları düzeltmek için birlikte adım adım bir çözüm planı yapabilir miyiz?",
        "en_feeling": "overwhelmed and anxious",
        "en_need": "safety, partnership and constructive repair",
        "en_request": "Can we take a step back and co-create an action plan together?"
    },
    "etiketleme": {
        "feeling": "kırılmış ve haksızlığa uğramış",
        "need": "saygı, insan onuru ve şefkatli bir yaklaşım",
        "request": "Birbirimize etiket yapıştırmadan, sadece ihtiyaçlarımızı ve duygularımızı paylaşmaya ne dersin?",
        "en_feeling": "hurt and defensive",
        "en_need": "dignity, non-judgmental acceptance and respect",
        "en_request": "Could we focus on what we each need without putting labels on each other?"
    },
    "tukenmislik": {
        "feeling": "tükenmiş, çaresiz ve desteğe muhtaç",
        "need": "dinlenme, nefes alanı ve dayanışma",
        "request": "Biraz soluklanıp sakinleşmek için kısa bir mola verebilir miyiz?",
        "en_feeling": "exhausted and fragile",
        "en_need": "rest, space and mutual gentleness",
        "en_request": "Could we pause for a while and revisit this when our minds are rested?"
    },
    "gunah_kecisi": {
        "feeling": "baskı altında ve hırpalanmış",
        "need": "adalet, ortak sorumluluk ve tarafsızlık",
        "request": "Suçlu aramak yerine, her birimizin bu duruma katkısını ve çözüm için ne yapabileceğimizi konuşabilir miyiz?",
        "en_feeling": "pressured and alienated",
        "en_need": "fairness, shared responsibility and restorative justice",
        "en_request": "Shall we shift our focus from finding fault to finding solutions together?"
    },
    "yetersizlik_ithami": {
        "feeling": "takdir edilmemiş ve değersizleştirilmiş",
        "need": "emeğimin görülmesi, güven ve işbirliği",
        "request": "Sorumlulukları daha dengeli ve net bir şekilde yeniden paylaşabilir miyiz?",
        "en_feeling": "unappreciated and discouraged",
        "en_need": "recognition, collaboration and clarity",
        "en_request": "Could we review task distribution to make it balanced and fair for both of us?"
    },
    "english_blame": {
        "feeling": "hurt and unheard",
        "need": "mutual understanding, fairness and calm communication",
        "request": "Could we pause the accusations and focus on what we both need to move forward?",
        "en_feeling": "hurt and unheard",
        "en_need": "mutual understanding, fairness and calm communication",
        "en_request": "Could we pause the accusations and focus on what we both need to move forward?"
    },
    "french_blame": {
        "feeling": "blessé et incompris",
        "need": "respect mutuel, équité et dialogue apaisé",
        "request": "Pouvons-nous parler calmement sans nous accuser mutuellement ?",
        "en_feeling": "hurt and misunderstood",
        "en_need": "mutual respect, equity and peaceful dialogue",
        "en_request": "Can we talk calmly without blaming each other?"
    }
}

DEFAULT_NVC = {
    "feeling": "kaygılı ve anlaşılmaya ihtiyaç duyan",
    "need": "huzur, karşılıklı empati ve saygı",
    "request": "Bu durumu birbirimizin kalbini kırmadan, sakince konuşmaya davet ediyorum.",
    "en_feeling": "anxious and seeking understanding",
    "en_need": "peace, mutual empathy and shared dignity",
    "en_request": "I invite us to explore this together with patience and open hearts."
}


def transform_to_nvc(text: str) -> Dict[str, Any]:
    """
    Suçlayıcı ve gergin bir metni Marshall Rosenberg'in 4 adımlı
    Şiddetsiz İletişim (NVC) yapısına dönüştürür.
    
    Args:
        text: İncelenecek ve dönüştürülecek metin.
        
    Returns:
        dict: Gözlem, Duygu, İhtiyaç, Rica bileşenleri ve birleşik diyalog köprüsü.
    """
    if not text or not isinstance(text, str):
        return {
            "is_conflict_heavy": False,
            "detected_triggers": [],
            "observation": "Durum sakin ve yapıcı.",
            "feeling": "huzurlu",
            "need": "dengeli diyalog",
            "request": "Aynı nezaketle devam edelim.",
            "restorative_dialogue": "Gönül dili zaten devrede.",
            "restorative_score": 100
        }

    detected_triggers = []
    matched_categories = []

    for pattern, cat in BLAME_PATTERNS:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            detected_triggers.extend([m[0] if isinstance(m, tuple) else m for m in matches])
            matched_categories.append(cat)

    is_conflict = len(detected_triggers) > 0
    primary_cat = matched_categories[0] if matched_categories else None
    config = FEELING_NEED_MAP.get(primary_cat, DEFAULT_NVC)

    # 1. Gözlem (Observation): Somut eyleme odaklanma
    clean_snippet = re.sub(r'[!?.,;]+', '', text).strip()
    if len(clean_snippet) > 40:
        clean_snippet = clean_snippet[:40] + "..."
    observation_tr = f"'{clean_snippet}' konusunu ele aldığımızda..."
    
    # 2. Duygu (Feeling)
    feeling_tr = config["feeling"]

    # 3. İhtiyaç (Need)
    need_tr = config["need"]

    # 4. Rica / Çözüm Adımı (Request)
    request_tr = config["request"]

    # Birleşik Onarıcı Diyalog Cümlesi (Restorative Dialogue Bridge)
    restorative_sentence = (
        f"{observation_tr} İçimde kendimi {feeling_tr} hissediyorum; "
        f"çünkü aramıza {need_tr} katmaya derin bir ihtiyaç duyuyorum. "
        f"{request_tr}"
    )

    english_sentence = (
        f"When we reflect on '{clean_snippet}', I feel {config.get('en_feeling', 'unsettled')} "
        f"because I deeply value {config.get('en_need', 'respect and connection')}. "
        f"{config.get('en_request', 'Would you be willing to talk with an open mind?')}"
    )

    restorative_score = max(20, 100 - (len(detected_triggers) * 25))

    return {
        "is_conflict_heavy": is_conflict,
        "conflict_triggers": list(set(detected_triggers)),
        "primary_category": primary_cat or "genel_paylasim",
        "steps": {
            "1_observation": observation_tr,
            "2_feeling": feeling_tr,
            "3_need": need_tr,
            "4_request": request_tr
        },
        "restorative_dialogue": restorative_sentence,
        "restorative_dialogue_en": english_sentence,
        "restorative_score": restorative_score,
        "principles": [
            "Yargılama yerine gözlem yap.",
            "Suçlama yerine kendi duygunu ve ihtiyacını ifade et.",
            "Talep etmek yerine rica et ve karşındakinin rızasını gözet."
        ]
    }


if __name__ == "__main__":
    sample = "Sen her zaman böylesin, hiçbir şeyi dinlemiyorsun ve her şeyi mahvettin!"
    res = transform_to_nvc(sample)
    print("Orijinal Metin:", sample)
    print("Çatışma Tetikleyicileri:", res["conflict_triggers"])
    print("\n--- 4 Aşamalı Şiddetsiz İletişim (NVC) ---")
    print("1. Gözlem:", res["steps"]["1_observation"])
    print("2. Duygu  :", res["steps"]["2_feeling"])
    print("3. İhtiyaç:", res["steps"]["3_need"])
    print("4. Rica   :", res["steps"]["4_request"])
    print("\nOnarıcı Köprü:\n", res["restorative_dialogue"])
