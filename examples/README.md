# Examples

## Notebooks

| Notebook | Needs | Shows |
| --- | --- | --- |
| [`notebooks/explore_coco_sample.ipynb`](notebooks/explore_coco_sample.ipynb) | `pip install pillow matplotlib` | Load the COCO sample in `samples/`, draw layout boxes, read the text of every region |

## SDK preview scripts

These scripts use the Python SDK preview in `src/`, which is planned for the next phase
and not yet on PyPI. Install it from a clone of this repository first:

```bash
pip install -e .
```

Each script runs against `sample-layout-export.json` in this directory.

## About the sample

A real DocuGraph export, trimmed to 3 pages and 36 elements to keep the repository small.
The source document is:

> Gupta, K. et al. *Improved modeling of RNA-binding protein motifs in an interpretable
> neural model of RNA splicing.* Genome Biology 25, 23 (2024).
> https://doi.org/10.1186/s13059-023-03162-x

Published open access under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The DocuGraph annotations are CC BY 4.0, © AI Asset Management.

Full `text_cells` are kept on the first two elements of each page and trimmed elsewhere;
element text is truncated to 400 characters. Everything else is exactly as exported.

| Script | Needs | Shows |
| --- | --- | --- |
| `01_export_to_coco.py` | nothing | Export to COCO and inspect the result |
| `02_export_to_huggingface.py` | `pip install 'docugraph-sdk[hf]'` | Build a `datasets.Dataset` ready for the Hub |
| `03_pytorch_dataset.py` | `pip install 'docugraph-sdk[torch]'` | Wrap an export in a PyTorch `Dataset` and batch it |

```bash
python examples/01_export_to_coco.py
```
