r"""Utilities for downloading, exporting, unpacking, inspecting and visualizing LiteRT / TFLite LLMs.

Gated Hugging Face models need a token:
    export HF_TOKEN="your_huggingface_token"

Examples:
    python extract_tf_ops.py download
    python extract_tf_ops.py export
    python extract_tf_ops.py unpack ~/Prejemi/gemma3-270m-it-q8.litertlm
    python extract_tf_ops.py info
    python extract_tf_ops.py visualize model.tflite
    python extract_tf_ops.py ops path/to/model.tflite
"""

import argparse
import os
import shutil
import subprocess
from pathlib import Path

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
FILE_FPATH = os.path.dirname(os.path.abspath(__file__))
MODELS_FPATH = os.path.join(FILE_FPATH, "Models")

MODEL_ID = "google/gemma-3-270m"
MODEL_NAME = MODEL_ID.split("/")[-1]

DOWNLOAD_DIR = os.path.join(MODELS_FPATH, MODEL_NAME)
EXPORT_DIR = os.path.join(MODELS_FPATH, f"{MODEL_NAME}-litertlm")
UNPACK_DIR = os.path.join(MODELS_FPATH, f"{MODEL_NAME}-unpacked")


# --------------------------------------------------------------------------- #
# Hugging Face: download
# --------------------------------------------------------------------------- #
def download_model(model_id=MODEL_ID, download_dir=DOWNLOAD_DIR):
    """Download a model repository from Hugging Face. Returns True on success."""
    from huggingface_hub import snapshot_download

    print(f"Downloading {model_id}...")
    try:
        snapshot_download(
            repo_id=model_id,
            local_dir=download_dir,
            token=os.getenv("HF_TOKEN"),
        )
    except Exception as e:
        print(f"\nDownload failed: {e}")
        return False

    print("\nDownload completed successfully!")
    print(f"Model saved to: {os.path.abspath(download_dir)}")
    return True


# --------------------------------------------------------------------------- #
# LiteRT-Torch: export
# --------------------------------------------------------------------------- #
def export_litertlm(model_id=MODEL_ID, output_dir=EXPORT_DIR):
    """Export a HF LLM to LiteRT-LM format (requires litert-torch-nightly)."""
    from litert_torch.generative.export_hf import export

    os.makedirs(output_dir, exist_ok=True)
    export.export(model=model_id, output_dir=output_dir)
    print(f"Exported {model_id} to {output_dir}")


# --------------------------------------------------------------------------- #
# LiteRT-LM bundle: unpack
# --------------------------------------------------------------------------- #
def unpack_litertlm(input_path, output_dir=UNPACK_DIR):
    """Unpack a .litertlm bundle (TFLite model, tokenizer, ...) into output_dir.

    Equivalent to:
        uvx litert-lm-builder unpack --input <input_path> --output <output_dir>
    Returns the list of .tflite files found in the output directory.
    """
    input_path = os.path.expanduser(input_path)
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Bundle not found: {input_path}")
    if shutil.which("uvx") is None:
        raise RuntimeError("'uvx' not found. Install uv: https://docs.astral.sh/uv/")

    os.makedirs(output_dir, exist_ok=True)
    subprocess.run(
        [
            "uvx", "litert-lm-builder", "unpack",
            "--input", input_path,
            "--output", output_dir,
        ],
        check=True,
    )

    tflite_files = find_tflite_models(output_dir)
    print(f"Unpacked {input_path} to {output_dir}")
    for path in tflite_files:
        print(f"  TFLite model: {path}")
    return tflite_files


def find_tflite_models(directory):
    """Return all .tflite files under directory, sorted by path."""
    return sorted(str(p) for p in Path(directory).rglob("*.tflite"))


# --------------------------------------------------------------------------- #
# Transformers: model info
# --------------------------------------------------------------------------- #
def print_model_info(model_id=MODEL_ID):
    """Load the model with transformers and print its architecture."""
    from transformers import AutoModelForCausalLM

    model = AutoModelForCausalLM.from_pretrained(model_id)
    print(model)


# --------------------------------------------------------------------------- #
# Model Explorer: visualization
# --------------------------------------------------------------------------- #
def visualize_model(model_path):
    """Open a model file in Model Explorer."""
    import model_explorer

    model_explorer.visualize(model_path)


# --------------------------------------------------------------------------- #
# TFLite: operator inspection
# --------------------------------------------------------------------------- #
def load_interpreter(model_path):
    """Create a LiteRT interpreter with tensors allocated."""
    from ai_edge_litert.interpreter import Interpreter

    interpreter = Interpreter(model_path)
    interpreter.allocate_tensors()
    return interpreter


def get_ops(interpreter):
    """Return the list of op detail dicts (uses a private interpreter API)."""
    return interpreter._get_ops_details()


def get_unique_op_names(ops):
    """Return the sorted unique operator names."""
    return sorted({op["op_name"] for op in ops})


def print_unique_ops(ops):
    """Print the unique operator names, one per line."""
    print("Unique operators:")
    for name in get_unique_op_names(ops):
        print(name)


def print_ops_details(ops):
    """Print every operator with its input / output tensor indices."""
    print("Operators in model:")
    for op in ops:
        print(
            f'{op["op_name"]:30s} '
            f'inputs={op["inputs"]} '
            f'outputs={op["outputs"]}'
        )


def inspect_tflite_ops(model_path):
    """Load a TFLite model and print its operator details and unique ops."""
    ops = get_ops(load_interpreter(model_path))
    print_ops_details(ops)
    print()
    print_unique_ops(ops)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("download", help="Download a model from Hugging Face")
    p.add_argument("--model-id", default=MODEL_ID)
    p.add_argument("--download-dir", default=DOWNLOAD_DIR)

    p = sub.add_parser("export", help="Export a HF model to LiteRT-LM")
    p.add_argument("--model-id", default=MODEL_ID)
    p.add_argument("--output-dir", default=EXPORT_DIR)

    p = sub.add_parser("unpack", help="Extract the TFLite model from a .litertlm bundle")
    p.add_argument("input_path", help="Path to the .litertlm file")
    p.add_argument("--output-dir", default=UNPACK_DIR)

    p = sub.add_parser("info", help="Print the transformers model architecture")
    p.add_argument("--model-id", default=MODEL_ID)

    p = sub.add_parser("visualize", help="Open a model in Model Explorer")
    p.add_argument("model_path")

    p = sub.add_parser("ops", help="List operators in a .tflite model")
    p.add_argument("model_path", help="Path to the .tflite file")

    return parser


def main():
    args = build_parser().parse_args()

    if args.command == "download":
        download_model(args.model_id, args.download_dir)
    elif args.command == "export":
        export_litertlm(args.model_id, args.output_dir)
    elif args.command == "unpack":
        unpack_litertlm(args.input_path, args.output_dir)
    elif args.command == "info":
        print_model_info(args.model_id)
    elif args.command == "visualize":
        visualize_model(args.model_path)
    elif args.command == "ops":
        inspect_tflite_ops(args.model_path)


if __name__ == "__main__":
    main()