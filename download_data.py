
import kagglehub
import shutil
from pathlib import Path

# Project data folder
project_dir = Path(__file__).resolve().parent
data_dir = project_dir / "data"
data_dir.mkdir(exist_ok=True)

# Download the dataset
path = kagglehub.dataset_download(
    "vivek468/superstore-dataset-final")
print("Downloaded dataset location:", path)

# Find CSV files in the downloaded dataset
csv_files = list(Path(path).rglob("*.csv"))

if not csv_files:
    raise FileNotFoundError("No CSV file found in the downloaded dataset.")

# Copy the first CSV into our project data folder
source_file = csv_files[0]
destination_file = data_dir / "superstore.csv"

shutil.copy2(source_file, destination_file)

print("Dataset copied successfully to:", destination_file)
