# What this data is

A plain guide to the Anthropic "Your thoughts on AI" interviews, for people who have not seen the data. The formal details, license and hashes are in the [data card](README.md).

## In short

- It holds **187,098 interviews about AI**, each a written chat between a person and an AI interviewer.
- They took place from September 29 to October 7, 2026, with people who use Claude. Everyone agreed to make theirs public.
- **1,470 were taken in Taiwan**: 936 in Chinese, 500 in English and 34 in other languages.
- It shows what these people said and how they said it. It cannot show what share of Taiwan's public thinks something.

## What one interview looks like

One row is one interview. This example is made up:

```json
{
  "id": "(a code for the interview)",
  "country": "TW",
  "language": "zh",
  "turns": [
    {"idx": 1, "role": "assistant", "text": "What's the last thing you used AI for?"},
    {"idx": 2, "role": "user", "text": "我用它整理會議記錄。"}
  ],
  "tags": [
    {
      "question": "The last thing they used AI for",
      "list": "What they used AI for",
      "path": ["Documents and writing", "Office documents"],
      "rank": "main"
    }
  ],
  "content_warnings": []
}
```

- `turns` is the conversation. `assistant` is the interviewer and `user` is the person. Half of the interviews have 16 or more answers from the person.
- `tags` are labels that Claude added afterwards to sort the answers. They are not the person's words.
- `content_warnings` marks sensitive subjects. 2.6% of all interviews and 2.0% of Taiwan's have one.

## What people were asked

The interviewer asked nine main questions and added its own follow-ups. The last column is the share of Taiwan interviews with at least one tag for that question. A lower share means more people skipped it, had no answer or went off topic.

| Question about | Taiwan |
|---|---|
| The last thing they used AI for | 100% |
| Their most memorable moment with AI | 99% |
| A time AI made something better | 99% |
| A time AI made something worse | 83% |
| What they won't use AI for, or are uneasy about | 81% |
| What they'd like AI to help change | 94% |
| What they wouldn't want AI to change | 76% |
| What they'd want Anthropic to do | 92% |
| Anything else they wanted to share | 74% |

Three questions have two sets of tags, such as what went wrong and what it was about. For those, the table shows the higher share.

## What it can and cannot tell you

| Good for | Not good for |
|---|---|
| How people describe using AI, in their own words | The share of Taiwan's public that uses or likes AI |
| Finding themes, worries and wishes worth studying | People who do not use AI, or who use only other products |
| Comparing places, if language is taken into account | Age, gender, job or income: there are no such fields |
| Examples of what goes right and wrong | Change over time: all interviews are from nine days |

## Easy mistakes

1. **Reading `TW` as Taiwanese.** It is where the interview was taken. Some people are foreign residents or visitors.
2. **Comparing countries without looking at language.** A third of Taiwan's interviews are in English, and people write differently in each language. Compare Chinese with Chinese and English with English.
3. **Looking for China or Hong Kong.** No interview has either code. Chinese interviews from elsewhere come mostly from the US, Japan and Singapore.
4. **Counting tag rows as people.** One interview has many tags, and a detailed tag is listed together with the broader ones above it. Count each interview once per tag.
5. **Using all interviews as the base.** Not everyone answered every question. Divide by the interviews that have a tag for that question.
6. **Trusting tags as fact.** Claude made them and only a small part was checked by hand.
7. **Quoting people.** The license allows it, but this repo does not store transcript text or interview IDs, and nobody may try to identify a participant.

## Start using it

Run from the root of the repo. `describe.py` prints the figures on this page.

```sh
pip install -r requirements.txt
python3 datasets/anthropic-interviewer-2026/download.py
python3 datasets/anthropic-interviewer-2026/describe.py
```

To load only Taiwan, without the text:

```python
import pyarrow.parquet as pq

taiwan = pq.read_table(
    "datasets/anthropic-interviewer-2026/raw/transcripts.parquet",
    columns=["country", "language", "tags"],
    filters=[("country", "=", "TW")],
)
print(taiwan.num_rows)  # 1470
```

## Where this comes from

Counts are our own, from Version 1 of the file on 2026-12-26. How the interviews were held and tagged is from the provider's [download page](https://www.anthropic.com/institute/your-thoughts-on-ai/download/) and [About this study](https://www.anthropic.com/institute/your-thoughts-on-ai/about/). This project is independent of Anthropic.
