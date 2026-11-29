# network-code-rerun

Can Farcaster's Network Code be re-run from its public page alone?

On 21 Oct 2026, asked to see "the scoring and what contributed to being in the list", the @farcaster account replied that "the full scoring info is on this page, including the prompts used" (https://farcaster.xyz/~/code). This repo re-runs those published questions on an open-weights model and records every place where I had to guess.

Everything here is small and cheap: 162 model calls, about $0.08 in total.

## What's here

| Path | What |
|---|---|
| `run.py` | The harness. One rule question per post, one model call each. |
| `run2.py` | 29 Nov 2026 harness: glue C (the page's own input block), glue A (17 Nov wrapper), glue D (glue C without the "Added to every post question" paragraph), `MODES=on,off` for thinking, a spend cap, a stop on a model-label mismatch, and backoff on 429/502/503. Usage is in its header. Results are in `results/2026-11-29/` and `RESULTS.md`. |
| `questions.json` | The 24 "Asked of the model" questions, copied verbatim from https://farcaster.xyz/~/code. Unchanged between the 17 Oct 2026 capture and a re-capture on 17 Nov 2026. The text belongs to its authors. |
| `sets/borderline.json` | 10 made-up posts written to sit near a rule's "doesn't count" line. |
| `sets/clear.json` | 10 made-up clear-cut posts (5 obvious yes, 5 obvious no). |
| `sets/rudeness.json` | A pointer to the page's own scored rudeness example (R1: source, format and SHA-256 of its text, not the text), five "never counts" quotes taken from the rudeness question itself, and borderline post P03. |
| `results/` | Every raw response (`.jsonl`, one line per call, with token usage) and run log. |
| `PREREG.md` | The pilot's rules, as written before its first call (unchanged since; it still says `posts.json`, now `sets/borderline.json`). |
| `RESULTS.md` | Results and declared deviations, appended after each run. |

`our_reading` in the post sets is my own reading of each post. It is not ground truth, and nothing here scores the model against it as if it were.

## Run it

Python 3 standard library only. The harness talks to any OpenAI-compatible endpoint; the runs here used OrcaRouter.

```
export ORCAROUTER_API_KEY=...        # your own key
GLUE=C MAXTOK=2000 python3 run.py questions.json sets/clear.json out.jsonl 2 0.7
```

Arguments: questions file, post set, output file, runs per temperature, comma-separated temperatures. Add `--dry` to print the first prompt without calling anything.

R1 is not stored in this repo. It is a real post the Code page quotes without its author, and I don't want this repo to be a trail back to that author. To re-run it, copy the example's text from the Code page into `local_posts.json` as `{"R1": "<text>"}` (gitignored), formatted as `post_format` in the set says. The harness checks it against `post_sha256` (`34846c90c3841b04b5d65193a664db5aab32948ce970c8d0f6b0cd7e9cf27eed`) and skips R1 if it's missing or doesn't match. The model's stated reasons for R1 in `results/rude_*.jsonl` quoted the text, so they are redacted; its answers and scores are kept. `GLUE` picks the setup (A, B or C, below); `MAXTOK` is the output token cap.

Model: `deepseek/deepseek-v4.1-flash-1017`, the dated 17 Oct 2026 snapshot of DeepSeek V4.1 Flash (open weights, MIT, Hugging Face `deepseek-ai/DeepSeek-V4.1-Flash-1017`). It is not Network School's model. Their page says "an open weights AI model" and doesn't name it.

## The three setups ("glue")

The page publishes the questions and one block added to every post question (the post is given as `post`, with `replying_to`, `ancestors` and `thread_root` as context). It doesn't publish the system prompt, the output format, what the % score is, the cutoff for a charge, or the thinking mode, temperature and token budget. So any re-run has to choose those. I tried three:

- **A**: my own system prompt; rule question first, then the thread and the post; answer as JSON yes/no plus a 0-100 confidence.
- **B**: a different system prompt ("trust-and-safety reviewer"); the post first, then the rule; answer as a 0-100 probability, counted as yes at 50 or above.
- **C**: the page's own published input block, with the post and its context as JSON fields (`thread_root`, `ancestors`, `replying_to`, `post`); answer as JSON yes/no plus confidence.

## Deviations from the pre-registration

**What you can and can't verify.** PREREG.md was written before the pilot's first call (local file times: rules 16:44 IST, first results 16:51 IST on 17 Nov 2026). But this repo's first commit was made after all 162 calls, so nothing here independently timestamps the rules before the results. Treat "written first" as my statement, not a proof. It covers the pilot only: the later runs (glue B and C, the rudeness check, the clear-cut control) had no rules written before they ran. Next time the rules get committed and pushed before any call.

Three things changed after the first run, and each is declared in RESULTS.md:

1. **The 400-token cap was a mistake.** The pre-registered pilot (setup A, `results/pilotA.jsonl`) capped output at 400 tokens. Thinking mode was on by the provider's default, and 6 of 40 calls spent the whole budget thinking and returned no answer. The pilot is reported as it ran, failures included.
2. **Later runs used a 2,000-token cap** (`glueA2k`, `glueB`, `rude_*`, `clear_*`), with no failures. These runs were not in the pre-registration.
3. **Setups B and C were added after the pilot.** B to test whether a different but reasonable setup moves verdicts; C after I found the page's published input block, which I had missed when writing the pre-registration.

## Results in short

- **Their example reproduces.** All three setups give the page's scored rudeness example (page: 98%) a yes at 97-98, and say no to all five "never counts" quotes. That is one scored example; the quotes are printed inside the question, so they are easy.
- **Clear posts are stable.** 10 clear-cut posts, setups A and C, two runs each: 0 of 20 pairs flipped, 0 of 40 answers went against the obvious reading.
- **Some borderline posts are not.** 3 of the 10 borderline posts changed answer between runs or between setups A and B. Both sets were written by me, and 3/10 vs 0/10 is not statistically significant (Fisher exact, p about 0.21).
- **Changing the setup moved verdicts about as much as re-running.** 15% of same-setup pairs disagreed and 15% of cross-setup pairs did, on 10 posts. Too few posts to tell the two apart.
- **Unstated settings can drop verdicts.** With thinking on by default, the 400-token cap lost 15% of verdicts, and temperature 0 still flipped 2 of 8 comparable answers.
- **The page's scores don't say what they are.** Its example scores are whole numbers from 82 to 98, none 99 or 100. That can't settle whether a score is the model's stated confidence or a token probability.

## Limits

Small, hand-written post sets; one model; one provider. This tests whether the published text is enough to re-run the moderation, not whether Network School's moderator is right or wrong about anyone. No real account's flagged posts are stored here. The one real example the page publishes is referenced by hash only.

## License

Code: MIT (see LICENSE). The questions and the quoted example are from https://farcaster.xyz/~/code and remain their authors'.
