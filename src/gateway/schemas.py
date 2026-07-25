from pydantic import BaseModel


class UnifiedRequest(BaseModel):
    """The gateway's internal request shape — every adapter translates to/from this.

    TODO: define the fields. Look at the three raw calls in src/experiments/
    (gemini_test.py, groq_test.py, mistral_test.py) and figure out which
    params are common to all three (those become required/default fields)
    vs. provider-specific (decide: optional passthrough, or skip for v1).
    """


class UnifiedResponse(BaseModel):
    """What every adapter normalizes a provider's raw response into.

    TODO: define the fields. Start minimal (e.g. just the generated text
    and which model produced it) — you can add usage/token accounting later
    once you build cost tracking.
    """
