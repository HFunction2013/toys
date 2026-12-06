import argparse
import os
from opencc import OpenCC

def main():
    parser = argparse.ArgumentParser(
        description="Convert Simplified Chinese to Traditional Chinese."
    )

    parser.add_argument(
        "input",
        help="Input file"
    )

    parser.add_argument(
        "output",
        nargs="?",
        default=None,
        help="Output file (default: input_converted.*)"
    )

    parser.add_argument(
        "-c", "--config",
        default="s2t",
        help="OpenCC config (default: s2t)"
    )

    parser.add_argument(
        "--replace",
        action="store_true",
        help="Overwrite existing output file"
    )

    args = parser.parse_args()

    if args.output is None:
        base, ext = os.path.splitext(args.input)
        args.output = f"{base}_converted{ext}"

    if os.path.exists(args.output) and not args.replace:
        parser.error(
            f"Output file already exists: {args.output} "
            "(use --replace to overwrite)"
        )

    cc = OpenCC(args.config)

    with open(args.input, "r", encoding="utf-8") as f:
        text = f.read()

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(cc.convert(text))

    print(f"Convert finished: {args.input} -> {args.output}")

if __name__ == "__main__":
    main()