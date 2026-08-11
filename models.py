from dataclasses import dataclass
from typing import Optional


@dataclass
class Design:
    """
    Represents a generated SmartFabric AI design.
    """

    id: Optional[int] = None
    created_at: Optional[str] = None

    fabric_summary: str = ""
    design_spec: str = ""

    image_path: Optional[str] = None

    garment_type: Optional[str] = None
    occasion: Optional[str] = None

    fabric_length: Optional[float] = None
    fabric_width: Optional[float] = None