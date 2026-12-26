"""What verb-garden's tests start from (flowerbox/docs/testing.md)."""

import pytest


@pytest.fixture
def baseline():
    """Reverb only, plate, the shortest decay, full bass and treble, level
    at noon (0 dB), pre-delay off."""
    return {"fx": "on", "type": "plate", "pre": "off",
            "level": 0.5, "mix": 1.0, "decay": 0.0, "tight": 0.0, "predelay": 0.5, "tone": 1.0}
