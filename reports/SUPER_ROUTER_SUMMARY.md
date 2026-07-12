# Super Router Summarization Report

The extractive first-sentence engine accepted 296/296 validation tasks with 100% accepted
precision and zero false accepts. It requires an explicit extractive instruction, finds a
literal sentence boundary, and verifies the word limit before acceptance.

Unrestricted abstractive summarization, semantic compression, and unsupported implicit
constraints are not accepted locally. They remain remote-fallback work.
