"""GUI package."""


def __getattr__(name: str):
    if name in ("CloudSchedulerGUI", "launch_gui"):
        from src.gui.app import CloudSchedulerGUI, launch_gui
        mapping = {"CloudSchedulerGUI": CloudSchedulerGUI, "launch_gui": launch_gui}
        return mapping[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["CloudSchedulerGUI", "launch_gui"]
