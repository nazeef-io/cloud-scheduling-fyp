import sys


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("--cli", "-c", "--demo"):
        from quick_demo import main as run_demo
        run_demo()
    else:
        from src.gui.app import launch_gui
        launch_gui()


if __name__ == "__main__":
    main()
