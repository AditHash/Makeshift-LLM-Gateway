"""Manual/pytest checks that call the real provider APIs.

Once GroqAdapter/MistralAdapter/GeminiAdapter are implemented, add checks
here that build a UnifiedRequest, run adapter.call(...), and confirm the
UnifiedResponse looks right for each provider. Compare against the raw
output of the matching script in src/experiments/ as ground truth.
"""
