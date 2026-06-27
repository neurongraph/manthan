import argparse


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="manthan",
        description="AI engineering maturity self-assessment tool",
    )
    parser.add_argument(
        "--prepare",
        action="store_true",
        help="Run the author-only prepare phase to generate the assessment sidecar",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force regeneration, ignoring any existing sidecar checkpoint",
    )
    args = parser.parse_args()

    if args.prepare:
        from manthan.prepare import run_prepare
        run_prepare(force=args.force)
    else:
        from manthan.tui.app import run_app
        run_app()


if __name__ == "__main__":
    main()
