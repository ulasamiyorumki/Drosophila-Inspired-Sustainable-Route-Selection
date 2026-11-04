"""
Parameter Registry Module for M1 CX Models
Drosophila-Inspired Sustainable Route Selection Project
"""

import json
from pathlib import Path
from typing import Dict, Any


def get_config_path() -> Path:
    return Path(__file__).resolve().parent / "m1_parameters.json"


def load_m1_parameters() -> Dict[str, Any]:
    """Load the full M1 parameter registry with metadata, tags, and citations."""
    cfg_file = get_config_path()
    with open(cfg_file, "r", encoding="utf-8") as f:
        return json.load(f)


def get_m1_default_values() -> Dict[str, Any]:
    """Extract flat dictionary of parameter values for model instantiation."""
    data = load_m1_parameters()
    params = data.get("parameters", {})
    return {k: v["value"] for k, v in params.items()}
