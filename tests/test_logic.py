"""
Kördüğüm Değil Gördüğüm — Kapsamlı Logic of Unity & NVC Birim Testleri.
"""

import unittest
import sys
import os

# Windows UTF-8
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Logic-of-Unity klasörünü path'e ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "Logic-of-Unity"))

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


class TestBiasDetector(unittest.TestCase):
    def test_clean_text(self):
        result = detect_bias("Gelin tanış olalım, sevelim sevilelim.")
        self.assertEqual(result["status"], "TEMİZ")
        self.assertEqual(result["score"], 0)
        self.assertEqual(len(result["found"]), 0)

    def test_toxic_text_detection(self):
        result = detect_bias("Barbarlar ve yabancılar burada istenmiyor, defolun!")
        self.assertIn(result["status"], ["DİKKAT", "YÜKSEK ÖNYARGI"])
        self.assertGreater(result["score"], 0)
        self.assertTrue(any("barbar" in f.lower() for f in result["found"]))

    def test_english_bias_detection(self):
        result = detect_bias("They are uncivilized savages, get out!")
        self.assertGreater(result["score"], 0)
        self.assertIn("uncivilized", [f.lower() for f in result["found"]])

    def test_multilingual_bias_german_spanish(self):
        de_res = detect_bias("Diese Untermenschen müssen raus hier!")
        self.assertGreater(de_res["score"], 0)
        es_res = detect_bias("No queremos salvajes, raza superior!")
        self.assertGreater(es_res["score"], 0)

    def test_empty_input(self):
        result = detect_bias("")
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["status"], "TEMİZ")

    def test_span_indexing(self):
        sample = "Bu barbarlar buraya ait değil."
        res = detect_bias(sample)
        self.assertGreater(len(res["spans"]), 0)
        first_span = res["spans"][0]
        self.assertIn("start", first_span)
        self.assertIn("end", first_span)
        self.assertEqual(sample[first_span["start"]:first_span["end"]].lower(), "barbarlar")


class TestEmpathyGenerator(unittest.TestCase):
    def test_turkish_plural_transformation(self):
        result = generate_empathy("Yabancılar buraya gelmesin.")
        self.assertIn("misafirler", result["transformed"].lower())
        self.assertTrue(result["changed"])

    def test_toxic_verb_transformation(self):
        result = generate_empathy("Biz onlardan nefret ediyoruz.")
        self.assertTrue(result["changed"])
        self.assertNotIn("nefret ediyoruz", result["transformed"].lower())

    def test_english_transformation(self):
        result = generate_empathy("Those people are inferior.")
        self.assertTrue(result["changed"])

    def test_german_transformation(self):
        result = generate_empathy("Diese Untermenschen müssen raus hier.")
        self.assertTrue(result["changed"])
        self.assertIn("menschen gleicher würde", result["transformed"].lower())

    def test_already_peaceful_text(self):
        result = generate_empathy("Dünya hepimizin ortak yuvasıdır.")
        self.assertFalse(result["changed"])

    def test_reframing_options(self):
        result = generate_empathy("Defolun buradan!")
        self.assertIn("reframings", result)
        self.assertIn("compassionate", result["reframings"])
        self.assertIn("inclusivity", result["reframings"])
        self.assertIn("restorative", result["reframings"])


