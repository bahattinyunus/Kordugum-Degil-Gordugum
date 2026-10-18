"""
Gönül ve Hikmet Tavsiye Motoru (Wisdom Recommender).
Kullanıcının metninde veya hissettiği temada geçen duyguya göre
kadim bilgelerden, evrensel manifestolardan ve barış şiirlerinden
iyileştirici söz ve şiirler önerir.

Wisdom-Archive klasöründeki 16 bilgeyi ve evrensel miras metinlerini dinamik
olarak yükler, etiket ve duygu bazlı akıllı eşleştirme yapar.
"""

import os
import re
import sys
import json
import random
from datetime import date
from typing import Dict, List, Any, Optional

# Windows terminali için UTF-8 ayarla
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Kapsamlı Bilgelik ve Manifestolar Külliyatı (16 Bilge ve Evrensel Ses)
CURATED_WISDOM = [
    {
        "source": "Yunus Emre",
        "origin": "🇹🇷 Anadolu",
        "era": "13. Yüzyıl Anadolu (1238 - 1320)",
        "concept": "Evrensel Aşk & Gönül Yapmak",
        "tags": ["sevgi", "birlik", "önyargı", "hoşgörü", "kin", "gönül", "barış"],
        "quote": "Düşmanımız kindir bizim, kamu alem birdir bize. Yaratılanı severiz, Yaradan'dan ötürü.",
        "context": "Ayrılık ve düşmanlık duygusuna karşı birliğin ebedi ilacı.",
        "all_quotes": [
            "Ben gelmedim dava için, benim işim sevi için. Dostun evi gönüllerdir, gönüller yapmaya geldim.",
            "Gelin tanış olalım, işi kolay kılalım. Sevelim sevilelim, dünya kimseye kalmaz.",
            "Yetmiş iki millete bir göz ile bakmayan, halka müderris olsa hakka asidir."
        ]
    },
    {
        "source": "Mevlana Celaleddin-i Rumi",
        "origin": "🇮🇷/🇹🇷 Konya",
        "era": "13. Yüzyıl Konya (1207 - 1273)",
        "concept": "Kuşatıcı Şefkat & Sonsuz Kapı",
        "tags": ["kucaklaşma", "af", "hata", "ayrılık", "umut", "sevgi", "dost"],
        "quote": "Gel, gel, ne olursan ol yine gel! İster kâfir, ister mecusi, ister puta tapan ol yine gel. Bizim dergâhımız ümitsizlik dergâhı değildir.",
        "context": "Hiç kimseyi dışarıda bırakmayan sonsuz şefkat kapısı.",
        "all_quotes": [
            "Sevgiyle acılar tatlılaşır, sevgiyle bakırlar altın olur.",
            "Aynı dili konuşanlar değil, aynı duyguyu paylaşanlar anlaşabilir.",
            "Bir mum diğer mumu tutuşturmakla ışığından bir şey kaybetmez."
        ]
    },
    {
        "source": "Hacı Bektaş-i Veli",
        "origin": "🇹🇷 Anadolu & Horasan",
        "era": "13. Yüzyıl Anadolu (1209 - 1271)",
        "concept": "72 Milleti Bir Görme Felsefesi",
        "tags": ["eşitlik", "millet", "ırkçılık", "insan", "incitmeme", "birlik"],
        "quote": "Yetmiş iki milleti bir gör. Bir olalım, iri olalım, diri olalım. İncinsen de incitme.",
        "context": "Farklılıkların tek bir canda buluşma çağrısı.",
        "all_quotes": [
            "Hararet nardadır, sacda değildir. Keramet baştadır, tacda değildir. Her ne arar isen kendinde ara.",
            "Dili, dini, rengi ne olursa olsun; iyiler iyidir.",
            "Düşmanınızın dahi insan olduğunu unutmayınız."
        ]
    },
    {
        "source": "Martin Luther King Jr.",
        "origin": "🇺🇸 ABD",
        "era": "1963 ABD (1929 - 1968)",
        "concept": "Şiddetsizlik & Kardeşlik Rüyası",
        "tags": ["nefret", "karanlık", "adalet", "ışık", "ırkçılık", "şiddetsizlik"],
        "quote": "Karanlık karanlığı kovamaz; bunu sadece ışık yapabilir. Nefret nefreti kovamaz; bunu sadece sevgi yapabilir.",
        "context": "Nefret döngüsünü şiddetsiz sevgiyle kırma ilkesi.",
        "all_quotes": [
            "Bir hayalim var: Dört küçük çocuğumun bir gün derilerinin rengine göre değil, karakterlerinin içeriğine göre değerlendirileceği bir ülkede yaşamaları.",
            "Herhangi bir yerdeki adaletsizlik, her yerdeki adalet için bir tehdittir.",
            "Kuşlar gibi uçmayı, balıklar gibi yüzmeyi öğrendik; ama bu arada çok basit bir sanatı unuttuk: Kardeşçe yaşamayı."
        ]
    },
    {
        "source": "Nelson Mandela",
        "origin": "🇿🇦 Güney Afrika",
        "era": "1994 Güney Afrika (1918 - 2013)",
        "concept": "Uzlaşma, Affetme & Ubuntu",
        "tags": ["öğrenme", "çocuk", "özgürlük", "ırk", "affetme", "onur"],
        "quote": "Hiç kimse derisinin rengi, geçmişi ya da dini yüzünden bir diğerinden nefret ederek doğmaz. İnsanlar nefret etmeyi öğrenirler; ve eğer nefret etmeyi öğrenebiliyorlarsa, onlara sevmeyi de öğretebiliriz; çünkü sevgi insan kalbine nefretten çok daha doğal gelir.",
        "context": "Sevginin insanın fıtratındaki en doğal güç olduğu gerçeği.",
        "all_quotes": [
            "Özgür olmak sadece birinin zincirlerini kırması demek değildir; başkalarının özgürlüğüne saygı duyacak ve bunu geliştirecek şekilde yaşamaktır.",
            "Görkemli olmak hiç düşmemek değil, her düştüğünde ayağa kalkabilmektir.",
            "Cesaretin korkusuz olmak değil, korkuyu alt etmek olduğunu öğrendim."
        ]
    },
    {
        "source": "Malcolm X",
        "origin": "🇺🇸 ABD",
        "era": "20. Yüzyıl (1925 - 1965)",
        "concept": "Dönüşüm & İnsanlık Ailesi",
        "tags": ["dönüşüm", "hac", "kardeşlik", "ırkçılık", "hakikat", "adalet"],
        "quote": "Hac yolculuğunda her renkten, her milletten insanın bir arada, aynı amaca yönelik, kardeşçe hareket ettiğini gördüm. Bu, benim tüm ırkçı fikirlerimi yıktı ve insanları birleştiren hakiki bağları gösterdi.",
        "context": "Önyargılardan arınarak evrensel insan kardeşliğine ulaşma uyanışı.",
        "all_quotes": [
            "İnsanlar birbirlerini tanımadıkları için nefret ederler, birbirlerini anlamadıkları için korkarlar.",
            "Ben adaletin, insan haklarının ve herkes için eşitliğin tarafındayım."
        ]
    },
    {
        "source": "Mahatma Gandhi",
        "origin": "🇮🇳 Hindistan",
        "era": "20. Yüzyıl (1869 - 1948)",
        "concept": "Satyagraha & Ahimsa (Zararsızlık)",
        "tags": ["şiddetsizlik", "barış", "öfke", "değişim", "ruh", "direniş"],
        "quote": "Göze göz ilkesi bütün dünyayı kör eder. Dünyada görmek istediğin değişimin bizzat kendisi ol.",
        "context": "Zulme karşı intikamla değil, sevgi ve hakikatle mukabele etme gücü.",
        "all_quotes": [
            "Zayıflar asla affedemez. Affetmek güçlülere has bir erdemdir.",
            "Öfke ve hoşgörüsüzlük, doğru anlayışın en büyük iki düşmanıdır."
        ]
    },
    {
        "source": "Rosa Parks",
        "origin": "🇺🇸 ABD",
        "era": "1955 ABD (1913 - 2005)",
        "concept": "Sessiz Cesaret & İnsan Onuru",
        "tags": ["onur", "eşitlik", "cesaret", "direniş", "hak"],
        "quote": "Yorgun olduğum tek şey, boyun eğmekten yorulmuş olmamdı. İnsanlar benim fiziksel olarak yorgun olduğumu sandılar; asıl yorgunluğum haksızlığaydı.",
        "context": "Ayrımcılığa karşı ayağa kalkmanın değil, onurla oturmanın devrimci duruşu.",
        "all_quotes": [
            "Korkulardan kurtulduğunuz an, ne yapılması gerektiğini çok iyi bilirsiniz.",
            "Her insan doğuştan haysiyetli ve eşit muamele görme hakkına sahiptir."
        ]
    },
    {
        "source": "Aşık Veysel",
        "origin": "🇹🇷 Anadolu",
        "era": "20. Yüzyıl Sivas (1894 - 1973)",
        "concept": "Kara Toprak & Eşitlik",
        "tags": ["toprak", "eşitlik", "kibir", "ayrımcılık", "birlik", "kardeşlik"],
        "quote": "Beni hor görme gardaşım, sen altınsın ben tunç muyum? Aynı vardan var olmuşuz, sen gümüşsün ben saç mıyım?",
        "context": "İnsanın topraktan gelen kökünde kibir ve üstünlüğün manasızlığı.",
        "all_quotes": [
            "Kürt'ü Türk'ü ne Çerkez'i, hep Adem'in oğlu kızı. Beraberce şehit gazi, yanlış yola gitmeyelim.",
            "Koyun kurt ile gezerdi, fikir başka başk'olmasa."
        ]
    },
    {
        "source": "Desmond Tutu",
        "origin": "🇿🇦 Güney Afrika",
        "era": "Güney Afrika (1931 - 2021)",
        "concept": "Ubuntu & Hakikat Komisyonu",
        "tags": ["ubuntu", "bağlılık", "insanlık", "ortaklık", "adalet", "merhamet"],
        "quote": "Ubuntu: 'Ben, biz olduğumuz için benim.' Benim insanlığım senin insanlığına sıkı sıkıya bağlıdır. Bir başkasının insanlığını eksilttiğinizde, kendinizi de eksiltirsiniz.",
        "context": "İnsanın ancak bir başkasıyla bütünleştiğinde insan olabileceği felsefesi.",
        "all_quotes": [
            "Eğer bir adaletsizlik karşısında tarafsızsanız, zalimin tarafını seçmişsiniz demektir.",
            "İyilik tohumu küçüktür; ama bütün dünyayı saracak bir ormana dönüşebilir."
        ]
    },
    {
        "source": "José Martí",
        "origin": "🇨🇺 Küba & Latin Amerika",
        "era": "19. Yüzyıl (1853 - 1895)",
        "concept": "La Raza Humana (Tek İnsan Irkı)",
        "tags": ["insanlık", "vatan", "ırkçılık", "özgürlük", "kardeşlik"],
        "quote": "İnsan ırkı tektir; derilerin rengi farklı olabilir ama kalpler aynı kırmızı kanla çarpar. Vatan ise bütün insanlıktır.",
        "context": "Etnik sınırların ve ırk teorilerinin üzerindeki insanlık mefkuresi.",
        "all_quotes": [
            "Ben her yerin adamıyım ve her yer benim yurdumdur.",
            "Dostum için beyaz bir gül dikerim; beni yaralayan düşmanım için de kin değil, yine beyaz bir gül dikerim."
        ]
    },
    {
        "source": "Simone Weil",
        "origin": "🇫🇷 Fransa",
        "era": "20. Yüzyıl (1909 - 1943)",
        "concept": "Kök Salmak & Katıksız Dikkat",
        "tags": ["dikkat", "şefkat", "acı", "onur", "adalet"],
        "quote": "Dikkat, cömertliğin en nadir ve en saf biçimidir. Bir başkasının acısına 'Ne çekiyorsun?' diye gerçekten bakabilmek, ruhun en yüce erdemidir.",
        "context": "Empatinin entelektüel değil, kalbi ve varoluşsal bir dikkat olduğu bilinci.",
        "all_quotes": [
            "Güçsüz olanın hakkını korumayan hiçbir güç adil kalamaz.",
            "Kök salmak, belki de insan ruhunun en önemli ve en az tanınan ihtiyacıdır."
        ]
    },
    {
        "source": "Rabindranath Tagore",
        "origin": "🇮🇳 Hindistan & Dünya",
        "era": "19. - 20. Yüzyıl (1861 - 1941)",
        "concept": "Dar Duvarları Aşan Kozmik Akıl",
        "tags": ["sınır", "evrensel", "birlik", "özgürlük", "barış"],
        "quote": "Aklın korkusuz olduğu, başın dik tutulduğu, bilginin serbest olduğu; dünyanın dar ev duvarlarıyla küçük parçalara bölünmediği bir dünyaya uyanalım.",
        "context": "Milliyetçilik ve mezhepçilik duvarlarının ötesindeki evrensel insan bilinci.",
        "all_quotes": [
            "Vatan sevgisi güzeldir, ama insanlık sevgisi vatan sevgisinden önce gelmelidir.",
            "Sevgi, sonsuzluğun sonlu bir varlıkta belirmesidir."
        ]
    },
    {
        "source": "Wangari Maathai",
        "origin": "🇰🇪 Kenya",
        "era": "20. - 21. Yüzyıl (1940 - 2011)",
        "concept": "Toprak Kardeşliği & Barış Ağaçları",
        "tags": ["toprak", "barış", "çevre", "kadın", "dayanışma", "fidan"],
        "quote": "Ben bir sinekkuşuyum. Büyük bir yangın ormanı sararken diğer hayvanlar çaresizce bakıyordu; ben ise gagamda bir damla su taşıyıp ateşe döküyordum: 'Elimden gelenin en iyisini yapıyorum.'",
        "context": "Küçük iyiliklerin ve ortak toprağı korumanın barışı getireceği inancı.",
        "all_quotes": [
            "Bir ağaç diktiğinizde, sadece kök salmazsınız; barış ve kardeşlik tohumu ekersiniz.",
            "Toprağını ve birbirini korumayan hiçbir toplum huzur bulamaz."
        ]
    },
    {
        "source": "James Baldwin",
        "origin": "🇺🇸 ABD",
        "era": "20. Yüzyıl (1924 - 1987)",
        "concept": "Cesur Sevgi & Aynaya Bakmak",
        "tags": ["yüzleşme", "korku", "sevgi", "öfke", "ırkçılık"],
        "quote": "İnsanlar sırf kendi acıları ve içsel boşluklarıyla yüzleşmemek için başkalarına eziyet ederler ve önyargılara sığınırlar. Nefret bir maskedir; altında korku yatar.",
        "context": "Irkçılığın temelindeki psikolojik korkuyla yüzleşme cesareti.",
        "all_quotes": [
            "Sevgi maskelerin düşmesini gerektirir; onlarsız yaşayamayacağımızdan korktuğumuz maskelerin.",
            "Dünyadaki hiçbir insan yabancı değildir; bizler aynı nehrin kollarıyız."
        ]
    },
    {
        "source": "Khalil Gibran",
        "origin": "🇱🇧 Lübnan & ABD",
        "era": "19. - 20. Yüzyıl (1883 - 1931)",
        "concept": "Kozmik İnsanlık Ailesi",
        "tags": ["vatan", "evrensel", "sınır", "kardeşlik", "aşk"],
        "quote": "Yeryüzü benim memleketimdir ve insanlık benim ailemdir. Aradaki sınırlar rüzgarın önüne çizilen çizgiler gibidir.",
        "context": "Coğrafi sınırların ötesindeki kozmik aile bilinci.",
        "all_quotes": [
            "Birlikte durun ama birbirinize fazla yapışmayın; çünkü tapınağın sütunları da ayrı durur.",
            "Birbirinizi sevin ama sevgi bir bağ haline gelmesin; ruhlarınızın kıyıları arasında dalgalanan bir deniz olsun."
        ]
    }
]


