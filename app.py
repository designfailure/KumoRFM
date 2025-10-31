#!/usr/bin/env python3
"""
KumoRFM Agent - Main Entry Point

Launch the Gradio-based KumoRFM Agent application.
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.ui.gradio_app import GradioKumoRFMApp
from src.utils.config import config
from src.utils.logger import app_logger as logger


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="KumoRFM Agent - RF Management Assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                          # Launch with default settings
  %(prog)s --port 8080              # Launch on port 8080
  %(prog)s --share                  # Create public share link
  %(prog)s --dev                    # Development mode (auto-reload)
        """,
    )

    parser.add_argument(
        "--host",
        type=str,
        default=None,
        help=f"Server host (default: {config.gradio.server_name})",
    )

    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help=f"Server port (default: {config.gradio.server_port})",
    )

    parser.add_argument(
        "--share", action="store_true", help="Create public share link"
    )

    parser.add_argument(
        "--dev", action="store_true", help="Development mode (auto-reload)"
    )

    parser.add_argument(
        "--no-connect",
        action="store_true",
        help="Don't attempt to connect to device on startup",
    )

    return parser.parse_args()


def main():
    """Main entry point"""
    args = parse_args()

    # Print banner
    print(
        """
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║         🛰️  KumoRFM Agent Assistant 🛰️              ║
    ║                                                       ║
    ║     Inteligentni agent za upravljanje RF sistemov    ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """
    )

    logger.info("Starting KumoRFM Agent Application...")
    logger.info(f"Configuration: {config.to_dict()}")

    try:
        # Create and launch app
        logger.info("Creating Gradio application...")
        app = GradioKumoRFMApp()

        logger.info("Launching application...")

        # Launch parameters
        launch_params = {
            "server_name": args.host or config.gradio.server_name,
            "server_port": args.port or config.gradio.server_port,
            "share": args.share or config.gradio.share,
        }

        # Add auth if configured
        if config.gradio.auth and config.gradio.username and config.gradio.password:
            launch_params["auth"] = (config.gradio.username, config.gradio.password)
            logger.info("Authentication enabled")

        # Add auto-reload in dev mode
        if args.dev:
            logger.info("Development mode enabled")
            # Gradio doesn't have native auto-reload, but we log it
            print("\n⚠️  Development mode: Manual restart required for code changes\n")

        # Launch
        app.launch(**launch_params)

    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        print("\n\nShutting down gracefully...")
    except Exception as e:
        logger.error(f"Error running application: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
        sys.exit(1)
    finally:
        logger.info("Application shutdown complete")


if __name__ == "__main__":
    main()
