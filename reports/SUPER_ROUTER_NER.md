# Super Router NER Report

The source-span email/URL engine accepted 400/400 validation tasks with 100% accepted
precision and zero false accepts. It verifies that every emitted string is an exact source
substring and preserves source order.

Person, organization, location, nested-entity, and statistical NER are not promoted in
this implementation. Those families require additional independent validation and
currently abstain or escalate.
