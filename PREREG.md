# Pilot pre-registration (written 2026-11-17, before any call)
Model: deepseek/deepseek-v4.1-flash-1017 via OrcaRouter (open weights, HF deepseek-ai/DeepSeek-V4.1-Flash-1017, MIT).
Glue (ours, not Network School's): system prompt in run.py; one rule question per post; parent post shown as "Thread as the model read it"; JSON yes/no + confidence; max_tokens 400.
Thinking mode: provider default (not set). Record reasoning tokens from usage to see whether it thought.
Temperatures: 0 and 0.7. Two runs each = 40 calls.
"our_reading" in posts.json = the authors' reading, NOT ground truth.
Read-outs: (1) self-flips per temperature (run 1 vs run 2); (2) matches with our reading.
Pre-set calls:
- "Variance angle may be dead" only if, at T=0.7, 0/10 self-flips AND 10/10 match our reading.
- "Alive, worth the full harness" if at T=0.7 >= 2/10 self-flip, OR the model splits from our reading on >= 3/10 (flagged as possibly our labels, not the questions).
- Anything between: inconclusive; 10 posts can't separate it.
