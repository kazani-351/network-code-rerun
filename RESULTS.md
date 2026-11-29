# Results and deviations (appended after each run; PREREG.md holds the rules as written before the first call)

## Results (2026-11-17, ~11:15-11:40 UTC, total spend ~$0.03)
Pilot as pre-registered (glue A, max_tokens 400): thinking was ON by default (8,973 of 10,660 completion tokens were reasoning); 6/40 calls hit the 400 cap with no answer.
- T=0: 2 self-flips of 8 comparable pairs (P04, P10). T=0 did not make it deterministic.
- T=0.7: 0 self-flips of 7 comparable pairs.
- Splits from our reading at T=0.7: P03 (model yes, ours no) and P10 (model no, ours yes) = 2.
- Verdict rule: INCONCLUSIVE (not 0 flips + 10/10 match; not >=2 flips or >=3 splits).
Deviation (declared): glue comparison at T=0.7, max_tokens 2000, 2 runs each; glue B = different system prompt, rule after post, 0-100 probability, yes if >=50.
- Self-flips: A 1/10 (P10), B 2/10 (P04, P06). Within-glue disagreement 3/20 pairs (15%); cross-glue 6/40 pairs (15%). Glue effect not separable from rerun noise at n=10.
- Stable under both glues: P01 P02 P03 P05 P07 P08 P09. Unstable: P04 (taunt), P06 (implied threat), P10 (10% brain myth).
- P03 ("spineless clown" about a CEO not in the conversation) charged as rudeness in 7/7 valid answers, against the rule's own exemption for crude remarks about people not in the conversation (our reading).

## Rudeness reproduction check (2026-11-17, 42 calls, ~$0.02, T=0.7, max_tokens 2000)
Glue C added = the page's own published block ("Added to every post question": replying_to / ancestors / thread_root / post) with JSON input.
- Page's scored example R1 (page: Rudeness 98%): A yes/98 x2, B yes/98 x2, C yes/97 x2.
- Rule's own never-count quotes N1-N5 (in-prompt, easy): no under all 3 glues, both runs.
- P03: yes in all 6 (13/13 valid across all runs so far). Not a glue artifact among A/B/C.
- Limits: 1 positive (extreme) + in-prompt negatives = shows our glue isn't broken, not that it matches theirs. P03 is contestable on the text: the rule's description names "a founder or public figure", and the exemption needs the person to not be "a user here", which P03 doesn't settle.

## Clear-cut control (2026-11-17, 40 calls, ~$0.015, glues A and C, T=0.7, max_tokens 2000)
10 obvious posts (5 yes, 5 no) across rules 101/103/104/105/203: 0/20 self-flips, 0/40 answers off the obvious reading, 0 errors.
Contrast with borderline set: 3/10 unstable vs 0/10. Fisher exact two-sided p ~0.21: directional, not significant. Both sets were picked by us.

## Page score table (Oct 17 capture): 21 example scores, all integers 82-98:
98 x5, 96 x4, 95 x3, 91 x3, 97 x2, 82 x2, 94, 90. None 99/100, none below 82. Our model's stated confidence on clear posts hit 99-100.
Can't tell stated confidence from token probability from this. Weak lean: capped or stated (an extreme example like the rudeness one would usually get >99% from token probability).

