"""Build a Hugging Face dataset from a DocuGraph export.

pip install 'docugraph-sdk[hf]'
python examples/02_export_to_huggingface.py
"""

from pathlib import Path

from docugraph_sdk import to_hf_dataset

HERE = Path(__file__).parent


def main() -> None:
    ds = to_hf_dataset(HERE / "sample-layout-export.json")

    print(ds)
    print()
    row = ds[0]
    print("first page:")
    print(f"  document    {row['document']}")
    print(f"  page        {row['page_number']}")
    print(f"  size        {row['width']} x {row['height']} pt")
    print(f"  boxes       {len(row['bboxes'])}")
    print(f"  labels      {row['label_names']}")

    # Publishing:
    # ds.push_to_hub("your-org/your-document-dataset")


if __name__ == "__main__":
    main()
