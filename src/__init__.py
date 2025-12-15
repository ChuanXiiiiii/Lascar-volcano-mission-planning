"""
Lascar Volcano Mission Planning Package

Autonomous path planning algorithms for volcanic gas sampling.
"""

__version__ = "1.0.0"
__author__ = "Ziyan Lei"
__email__ = "your.email@bristol.ac.uk"

from .arc_scanning import arc_scanning_planner
from .layered_spiral import layered_spiral_planner

__all__ = ['arc_scanning_planner', 'layered_spiral_planner']
