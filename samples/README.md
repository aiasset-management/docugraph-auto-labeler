# Sample data

Two labelled documents in COCO format, with `categories.json` and
`ATTRIBUTION.md` for the source papers. Enough to read the export format and
run the SDK without downloading anything else.

## The full dataset

130 papers, 2,364 pages, 28,434 labelled regions across 15 labels. Two places
to get it:

**[Hugging Face](https://huggingface.co/datasets/aiasset-management/docugraph-pdf-layout)** — dataset viewer, Parquet streaming, `load_dataset()`.

**[`dataset-v1` release](https://github.com/aiasset-management/docugraph-auto-labeler/releases/tag/dataset-v1)** — plain downloads, no account needed:

```bash
BASE=https://github.com/aiasset-management/docugraph-auto-labeler/releases/download/dataset-v1
curl -LO $BASE/docugraph-pdf-layout-coco.tar.gz   # COCO annotations, 585 MB
curl -LO $BASE/docugraph-pdf-layout-data.tar.gz   # page images, 584 MB
curl -LO $BASE/SHA256SUMS.txt
sha256sum -c SHA256SUMS.txt
```

The annotations and the page images are separate archives, so either can be
taken without the other.

The dataset is not kept in this directory: GitHub rejects any file over
100 MiB, and carrying it in the tree would make every clone of this repository
download it.
