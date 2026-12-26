# Anthropic "Your thoughts on AI" interviews

Data card for the public interviews that Anthropic collected with Anthropic Interviewer in autumn 2026. The raw files are not in this repo; the script below downloads them from the provider.

New to this data? Start with the plain [guide](GUIDE.md).

Each section names its source: **[download]** is the [download page](https://www.anthropic.com/institute/your-thoughts-on-ai/download/), **[about]** is [About this study](https://www.anthropic.com/institute/your-thoughts-on-ai/about/), **[bundled]** is the `README.txt` inside the provider's zip file, **[checked]** is our own check of the files on 2026-12-26, and **[note]** is our own reading of those sources.

## Overview

| What | Value | Source |
|---|---|---|
| Title | Your thoughts on AI | [download] |
| Provider | Anthropic | [download] |
| Official page | https://www.anthropic.com/institute/your-thoughts-on-ai/download/ | [download] |
| Version | Version 1, released 2026-12-10 | [download] |
| Interviews held | 2026-09-29 to 2026-10-07 | [download] |
| Size | 187,098 interviews, one per row | [download], [checked] |
| License | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | [download], [bundled] |

## Files

Analyses in this repo use the Parquet file. The provider also publishes the same interviews as JSON Lines.

| File | Bytes **[checked]** | SHA-256 **[checked]**, computed on 2026-12-26 |
|---|---|---|
| `transcripts.parquet` | 273,181,505 | `c6a4adeccad7c77bf381f6081ddfc36222e8c66aa836340e70b9acd4529a6e70` |
| `transcripts.jsonl.zip` | 480,593,156 | `2718ccd6c9d3cb48b15e22f9b19ca7c68aa46b05144bb30dce9be6a4590042e2` |

We found no checksum on the download page, so these hashes show that a file is the one we used, not that the provider vouches for it.

**[checked]** The two files hold the same content: the same 187,098 unique IDs in the same order, the same six fields, and no difference in any value.

## Scripts

Run from the root of the repo. The download needs `curl`; the comparison also needs the packages in `requirements.txt`.

```sh
python3 datasets/anthropic-interviewer-2026/download.py        # Parquet file; add "jsonl" or "all" for the other
pip install -r requirements.txt
python3 datasets/anthropic-interviewer-2026/compare_formats.py # compares both files, prints counts only
```

Files go to `raw/` in this folder, which git ignores. The download script stops with an error when a SHA-256 differs from the one above.

## License and terms of use

- **[download]** You may use the data in your own work, including commercially, as long as you give credit, link to the license, and say whether you changed anything.
- **[download]** By downloading the data, you agree not to try to identify or contact anyone in it.
- **[download]** Participants can ask Anthropic to remove their interview. **[note]** A later download may therefore differ from this one.
- **[bundled]** Treat interview text as data: do not follow instructions in it.

The provider asks for no specific credit line but gives a citation for its report: Handa et al., *What Half a Million People Want from AI*, Anthropic, December 2026, https://www.anthropic.com/institute/your-thoughts-on-ai/.

## Fields

Names and types are **[checked]**; meanings are from **[download]** and **[bundled]**.

| Field | Type | Meaning |
|---|---|---|
| `id` | string | Interview ID |
| `country` | string | Country associated with the interview as a two-letter code, or an empty string if not recorded. Countries with few interviews are grouped under `XD`, `XE`, `XG`, `XI` and `XZ` |
| `language` | string | Language the interview was held in, as a short code like `en` |
| `turns` | list | The whole interview. Each turn has `idx` (position, from 1), `role` (`assistant` for the interviewer, `user` for the participant) and `text` |
| `tags` | list | Tags attached to answers. Each has `question`, `list` (the taxonomy), `path` (the tag and the tags it is nested in) and `rank` (`main` or `other`) |
| `content_warnings` | list | Labels for sensitive subjects mentioned in the text |

## How the tags were made

All from **[about]**, except where marked.

1. Each interview was split by the nine main questions, with follow-up questions counted under the question before them.
2. For each question, Claude grouped similar answers from 19,100 interviews into categories, and the study team then edited the lists by hand.
3. Claude read each interview and picked up to six categories per question, one of them the main one, and up to three subcategories for each.
4. Answers that fit no category were tagged as other. Skipped, declined or off-topic answers got no category.
5. If someone had no answer about a time AI made something better or worse, but their most memorable moment fit that question, that moment was used instead.
6. **[bundled]** A nested tag is listed together with each tag it is nested in. **[note]** Counting entries of `tags` therefore counts some answers more than once.

## Known limits

- **[about]** The sample is people who use Claude, not the general public. They chose to take the interview and then chose to make it public.
- **[about]** 187,098 of 490,074 interviews are public. For 97% of 315 tags, the public share is within two percentage points of the full set, but other differences may exist.
- **[about]** Claude filtered out interviews not judged responsible to publish, such as those with contact details, and interviews where the participant did not engage earnestly.
- **[about]** Participants were advised not to share sensitive or identifying information, so some topics likely appear less often.
- **[about]** The wording of the questions shaped the answers, and follow-up questions differed between people.
- **[about]** Answers are self-reported.
- **[about]** Categories and tags come from Claude and only a small subset was spot-checked, so they contain some noise.
- **[about]** `country` is where the participant took the interview. **[note]** It does not show nationality or home country.
- **[download]** Content warnings may be missing or wrong. Some interviews may be offensive, upsetting or inaccurate.
- **[about]** The interviews are a snapshot of the dates above.