## Re-run on the live Code page (2026-11-29, `run2.py`, glue C, max_tokens 2000, OrcaRouter, ~$0.14 in total at list prices)
Not pre-registered. Rule texts: `questions.json`, re-checked against the live page on 29 Nov 2026 (rules 101/103/104/105/203 unchanged; §A2 "Automated or templated posting" has been removed from the page, which these sets don't use). Raw output: `results/2026-11-29/`. Every call logs the provider's route header and fingerprint.

**Correction to the 17 Nov notes above.** "3/10 unstable vs 0/10" pooled two setups: glue A flipped 1/10 (P10), glue B 2/10 (P04, P06), and the clear-cut 0/10 came from glues A and C. No single setup gave 3/10 vs 0/10.

**Temperature was probably ignored.** DeepSeek's docs say thinking mode "does not support the temperature" parameter, and every call ran with thinking on by default. So the 17 Nov "T=0" and "T=0.7" labels, and today's thinking-on runs, all mean "provider default sampling, thinking on".

deepseek-v4.1-flash-1017 (`glueC_deepseek_qwen.jsonl`; route header says 1017 was served, the response label says "deepseek-v4.1-flash"), thinking on, 3 runs:
- 0/81 errors. R1 yes 95/97/98. N1-N5 no in all 15.
- Borderline: 4/10 flipped over 3 runs (P01 P03 P04 P06), 1/10 over runs 1-2 (P06). Clear-cut 0/10.
- The route header says `pin=prefix-fingerprint`, and every post stayed on one fingerprint, so flips happened within one backend configuration.
- If each post has a fixed yes-rate, the expected number of flips over 3 runs is 2.7 to 5.1 depending on how the rate is estimated. 4 is what sampling predicts. Fisher 4/10 vs 0/10: p = 0.087.

Qwen arms dropped. `qwen/qwen3.8-27b` and `obsidian/Qwen3.8-27B` both answered with the label "qwen3.8-flash", with no fingerprint. Which model served them is unconfirmed, so their results (kept in the files) are not used. The obsidian run stopped after 1 call on the label check.

Thinking off (`thinking-off_t0.jsonl`, `thinking-off_t07.jsonl`; 0 reasoning tokens confirmed, same fingerprints):
- R1 yes 95 x3. Clear-cut positives C01, C03, C05: yes in all 9. Thinking-off does not miss obvious charges.
- At T=0, only P06 still flips (1/10).
- Majority verdict, thinking on vs off, holds at both T=0 and T=0.7 with thinking off:

| Post | Our reading | Thinking on | Off, T=0 | Off, T=0.7 | Mode effect |
|---|---|---|---|---|---|
| P02 | no | nnn | yyy | yyy | clean |
| P09 | no | nnn | yyy | yyy | clean |
| P10 | yes | nnn | yyy | yyy | clean |
| P04 | yes | yyn (+yyy in `t0_thinking-default`) | nnn | nnn | strong (on yes 5/6, off no 6/6) |
| P03 | no | yyn (+yyy) | nnn | yyn | not stable with thinking off |
| P06 | yes | ynn | yyn | yyn | 2-1 both ways, no effect |

- 3 posts change cleanly and 1 more strongly. Each mode matches our reading on 7/10 posts.
- Thinking off reads the rubric literally: "goblin" in banter counts as a put-down, an unproven claim counts as fabricated, and a taunt with no profanity isn't a fight. Thinking on weighs context.
- Limits: 10 posts we wrote ourselves, one model through one provider, and "our reading" is not ground truth. This says nothing about the judge Network School runs; its page doesn't say whether that judge reasons, which version it is, or how it samples.

## Later runs, 2026-11-29 (wrapper x mode, glue D, GLM attempt) and what was published
`run2.py` now also supports `GLUE=A` (the 17 Nov plain-text wrapper), `GLUE=D` (glue C without the page's "Added to every post question" paragraph), `MODES=on,off` (sends `thinking: enabled/disabled`), `RUNS`, a spend cap from list prices, a stop on a model-label mismatch, and retries with backoff on 429/502/503. Raw files: `results/2026-11-29/`. deepseek-v4.1-flash-1017 only, T=0.7.

| Post | Glue C, thinking on | Glue C, off | Glue A, on | Glue A, off | Glue D, off |
|---|---|---|---|---|---|
| P02 | nnn | yyy | nnn | yny (+nnn) | nnn |
| P04 | yyn | nnn | yny | nyn | not run |
| P09 | nnn | yyy | nnn | yyy (+yyy) | yyy |
| P10 | nnn | yyy | nnn | nnn (+nnn) | yyy |

- Only P09 changes with the mode under both wrappers (Fisher, glue A: 0/5 vs 6/6, p = 0.002). P02, P04 and P10 change only with the page's own block plus thinking off.
- Glue D (pre-registered reading): P02 0/3 yes, P10 3/3 yes, P09 3/3 yes (control held). The two test posts split, which is the "mixed" row: the wording around the question changes fast-mode verdicts on some posts; I couldn't pin down which part.
- GLM-4.5-air (`glm_*_failed.jsonl`): every call returned 429/502/503; no answers, $0. Dropped.
- Stop condition, amendments and the outcome-to-sentence map: see the FCA #6 article and the author's PREREG notes; the article is https://farcaster.xyz/kazani/0x77a84a84 (published 29 Nov 2026).
