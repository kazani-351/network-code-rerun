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
