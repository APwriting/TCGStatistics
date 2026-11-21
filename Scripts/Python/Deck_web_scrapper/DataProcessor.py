import re
from typing import Any


class DataProcessor:
    """Cleans and validates data extracted by a web scraper.
    For Archidekt data right now.
    """

    def __init__(self, required_fields: tuple[str, ...] = ()):
        self.required_fields = required_fields

    def clean_data(self, raw_data: dict[str, Any]) -> dict[str, Any]:
        """Normalize string values and whitespace."""

        cleaned_data = {}

        for key, value in raw_data.items():
            if isinstance(value, str):
                value = re.sub(r"\s+", " ", value).strip()

                if value == "":
                    value = None

            cleaned_data[key] = value

        return cleaned_data

    def validate_data(self, data: dict[str, Any]) -> bool:
        """Check whether all required fields are populated."""

        for field in self.required_fields:
            if field not in data or data[field] is None:
                raise ValueError(f"Missing required field: {field}")

        return True
    
    def process(self, raw_data: dict[str, Any]) -> dict[str, Any]:
        """Run the complete processing pipeline."""

        cleaned_data = self.clean_data(raw_data)
        self.validate_data(cleaned_data)

        return cleaned_data