import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image, ImageTk
import numpy as np
import webcolors 
from scipy.spatial import KDTree
import threading
import time

class ColorExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Color Palette Extractor")
        self.root.geometry("1000x600")
        
        # Prepare KDTree for color names
        self.css3_names = []
        self.css3_rgb = []
        for name in webcolors.names("css3"):
            self.css3_names.append(name)
            self.css3_rgb.append(webcolors.name_to_rgb(name, spec="css3"))
        self.kdtree = KDTree(self.css3_rgb)
        
        self.setup_ui()
        
    def setup_ui(self):
        # Left frame for image
        self.left_frame = tk.Frame(self.root, width=400, bg="#f0f0f0")
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        self.left_frame.pack_propagate(False)
        
        self.btn_upload = tk.Button(self.left_frame, text="Upload Image", command=self.upload_image, font=("Arial", 12))
        self.btn_upload.pack(pady=20)
        
        self.lbl_image = tk.Label(self.left_frame, text="No image selected", bg="#e0e0e0")
        self.lbl_image.pack(expand=True, fill=tk.BOTH)
        
        self.lbl_status = tk.Label(self.left_frame, text="", fg="blue", bg="#f0f0f0")
        self.lbl_status.pack(pady=10)
        
        # Right frame for colors list
        self.right_frame = tk.Frame(self.root)
        self.right_frame.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        # Treeview
        columns = ("hex", "percentage", "name")
        self.tree = ttk.Treeview(self.right_frame, columns=columns, show="headings")
        self.tree.heading("hex", text="Hex Code")
        self.tree.heading("percentage", text="Percentage")
        self.tree.heading("name", text="Color Name (Top 5)")
        
        self.tree.column("hex", width=100, anchor="center")
        self.tree.column("percentage", width=100, anchor="center")
        self.tree.column("name", width=200, anchor="center")
        
        self.scrollbar = ttk.Scrollbar(self.right_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scrollbar.set)
        
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        
    def upload_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif")]
        )
        if not file_path:
            return
            
        # Load and display image (resized for UI)
        try:
            img = Image.open(file_path).convert("RGB")
            
            # Keep full image for processing
            self.full_img = img
            
            # Resize for display
            display_img = img.copy()
            display_img.thumbnail((380, 450))
            self.tk_img = ImageTk.PhotoImage(display_img)
            self.lbl_image.config(image=self.tk_img, text="")
            
            # Clear previous treeview
            for item in self.tree.get_children():
                self.tree.delete(item)
                
            self.lbl_status.config(text="Processing full image... this may take a while.", fg="red")
            self.btn_upload.config(state=tk.DISABLED)
            
            # Start processing thread
            threading.Thread(target=self.process_image, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image: {e}")
            
    def process_image(self):
        try:
            # Get numpy array
            arr = np.array(self.full_img)
            
            # Reshape to a list of pixels
            pixels = arr.reshape(-1, 3)
            total_pixels = pixels.shape[0]
            
            self.update_status("Finding unique colors...")
            
            # Find unique colors and their counts
            unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)
            
            # Sort by count (descending)
            sorted_indices = np.argsort(-counts)
            unique_colors = unique_colors[sorted_indices]
            counts = counts[sorted_indices]
            
            self.update_status("Populating list...")
            
            # We must be careful not to completely freeze the UI if there are millions of colors.
            # We will gather the data and then insert it in chunks via the main thread.
            
            color_data = []
            for i in range(len(unique_colors)):
                r, g, b = unique_colors[i]
                hex_val = f"#{r:02x}{g:02x}{b:02x}"
                pct = (counts[i] / total_pixels) * 100
                
                name = ""
                # Only top 5 get names
                if i < 5:
                    dist, idx = self.kdtree.query((r, g, b))
                    name = self.css3_names[idx]
                
                fg_col = self.get_fg_color(hex_val)
                color_data.append((hex_val, f"{pct:.4f}%", name, hex_val, fg_col))
                
            # Now insert into treeview in main thread
            self.root.after(0, self.insert_data_in_chunks, color_data, 0)
            
        except Exception as e:
            self.root.after(0, lambda err=e: messagebox.showerror("Error", f"Processing failed: {err}"))
            self.root.after(0, self.reset_ui)

    def insert_data_in_chunks(self, color_data, start_idx):
        chunk_size = 5000
        end_idx = min(start_idx + chunk_size, len(color_data))
        
        for i in range(start_idx, end_idx):
            hex_val, pct_str, name, bg_col, fg_col = color_data[i]
            
            # We use the hex value as the tag name so we can color the row
            tag_name = f"tag_{bg_col}"
            self.tree.insert("", "end", values=(hex_val, pct_str, name), tags=(tag_name,))
            self.tree.tag_configure(tag_name, background=bg_col, foreground=fg_col)
            
        if end_idx < len(color_data):
            self.update_status(f"Populating list... {end_idx}/{len(color_data)}")
            self.root.after(50, self.insert_data_in_chunks, color_data, end_idx)
        else:
            self.update_status(f"Done! Found {len(color_data)} unique colors.")
            self.reset_ui()
            
    def get_fg_color(self, hex_color):
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        luminance = (0.299*r + 0.587*g + 0.114*b) / 255
        if luminance > 0.5:
            return '#000000'
        else:
            return '#ffffff'
            
    def update_status(self, text):
        self.root.after(0, lambda t=text: self.lbl_status.config(text=t))
        
    def reset_ui(self):
        self.btn_upload.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = ColorExtractorApp(root)
    root.mainloop()
