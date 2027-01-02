"""What verb-garden's tests start from (flowerbox/docs/testing.md)."""

import pytest


@pytest.fixture
def baseline():
    """Reverb only, plate, the shortest decay, full bass and treble, no
    pre-delay, damping at noon."""
    return {"fx": "on", "type": "plate",
            "tight": 0.0, "predelay": 0.0, "decay": 0.0, "damping": 0.5, "tone": 1.0, "mix": 1.0}
