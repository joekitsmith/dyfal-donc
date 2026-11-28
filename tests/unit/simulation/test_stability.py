import pytest

from simulation.errors import SimulationError
from simulation.stability import StabilityUpdate


class TestStabilityUpdate:
    @pytest.mark.parametrize(
        ("update", "message"),
        (
            ({"initial_days": 0}, "Initial stability must be positive"),
            ({"gain_scale": -1}, "gain settings must not be negative"),
            ({"gain_steepness": -1}, "gain settings must not be negative"),
            ({"gain_decay": -1}, "gain settings must not be negative"),
            ({"max_gain": -1}, "Maximum gain must not be negative"),
            ({"failure_keeps": 0}, "Failure keeps must be between 0 and 1"),
            ({"failure_keeps": 1}, "Failure keeps must be between 0 and 1"),
        ),
    )
    def test_invalid_values_are_rejected(
        self, update: dict[str, float], message: str
    ) -> None:
        with pytest.raises(SimulationError, match=message):
            StabilityUpdate(**update)
