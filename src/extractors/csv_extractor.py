"""
CSV file extractor for local file sources.
Useful for batch processing and historical data loads.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from .base_extractor import BaseExtractor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CSVExtractor(BaseExtractor):
    """Extract data from CSV files."""

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the CSV extractor.

        Args:
            config: Configuration dictionary with 'filepath' or 'filepaths'
        """
        super().__init__(config)
        self.filepath = self.config.get("filepath")
        self.filepaths = self.config.get("filepaths", [])
        self.encoding = self.config.get("encoding", "utf-8")
        self.delimiter = self.config.get("delimiter", ",")

        if not self.filepath and not self.filepaths:
            raise ValueError("Either 'filepath' or 'filepaths' must be provided in config")

    def _read_single_csv(self, filepath: str) -> pd.DataFrame:
        """
        Read a single CSV file.

        Args:
            filepath: Path to CSV file

        Returns:
            DataFrame containing CSV data
        """
        try:
            logger.info(f"Reading CSV file: {filepath}")
            df = pd.read_csv(
                filepath,
                encoding=self.encoding,
                delimiter=self.delimiter
            )
            
            # Add source file column
            df["source_file"] = Path(filepath).name
            
            logger.info(f"Successfully read {len(df)} rows from {filepath}")
            return df
        except Exception as e:
            logger.error(f"Error reading {filepath}: {str(e)}")
            raise

    def extract(self) -> pd.DataFrame:
        """
        Extract data from CSV file(s).

        Returns:
            DataFrame containing all CSV data
        """
        logger.info("Starting CSV data extraction")

        dataframes = []

        # Handle single file
        if self.filepath:
            df = self._read_single_csv(self.filepath)
            dataframes.append(df)

        # Handle multiple files
        if self.filepaths:
            for filepath in self.filepaths:
                try:
                    df = self._read_single_csv(filepath)
                    dataframes.append(df)
                except Exception as e:
                    logger.error(f"Skipping file due to error: {str(e)}")
                    continue

        # Combine all dataframes
        if not dataframes:
            raise ValueError("No data extracted from CSV files")

        combined_df = pd.concat(dataframes, ignore_index=True)

        # Add metadata
        combined_df = self.add_metadata(combined_df)

        # Validate
        if not self.validate_data(combined_df):
            raise ValueError("Data validation failed")

        logger.info(f"Successfully extracted {len(combined_df)} total records from CSV files")
        return combined_df


if __name__ == "__main__":
    # Create sample CSV for testing
    sample_data = {
        "product_id": [1, 2, 3, 4, 5],
        "product_name": ["Laptop", "Mouse", "Keyboard", "Monitor", "Headphones"],
        "category": ["Electronics", "Accessories", "Accessories", "Electronics", "Accessories"],
        "price": [999.99, 25.50, 79.99, 299.99, 149.99],
        "stock": [50, 200, 150, 75, 100]
    }
    
    sample_df = pd.DataFrame(sample_data)
    sample_df.to_csv("sample_products.csv", index=False)
    
    # Test the extractor
    extractor = CSVExtractor(config={"filepath": "sample_products.csv"})
    data = extractor.extract()
    print(data.head())
    print(f"\nShape: {data.shape}")
    print(f"\nColumns: {data.columns.tolist()}")

