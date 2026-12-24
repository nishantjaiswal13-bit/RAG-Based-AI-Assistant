"""Launch the RAG-Based Desktop AI Assistant."""
from __future__ import annotations

import logging
import sys
from tkinter import messagebox

from config.settings import configure_logging, initialise_environment, settings


def main() -> int:
    initialise_environment()
    configure_logging()
    logger = logging.getLogger(__name__)
    logger.info("Starting %s", settings.app_name)
    try:
        from app.gui import AssistantApp
        from rag.pipeline import RAGPipeline
        app = AssistantApp(RAGPipeline(settings), settings)
        app.mainloop()
        return 0
    except Exception as exc:
        logger.exception("Application failed to start")
        try:
            messagebox.showerror(settings.app_name, f"The application could not start. See logs/app.log for details.\n\n{exc}")
        except Exception:
            print(f"Startup error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
