
import json
from pathlib import Path

from bkt_model import BKTParams


CONFIG_PATH = (
    Path(__file__).resolve().parents[1]
    / "config"
    / "bkt_independent_selected_params.json"
)


def load_fitted_bkt_params():
    """Load BKT parameters selected using validation log-loss."""

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Fitted BKT configuration not found: {CONFIG_PATH}"
        )

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        config = json.load(file)

    parameters = config["selected_parameters"]

    required = {"p_init", "p_learn", "p_guess", "p_slip"}

    if set(parameters) != required:
        raise ValueError(
            "BKT configuration must contain exactly: "
            + ", ".join(sorted(required))
        )

    return BKTParams(**parameters)
