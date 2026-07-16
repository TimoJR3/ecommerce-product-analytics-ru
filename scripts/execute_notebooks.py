from pathlib import Path

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor

PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = [
    PROJECT_ROOT / "notebooks/01_product_analysis.ipynb",
    PROJECT_ROOT / "notebooks/03_data_quality.ipynb",
    PROJECT_ROOT / "notebooks/02_propensity_model.ipynb",
]


def execute_notebook(path: Path) -> None:
    notebook = nbformat.read(path, as_version=4)
    processor = ExecutePreprocessor(timeout=900, kernel_name="python3")
    processor.preprocess(notebook, {"metadata": {"path": str(PROJECT_ROOT)}})
    nbformat.write(notebook, path)


if __name__ == "__main__":
    for notebook_path in NOTEBOOKS:
        execute_notebook(notebook_path)
