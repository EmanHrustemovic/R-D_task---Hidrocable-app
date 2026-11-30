from core.data_loader import load_boulders, inspect_boulders


def main() -> None:
    try:
        boulders = load_boulders()
        inspect_boulders(boulders)
    except Exception as exc:
        print(f" Error: {exc}")


if __name__ == "__main__":
    main()
