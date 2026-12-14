"""Wrap a DocuGraph export in a PyTorch Dataset.

    pip install 'docugraph-sdk[torch]'
    python examples/03_pytorch_dataset.py

Page images are not needed to inspect targets: leave images_dir unset and the
image comes back as None while the target is fully populated.
"""

from pathlib import Path

from docugraph_sdk import LayoutDataset

HERE = Path(__file__).parent


def collate(batch):
    """Detection targets vary in length, so the default collate will not do."""
    images, targets = zip(*batch, strict=True)
    return list(images), list(targets)


def main() -> None:
    dataset = LayoutDataset(HERE / "sample-layout-export.json")
    print(f"{len(dataset)} pages, {len(dataset.labels)} labels")

    _, target = dataset[0]
    print()
    print("page 1 target:")
    print(f"  boxes        {tuple(target['boxes'].shape)}  (xyxy)")
    print(f"  labels       {target['labels'].tolist()}")
    print(f"  label_names  {target['label_names']}")
    print(f"  scores       {[round(s, 2) for s in target['scores'].tolist()]}")
    print(f"  orig_size    {target['orig_size'].tolist()}  (height, width in pt)")

    from torch.utils.data import DataLoader

    loader = DataLoader(dataset, batch_size=2, collate_fn=collate)
    images, targets = next(iter(loader))
    print(f"\nbatched {len(images)} pages")


if __name__ == "__main__":
    main()
