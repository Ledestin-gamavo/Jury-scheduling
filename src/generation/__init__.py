"""Génération d'instances v4.0 solvables par construction (témoin planté)."""

from .instance_generator import GeneratedInstance, generate_instance
from .profiles import SIZES, VARIANTS, SizeProfile, VariantProfile

__all__ = [
    "GeneratedInstance",
    "generate_instance",
    "SIZES",
    "VARIANTS",
    "SizeProfile",
    "VariantProfile",
]
