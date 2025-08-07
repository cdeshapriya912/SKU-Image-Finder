import subprocess
import os

# Set the folder where PSD files are located
FOLDER_PATH = r"C:\Users\cdesh\Desktop\copy"

def check_description(filename):
    """
    Check if a PSD file has a description - returns True/False
    """
    # Create full file path
    full_path = os.path.join(FOLDER_PATH, filename)
    
    # Check if file exists
    if not os.path.exists(full_path):
        return False
    
    # Run exiftool command
    try:
        cmd = ['exiftool', '-XMP:Description', full_path]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # Get the output
        output = result.stdout.strip()
        
        # Check if description exists and has content
        if 'Description' in output and ':' in output:
            description = output.split(':', 1)[1].strip()
            return bool(description)  # True if description has content, False if empty
        else:
            return False
            
    except FileNotFoundError:
        print("Error: exiftool not found. Install exiftool first.")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def scan_all_psd_files():
    """
    Scan all PSD files in directory and return list of files without description
    """
    files_without_description = []
    
    # Get all files in the directory
    try:
        all_files = os.listdir(FOLDER_PATH)
    except FileNotFoundError:
        print(f"Directory not found: {FOLDER_PATH}")
        return []
    
    # Filter only PSD files
    psd_files = [f for f in all_files if f.lower().endswith('.psd')]
    
    if not psd_files:
        print("No PSD files found in directory.")
        return []
    
    print(f"Found {len(psd_files)} PSD files. Checking descriptions...")
    print("-" * 50)
    
    # Check each PSD file
    for filename in psd_files:
        has_description = check_description(filename)
        if not has_description:
            files_without_description.append(filename)
    
    return files_without_description

def main():
    print("PSD Description Scanner")
    print(f"Scanning directory: {FOLDER_PATH}")
    print("=" * 50)
    
    # Scan all files and get list of files without description
    files_without_description = scan_all_psd_files()
    
    print("\n" + "=" * 50)
    print("FILES WITHOUT DESCRIPTION:")
    print("=" * 50)
    
    if files_without_description:
        for filename in files_without_description:
            print(f"❌ {filename}")
        print(f"\nTotal: {len(files_without_description)} files without description")
    else:
        print("✅ All PSD files have descriptions!")
    
    print("=" * 50)

if __name__ == "__main__":
    main()
