"""s2turb: Sentinel-2 turbidity / TSS retrieval with honest validation."""
__version__ = "0.1.0"
from .data import load_matchups, SYNTHETIC_WARNING
from .models import MODELS, evaluate_models
from .synthetic import make_synthetic_matchups
