"""
Base extractor class that all extractors should inherit from.
Provides common functionality for data extraction.
"""

import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List

import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseExtractor(ABC):
    """Abstract base class for all data extractors."""

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the extractor.

        Args:
            config: Configuration dictionary for the extractor
        """
        self.config = config or {}
        self.extraction_timestamp = datetime.utcnow()

    @abstractmethod
    def extract(self) -> pd.DataFrame:
        """
        Extract data from the source.

        Returns:
            DataFrame containing extracted data
        """
        pass

    def validate_data(self, df: pd.DataFrame) -> bool:
        """
        Validate the extracted data.

        Args:
            df: DataFrame to validate

        Returns:
            True if valid, False otherwise
        """
        if df is None or df.empty:
            logger.warning("DataFrame is empty")
            return False

        logger.info(f"Validation passed: {len(df)} rows extracted")
        return True

    def add_metadata(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add metadata columns to the DataFrame.

        Args:
            df: Input DataFrame

        Returns:
            DataFrame with added metadata columns
        """
        df["extracted_at"] = self.extraction_timestamp
        df["extraction_source"] = self.__class__.__name__
        return df

    def save_to_file(self, df: pd.DataFrame, filepath: str, file_format: str = "csv"):
        """
        Save DataFrame to a file.

        Args:
            df: DataFrame to save
            filepath: Path to save the file
            file_format: Format (csv, parquet, json)
        """
        try:
            if file_format == "csv":
                df.to_csv(filepath, index=False)
            elif file_format == "parquet":
                df.to_parquet(filepath, index=False)
            elif file_format == "json":
                df.to_json(filepath, orient="records", lines=True)
            else:
                raise ValueError(f"Unsupported format: {file_format}")

            logger.info(f"Data saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving data to {filepath}: {str(e)}")
            raise