def load_sages_from_archive(archive_dir: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Wisdom-Archive klasöründeki Markdown dosyalarını tarar ve mevcut listeyle harmanlar.
    """
    if archive_dir is None:
        # Repositorinin ana dizinindeki Wisdom-Archive'ı bul
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        archive_dir = os.path.join(base, "Wisdom-Archive")

    if not os.path.exists(archive_dir):
        return CURATED_WISDOM

    loaded_sages = list(CURATED_WISDOM)
    existing_sources = {item["source"].lower() for item in loaded_sages}

    try:
        for fname in os.listdir(archive_dir):
            if not fname.endswith(".md"):
                continue
            fpath = os.path.join(archive_dir, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                content = f.read()

            title_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
            quote_match = re.search(r">\s*\*(.+?)\*", content, re.DOTALL)
            
            if title_match:
                sage_name = title_match.group(1).split("(")[0].strip()
                if sage_name.lower() not in existing_sources and quote_match:
                    quote_text = quote_match.group(1).strip().strip('"')
                    loaded_sages.append({
                        "source": sage_name,
                        "origin": "Dünya Mirası",
                        "era": "Tarihi Dönem",
                        "concept": "Evrensel Adalet & İnsanlık",
                        "tags": ["birlik", "adalet", "sevgi", "onur"],
                        "quote": quote_text,
                        "context": f"{sage_name} tarafından insanlığa bırakılan evrensel miras.",
                        "all_quotes": [quote_text]
                    })
                    existing_sources.add(sage_name.lower())
    except Exception:
        pass

    return loaded_sages


def recommend_wisdom(text: str = "", tag: Optional[str] = None, sage: Optional[str] = None) -> Dict[str, Any]:
    """
    Metin içeriğine, anahtar kelimeye, bilge adına veya rastgele bir esintiye göre
    hikmetli söz önerir.
    
    Args:
        text: İncelenen metin.
        tag: Doğrudan tema filtresi (ör: 'adalet', 'nefret', 'birlik', 'toprak').
        sage: İstenen belirli bilgenin adı (ör: 'Yunus Emre', 'Mandela').
        
    Returns:
        dict: Seçilen bilge, söz, dönem, bağlam ve köken bilgisi.
    """
    wisdom_pool = CURATED_WISDOM

    # 1. Bilge adına göre filtrele
    if sage:
        sage_lower = sage.lower()
        matched_sages = [item for item in wisdom_pool if sage_lower in item["source"].lower()]
        if matched_sages:
            return random.choice(matched_sages)

    # 2. Etikete göre ara
    if tag:
        tag_lower = tag.lower()
        candidates = [item for item in wisdom_pool if any(tag_lower in t for t in item["tags"])]
        if candidates:
            return random.choice(candidates)

    # 3. Metne göre puanlayarak eşleştir
    if text:
        text_lower = text.lower()
        scored = []
        for item in wisdom_pool:
            score = 0
            for t in item["tags"]:
                if t in text_lower:
                    score += 2
            # Bilge adı metinde geçiyorsa yüksek öncelik
            if item["source"].lower() in text_lower:
                score += 5
            if score > 0:
                scored.append((score, item))

        if scored:
            scored.sort(key=lambda x: x[0], reverse=True)
            return scored[0][1]

    # 4. Hiçbiri yoksa rastgele bir bilge ve söz seç
    selected = random.choice(wisdom_pool)
    return selected


def get_all_sages() -> List[str]:
    """Sistemde kayıtlı bilgelerin isim listesini döner."""
    return [item["source"] for item in CURATED_WISDOM]


def get_all_sages_detailed() -> List[Dict[str, Any]]:
    """Tüm bilgelerin detaylı kart bilgilerini döner."""
    return CURATED_WISDOM


def get_sage_by_name(name: str) -> Optional[Dict[str, Any]]:
    """İsmi verilen bilgenin tüm profilini döner."""
    name_clean = name.strip().lower()
    for item in CURATED_WISDOM:
        if name_clean in item["source"].lower():
            return item
    return None


def get_quote_of_the_day() -> Dict[str, Any]:
    """
    Günün tarihine göre deterministik fakat her gün değişen bir günün hikmeti döner.
    """
    today = date.today()
    seed_val = today.year * 1000 + today.month * 50 + today.day
    idx = seed_val % len(CURATED_WISDOM)
    selected = CURATED_WISDOM[idx]
    return {
        "date": today.isoformat(),
        "sage": selected["source"],
        "origin": selected["origin"],
        "concept": selected["concept"],
        "quote": selected["quote"],
        "context": selected["context"]
    }


def search_wisdom(query: str) -> List[Dict[str, Any]]:
    """Kullanıcının sorgusuna uyan bilge ve sözleri listeler."""
    if not query:
        return []
    q_lower = query.lower()
    results = []
    for item in CURATED_WISDOM:
        if (q_lower in item["source"].lower() or
            q_lower in item["quote"].lower() or
            q_lower in item["concept"].lower() or
            any(q_lower in t for t in item["tags"])):
            results.append(item)
    return results


if __name__ == "__main__":
    print(f"Toplam Bilge Sayısı: {len(CURATED_WISDOM)}")
    print("\nGünün Hikmeti:")
    print(get_quote_of_the_day())
    print("\n'Rosa Parks' Arama:")
    print(get_sage_by_name("Rosa Parks")["quote"])
    print("\n'toprak' Etiketli Söz:")
    print(recommend_wisdom(tag="toprak")["source"])
