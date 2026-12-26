"""Count topics and script use in the participants' own words, for all interviews.

Compares Taiwan with everywhere else inside Chinese and inside English. Prints
shares only, never an interview ID or transcript text.

Usage: python3 count_terms.py
"""

import re
from collections import Counter

import pyarrow.parquet as pq

from sample import SOURCE

# Common characters that exist in only one of the two scripts.
TRADITIONAL = set("這個們來時說會為對沒還過後點讓樣問題實際應該覺產開發學習體經驗認識機關係與無從見長電腦")
SIMPLIFIED = set("这个们来时说会为对没还过后点让样问题实际应该觉产开发学习体经验认识机关系与无从见长电脑")
TRADITIONAL, SIMPLIFIED = TRADITIONAL - SIMPLIFIED, SIMPLIFIED - TRADITIONAL

# topic: (pattern for Chinese, pattern for English)
TOPICS = {
    "privacy or data leaks": (r"隱私|隐私|個資|个资|個人資料|个人资料|外洩|外泄|洩漏|資安|机密|機密", r"\bprivacy\b|personal (data|info)|data leak|confidential"),
    "price or usage limits": (r"額度|额度|太貴|太贵|便宜|token|訂閱|订阅|月費|月费", r"\btokens?\b|usage limit|cheaper|expensive|\bpricing\b|subscription"),
    "made-up or wrong answers": (r"幻覺|幻觉|胡說|胡说|亂講|乱讲|瞎掰|唬爛|錯誤的?資訊|假資訊|错误信息", r"hallucinat|made[- ]up|make up|wrong (info|answer)|inaccura"),
    "stocks or investing": (r"股票|股市|投資|投资|台股|美股|理財|理财", r"\bstocks?\b|\binvest(ing|ment|ments)?\b"),
    "scams or fraud": (r"詐騙|诈骗|詐欺|骗子|騙子", r"\bscam|\bfraud"),
    "China, the CCP or war with it": (r"中共|共產黨|共产党|台海|兩岸|两岸|中國|中国", r"\bchina\b|\bchinese (government|communist)|\bccp\b"),
    "war or military use": (r"戰爭|战争|軍事|军事|武器", r"\bwars?\b|\bmilitary\b|\bweapon"),
    "Traditional Chinese or a Chinese interface": (r"繁體|繁体|繁中|中文(介面|界面|版)|台灣用語", r"traditional chinese|chinese (interface|version|ui)"),
    "destroying books for training": (r"(燒|烧|銷|销|毀|毁|拆|掃描|扫描).{0,12}(書|书)|(書|书).{0,12}(銷毀|销毁|燒|烧|拆)", r"(destroy|burn|scan|shred)\w* .{0,20}books?"),
    "falling birth rate or labour shortage": (r"少子化|缺工|人力不足|高齡化|老齡化|老龄化", r"birth ?rate|labou?r shortage|aging (society|population)"),
}


def script(text):
    traditional = sum(c in TRADITIONAL for c in text)
    simplified = sum(c in SIMPLIFIED for c in text)
    if traditional + simplified < 5:
        return "too short to tell"
    return "traditional" if traditional >= simplified else "simplified"


def main():
    sizes, hits, user_script, reply_script = Counter(), Counter(), Counter(), Counter()
    patterns = {
        (topic, language): re.compile(pattern, re.IGNORECASE)
        for topic, pair in TOPICS.items()
        for language, pattern in zip(("zh", "en"), pair)
    }
    columns = ["country", "language", "turns"]
    for batch in pq.ParquetFile(SOURCE).iter_batches(batch_size=1000, columns=columns):
        for row in batch.to_pylist():
            language = row["language"]
            if language not in ("zh", "en"):
                continue
            group = (language, "TW" if row["country"] == "TW" else "elsewhere")
            sizes[group] += 1
            user = "\n".join(t["text"] for t in row["turns"] if t["role"] == "user")
            for topic in TOPICS:
                hits[topic, group] += bool(patterns[topic, language].search(user))
            if group == ("zh", "TW"):
                reply = "\n".join(t["text"] for t in row["turns"] if t["role"] == "assistant")
                user_script[script(user)] += 1
                if script(user) == "traditional":
                    reply_script[script(reply)] += 1

    print("interviews:", {" ".join(g): n for g, n in sizes.items()})
    print("\nshare of interviews whose participant mentions the topic, %")
    groups = [("zh", "TW"), ("zh", "elsewhere"), ("en", "TW"), ("en", "elsewhere")]
    print("topic | " + " | ".join(" ".join(g) for g in groups))
    for topic in TOPICS:
        cells = [f"{100 * hits[topic, g] / sizes[g]:.1f} ({hits[topic, g]})" for g in groups]
        print(f"{topic} | " + " | ".join(cells))
    print("\nscript of Taiwan participants in Chinese interviews:", dict(user_script))
    print("interviewer's main script when they wrote Traditional:", dict(reply_script))


if __name__ == "__main__":
    main()
