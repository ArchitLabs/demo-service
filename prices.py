"""Claude API list prices, USD per million tokens, for the session's cost line.
Read on the Pricing page and on What's new in Claude Opus 5.5
(platform.claude.com/docs), 4 Dec 2026. With an API key, Claude Code writes
the prompt cache with the 5-minute lifetime (Agent SDK docs, Track cost)."""

PRICES_DATE = "4 Dec 2026"

#          model:        input, 5m cache write, cache read, output
PRICES = {"claude-opus-5-5": (4.00, 5.00, 0.20, 20.00)}


def cost_usd(model: str, use: dict) -> float | None:
    """One model's spend from Claude Code's per-model usage; None if unpriced."""
    price = next((p for name, p in PRICES.items() if model.startswith(name)), None)
    if price is None:
        return None
    tokens = (use.get("inputTokens", 0), use.get("cacheCreationInputTokens", 0),
              use.get("cacheReadInputTokens", 0), use.get("outputTokens", 0))
    return sum(t * p for t, p in zip(tokens, price)) / 1_000_000
