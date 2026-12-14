import pytest


@pytest.fixture
def sample_export() -> dict:
    """A two-page export in the real DocuGraph format.

    Shaped after the 154-document reference corpus: bbox is [x0,y0,x1,y1]
    with a top-left origin in PDF points. Covers the awkward cases -- an
    element with a `details` sub-classification, an undeclared custom label,
    an unlabelled detection, and a page with no elements.
    """
    return {
        "file_name": "report.pdf",
        "fonts": [
            {"id": 1, "name": "MyriadPro-Bold", "bold": True, "italic": False},
            {"id": 2, "name": "MinionPro-Regular", "bold": False, "italic": False},
        ],
        "pages": [
            {
                "width": 595.28,
                "height": 790.87,
                "page_number": 1,
                "elements": [
                    {
                        "id": 1,
                        "label": "page_header",
                        "confidence": 0.87,
                        "bbox": [55.94, 32.315, 204.438, 50.973],
                        "text": "Gupta et al.",
                        "text_cells": [
                            {
                                "text": "Gupta",
                                "quad": [56.6, 33.1, 80.2, 33.1, 80.2, 44.0, 56.6, 44.0],
                                "ltr": True,
                                "confidence": 1.0,
                                "from_ocr": False,
                                "rgba": "000000ff",
                                "font_id": 1,
                                "font_size": 8.0,
                            }
                        ],
                    },
                    {
                        "id": 2,
                        "label": "title",
                        "confidence": 0.96,
                        "bbox": [56.7, 119.5, 521.8, 195.4],
                        "text": "Improved modeling",
                        "text_cells": [],
                    },
                    {
                        "id": 3,
                        "label": "picture",
                        "confidence": 0.55,
                        "bbox": [509.2, 107.7, 539.4, 137.9],
                        "text": "",
                        "text_cells": [],
                        "details": {
                            "picture": {"class_name": "table", "confidence": 0.5}
                        },
                    },
                    {
                        "id": 4,
                        "label": "stamp",  # not in DEFAULT_LABELS
                        "confidence": 0.41,
                        "bbox": [400.0, 700.0, 520.0, 760.0],
                        "text": "DRAFT",
                        "text_cells": [],
                    },
                    {
                        "id": 5,  # detected but never classified
                        "confidence": 0.33,
                        "bbox": [60.0, 600.0, 200.0, 640.0],
                        "text": "",
                        "text_cells": [],
                    },
                ],
            },
            {
                "width": 595.28,
                "height": 790.87,
                "page_number": 2,
                "elements": [],
            },
        ],
    }
