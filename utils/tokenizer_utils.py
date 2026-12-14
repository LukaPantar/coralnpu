r"""Utilities for converting SentencePiece tokenizers for SentencePiece Lite.

Examples:
    python tokenizer_utils.py                   # use the default paths
    python tokenizer_utils.py --input model.spiece --output model.spm.fb
"""

import argparse
import os

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
# Relative to the current working directory
MODELS_FPATH = "./tests/cocotb/tutorial/tfmicro/models"

TOKENIZER_FPATH = os.path.join(MODELS_FPATH, "SP_Tokenizer.spiece")
OUTPUT_FPATH = os.path.join(MODELS_FPATH, "SP_Tokenizer.spm.fb")


# --------------------------------------------------------------------------- #
# SentencePiece: convert
# --------------------------------------------------------------------------- #
def convert_to_flatbuffer(input_path=TOKENIZER_FPATH, output_path=OUTPUT_FPATH):
    """Convert a SentencePiece model to the SentencePiece Lite flatbuffer format."""
    import sentencepiece as spm

    input_path = os.path.expanduser(input_path)
    output_path = os.path.expanduser(output_path)
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Tokenizer not found: {input_path}")

    spm.convert_to_flatbuffer(model_file=input_path, output_file=output_path)
    print(f"Converted {input_path} to {output_path}")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--input", dest="input_path", default=TOKENIZER_FPATH)
    parser.add_argument("--output", dest="output_path", default=OUTPUT_FPATH)
    return parser


def main():
    args = build_parser().parse_args()
    convert_to_flatbuffer(args.input_path, args.output_path)


if __name__ == "__main__":
    main()