# First look at the Taiwan interviews

Exploration of 2026-12-26, based on the tags in the [Anthropic "Your thoughts on AI" dataset](../../datasets/anthropic-interviewer-2026/README.md). It shows where Taiwan differs and what is worth reading next. It does not explain why: no transcript was read.

## Main findings

1. **Taiwan stands out for unease about AI acting without human review.** 19.8% of those who named something they hold back from AI or feel uneasy about gave this answer, against an average of 10.0% across the other 68 countries. It is the highest share, but only just: Israel has 18.8%. The gap is clear in Chinese interviews (+9.1 points) and not in English ones (+2.3 ± 3.5).
2. **People in Taiwan want AI to take over tedious work.** 21.2% want tedious work and long hours changed (average 11.6%) and 17.5% want less repetitive work (average 10.6%). Both are the highest shares of 69 countries.
3. **They talk less about politics and schools as things for AI to change.** Politics and policymaking: 9.0%, average 16.6%, rank 63. Schools and education: 24.7%, average 29.4%, rank 63. Japan (18.1%) and Korea (16.0%) are lower still on schools.
4. **Software dominates their experience of AI.** It is the subject of 51.3% of most memorable moments (average 44.7%, rank 13).
5. **They are less likely to say they keep AI out of their inner life.** 10.5% name personal and inner life as something they hold back or feel uneasy about, average 18.5%, rank 68.

Findings 1 to 3 and 5 remain after adjusting for how many people last used AI for software.

## The numbers

Shares are of interviews that have at least one tag for that question. "Average" is the plain mean of the other 68 countries. "Adjusted" is Taiwan minus everywhere else in points, compared within Chinese and within English, with a 95% interval.

| Tag | Taiwan | Average | Japan | Korea | Singapore | Rank | Adjusted | Also adjusted for software use |
|---|---|---|---|---|---|---|---|---|
| Uneasy: AI acting without human review | 19.8% | 10.0% | 8.5% | 11.0% | 13.5% | 1 | +6.9 ± 2.6 | +6.0 ± 2.7 |
| Uneasy: letting AI decide or act alone (all) | 34.1% | 20.6% | 23.1% | 22.4% | 28.8% | 1 | +4.9 ± 3.3 | +4.1 ± 3.3 |
| Change: tedious work and long hours | 21.2% | 11.6% | 19.5% | 16.2% | 14.1% | 1 | +4.8 ± 2.6 | +4.9 ± 2.6 |
| Change: less repetitive work | 17.5% | 10.6% | 17.1% | 13.8% | 11.7% | 1 | +4.9 ± 2.3 | +5.0 ± 2.3 |
| Change: politics and policymaking | 9.0% | 16.6% | 12.8% | 10.4% | 11.5% | 63 | -6.7 ± 1.9 | -6.7 ± 2.0 |
| Change: schools and education | 24.7% | 29.4% | 18.1% | 16.0% | 28.7% | 63 | -5.6 ± 2.8 | -5.8 ± 2.8 |
| Memorable moment: software and automation | 51.3% | 44.7% | 41.4% | 46.7% | 45.3% | 13 | +10.7 ± 3.1 | +7.2 ± 2.7 |
| Uneasy: personal and inner life | 10.5% | 18.5% | 12.9% | 12.0% | 12.8% | 68 | -4.5 ± 2.2 | -4.3 ± 2.2 |

All 434 tags with at least 10 Taiwan interviews are in [`results/tags.csv`](results/tags.csv). 59 of them are marked `consistent`: significant after language adjustment at a 5% false discovery rate, and pointing the same way in both languages. Many of the 59 are small, and only 22 are significant in each language on its own.

## Who is in the Taiwan sample

- 1,470 interviews, the 25th largest group by country code.
- 936 in Chinese (64%), 500 in English (34%) and 34 in other languages.
- 46.6% of the Chinese and 44.4% of the English interviews last used AI for software, against 37.7% and 38.8% in the same languages elsewhere.

## How to read this

- **This is not Taiwan's public.** It is Claude users who chose to be interviewed and to make it public, and they lean towards software work.
- **Language and country are mixed.** About a third of the Taiwan interviews are in English, and the raw averages compare answers across many languages. Trust the adjusted columns more than the raw gaps.
- **The Chinese comparison is narrow.** It rests on 1,490 Chinese interviews from elsewhere, mostly the US, Japan and Singapore. The dataset has none from China or Hong Kong.
- **Close ranks mean little.** A Taiwan share near 20% has a margin of about 2 points.
- **Tags were made by Claude** and contain some noise. The dataset does not say whether tagging works equally well in every language.
- **This was a wide search with no hypothesis set beforehand.** Treat the findings as leads to test.

## What to look at next

1. Read the Chinese interviews tagged with acting without human review: is it about coding agents, work rules or something else?
2. Check whether the wish for less tedious work is tied to certain jobs, which the tags do not record.
3. Read a sample of Taiwan interviews against their tags to see how reliable the tagging is in Traditional Chinese.

## Reproduce

Run from the root of the repo.

```sh
pip install -r requirements.txt
python3 datasets/anthropic-interviewer-2026/download.py
python3 analyses/taiwan-exploration/explore.py
```
