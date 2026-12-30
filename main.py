"""Entry point for Taptory — Educational Keyboard Event Monitoring System.

Run directly from VS Code or terminal:
    python main.py
"""

from app import TaptoryApp


def main() -> None:
    app = TaptoryApp()
    app.run()


if __name__ == "__main__":
    main()
