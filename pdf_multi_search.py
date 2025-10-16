import tkinter as tk
from tkinter import filedialog, messagebox
import fitz  # PyMuPDF


class PDFMultiSearchHighlighter:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Multi-Search Highlighter")
        self.root.geometry("1200x800")

        self.pdf_document = None
        self.pdf_path = None
        self.current_page = 0
        self.total_pages = 0
        self.searches = []

        self.colors = [
            (1, 1, 0), (0, 0.7, 1), (1, 0.4, 0.6), (0.58, 0.88, 0.83),
            (1, 0.63, 0.48), (0.87, 0.63, 0.87), (0.53, 0.81, 0.92),
            (0.94, 0.9, 0.55), (1, 0.71, 0.76), (0.6, 0.98, 0.6)
        ]

        self.setup_ui()

    def setup_ui(self):
        top_frame = tk.Frame(self.root, bg="#f0f0f0", pady=10)
        top_frame.pack(fill=tk.X)

        tk.Button(top_frame, text="Open PDF", command=self.open_pdf,
                  bg="#4CAF50", fg="white", font=("Arial", 12, "bold"),
                  padx=20, pady=5).pack(side=tk.LEFT, padx=10)

        self.file_label = tk.Label(top_frame, text="No PDF loaded",
                                   font=("Arial", 10), bg="#f0f0f0")
        self.file_label.pack(side=tk.LEFT, padx=10)

        search_frame = tk.Frame(self.root, bg="#e8e8e8", pady=15)
        search_frame.pack(fill=tk.X)

        tk.Label(search_frame, text="Search Term:", font=("Arial", 11),
                 bg="#e8e8e8").pack(side=tk.LEFT, padx=10)

        self.search_entry = tk.Entry(search_frame, font=("Arial", 11), width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<Return>', lambda e: self.add_search())

        tk.Button(search_frame, text="Add Search", command=self.add_search,
                  bg="#2196F3", fg="white", font=("Arial", 10, "bold"),
                  padx=15, pady=5).pack(side=tk.LEFT, padx=5)

        tk.Button(search_frame, text="Clear All", command=self.clear_all_searches,
                  bg="#f44336", fg="white", font=("Arial", 10, "bold"),
                  padx=15, pady=5).pack(side=tk.LEFT, padx=5)

        self.searches_frame = tk.Frame(self.root, bg="#ffffff", pady=10)
        self.searches_frame.pack(fill=tk.X)

        content_frame = tk.Frame(self.root)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        canvas_frame = tk.Frame(content_frame, bg="#ffffff", relief=tk.SUNKEN, bd=2)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        v_scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        h_scrollbar = tk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        self.canvas = tk.Canvas(canvas_frame, bg="white",
                                yscrollcommand=v_scrollbar.set,
                                xscrollcommand=h_scrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        v_scrollbar.config(command=self.canvas.yview)
        h_scrollbar.config(command=self.canvas.xview)

        nav_frame = tk.Frame(self.root, bg="#f0f0f0", pady=10)
        nav_frame.pack(fill=tk.X)

        tk.Button(nav_frame, text="Previous", command=self.prev_page,
                  bg="#607D8B", fg="white", font=("Arial", 10),
                  padx=15, pady=5).pack(side=tk.LEFT, padx=10)

        self.page_label = tk.Label(nav_frame, text="Page 0 of 0",
                                   font=("Arial", 11, "bold"), bg="#f0f0f0")
        self.page_label.pack(side=tk.LEFT, padx=20)

        tk.Button(nav_frame, text="Next", command=self.next_page,
                  bg="#607D8B", fg="white", font=("Arial", 10),
                  padx=15, pady=5).pack(side=tk.LEFT, padx=10)

        self.match_label = tk.Label(nav_frame, text="",
                                    font=("Arial", 10), bg="#f0f0f0", fg="#4CAF50")
        self.match_label.pack(side=tk.RIGHT, padx=20)

    def open_pdf(self):
        file_path = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )

        if file_path:
            try:
                self.pdf_document = fitz.open(file_path)
                self.pdf_path = file_path
                self.total_pages = len(self.pdf_document)
                self.current_page = 0

                filename = file_path.split('\\')[-1]
                self.file_label.config(text=f"Loaded: {filename}")

                self.render_page()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open PDF: {str(e)}")

    def add_search(self):
        search_term = self.search_entry.get().strip()

        if not search_term:
            return

        if any(s[0] == search_term for s in self.searches):
            messagebox.showinfo("Info", "This search term already exists!")
            return

        if len(self.searches) >= 10:
            messagebox.showwarning("Warning", "Maximum 10 searches allowed!")
            return

        color_index = len(self.searches) % len(self.colors)
        self.searches.append([search_term, self.colors[color_index], True])

        self.search_entry.delete(0, tk.END)
        self.update_searches_display()

        if self.pdf_document:
            self.render_page()

    def remove_search(self, index):
        if 0 <= index < len(self.searches):
            self.searches.pop(index)
            self.update_searches_display()

            if self.pdf_document:
                self.render_page()

    def toggle_search_visibility(self, index):
        if 0 <= index < len(self.searches):
            self.searches[index][2] = not self.searches[index][2]
            self.update_searches_display()

            if self.pdf_document:
                self.render_page()

    def clear_all_searches(self):
        self.searches = []
        self.update_searches_display()

        if self.pdf_document:
            self.render_page()

    def update_searches_display(self):
        for widget in self.searches_frame.winfo_children():
            widget.destroy()

        if not self.searches:
            tk.Label(self.searches_frame, text="No active searches",
                     font=("Arial", 10), bg="#ffffff", fg="#999").pack()
            return

        tk.Label(self.searches_frame, text="Active Searches:",
                 font=("Arial", 11, "bold"), bg="#ffffff").pack(anchor=tk.W, padx=10)

        for idx, (term, color, visible) in enumerate(self.searches):
            search_item = tk.Frame(self.searches_frame, bg="#ffffff")
            search_item.pack(fill=tk.X, padx=10, pady=2)

            color_hex = self.rgb_to_hex(color)
            color_canvas = tk.Canvas(search_item, width=20, height=20,
                                     bg=color_hex, highlightthickness=1,
                                     highlightbackground="#999")
            color_canvas.pack(side=tk.LEFT, padx=5)

            tk.Label(search_item, text=term, font=("Arial", 10),
                     bg="#ffffff").pack(side=tk.LEFT, padx=5)

            toggle_text = "Show" if not visible else "Hide"
            tk.Button(search_item, text=toggle_text,
                      command=lambda i=idx: self.toggle_search_visibility(i),
                      font=("Arial", 9), width=6).pack(side=tk.LEFT, padx=2)

            tk.Button(search_item, text="Remove", fg="red",
                      command=lambda i=idx: self.remove_search(i),
                      font=("Arial", 9), width=6).pack(side=tk.LEFT, padx=2)

    def rgb_to_hex(self, rgb):
        r, g, b = [int(x * 255) for x in rgb]
        return f'#{r:02x}{g:02x}{b:02x}'

    def render_page(self):
        if not self.pdf_document:
            return

        page = self.pdf_document[self.current_page]

        annots = page.annots()
        if annots:
            for annot in annots:
                page.delete_annot(annot)

        total_matches = 0
        for term, color, visible in self.searches:
            if visible:
                areas = page.search_for(term)
                total_matches += len(areas)

                for area in areas:
                    highlight = page.add_highlight_annot(area)
                    highlight.set_colors(stroke=color)
                    highlight.update()

        if total_matches > 0:
            self.match_label.config(text=f"✓ {total_matches} matches on this page")
        else:
            self.match_label.config(text="")

        zoom = 2.0
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)

        img_data = pix.tobytes("ppm")
        self.photo = tk.PhotoImage(data=img_data)

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo)
        self.canvas.config(scrollregion=self.canvas.bbox(tk.ALL))

        self.page_label.config(text=f"Page {self.current_page + 1} of {self.total_pages}")

    def prev_page(self):
        if self.pdf_document and self.current_page > 0:
            self.current_page -= 1
            self.render_page()

    def next_page(self):
        if self.pdf_document and self.current_page < self.total_pages - 1:
            self.current_page += 1
            self.render_page()


if __name__ == "__main__":
    root = tk.Tk()
    app = PDFMultiSearchHighlighter(root)
    root.mainloop()