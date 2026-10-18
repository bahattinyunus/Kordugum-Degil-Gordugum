#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║             GÖNÜL TERMİNALİ - Kördüğüm Değil Gördüğüm            ║
║     Sevginin, adaletin ve empati dilinin komut satırı aracı.     ║
╚══════════════════════════════════════════════════════════════════╝

Kullanım:
  python gonul_terminali.py --hepsi "incelenecek metin"
  python gonul_terminali.py --nvc "sen hep böylesin her şeyi mahvettin"
  python gonul_terminali.py --analiz "metin"
  python gonul_terminali.py --donustur "metin"
  python gonul_terminali.py --birlik "metin"
  python gonul_terminali.py --hikmet "konu veya duygu"
  python gonul_terminali.py --gunun-sozu
  python gonul_terminali.py --bilgeler
  python gonul_terminali.py --bilge "Yunus Emre"
  python gonul_terminali.py --diller
  python gonul_terminali.py --web [8080]
  python gonul_terminali.py --json --hepsi "metin"
  python gonul_terminali.py --interaktif
"""

import argparse
import json
import os
import sys
import subprocess

# Windows terminali için UTF-8 ayarla
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Modül yollarını ekle
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CURRENT_DIR)
from bias_detector import detect_bias
from empathy_generator import generate_empathy
from unity_analyzer import analyze_unity
from wisdom_recommender import (
    recommend_wisdom,
    get_all_sages,
    get_all_sages_detailed,
    get_sage_by_name,
    get_quote_of_the_day,
    search_wisdom
)
from nvc_transformer import transform_to_nvc


# ANSI Renk Kodları
C_RESET = "\033[0m"
C_BOLD = "\033[1m"
C_CYAN = "\033[96m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_RED = "\033[91m"
C_MAGENTA = "\033[95m"
C_GRAY = "\033[90m"
C_WHITE = "\033[97m"

BANNER = f"""{C_MAGENTA}╔══════════════════════════════════════════════════════════════╗
║        🪢  GÖNÜL TERMİNALİ — Kördüğüm Değil Gördüğüm        ║
║          "Aşk gelicek cümle eksikler biter." — Yunus         ║
╚══════════════════════════════════════════════════════════════╝{C_RESET}"""


def draw_bar(score: int, max_val: int = 100, length: int = 20, color: str = C_GREEN) -> str:
    """Metin tabanlı renkli bir ilerleme/seviye çubuğu çizer."""
    score = max(0, min(max_val, score))
    filled = int((score / max_val) * length)
    empty = length - filled
    return f"{color}{'█' * filled}{C_GRAY}{'░' * empty}{C_RESET} {score}/{max_val}"


def print_separator():
    print(f"{C_GRAY}{'─' * 62}{C_RESET}")


def run_full_analysis(text: str, as_json: bool = False):
    """Metin için tüm analiz, NVC ve bilgelik tavsiyelerini çalıştırır."""
    bias = detect_bias(text)
    empathy = generate_empathy(text)
    unity = analyze_unity(text)
    nvc = transform_to_nvc(text)
    wisdom = recommend_wisdom(text=text)

    if as_json:
        payload = {
            "input_text": text,
            "bias_analysis": bias,
            "empathy_transformation": empathy,
            "unity_analysis": unity,
            "nvc_restorative": nvc,
            "wisdom_guidance": wisdom
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    print(BANNER)
    print(f"\n{C_YELLOW}📋 GİRDİ METNİ:{C_RESET}")
    print(f"  {C_WHITE}\"{text}\"{C_RESET}")
    print_separator()

    # 1. Önyargı Analizi
    bias_color = C_GREEN if bias["score"] == 0 else (C_YELLOW if bias["score"] < 40 else C_RED)
    print(f"{C_RED}🔍 1. ÖNYARGI & AYRIMCILIK ANALİZİ:{C_RESET}")
    print(f"  Durum     : {bias_color}{C_BOLD}{bias['status']}{C_RESET}")
    print(f"  Yoğunluk  : {draw_bar(bias['score'], color=bias_color)}")
    if bias["found"]:
        print(f"  Tespitler : {C_YELLOW}{', '.join(bias['found'])}{C_RESET}")
        for cat, items in bias["categories"].items():
            print(f"    • {C_GRAY}{cat}:{C_RESET} {', '.join(items)}")
    else:
        print(f"  Tespitler : {C_GREEN}Önyargılı veya ayrımcı ifadeye rastlanmadı.{C_RESET}")
    print(f"  Rehberlik : {bias['advice']}")
    print_separator()

    # 2. Empatik Dönüşüm
    print(f"{C_CYAN}💚 2. EMPATİK DÖNÜŞÜM & GÖNÜL DİLİ:{C_RESET}")
    if empathy["changed"]:
        print(f"  Onarılmış : {C_GREEN}{C_BOLD}{empathy['transformed']}{C_RESET}")
    else:
        print(f"  Onarılmış : {C_GREEN}Metin zaten nezaket ve hürmetle söylenmiş.{C_RESET}")
    print(f"  Gönül İzi : {C_CYAN}«{empathy['harmony_tip']}»{C_RESET}")
    print_separator()

    # 3. Şiddetsiz İletişim (NVC)
    print(f"{C_MAGENTA}🕊️  3. ŞİDDETSİZ İLETİŞİM (NVC) & ONARICI DİYALOG:{C_RESET}")
    if nvc["is_conflict_heavy"]:
        print(f"  Tetikleyici: {C_RED}{', '.join(nvc['conflict_triggers'])}{C_RESET}")
        print(f"  Gözlem     : {C_WHITE}{nvc['steps']['1_observation']}{C_RESET}")
        print(f"  Duygu      : {C_YELLOW}{nvc['steps']['2_feeling']}{C_RESET}")
        print(f"  İhtiyaç    : {C_CYAN}{nvc['steps']['3_need']}{C_RESET}")
        print(f"  Rica       : {C_GREEN}{nvc['steps']['4_request']}{C_RESET}")
        print(f"\n  {C_BOLD}Diyalog Köprüsü:{C_RESET}")
        print(f"  {C_GREEN}\"{nvc['restorative_dialogue']}\"{C_RESET}")
    else:
        print(f"  Durum      : {C_GREEN}Metinde sert suçlama veya çatışma baskısı görülmedi.{C_RESET}")
    print_separator()

    # 4. Birlik Endeksi
    unity_color = C_GREEN if unity["unity_score"] >= 50 else (C_YELLOW if unity["unity_score"] > 0 else C_GRAY)
    print(f"{C_GREEN}🌐 4. BİRLİK & GÖNÜL ENDEKSİ:{C_RESET}")
    print(f"  Puan       : {draw_bar(unity['unity_score'], color=unity_color)}")
    print(f"  Makam      : {C_BOLD}{unity['level']}{C_RESET} ({unity['bridge_diversity']}/8 boyut)")
    if unity["bridges"]:
        print(f"  Köprüler   :")
        for cat, tokens in unity["bridges"].items():
            print(f"    • {C_GRAY}{cat}:{C_RESET} {', '.join(tokens)}")
    print(f"  Frekans    : {unity['message']}")
    print_separator()

    # 5. Bilgelik Tavsiyesi
    print(f"{C_YELLOW}📜 5. KADİM BİLGELİKTEN ŞİFA:{C_RESET}")
    print(f"  {C_WHITE}«{wisdom['quote']}»{C_RESET}")
    print(f"  — {C_BOLD}{wisdom['source']}{C_RESET} ({wisdom.get('origin', '')} • {wisdom.get('era', '')})")
    print(f"  {C_GRAY}Bağlam: {wisdom.get('context', '')}{C_RESET}")
    print_separator()


def show_quote_of_the_day(as_json: bool = False):
    """Günün hikmetini gösterir."""
    q = get_quote_of_the_day()
    if as_json:
        print(json.dumps(q, ensure_ascii=False, indent=2))
        return
    print(BANNER)
    print(f"\n{C_YELLOW}✨ GÜNÜN GÖNÜL HİKMETİ ({q['date']}):{C_RESET}\n")
    print(f"  {C_WHITE}{C_BOLD}«{q['quote']}»{C_RESET}\n")
    print(f"  — {C_CYAN}{q['sage']}{C_RESET} ({q['origin']} • {q['concept']})")
    print(f"  {C_GRAY}Rehberlik: {q['context']}{C_RESET}\n")


def list_sages(as_json: bool = False):
    """Tüm bilgeleri listeler."""
    sages = get_all_sages_detailed()
    if as_json:
        print(json.dumps(sages, ensure_ascii=False, indent=2))
        return
    print(BANNER)
    print(f"\n{C_CYAN}🕊️  KAYITLI 16 BİLGE VE İNSANLIK ÖNDERİ:{C_RESET}\n")
    for idx, s in enumerate(sages, 1):
        print(f"{C_YELLOW}{idx:2d}. {s['source']:<26}{C_RESET} {C_GRAY}|{C_RESET} {s['origin']:<15} {C_GRAY}|{C_RESET} {s['concept']}")
        print(f"    {C_WHITE}«{s['quote']}»{C_RESET}\n")


def show_sage_detail(name: str, as_json: bool = False):
    """Belirli bir bilgenin detaylı bilgilerini döner."""
    s = get_sage_by_name(name)
    if not s:
        print(f"{C_RED}Hata: '{name}' isimli bilge bulunamadı. Listeyi görmek için: python gonul_terminali.py --bilgeler{C_RESET}")
        return
    if as_json:
        print(json.dumps(s, ensure_ascii=False, indent=2))
        return
    print(BANNER)
    print(f"\n{C_CYAN}📖 BİLGE PROFİLİ: {C_BOLD}{s['source']}{C_RESET}")
    print(f"  Köken   : {s['origin']}")
    print(f"  Dönem   : {s['era']}")
    print(f"  Kavram  : {s['concept']}")
    print(f"  Etiketler: {', '.join(s['tags'])}")
    print(f"\n{C_YELLOW}Başlıca Sözü:{C_RESET}\n  «{s['quote']}»")
    if s.get("all_quotes"):
        print(f"\n{C_GREEN}Diğer Hikmetli Sözleri:{C_RESET}")
        for q in s["all_quotes"]:
            print(f"  • «{q}»")
    print(f"\n{C_GRAY}Bağlam: {s['context']}{C_RESET}\n")


def launch_web(port: int = 8080):
    """Web sunucusunu başlatır."""
    repo_root = os.path.dirname(CURRENT_DIR)
    serve_script = os.path.join(repo_root, "web", "serve.py")
    if os.path.exists(serve_script):
        subprocess.run([sys.executable, serve_script, str(port)])
    else:
        print(f"{C_RED}web/serve.py bulunamadı.{C_RESET}")


def interactive_mode():
    """Etkileşimli terminal oturumu."""
    print(BANNER)
    print(f"{C_GREEN}Gönül Terminali Etkileşimli Moduna Hoş Geldiniz!{C_RESET}")
    print(f"{C_GRAY}Çıkmak için 'q', 'exit' veya 'cikis' yazabilirsiniz.\n{C_RESET}")

    while True:
        try:
            user_input = input(f"{C_YELLOW}Gönül Sözü >> {C_RESET}").strip()
            if not user_input:
                continue
            if user_input.lower() in ["q", "exit", "cikis", "quit"]:
                print(f"\n{C_CYAN}Aşk ile, sevgi ile kalın... Görüşmek üzere! 🕊️{C_RESET}")
                break
            run_full_analysis(user_input, as_json=False)
            print()
        except (KeyboardInterrupt, EOFError):
            print(f"\n\n{C_CYAN}Program kapatıldı. Barışla kalın! 🕊️{C_RESET}")
            break


def main():
    parser = argparse.ArgumentParser(
        description="Gönül Terminali — Kördüğüm Değil Gördüğüm CLI Aracı",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--hepsi", type=str, help="Girdi metni için tüm analizleri ve tavsiyeleri çalıştırır.")
    parser.add_argument("--analiz", type=str, help="Önyargı ve ayrımcılık analizi yapar.")
    parser.add_argument("--donustur", type=str, help="Metni empatik sevgi diline dönüştürür.")
    parser.add_argument("--birlik", type=str, help="Birlik ve Gönül Köprüleri endeksini hesaplar.")
    parser.add_argument("--nvc", "--siddetsiz", type=str, help="Marshall Rosenberg Şiddetsiz İletişim (NVC) onarıcı diyaloguna dönüştürür.")
    parser.add_argument("--hikmet", type=str, nargs="?", const="", help="Konuya veya hisse göre bilgelik tavsiyesi verir.")
    parser.add_argument("--gunun-sozu", action="store_true", help="Günün hikmetini ve bilge sözünü getirir.")
    parser.add_argument("--bilgeler", action="store_true", help="Kayıtlı 16 bilgenin listesini gösterir.")
    parser.add_argument("--bilge", type=str, help="İsmi verilen bilgenin detaylı sözlerini ve mirasını gösterir.")
    parser.add_argument("--web", nargs="?", const=8080, type=int, help="Web portalını yerel sunucuda başlatır (varsayılan port: 8080).")
    parser.add_argument("--interaktif", action="store_true", help="Etkileşimli konsol modunu başlatır.")
    parser.add_argument("--json", action="store_true", help="Çıktıyı saf JSON formatında verir.")

    args = parser.parse_args()

    if args.json and not (args.hepsi or args.analiz or args.donustur or args.birlik or args.nvc or args.hikmet is not None or args.gunun-sozu or args.bilgeler or args.bilge):
        # JSON bayrağı tek başına verilmişse yardım göster
        pass

    if args.web:
        launch_web(args.web)
    elif args.gunun_sozu:
        show_quote_of_the_day(as_json=args.json)
    elif args.bilgeler:
        list_sages(as_json=args.json)
    elif args.bilge:
        show_sage_detail(args.bilge, as_json=args.json)
    elif args.hepsi:
        run_full_analysis(args.hepsi, as_json=args.json)
    elif args.nvc:
        res = transform_to_nvc(args.nvc)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(BANNER)
            print(f"\n{C_MAGENTA}🕊️  ŞİDDETSİZ İLETİŞİM (NVC) DÖNÜŞÜMÜ:{C_RESET}")
            print(f"Gözlem  : {res['steps']['1_observation']}")
            print(f"Duygu   : {res['steps']['2_feeling']}")
            print(f"İhtiyaç : {res['steps']['3_need']}")
            print(f"Rica    : {res['steps']['4_request']}")
            print(f"\n{C_GREEN}Diyalog : \"{res['restorative_dialogue']}\"{C_RESET}")
    elif args.analiz:
        res = detect_bias(args.analiz)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(BANNER)
            print(f"Durum: {res['status']} | Skor: {res['score']}/100")
            print(f"Kategoriler: {res['categories']}")
            print(f"Tavsiye: {res['advice']}")
    elif args.donustur:
        res = generate_empathy(args.donustur)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(BANNER)
            print(f"Orijinal : {res['original']}")
            print(f"Empatik  : {res['transformed']}")
            print(f"Gönül İzi: {res['harmony_tip']}")
    elif args.birlik:
        res = analyze_unity(args.birlik)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(BANNER)
            print(f"Birlik Skoru: {res['unity_score']}/100 | Makam: {res['level']}")
            print(f"Köprüler: {res['bridges']}")
    elif args.hikmet is not None:
        res = recommend_wisdom(text=args.hikmet, tag=args.hikmet if args.hikmet else None)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(BANNER)
            print(f"\n«{res['quote']}»")
            print(f"— {res['source']} ({res.get('origin', '')} • {res.get('era', '')})")
    elif args.interaktif:
        interactive_mode()
    else:
        # Varsayılan olarak etkileşimli mod yerine örnek analiz çalıştır
        sample = "Bu barbarlar burada istenmiyor, biz onlardan nefret ediyoruz!"
        print(f"{C_YELLOW}Herhangi bir parametre verilmedi. Örnek analiz çalıştırılıyor:{C_RESET}\n")
        run_full_analysis(sample)
        print(f"\n{C_GRAY}Yardım için: python gonul_terminali.py --help{C_RESET}")


if __name__ == "__main__":
    main()
