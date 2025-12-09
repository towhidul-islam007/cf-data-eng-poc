"""
BigQuery loader for uploading data to Google BigQuery.
"""

import logging
import pandas as pd
from google.cloud import bigquery
from google.cloud.exceptions import NotFound
from typing import Optional, Dict, Any

from config import GCP_PROJECT_ID, GCP_LOCATION

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BigQueryLoader:
    """Load data into BigQuery tables."""

    def __init__(self, project_id: str = None, location: str = None):
        """
        Initialize BigQuery loader.

        Args:
            project_id: GCP project ID
            location: BigQuery dataset location
        """
        self.project_id = project_id or GCP_PROJECT_ID
        self.location = location or GCP_LOCATION
        self.client = bigquery.Client(project=self.project_id, location=self.location)

    def create_dataset_if_not_exists(self, dataset_id: str):
        """
        Create a BigQuery dataset if it doesn't exist.

        Args:
            dataset_id: Dataset ID to create
        """
        dataset_ref = f"{self.project_id}.{dataset_id}"
        
        try:
            self.client.get_dataset(dataset_ref)
            logger.info(f"Dataset {dataset_ref} already exists")
        except NotFound:
            dataset = bigquery.Dataset(dataset_ref)
            dataset.location = self.location
            dataset = self.client.create_dataset(dataset, timeout=30)
            logger.info(f"Created dataset {dataset_ref}")

    def load_dataframe(
        self,
        df: pd.DataFrame,
        dataset_id: str,
        table_id: str,
        write_disposition: str = "WRITE_TRUNCATE",
        schema: Optional[list] = None,
        partition_field: Optional[str] = None,
        cluster_fields: Optional[list] = None
    ) -> bigquery.LoadJob:
        """
        Load a pandas DataFrame into BigQuery.

        Args:
            df: DataFrame to load
            dataset_id: Target dataset ID
            table_id: Target table ID
            write_disposition: WRITE_TRUNCATE, WRITE_APPEND, or WRITE_EMPTY
            schema: Optional schema definition
            partition_field: Field to partition by (typically a DATE/TIMESTAMP)
            cluster_fields: List of fields to cluster by

        Returns:
            BigQuery load job
        """
        # Ensure dataset exists
        self.create_dataset_if_not_exists(dataset_id)

        # Construct table reference
        table_ref = f"{self.project_id}.{dataset_id}.{table_id}"

        # Configure load job
        job_config = bigquery.LoadJobConfig(
            write_disposition=write_disposition,
            schema=schema,
        )

        # Add partitioning if specified
        if partition_field:
            job_config.time_partitioning = bigquery.TimePartitioning(
                type_=bigquery.TimePartitioningType.DAY,
                field=partition_field
            )

        # Add clustering if specified
        if cluster_fields:
            job_config.clustering_fields = cluster_fields

        logger.info(f"Loading {len(df)} rows to {table_ref}")

        try:
            # Load data
            job = self.client.load_table_from_dataframe(
                df,
                table_ref,
                job_config=job_config
            )
            
            # Wait for job to complete
            job.result()
            
            # Get table info
            table = self.client.get_table(table_ref)
            logger.info(
                f"Loaded {table.num_rows} rows to {table_ref}"
            )
            
            return job

        except Exception as e:
            logger.error(f"Error loading data to BigQuery: {str(e)}")
            raise

    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute a query and return results as DataFrame.

        Args:
            query: SQL query to execute

        Returns:
            Query results as DataFrame
        """
        try:
            logger.info("Executing query")
            query_job = self.client.query(query)
            df = query_job.to_dataframe()
            logger.info(f"Query returned {len(df)} rows")
            return df
        except Exception as e:
            logger.error(f"Error executing query: {str(e)}")
            raise

    def get_table_info(self, dataset_id: str, table_id: str) -> Dict[str, Any]:
        """
        Get information about a table.

        Args:
            dataset_id: Dataset ID
            table_id: Table ID

        Returns:
            Dictionary with table information
        """
        table_ref = f"{self.project_id}.{dataset_id}.{table_id}"
        
        try:
            table = self.client.get_table(table_ref)
            return {
                "table_id": table.table_id,
                "num_rows": table.num_rows,
                "num_bytes": table.num_bytes,
                "created": table.created,
                "modified": table.modified,
                "schema": [field.name for field in table.schema]
            }
        except NotFound:
            logger.warning(f"Table {table_ref} not found")
            return {}


if __name__ == "__main__":
    # Test the loader with sample data
    sample_data = {
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"],
        "value": [100, 200, 300]
    }
    
    df = pd.DataFrame(sample_data)
    
    loader = BigQueryLoader()
    # Note: This will fail without proper GCP credentials
    # loader.load_dataframe(df, "staging", "test_table")
    print("BigQuery loader initialized successfully")

