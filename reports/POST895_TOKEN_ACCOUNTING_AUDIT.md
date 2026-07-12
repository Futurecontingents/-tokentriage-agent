# Token Accounting Audit

Hidden 6,033 versus estimate 3,804 is +2,229 (+58.6%). Reproduced A0 split: 8814 prompt and 3962 completion tokens. No reasoning tokens were reported and calls equaled tasks. Independent logic showed model wrapper/tokenizer sensitivity: MiniMax 4645 prompt tokens versus Kimi 1618 on the same 32 prompts. Longer hidden prompts and MiniMax-specific tokenization/wrappers plausibly explain most of the gap; retries, duplicated calls, and exposed reasoning do not. Competition accounting uncertainty remains.
