"""Entry point for MindShift 2.0."""

from core.game import GameApp


def main() -> None:
    app = GameApp()
    app.run()


if __name__ == "__main__":
    main()