"""Experiments runner package."""


def __getattr__(name: str):
    if name == "ExperimentRunner":
        from src.experiments.runner import ExperimentRunner
        return ExperimentRunner
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["ExperimentRunner"]
