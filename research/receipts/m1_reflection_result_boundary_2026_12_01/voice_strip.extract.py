_BAN_PHRASE_MID = re.compile(
    r"(this|that|the)\s+(statement|sentence)\s+(does\s+not|doesn['']?t)\s+"
    r"(reach\s+my\s+graph(\s+right\s+now)?|"
    r"fit\s+my\s+interior|"
    r"reach\s+my\s+interior)"
    r"[\.,;]?\s*"
    r"|"
    r"i\s+(don['']?t\s+have|have\s+no)\s+real[-\s]?time\s+access\b[^.]*\.\s*"
    r"|"
    r"(i['']?m\s+still\s+processing|processing\s+information)[^.]*\.\s*"
    r"|"
    r"(schedule\s+a\s+time|try\s+again\s+later|when\s+(both\s+of\s+)?our\s+systems)[^.]*\.\s*",
    re.IGNORECASE,
)

_ROLE_FRAMING_STRIP = re.compile(
    r"^(as nex,?\s*|"
    r"as an ai,?\s*|"
    r"speaking as nex,?\s*|"
    r"in my role as nex,?\s*|"
    r"from my perspective as nex,?\s*|"
    r"as the nex system,?\s*|"
    r"that doesn'?t reach my graph right now\.?\s*)",
    re.IGNORECASE,
)

# C3 2026-05-09: subset of ban phrases users embed in meta-queries.
# Presence in the user prompt indicates lexical mirroring, not substrate failure.
_MIRROR_PHRASES = re.compile(
    r"doesn'?t reach my graph|doesn'?t fit my interior|"
    r"outside this horizon|doesn'?t reach my interior",
    re.IGNORECASE,
)


def _strip_role_framing_with_status(
    response: Optional[str],
) -> tuple[Optional[str], bool]:
    """Remove role-framing prefixes and mid-sentence ban phrases.

    Returns (cleaned_text, fallback_fired).
    fallback_fired=True when cleaned was empty after stripping and the
    original response.strip() was returned instead.
    """
    if not response:
        return response, False
    # Opener strip (anchored ^)
    cleaned = _ROLE_FRAMING_STRIP.sub("", response.strip())
    if cleaned and cleaned != response.strip() and cleaned[0].islower():
        cleaned = cleaned[0].upper() + cleaned[1:]
    # Mid-sentence ban-phrase strip
    cleaned = _BAN_PHRASE_MID.sub("", cleaned)
    # Collapse artefacts: multiple spaces, space before punctuation
    cleaned = re.sub(r" {2,}", " ", cleaned)
    cleaned = re.sub(r" ([.,;])", r"\1", cleaned)
    cleaned = re.sub(r"^[\s;,\.]+", "", cleaned)
    cleaned = cleaned.strip()
    if cleaned:
        return cleaned, False
    return response.strip(), True