class TestUnityAnalyzer(unittest.TestCase):
    def test_high_unity_text(self):
        text = "Biz sevgiyle, dostlukla ve bütün canlarla barış içinde bir dünya kuracağız. Soframızı paylaşırız, her insanın onuru yücedir."
        result = analyze_unity(text)
        self.assertGreaterEqual(result["unity_score"], 80)
        self.assertEqual(result["level"], "Gönül Güneşi")
        self.assertGreaterEqual(result["bridge_diversity"], 4)

    def test_zero_unity_text(self):
        result = analyze_unity("Masa lambası çalışmıyor.")
        self.assertEqual(result["unity_score"], 0)
        self.assertEqual(result["level"], "Toprak Bekliyor")

    def test_multilingual_bridges(self):
        result = analyze_unity("Peace, love, unity, ubuntu and solidarity for everyone.")
        self.assertGreater(result["unity_score"], 40)
        self.assertIn("Barış & Adalet", result["bridges"])
        self.assertIn("Sevgi & Muhabbet", result["bridges"])

    def test_dimensions_radar(self):
        text = "Barış, sevgi, adalet, insan onuru ve ortak geleceğimiz için çalışıyoruz."
        res = analyze_unity(text)
        self.assertIn("dimensions_radar", res)
        self.assertIn("İnsan Onuru & Eşitlik", res["dimensions_radar"])
        self.assertIn("Ortak Gelecek & Ekolojik Birlik", res["dimensions_radar"])
        self.assertGreater(res["dimensions_radar"]["İnsan Onuru & Eşitlik"], 0)


class TestWisdomRecommender(unittest.TestCase):
    def test_recommend_by_tag(self):
        result = recommend_wisdom(tag="nefret")
        self.assertIn("quote", result)
        self.assertIn("source", result)

    def test_recommend_by_text(self):
        result = recommend_wisdom(text="kin ve düşmanlık dünyayı yakıyor")
        self.assertIn("quote", result)
        self.assertTrue(len(result["quote"]) > 10)

    def test_all_16_sages_present(self):
        sages = get_all_sages()
        self.assertEqual(len(sages), 16)
        expected = [
            "Yunus Emre", "Mevlana Celaleddin-i Rumi", "Hacı Bektaş-i Veli",
            "Martin Luther King Jr.", "Nelson Mandela", "Malcolm X",
            "Mahatma Gandhi", "Rosa Parks", "Aşık Veysel", "Desmond Tutu",
            "José Martí", "Simone Weil", "Rabindranath Tagore",
            "Wangari Maathai", "James Baldwin", "Khalil Gibran"
        ]
        for name in expected:
            self.assertIn(name, sages)

    def test_get_sage_by_name(self):
        mandela = get_sage_by_name("Mandela")
        self.assertIsNotNone(mandela)
        self.assertEqual(mandela["source"], "Nelson Mandela")
        self.assertIn("Ubuntu", mandela["concept"])

    def test_quote_of_the_day(self):
        q = get_quote_of_the_day()
        self.assertIn("date", q)
        self.assertIn("quote", q)
        self.assertIn("sage", q)

    def test_search_wisdom(self):
        res = search_wisdom("toprak")
        self.assertGreater(len(res), 0)
        sources = [r["source"] for r in res]
        self.assertTrue("Aşık Veysel" in sources or "Wangari Maathai" in sources)


class TestNVCTransformer(unittest.TestCase):
    def test_conflict_detection(self):
        text = "Sen her zaman böylesin, hiçbir şeyi dinlemiyorsun ve her şeyi mahvettin!"
        res = transform_to_nvc(text)
        self.assertTrue(res["is_conflict_heavy"])
        self.assertGreater(len(res["conflict_triggers"]), 0)

    def test_4_steps_generated(self):
        text = "Sizden bıktım, suç senin!"
        res = transform_to_nvc(text)
        steps = res["steps"]
        self.assertIn("1_observation", steps)
        self.assertIn("2_feeling", steps)
        self.assertIn("3_need", steps)
        self.assertIn("4_request", steps)
        self.assertIn("restorative_dialogue", res)
        self.assertTrue(len(res["restorative_dialogue"]) > 20)

    def test_calm_input(self):
        calm_text = "Gelin birlikte çay içelim."
        res = transform_to_nvc(calm_text)
        self.assertFalse(res["is_conflict_heavy"])
        self.assertEqual(res["restorative_score"], 100)


if __name__ == "__main__":
    unittest.main()
