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
    args = parser.parse_args()

    if args.prepare:
        from manthan.prepare import run_prepare
        run_prepare()
    else:
        from manthan.tui.app import run_app
        run_app()


if __name__ == "__main__":
    main()
