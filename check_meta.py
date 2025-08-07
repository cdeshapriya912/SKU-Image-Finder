import subprocess
import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
from pathlib import Path

class ModernPSDScanner:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PSD Description Scanner & File Mover")
        self.root.geometry("800x600")
        self.root.configure(bg='#1e1e1e')
        
        # Variables
        self.folder_path = tk.StringVar()
        self.files_without_description = []
        self.all_psd_files = []
        
        # Window dragging variables
        self.drag_start_x = 0
        self.drag_start_y = 0
        
        self.setup_ui()
        self.setup_window_dragging()
        
    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.root, bg='#1e1e1e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(main_frame, text="PSD Description Scanner", 
                              font=("Arial", 16, "bold"), bg='#1e1e1e', fg='#ffffff')
        title_label.pack(pady=(0, 20))
        
        # Folder selection frame
        folder_frame = tk.LabelFrame(main_frame, text="Folder Selection", 
                                   font=("Arial", 12, "bold"), bg='#2d2d2d', fg='#ffffff')
        folder_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Folder entry and browse button
        folder_entry_frame = tk.Frame(folder_frame, bg='#2d2d2d')
        folder_entry_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(folder_entry_frame, text="Folder Path:", font=("Arial", 10), 
                bg='#2d2d2d', fg='#ffffff').pack(side=tk.LEFT, padx=(0, 10))
        
        folder_entry = tk.Entry(folder_entry_frame, textvariable=self.folder_path, 
                              font=("Arial", 10), width=50, bg='#3d3d3d', fg='#ffffff',
                              insertbackground='#ffffff', relief=tk.FLAT)
        folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_btn = tk.Button(folder_entry_frame, text="Browse", 
                              command=self.browse_folder, bg='#4CAF50', fg='black',
                              font=("Arial", 10, "bold"), relief=tk.RAISED, bd=2, padx=20)
        browse_btn.pack(side=tk.RIGHT)
        
        # Drag and drop area
        self.drop_area = tk.LabelFrame(folder_frame, text="Drag & Drop Folder Here", 
                                      font=("Arial", 10), bg='#1a4d1a', fg='#4CAF50',
                                      relief=tk.RAISED, bd=2)
        self.drop_area.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        drop_label = tk.Label(self.drop_area, text="Drop a folder here to set the path", 
                             font=("Arial", 10), bg='#1a4d1a', fg='#4CAF50')
        drop_label.pack(pady=20)
        
        # Bind drag and drop events
        self.drop_area.bind('<Button-1>', self.on_drop_area_click)
        self.drop_area.bind('<B1-Motion>', self.on_drag)
        self.drop_area.bind('<ButtonRelease-1>', self.on_drop)
        
        # Store references to buttons for better visibility
        self.browse_btn = browse_btn
        
        # Search button
        search_frame = tk.Frame(main_frame, bg='#1e1e1e')
        search_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.search_btn = tk.Button(search_frame, text="�� Search PSD Files", 
                                   command=self.search_psd_files, bg='#2196F3', fg='black',
                                   font=("Arial", 12, "bold"), relief=tk.RAISED, bd=3, padx=30, pady=10)
        self.search_btn.pack()
        
        # Results frame
        results_frame = tk.LabelFrame(main_frame, text="Search Results", 
                                    font=("Arial", 12, "bold"), bg='#2d2d2d', fg='#ffffff')
        results_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Treeview for results
        self.tree = ttk.Treeview(results_frame, columns=("Status", "Description"), 
                                 show='headings', height=15)
        self.tree.heading("Status", text="Status")
        self.tree.heading("Description", text="File Name")
        self.tree.column("Status", width=100)
        self.tree.column("Description", width=400)
        
        # Configure treeview style for dark theme
        style = ttk.Style()
        style.theme_use('clam')  # Use clam theme as base
        style.configure("Treeview", background="#3d3d3d", foreground="#ffffff", 
                      fieldbackground="#3d3d3d", borderwidth=0)
        style.configure("Treeview.Heading", background="#2d2d2d", foreground="#ffffff", 
                      relief="flat")
        style.map("Treeview", background=[('selected', '#4CAF50')])
        
        # Scrollbar for treeview
        tree_scroll = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Summary label
        self.summary_label = tk.Label(main_frame, text="Ready to scan", 
                                     font=("Arial", 10), bg='#1e1e1e', fg='#cccccc')
        self.summary_label.pack(pady=(0, 10))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, orient="horizontal", 
                                       length=600, mode="determinate")
        self.progress.pack(pady=(0, 20))
        
        # Action buttons frame
        button_frame = tk.Frame(main_frame, bg='#1e1e1e')
        button_frame.pack(fill=tk.X)
        
        self.drop_btn = tk.Button(button_frame, text="📁 Move to Drop Folder", 
                                 command=self.move_to_drop, bg='#FF9800', fg='black',
                                 font=("Arial", 12, "bold"), relief=tk.RAISED, bd=3, padx=30, pady=10)
        self.drop_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.drop_btn.config(state=tk.DISABLED)
        
        clear_btn = tk.Button(button_frame, text="🗑️ Clear Results", 
                             command=self.clear_results, bg='#F44336', fg='black',
                             font=("Arial", 12, "bold"), relief=tk.RAISED, bd=3, padx=30, pady=10)
        clear_btn.pack(side=tk.RIGHT)
        
        # Store reference to clear button
        self.clear_btn = clear_btn
        
        # Improve button visibility with better styling
        self.enhance_button_visibility()
        
    def browse_folder(self):
        """Browse for folder manually"""
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path.set(folder)
            self.update_drop_area()
    
    def on_drop_area_click(self, event):
        """Handle click on drop area"""
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path.set(folder)
            self.update_drop_area()
    
    def on_drag(self, event):
        """Handle drag motion"""
        pass
    
    def on_drop(self, event):
        """Handle file drop"""
        # This is a simplified version - in a real implementation you'd handle actual file drops
        pass
    
    def update_drop_area(self):
        """Update drop area appearance based on folder selection"""
        if self.folder_path.get():
            self.drop_area.configure(text=f"Selected: {os.path.basename(self.folder_path.get())}")
            self.drop_area.configure(bg='#0d4d0d', fg='#4CAF50')
        else:
            self.drop_area.configure(text="Drag & Drop Folder Here")
            self.drop_area.configure(bg='#1a4d1a', fg='#4CAF50')
    
    def search_psd_files(self):
        """Search PSD files in the selected folder"""
        if not self.folder_path.get():
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return
        
        if not os.path.exists(self.folder_path.get()):
            messagebox.showerror("Invalid Folder", "The selected folder does not exist.")
            return
        
        # Run search in a separate thread
        self.search_btn.config(state=tk.DISABLED, text="🔍 Searching...")
        self.progress["value"] = 0
        self.clear_results()
        
        thread = threading.Thread(target=self.perform_search)
        thread.start()
    
    def perform_search(self):
        """Perform the actual search operation"""
        try:
            folder_path = self.folder_path.get()
            all_files = os.listdir(folder_path)
            
            # Filter PSD files
            psd_files = [f for f in all_files if f.lower().endswith('.psd')]
            self.all_psd_files = psd_files
            
            if not psd_files:
                self.root.after(0, lambda: self.update_summary("No PSD files found in the selected folder."))
                self.root.after(0, lambda: self.search_btn.config(state=tk.NORMAL, text="🔍 Search PSD Files"))
                return
            
            self.progress["maximum"] = len(psd_files)
            files_without_description = []
            
            for i, filename in enumerate(psd_files):
                has_description = self.check_description(filename)
                status = "✅ Has Description" if has_description else "❌ No Description"
                
                if not has_description:
                    files_without_description.append(filename)
                
                # Update UI in main thread
                self.root.after(0, lambda f=filename, s=status: self.tree.insert("", "end", values=(s, f)))
                self.root.after(0, lambda v=i+1: self.progress.config(value=v))
            
            self.files_without_description = files_without_description
            
            # Update summary
            total = len(psd_files)
            without_desc = len(files_without_description)
            with_desc = total - without_desc
            
            summary_text = f"Total PSD files: {total} | With Description: {with_desc} | Without Description: {without_desc}"
            self.root.after(0, lambda: self.update_summary(summary_text))
            
            # Enable drop button if there are files without description
            if files_without_description:
                self.root.after(0, lambda: self.drop_btn.config(state=tk.NORMAL))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.search_btn.config(state=tk.NORMAL, text="🔍 Search PSD Files"))
    
    def check_description(self, filename):
        """Check if a PSD file has a description"""
        full_path = os.path.join(self.folder_path.get(), filename)
        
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
            self.root.after(0, lambda: messagebox.showerror("Error", "exiftool not found. Please install exiftool first."))
            return False
        except Exception as e:
            print(f"Error checking {filename}: {e}")
            return False
    
    def move_to_drop(self):
        """Move files without description to Drop folder"""
        if not self.files_without_description:
            messagebox.showinfo("No Files", "No files to move.")
            return
        
        # Create Drop folder
        drop_folder = os.path.join(self.folder_path.get(), "Drop")
        os.makedirs(drop_folder, exist_ok=True)
        
        moved_count = 0
        failed_count = 0
        
        for filename in self.files_without_description:
            source_path = os.path.join(self.folder_path.get(), filename)
            dest_path = os.path.join(drop_folder, filename)
            
            try:
                # Copy to Drop folder
                shutil.copy2(source_path, dest_path)
                # Delete from original location
                os.remove(source_path)
                moved_count += 1
            except Exception as e:
                print(f"Failed to move {filename}: {e}")
                failed_count += 1
        
        # Show results
        message = f"Successfully moved {moved_count} files to Drop folder.\n"
        if failed_count > 0:
            message += f"Failed to move {failed_count} files."
        
        messagebox.showinfo("Move Complete", message)
        
        # Refresh the search results
        self.search_psd_files()
    
    def clear_results(self):
        """Clear the results treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.summary_label.config(text="Ready to scan")
        self.progress["value"] = 0
        self.drop_btn.config(state=tk.DISABLED)
        self.files_without_description = []
    
    def setup_window_dragging(self):
        """Setup window dragging functionality"""
        # Only bind dragging to the main frame, not the entire window
        main_frame = self.root.winfo_children()[0]  # Get the main frame
        
        # Bind dragging to the main frame only
        main_frame.bind('<Button-1>', self.start_drag)
        main_frame.bind('<B1-Motion>', self.on_window_drag)
        main_frame.bind('<ButtonRelease-1>', self.stop_drag)
        
        # Prevent dragging on interactive elements by stopping event propagation
        interactive_widgets = [self.browse_btn, self.search_btn, self.drop_btn, self.clear_btn, self.drop_area]
        for widget in interactive_widgets:
            if widget:
                widget.bind('<Button-1>', lambda e: 'break')
                widget.bind('<B1-Motion>', lambda e: 'break')
                widget.bind('<ButtonRelease-1>', lambda e: 'break')
    
    def start_drag(self, event):
        """Start window dragging"""
        self.drag_start_x = event.x
        self.drag_start_y = event.y
    
    def on_window_drag(self, event):
        """Handle window dragging"""
        x = self.root.winfo_x() + (event.x - self.drag_start_x)
        y = self.root.winfo_y() + (event.y - self.drag_start_y)
        self.root.geometry(f"+{x}+{y}")
    
    def stop_drag(self, event):
        """Stop window dragging"""
        pass
    
    def enhance_button_visibility(self):
        """Enhance button visibility with better styling"""
        # Configure button styles for better visibility
        button_configs = [
            (self.browse_btn, '#4CAF50', '#45a049'),  # Green
            (self.search_btn, '#2196F3', '#1976D2'),  # Blue
            (self.drop_btn, '#FF9800', '#F57C00'),    # Orange
            (self.clear_btn, '#F44336', '#D32F2F')    # Red
        ]
        
        for button, normal_color, hover_color in button_configs:
            if button:
                # Add hover effects
                button.bind('<Enter>', lambda e, b=button, c=hover_color: b.config(bg=c))
                button.bind('<Leave>', lambda e, b=button, c=normal_color: b.config(bg=c))
                
                # Ensure proper relief and border for better visibility
                button.config(relief=tk.RAISED, bd=3, fg='black')
                
                # Add focus highlighting
                button.bind('<FocusIn>', lambda e, b=button: b.config(bd=4))
                button.bind('<FocusOut>', lambda e, b=button: b.config(bd=3))
    
    def update_summary(self, text):
        """Update the summary label"""
        self.summary_label.config(text=text)
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

def main():
    app = ModernPSDScanner()
    app.run()

if __name__ == "__main__":
    main()
