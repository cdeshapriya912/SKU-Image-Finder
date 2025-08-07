#!/usr/bin/env python3
import subprocess
import os
import shutil
import sys
import time

def print_banner():
    """Print application banner"""
    print("=" * 60)
    print("           PSD Description Scanner - Terminal Version")
    print("=" * 60)
    print("📁 Drag and drop a folder here to get started...")
    print("   Or type the folder path manually")
    print("=" * 60)

def get_folder_path():
    """Get folder path from user input or drag and drop"""
    while True:
        try:
            # Try to get input from drag and drop or manual input
            folder_path = input("\n📂 Enter folder path (or drag folder here): ").strip()
            
            # Remove quotes if present (common when dragging folders)
            folder_path = folder_path.strip('"').strip("'")
            
            # Check if path exists
            if os.path.exists(folder_path) and os.path.isdir(folder_path):
                print(f"✅ Folder selected: {folder_path}")
                return folder_path
            else:
                print(f"❌ Invalid folder path: {folder_path}")
                print("Please enter a valid folder path or drag a folder here.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            sys.exit(0)
        except EOFError:
            print("\n\n👋 Goodbye!")
            sys.exit(0)

def check_description(filename, folder_path):
    """Check if a PSD file has a description"""
    full_path = os.path.join(folder_path, filename)
    
    if not os.path.exists(full_path):
        return False
    
    try:
        cmd = ['exiftool', '-XMP:Description', full_path]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        output = result.stdout.strip()
        
        if 'Description' in output and ':' in output:
            description = output.split(':', 1)[1].strip()
            return bool(description)
        else:
            return False
            
    except FileNotFoundError:
        print("❌ Error: exiftool not found. Please install exiftool first.")
        print("   macOS: brew install exiftool")
        print("   Windows: Download from https://exiftool.org/")
        return False
    except Exception as e:
        print(f"❌ Error checking {filename}: {e}")
        return False

def scan_psd_files(folder_path):
    """Scan all PSD files in the folder"""
    print(f"\n🔍 Scanning folder: {folder_path}")
    print("-" * 50)
    
    try:
        all_files = os.listdir(folder_path)
    except PermissionError:
        print(f"❌ Permission denied accessing folder: {folder_path}")
        return [], []
    except FileNotFoundError:
        print(f"❌ Folder not found: {folder_path}")
        return [], []
    
    # Filter PSD files
    psd_files = [f for f in all_files if f.lower().endswith('.psd')]
    
    if not psd_files:
        print("❌ No PSD files found in the selected folder.")
        return [], []
    
    print(f"📊 Found {len(psd_files)} PSD files")
    print("-" * 50)
    
    files_with_description = []
    files_without_description = []
    
    for i, filename in enumerate(psd_files, 1):
        print(f"Checking {i}/{len(psd_files)}: {filename}", end=" ")
        
        has_description = check_description(filename, folder_path)
        
        if has_description:
            print("✅ Has Description")
            files_with_description.append(filename)
        else:
            print("❌ No Description")
            files_without_description.append(filename)
    
    return files_with_description, files_without_description

def create_drop_folder(folder_path):
    """Create Drop folder inside the selected folder"""
    drop_folder = os.path.join(folder_path, "Drop")
    
    if not os.path.exists(drop_folder):
        os.makedirs(drop_folder)
        print(f"📁 Created Drop folder: {drop_folder}")
    else:
        print(f"📁 Drop folder already exists: {drop_folder}")
    
    return drop_folder

def move_files_to_drop(files_without_description, folder_path):
    """Move files without description to Drop folder"""
    if not files_without_description:
        print("✅ No files to move - all PSD files have descriptions!")
        return
    
    drop_folder = create_drop_folder(folder_path)
    
    print(f"\n📦 Moving {len(files_without_description)} files to Drop folder...")
    print("-" * 50)
    
    moved_count = 0
    failed_count = 0
    
    for filename in files_without_description:
        source_path = os.path.join(folder_path, filename)
        dest_path = os.path.join(drop_folder, filename)
        
        try:
            # Copy file to Drop folder
            shutil.copy2(source_path, dest_path)
            print(f"✅ Copied: {filename}")
            
            # Delete file from original location
            os.remove(source_path)
            print(f"🗑️  Deleted: {filename}")
            
            moved_count += 1
            
        except Exception as e:
            print(f"❌ Failed to move {filename}: {e}")
            failed_count += 1
    
    print("-" * 50)
    print(f"📊 Operation Summary:")
    print(f"   ✅ Successfully moved: {moved_count} files")
    if failed_count > 0:
        print(f"   ❌ Failed to move: {failed_count} files")
    
    return moved_count, failed_count

def show_summary(files_with_description, files_without_description, moved_count=0, failed_count=0):
    """Show summary of the operation"""
    print("\n" + "=" * 60)
    print("📊 FINAL SUMMARY")
    print("=" * 60)
    
    total_files = len(files_with_description) + len(files_without_description)
    
    print(f"📁 Total PSD files scanned: {total_files}")
    print(f"✅ Files with description: {len(files_with_description)}")
    print(f"❌ Files without description: {len(files_without_description)}")
    
    if moved_count > 0:
        print(f"📦 Files moved to Drop folder: {moved_count}")
        if failed_count > 0:
            print(f"❌ Files that failed to move: {failed_count}")
    
    if files_without_description:
        print(f"\n📋 Files without description:")
        for filename in files_without_description:
            print(f"   • {filename}")
    
    print("=" * 60)

def main():
    """Main application function"""
    print_banner()
    
    # Get folder path
    folder_path = get_folder_path()
    
    # Scan PSD files
    files_with_description, files_without_description = scan_psd_files(folder_path)
    
    if not files_with_description and not files_without_description:
        print("❌ No PSD files found or error occurred.")
        return
    
    # Show initial results
    print(f"\n📊 Scan Results:")
    print(f"   ✅ Files with description: {len(files_with_description)}")
    print(f"   ❌ Files without description: {len(files_without_description)}")
    
    if files_without_description:
        # Ask user if they want to move files
        print(f"\n🤔 {len(files_without_description)} files found without descriptions.")
        response = input("Do you want to move these files to a 'Drop' folder? (y/n): ").strip().lower()
        
        if response in ['y', 'yes']:
            moved_count, failed_count = move_files_to_drop(files_without_description, folder_path)
            show_summary(files_with_description, files_without_description, moved_count, failed_count)
        else:
            print("❌ Operation cancelled.")
            show_summary(files_with_description, files_without_description)
    else:
        print("✅ All PSD files have descriptions!")
        show_summary(files_with_description, files_without_description)
    
    print("\n👋 Done!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        sys.exit(1) 