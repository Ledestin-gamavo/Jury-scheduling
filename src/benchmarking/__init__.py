"""Outils de benchmark et de synthèse.

* :mod:`.campaign` / :mod:`.campaign_report` : campagne **conforme au
  protocole** (budget commun, graines 0–4, export, validation officielle des
  fichiers, journal par exécution). C'est l'outil des résultats finaux.
* :class:`BenchmarkRunner` : comparaison rapide en mémoire (diagnostic).
"""
from .benchmark_runner import BenchmarkConfig, BenchmarkResult, BenchmarkRunner
from .campaign import METHODS, CampaignConfig, MethodOutcome, environment_info, run_campaign
from .campaign_report import campaign_markdown, write_campaign_report
from .performance_report import PerformanceReport, summarize_results
from .result_logger import ResultLogger

__all__ = [
    "BenchmarkConfig", "BenchmarkResult", "BenchmarkRunner",
    "CampaignConfig", "MethodOutcome", "METHODS", "environment_info", "run_campaign",
    "campaign_markdown", "write_campaign_report",
    "PerformanceReport", "ResultLogger", "summarize_results",
]
