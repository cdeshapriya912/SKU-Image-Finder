import os
import shutil
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import time
import csv

##### --- Helper Functions for Index --- #####
def get_documents_folder():
    return os.path.join(os.path.expanduser("~"), "Documents")

def get_save_folder():
    doc_folder = get_documents_folder()
    index_folder = os.path.join(doc_folder, "Image Index")
    os.makedirs(index_folder, exist_ok=True)
    return index_folder

def get_config_path():
    return os.path.join(get_save_folder(), "config.txt")

def save_last_folder(path):
    try:
        with open(get_config_path(), "w", encoding="utf-8") as f:
            f.write(path)
    except Exception:
        pass

def load_last_folder():
    try:
        with open(get_config_path(), "r", encoding="utf-8") as f:
            folder = f.read().strip()
            if os.path.isdir(folder):
                return folder
    except Exception:
        pass
    return ""

def get_save_filename():
    now = time.strftime("%Y-%m-%d_%H-%M-%S")
    return f"{now}_index.csv"

def delete_existing_csvs(folder):
    for filename in os.listdir(folder):
        if filename.lower().endswith('.csv'):
            try:
                os.remove(os.path.join(folder, filename))
            except Exception as e:
                print(f"Could not delete {filename}: {e}")

def get_latest_index_csv():
    folder = get_save_folder()
    if not os.path.isdir(folder):
        return None
    csv_files = [f for f in os.listdir(folder) if f.lower().endswith('.csv')]
    if not csv_files:
        return None
    latest_file = max([os.path.join(folder, f) for f in csv_files], key=os.path.getctime)
    return latest_file

def load_index():
    index_file = get_latest_index_csv()
    if not index_file:
        return None
    df = pd.read_csv(index_file)
    index_dict = {}
    for _, row in df.iterrows():
        sku = str(row['SKU'])
        create_date = row['CreateDate']
        file_path = row['FilePath']
        folder = os.path.basename(os.path.dirname(file_path))
        index_dict[sku] = (create_date, file_path, folder)
    return index_dict

