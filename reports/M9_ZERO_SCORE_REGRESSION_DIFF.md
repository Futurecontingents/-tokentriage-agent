# M9 Runtime Regression Diff

Compared with the prior output-safe/C0 integration path, M9 added a mandatory
production registry intersection. That is correct authorization behavior, but
the new boundary received a comma-only parsed value. The prior path selected
from the raw allowlist; M9 instead failed closed after a malformed split. This
changed a valid runner formatting variation into universal remote suppression.

The repair is intentionally limited to normalization before the existing M9
intersection. It does not copy older model-selection behavior, loosen the
registry, change prompts, reassign models, or alter provider endpoint/payload
format. The second change finalizes pending rows under the already-existing
durable checkpoint lifecycle, making a degraded batch observable without
changing public row keys.
