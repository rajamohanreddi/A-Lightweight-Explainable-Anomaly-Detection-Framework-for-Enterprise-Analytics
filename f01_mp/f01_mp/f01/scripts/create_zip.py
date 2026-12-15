import os
import zipfile
import shutil
from pathlib import Path

def create_project_zip():
    project_root = Path(__file__).resolve().parents[1]
    zip_output_path = Path(r"c:\Users\araje\Downloads\Explainable_Anomaly_Intelligence.zip")
    zip_copy_path = Path(r"c:\Users\araje\Downloads\f01_mp\Explainable_Anomaly_Intelligence.zip")
    
    exclude_dirs = {
        "node_modules",
        "venv",
        "venv_old",
        "python_embed",
        "node_embed",
        ".pytest_cache",
        "__pycache__",
        ".git"
    }
    
    exclude_extensions = {".pyc", ".pyo"}
    exclude_files = {"enterprise_anomaly.db-shm", "enterprise_anomaly.db-wal"}
    
    print(f"[ZIP] Packaging project from: {project_root}")
    print(f"[ZIP] Output destination: {zip_output_path}")
    
    file_count = 0
    total_uncompressed_bytes = 0
    
    with zipfile.ZipFile(zip_output_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zip_file:
        for root, dirs, files in os.walk(project_root):
            # Filter out excluded directories in-place
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in exclude_extensions or file in exclude_files:
                    continue
                
                full_path = Path(root) / file
                rel_path = full_path.relative_to(project_root)
                arcname = Path("Explainable_Anomaly_Intelligence") / rel_path
                
                zip_file.write(full_path, arcname.as_posix())
                file_count += 1
                total_uncompressed_bytes += full_path.stat().st_size
    
    compressed_bytes = zip_output_path.stat().st_size
    compressed_mb = compressed_bytes / (1024 * 1024)
    uncompressed_mb = total_uncompressed_bytes / (1024 * 1024)
    
    # Also place a copy directly in f01_mp workspace
    shutil.copy2(zip_output_path, zip_copy_path)
    
    print(f"[ZIP] Successfully archived {file_count} files.")
    print(f"[ZIP] Uncompressed size: {uncompressed_mb:.2f} MB")
    print(f"[ZIP] Compressed size: {compressed_mb:.2f} MB")
    print(f"[ZIP] Primary archive: {zip_output_path}")
    print(f"[ZIP] Workspace copy: {zip_copy_path}")

if __name__ == "__main__":
    create_project_zip()