##### --- SKU Image Finder (Tab 1) --- #####
class SKUImageFinder(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.csv_path = tk.StringVar()
        self.copy_folder = tk.StringVar()
        self.sku_status = []
        self.root = parent
        self.create_widgets()

    def create_widgets(self):
        frame = tk.Frame(self)
        frame.pack(pady=10)

        tk.Label(frame, text="Add SKU (.csv):").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        tk.Entry(frame, textvariable=self.csv_path, width=50).grid(row=0, column=1, padx=5)
        tk.Button(frame, text="Browse", command=self.browse_csv).grid(row=0, column=2, padx=5)
        tk.Button(frame, text="Search Images", command=self.run_refresh_thread).grid(row=0, column=3, padx=5)

        tk.Label(frame, text="Copy to (Destination):").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        tk.Entry(frame, textvariable=self.copy_folder, width=50).grid(row=1, column=1, padx=5)
        tk.Button(frame, text="Browse", command=self.browse_copy_folder).grid(row=1, column=2, padx=5)

        # Treeview with SKU, Availability, Folder, Create Date
        self.tree = ttk.Treeview(self, columns=("SKU", "Availability", "Folder", "CreateDate"), show='headings')
        self.tree.heading("SKU", text="SKU")
        self.tree.heading("Availability", text="Availability")
        self.tree.heading("Folder", text="Folder")
        self.tree.heading("CreateDate", text="Create Date")
        self.tree.pack(pady=10, fill=tk.BOTH, expand=True)

        self.summary_label = tk.Label(self, text="", font=("Arial", 12, "bold"))
        self.summary_label.pack(pady=5)

        self.progress = ttk.Progressbar(self, orient="horizontal", length=500, mode="determinate")
        self.progress.pack(pady=5)

        self.percent_label = tk.Label(self, text="", font=("Arial", 10))
        self.percent_label.pack(pady=2)

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)

        self.start_copy_button = tk.Button(btn_frame, text="Start Copy", command=self.start_copy, width=20)
        self.start_copy_button.pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Export CSV", command=self.export_csv, width=20).pack(side=tk.LEFT, padx=10)

        self.footer_label = tk.Label(self, text="Program Developed by Chinthaka Deshapriya 2025", font=("Arial", 9))
        self.footer_label.pack(pady=5)

    def browse_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if path:
            self.csv_path.set(path)
            self.load_skus()

    def browse_copy_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.copy_folder.set(path)

    def load_skus(self):
        try:
            df = pd.read_csv(self.csv_path.get())
            self.sku_list = df.iloc[:, 0].astype(str).tolist()
            self.clear_table()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load CSV: {e}")

    def run_refresh_thread(self):
        thread = threading.Thread(target=self.refresh_table)
        thread.start()

    def refresh_table(self):
        if not hasattr(self, 'sku_list'):
            messagebox.showwarning("No SKU", "Please load SKU CSV file first.")
            return

        index_dict = load_index()
        if index_dict is None:
            messagebox.showerror("Index Not Found", "Image Index CSV not found in Documents/Image Index. Please run the Update Database tab first.")
            return

        self.clear_table()
        self.sku_status = []
        available_count = 0
        not_available_count = 0

        total = len(self.sku_list)
        self.progress["maximum"] = total
        self.progress["value"] = 0

        for idx, sku in enumerate(self.sku_list, 1):
            if sku in index_dict:
                status = "Available"
                create_date, file_path, folder = index_dict[sku]
                available_count += 1
            else:
                status = "N/A"
                create_date, file_path, folder = "-", "-", "-"
                not_available_count += 1

            self.sku_status.append((sku, status, folder, create_date, file_path))
            self.tree.insert("", "end", values=(sku, status, folder, create_date))

            self.progress["value"] = idx
            percent = int((idx / total) * 100)
            self.percent_label.config(text=f"Searching... {percent}%")
            self.root.update_idletasks()

        self.summary_label.config(text=f"Total SKU: {total}  |  Available: {available_count}  |  Not Available: {not_available_count}")
        self.percent_label.config(text="Search Complete")
        self.start_copy_button.config(state=tk.NORMAL)

    def clear_table(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

    def start_copy(self):
        self.start_copy_button.config(state=tk.DISABLED)
        if not os.path.exists(self.copy_folder.get()):
            messagebox.showerror("Error", "Please select a valid destination folder.")
            self.start_copy_button.config(state=tk.NORMAL)
            return

        if not self.sku_status:
            messagebox.showwarning("No Data", "Please search for image availability first.")
            self.start_copy_button.config(state=tk.NORMAL)
            return

        available_files = [(sku, file_path) for sku, status, folder, create_date, file_path in self.sku_status if status == "Available"]

        total = len(available_files)
        if total == 0:
            messagebox.showinfo("No Files", "No available files to copy.")
            self.start_copy_button.config(state=tk.NORMAL)
            return

        self.progress["maximum"] = total
        self.progress["value"] = 0
        copied = 0

        for i, (sku, src) in enumerate(available_files, 1):
            dst = os.path.join(self.copy_folder.get(), f"{sku}.psd")
            try:
                shutil.copy2(src, dst)
                copied += 1
            except Exception as e:
                print(f"Failed to copy {sku}: {e}")
            self.progress["value"] = i
            self.root.update_idletasks()

        messagebox.showinfo("Copy Complete", f"{copied} files copied.")
        self.start_copy_button.config(state=tk.NORMAL)

    def export_csv(self):
        if not self.sku_status:
            messagebox.showwarning("Export Failed", "No data to export.")
            return

        export_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if export_path:
            df = pd.DataFrame(self.sku_status, columns=["SKU", "Availability", "Folder", "CreateDate", "FilePath"])
            df.to_csv(export_path, index=False)
            messagebox.showinfo("Export Complete", "CSV exported successfully.")

##### --- Index Creator (Tab 2) --- #####
class IndexCreator(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.root = parent
        self.image_folder_var = tk.StringVar(value=load_last_folder())
        self.progress_label_var = tk.StringVar(value="Ready.")
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="Select Image Folder:").pack(pady=(16,5))
        tk.Entry(self, textvariable=self.image_folder_var, width=68).pack(pady=2)
        tk.Button(self, text="Browse", command=self.browse_folder, width=12).pack(pady=(0,10))

        self.progress = ttk.Progressbar(self, orient="horizontal", length=350, mode="determinate")
        self.progress.pack(pady=8)
        self.progress_label = tk.Label(self, textvariable=self.progress_label_var, font=("Arial", 10))
        self.progress_label.pack()

       ## tk.Button(self, text="Create Index", command=self.create_index, width=30, bg="#4CAF50", fg="white", height=2).pack(pady=16)
        tk.Button(self, text="Create Index", command=self.create_index, width=30, height=2).pack(pady=16)

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.image_folder_var.set(folder)
            save_last_folder(folder)

    def create_index(self):
        image_folder = self.image_folder_var.get()
        if not image_folder:
            messagebox.showwarning("Input Missing", "Please select an image folder.")
            return
        save_last_folder(image_folder)

        # Gather all .psd files (recursively, skipping AppleDouble files)
        file_list = []
        for root, _, files in os.walk(image_folder):
            for file in files:
                if file.lower().endswith('.psd') and not file.startswith('._'):
                    file_list.append((root, file))
        total_files = len(file_list)
        if total_files == 0:
            messagebox.showwarning("No PSD Files", "No PSD files found in the selected folder.")
            return

        # Set up progress bar
        self.progress['maximum'] = total_files
        self.progress['value'] = 0

        rows = []
        start_time = time.time()
        for idx, (root, file) in enumerate(file_list, 1):
            sku = os.path.splitext(file)[0]
            path = os.path.normpath(os.path.join(root, file))
            try:
                created = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getctime(path)))
            except Exception:
                created = ""
            rows.append([sku, created, path])

            # Update progress bar and label
            percent = int((idx / total_files) * 100)
            elapsed = time.time() - start_time
            est_total = (elapsed / idx) * total_files if idx > 0 else 0
            est_remain = est_total - elapsed if idx > 0 else 0
            self.progress_label_var.set(f"{percent}% - Estimated: {int(est_remain)}s left")
            self.progress['value'] = idx
            self.root.update_idletasks()

        # Prepare save path and delete old CSVs
        save_folder = get_save_folder()
        delete_existing_csvs(save_folder)
        save_filename = get_save_filename()
        save_path = os.path.join(save_folder, save_filename)

        # Write results to CSV
        with open(save_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['SKU', 'CreateDate', 'FilePath'])
            writer.writerows(rows)

        self.progress['value'] = 0
        self.progress_label_var.set("Done.")
        messagebox.showinfo("Done", f"Index created for {total_files} images.\nSaved to:\n{save_path}")

##### --- Main Window with Tabs --- #####
def main():
    root = tk.Tk()
    root.title("Panda SKU Image Finder V4.1")
    root.geometry("1100x700")
    root.resizable(False, False)
    notebook = ttk.Notebook(root)
    finder_tab = SKUImageFinder(notebook)
    index_tab = IndexCreator(notebook)
    notebook.add(finder_tab, text="SKU Image Finder")
    notebook.add(index_tab, text="Update Database")
    notebook.pack(expand=True, fill='both')
    root.mainloop()

if __name__ == "__main__":
    main()
