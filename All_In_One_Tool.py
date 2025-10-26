import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, colorchooser
from PIL import Image, ImageTk, ImageEnhance, ImageFilter, ImageDraw, ImageFont

class ImageTool:
    def __init__(self, root):
        self.root = root
        self.root.title("All-in-One Image Tool")
        self.root.geometry("1100x650")
        self.root.configure(bg="#2b2b2b")

        self.image = None
        self.tk_img = None
        self.image_path = None
        self.start_x = None
        self.start_y = None
        self.rect_id = None
        self.selection_box = None
        self.text_mode = False
        self.text_color = "white"

        self.create_ui()

    def create_ui(self):
        sidebar_frame = tk.Frame(self.root, bg="#1e1e1e", width=220)
        sidebar_frame.pack(side="left", fill="y")

        canvas_sidebar = tk.Canvas(sidebar_frame, bg="#1e1e1e", highlightthickness=0)
        scrollbar = tk.Scrollbar(sidebar_frame, orient="vertical", command=canvas_sidebar.yview)
        scrollable_frame = tk.Frame(canvas_sidebar, bg="#1e1e1e")

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas_sidebar.configure(scrollregion=canvas_sidebar.bbox("all"))
        )

        canvas_sidebar.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas_sidebar.configure(yscrollcommand=scrollbar.set)
        canvas_sidebar.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        buttons = [
            ("Open Image", self.open_image),
            ("Save Image", self.save_image),
            ("Brightness +", lambda: self.adjust_brightness(1.2)),
            ("Brightness -", lambda: self.adjust_brightness(0.8)),
            ("Contrast +", lambda: self.adjust_contrast(1.3)),
            ("Contrast -", lambda: self.adjust_contrast(0.7)),
            ("Rotate Left", lambda: self.rotate_image(-90)),
            ("Rotate Right", lambda: self.rotate_image(90)),
            ("Flip Horizontal", lambda: self.flip_image("H")),
            ("Flip Vertical", lambda: self.flip_image("V")),
            ("Crop Image", self.crop_image_tool),
            ("Remove Background", self.remove_background_tool),
            ("Resize", self.resize_image),
            ("Sharpen", self.sharpen_image),
            ("Add Text", self.add_text_tool),
            ("Reset", self.reset_image),
        ]

        for text, command in buttons:
            btn = tk.Button(
                scrollable_frame,
                text=text,
                command=command,
                bg="#3c3f41",
                fg="white",
                font=("Segoe UI", 10),
                relief="flat",
                height=2,
                width=25,
            )
            btn.pack(pady=3, padx=10)

        self.canvas = tk.Canvas(self.root, bg="#2b2b2b", width=800, height=600)
        self.canvas.pack(side="right", expand=True, padx=10, pady=10)
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_release)

    # ---------- Image Functions ----------
    def open_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )
        if file_path:
            self.image_path = file_path
            self.image = Image.open(file_path).convert("RGBA")
            self.display_image(self.image)

    def save_image(self):
        if not self.image:
            messagebox.showerror("Error", "No image to save.")
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".png")
        if save_path:
            self.image.save(save_path)
            messagebox.showinfo("Saved", "Image saved successfully!")

    def display_image(self, img):
        img = img.copy()
        img.thumbnail((750, 550))
        self.tk_img = ImageTk.PhotoImage(img)
        self.canvas.delete("all")
        self.canvas.create_image(400, 300, image=self.tk_img)

    def adjust_brightness(self, factor):
        if self.image:
            enhancer = ImageEnhance.Brightness(self.image)
            self.image = enhancer.enhance(factor)
            self.display_image(self.image)

    def adjust_contrast(self, factor):
        if self.image:
            enhancer = ImageEnhance.Contrast(self.image)
            self.image = enhancer.enhance(factor)
            self.display_image(self.image)

    def rotate_image(self, angle):
        if self.image:
            self.image = self.image.rotate(angle, expand=True)
            self.display_image(self.image)

    def flip_image(self, mode):
        if self.image:
            if mode == "H":
                self.image = self.image.transpose(Image.FLIP_LEFT_RIGHT)
            else:
                self.image = self.image.transpose(Image.FLIP_TOP_BOTTOM)
            self.display_image(self.image)

    def reset_image(self):
        if self.image_path:
            self.image = Image.open(self.image_path).convert("RGBA")
            self.display_image(self.image)

    def sharpen_image(self):
        if self.image:
            self.image = self.image.filter(ImageFilter.SHARPEN)
            self.display_image(self.image)

    # ---------- Crop ----------
    def crop_image_tool(self):
        if not self.image:
            messagebox.showerror("Error", "Please open an image first.")
            return
        messagebox.showinfo("Crop", "Drag on the image to select the crop area.")
        self.selection_box = "crop"

    def on_mouse_down(self, event):
        if self.text_mode:
            self.place_text(event)
            return
        if not self.selection_box:
            return
        self.start_x, self.start_y = event.x, event.y
        self.rect_id = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y, outline="red", width=2
        )

    def on_mouse_drag(self, event):
        if self.rect_id and self.selection_box:
            self.canvas.coords(self.rect_id, self.start_x, self.start_y, event.x, event.y)

    def on_mouse_release(self, event):
        if not self.selection_box:
            return
        if self.selection_box == "crop":
            self.perform_crop(event)
        elif self.selection_box == "remove_bg":
            self.perform_remove_bg(event)
        self.selection_box = None

    def perform_crop(self, event):
        coords = self.canvas.coords(self.rect_id)
        if coords:
            x0, y0, x1, y1 = map(int, coords)
            img_w, img_h = self.image.size
            ratio_x = img_w / 800
            ratio_y = img_h / 600
            x0, y0, x1, y1 = (
                int(x0 * ratio_x),
                int(y0 * ratio_y),
                int(x1 * ratio_x),
                int(y1 * ratio_y),
            )
            self.image = self.image.crop((x0, y0, x1, y1))
            self.display_image(self.image)
        self.canvas.delete(self.rect_id)

    # ---------- Background Removal ----------
    def remove_background_tool(self):
        if not self.image:
            messagebox.showerror("Error", "Please open an image first.")
            return
        messagebox.showinfo("Remove Background", "Draw a box around the subject to keep it.")
        self.selection_box = "remove_bg"

    def perform_remove_bg(self, event):
        coords = self.canvas.coords(self.rect_id)
        if coords:
            x0, y0, x1, y1 = map(int, coords)
            img_w, img_h = self.image.size
            ratio_x = img_w / 800
            ratio_y = img_h / 600
            x0, y0, x1, y1 = (
                int(x0 * ratio_x),
                int(y0 * ratio_y),
                int(x1 * ratio_x),
                int(y1 * ratio_y),
            )
            mask = Image.new("L", self.image.size, 255)
            draw = ImageDraw.Draw(mask)
            draw.rectangle([x0, y0, x1, y1], fill=0)
            self.image.putalpha(mask)
            self.display_image(self.image)
        self.canvas.delete(self.rect_id)

    # ---------- Resize ----------
    def resize_image(self):
        if not self.image:
            messagebox.showerror("Error", "Please open an image first.")
            return
        try:
            new_width = simpledialog.askinteger("Resize", "Enter new width:")
            new_height = simpledialog.askinteger("Resize", "Enter new height:")
            if new_width and new_height:
                self.image = self.image.resize((new_width, new_height))
                self.display_image(self.image)
                messagebox.showinfo("Success", "Image resized successfully.")
        except Exception as e:
            messagebox.showerror("Error", f"Resize failed: {e}")

    # ---------- Add Text ----------
    def add_text_tool(self):
        if not self.image:
            messagebox.showerror("Error", "Please open an image first.")
            return
        text = simpledialog.askstring("Add Text", "Enter the text to add:")
        if not text:
            return
        size = simpledialog.askinteger("Text Size", "Enter font size:", initialvalue=24)
        color = colorchooser.askcolor(title="Choose text color")[1]
        if not color:
            color = "white"
        self.text_to_add = text
        self.text_color = color
        self.text_size = size
        self.text_mode = True
        messagebox.showinfo("Add Text", "Click anywhere on the image to place your text.")

    def place_text(self, event):
        if not self.image or not self.text_mode:
            return
        img_w, img_h = self.image.size
        ratio_x = img_w / 800
        ratio_y = img_h / 600
        draw_x, draw_y = int(event.x * ratio_x), int(event.y * ratio_y)

        draw = ImageDraw.Draw(self.image)
        try:
            font = ImageFont.truetype("arial.ttf", self.text_size)
        except:
            font = ImageFont.load_default()

        draw.text((draw_x, draw_y), self.text_to_add, fill=self.text_color, font=font)
        self.display_image(self.image)
        self.text_mode = False
        messagebox.showinfo("Done", "Text added successfully!")

# ---------- Run ----------
if __name__ == "__main__":
    root = tk.Tk()
    app = ImageTool(root)
    root.mainloop()
