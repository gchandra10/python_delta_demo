import pandas as pd
from deltalake import write_deltalake, DeltaTable
import os

def create_initial_data(parquet_table_path, delta_table_path):
    """Create initial dataset and write to both Parquet and Delta formats"""
    data = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Rachel", "Ross", "Monica"]
    })

    # Create directory for Parquet file if it doesn't exist
    parquet_dir = os.path.dirname(parquet_table_path)
    if parquet_dir and not os.path.exists(parquet_dir):
        os.makedirs(parquet_dir)

    # Write to Parquet file
    data.to_parquet(parquet_table_path)
    print("Created Parquet table")

    # Write to Delta Lake table
    write_deltalake(delta_table_path, data, mode="overwrite")
    print("Created Delta table")

    return data

def query_parquet():
    """Query Parquet file using DuckDB"""
    try:
        result = pd.read_parquet("parquet_table/data.parquet")
        print("Parquet query result:")
        print(result)
        return result
    except Exception as e:
        print(f"Error querying Parquet: {e}")
        return None

def update_parquet(parquet_table_path):
    """Update Parquet file by reading, modifying, and writing back"""
    try:
        # Read the parquet file
        df = pd.read_parquet(parquet_table_path)

        # Update the data
        df.loc[df['id'] == 2, 'name'] = 'Updated_Parquet'

        # Write back (overwrites the file completely)
        df.to_parquet(parquet_table_path)

        print("Parquet updated successfully")
        return df

    except Exception as e:
        print(f"Error updating Parquet: {e}")
        return None

def query_delta(ver=None):
    """Query Delta table using native Delta Lake library"""
    try:
        if ver is not None:
            dt = DeltaTable("delta_table", version=ver)
        else:
            dt = DeltaTable("delta_table")
            
        print(f"Current version: {dt.version()}")
        print(f"Schema: {dt.schema()}")
        df = dt.to_pandas()
        print("Delta native query result:")
        print(df)
        return df
    except Exception as e:
        print(f"Error querying Delta natively: {e}")
        return None

def update_delta():
    """Update Delta table using read-modify-write approach"""
    try:
        # Read the Delta table
        dt = DeltaTable("delta_table")
        df = dt.to_pandas()

        # Update the data
        df.loc[df['id'] == 2, 'name'] = 'Ross Geller'

        # Write back to Delta table (creates new version, preserves history)
        write_deltalake("delta_table", df, mode="overwrite")

        print("Delta table updated successfully")
        return df

    except Exception as e:
        print(f"Error updating Delta: {e}")
        return None
    
def add_column_to_delta():
    """Add a new column to existing Delta table"""
    try:

        # Read current data
        dt = DeltaTable("delta_table")
        df = dt.to_pandas()
        
        print("Before adding column:")
        print(df)
        print(f"Columns: {list(df.columns)}")
        
        # Add new column(s)
        df['department'] = ['Engineering', 'Marketing', 'Finance']
        df['salary'] = [75000, 65000, 55000]
        df['is_active'] = True  # Same value for all rows
        
        # Write back to Delta table (creates new version)
        write_deltalake("delta_table", df, mode="overwrite",schema_mode="overwrite")
        
        print("\nAfter adding columns:")
        updated_dt = DeltaTable("delta_table")
        updated_df = updated_dt.to_pandas()
        print(updated_df)
        print(f"Columns: {list(updated_df.columns)}")
        print(f"New version: {updated_dt.version()}")
        
        return updated_df
        
    except Exception as e:
        print(f"Error adding column: {e}")
        return None

def show_delta_features():
    """Demonstrate unique Delta Lake features like versioning"""
    try:
        dt = DeltaTable("delta_table")

        print("Delta Table Features:")
        print(f"Current version: {dt.version()}")
        print(f"Number of files: {len(dt.file_uris())}")

        # Show version history
        history = dt.history()
        print("Version history:")
        print(history)
        if isinstance(history, list):
            for i, entry in enumerate(history):
                print(f"  [{i}] Version: {entry.get('version', 'N/A')}")
                print(f"      Operation: {entry.get('operation', 'N/A')}")
                print(f"      Timestamp: {entry.get('timestamp', 'N/A')}")
                if 'operationParameters' in entry:
                    print(f"      Parameters: {entry['operationParameters']}")
                print()
                
        print("File URIs:")
        for i, uri in enumerate(dt.file_uris()):
            print(f"  [{i}] {uri}")

    except Exception as e:
        print(f"Error showing Delta features: {e}")

def main():
    """Main function to demonstrate Parquet vs Delta Lake operations"""

    parquet_table_path = "parquet_table/data.parquet"
    delta_table_path = "delta_table"

    print("PARQUET vs DELTA LAKE COMPARISON")
    print("=" * 50)

    # Create initial data
    initial_data = create_initial_data(parquet_table_path, delta_table_path)
    print(f"Initial data:\n{initial_data}")

    # Test Parquet operations
    print("\n PARQUET OPERATIONS:")
    query_parquet()
    update_parquet(parquet_table_path)
    print("\n After update:")
    query_parquet()

    # Test Delta operations
    print("DELTA LAKE OPERATIONS:")
    query_delta()
    update_delta()
    print("\n After update:")
    query_delta()
        
    # # Show Delta-specific features
    # print("DELTA LAKE UNIQUE FEATURES:")
    # show_delta_features()
    # print("\n" + "-" * 30 + "\n")
    
    print("\n Querying specific Delta version: 0")
    query_delta(0)
    
    add_column_to_delta()
    print("Querying latest")
    query_delta()

if __name__ == "__main__":
    main()