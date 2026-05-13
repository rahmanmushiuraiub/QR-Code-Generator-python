import os
import tkinter as tk
from tkinter import filedialog, colorchooser, messagebox

import qrcode
from PIL import Image, ImageDraw, ImageTk


class QRGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("QR Code Generator")
        self.root.geometry("620x520")
        self.root.resizable(False, False)

        self.logo_path = None
        self.preview_image = None
        self.custom_color = "#000000"
        self.gradient_color1 = "#000000"
        self.gradient_color2 = "#0000FF"

        self._build_ui()

    def _build_ui(self):
        frame = tk.Frame(self.root, padx=12, pady=12)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Enter text or URL:", font=(None, 11, "bold")).grid(row=0, column=0, sticky="w")
        self.input_text = tk.Text(frame, width=48, height=5, wrap="word")
        self.input_text.grid(row=1, column=0, columnspan=3, pady=(4, 12), sticky="w")

        tk.Label(frame, text="QR size:", font=(None, 10)).grid(row=2, column=0, sticky="w")
        self.size_var = tk.IntVar(value=10)
        self.size_spin = tk.Spinbox(frame, from_=4, to=20, width=5, textvariable=self.size_var)
        self.size_spin.grid(row=2, column=1, sticky="w")
        tk.Label(frame, text="(higher = larger PNG)").grid(row=2, column=2, sticky="w")

        tk.Label(frame, text="Color style:", font=(None, 10)).grid(row=3, column=0, sticky="w", pady=(12, 0))
        self.color_mode = tk.StringVar(value="black")
        modes = ["black", "blue", "custom", "gradient"]
        for idx, mode in enumerate(modes):
            text = mode.capitalize()
            tk.Radiobutton(frame, text=text, variable=self.color_mode, value=mode, command=self._update_color_controls).grid(row=4, column=idx, sticky="w")

        self.custom_color_button = tk.Button(frame, text="Pick custom color", command=self._pick_custom_color, state="disabled")
        self.custom_color_button.grid(row=5, column=0, pady=(8, 0), sticky="w")
        self.custom_color_label = tk.Label(frame, text=self.custom_color, bg=self.custom_color, width=10, relief="sunken")
        self.custom_color_label.grid(row=5, column=1, sticky="w", padx=(4, 0))

        self.gradient_button1 = tk.Button(frame, text="Gradient start", command=self._pick_gradient_start, state="disabled")
        self.gradient_button1.grid(row=6, column=0, pady=(8, 0), sticky="w")
        self.gradient_label1 = tk.Label(frame, text=self.gradient_color1, bg=self.gradient_color1, width=10, relief="sunken")
        self.gradient_label1.grid(row=6, column=1, sticky="w", padx=(4, 0))

        self.gradient_button2 = tk.Button(frame, text="Gradient end", command=self._pick_gradient_end, state="disabled")
        self.gradient_button2.grid(row=6, column=2, pady=(8, 0), sticky="w")
        self.gradient_label2 = tk.Label(frame, text=self.gradient_color2, bg=self.gradient_color2, width=10, relief="sunken")
        self.gradient_label2.grid(row=6, column=3, sticky="w", padx=(4, 0))

        logo_frame = tk.Frame(frame)
        logo_frame.grid(row=7, column=0, columnspan=4, pady=(14, 0), sticky="w")
        tk.Button(logo_frame, text="Add logo", command=self._select_logo).pack(side="left")
        self.logo_label = tk.Label(logo_frame, text="No logo selected", fg="#555555")
        self.logo_label.pack(side="left", padx=(10, 0))

        action_frame = tk.Frame(frame)
        action_frame.grid(row=8, column=0, columnspan=4, pady=(16, 0), sticky="w")
        tk.Button(action_frame, text="Generate Preview", command=self._generate_preview, width=16).pack(side="left")
        tk.Button(action_frame, text="Save PNG", command=self._save_png, width=12).pack(side="left", padx=(10, 0))

        preview_border = tk.LabelFrame(frame, text="Preview", padx=8, pady=8)
        preview_border.grid(row=9, column=0, columnspan=4, pady=(16, 0), sticky="nsew")
        self.preview_label = tk.Label(preview_border, bg="#f0f0f0", width=48, height=20)
        self.preview_label.pack(fill="both", expand=True)

        self._update_color_controls()

    def _pick_custom_color(self):
        color = colorchooser.askcolor(title="Choose QR color", color=self.custom_color)
        if color and color[1]:
            self.custom_color = color[1]
            self.custom_color_label.config(text=self.custom_color, bg=self.custom_color)

    def _pick_gradient_start(self):
        color = colorchooser.askcolor(title="Gradient start color", color=self.gradient_color1)
        if color and color[1]:
            self.gradient_color1 = color[1]
            self.gradient_label1.config(text=self.gradient_color1, bg=self.gradient_color1)

    def _pick_gradient_end(self):
        color = colorchooser.askcolor(title="Gradient end color", color=self.gradient_color2)
        if color and color[1]:
            self.gradient_color2 = color[1]
            self.gradient_label2.config(text=self.gradient_color2, bg=self.gradient_color2)

    def _update_color_controls(self):
        mode = self.color_mode.get()
        self.custom_color_button.config(state="normal" if mode == "custom" else "disabled")
        self.gradient_button1.config(state="normal" if mode == "gradient" else "disabled")
        self.gradient_button2.config(state="normal" if mode == "gradient" else "disabled")

    def _select_logo(self):
        path = filedialog.askopenfilename(
            title="Select logo image",
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif"), ("All files", "*")],
        )
        if path:
            self.logo_path = path
            self.logo_label.config(text=os.path.basename(path), fg="#000000")

    def _generate_preview(self):
        try:
            qr_img = self._build_qr_image()
            self._display_preview(qr_img)
        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def _save_png(self):
        try:
            qr_img = self._build_qr_image()
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG image", "*.png")],
            title="Save QR code as PNG",
        )
        if not file_path:
            return

        qr_img.save(file_path)
        messagebox.showinfo("Saved", f"QR code saved to:\n{file_path}")

    def _build_qr_image(self):
        data = self.input_text.get("1.0", "end").strip()
        if not data:
            raise ValueError("Please enter text or a URL before generating a QR code.")

        box_size = max(4, min(20, self.size_var.get()))
        qr = qrcode.QRCode(
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            border=4,
            box_size=box_size,
        )
        qr.add_data(data)
        qr.make(fit=True)

        mode = self.color_mode.get()
        if mode == "blue":
            qr_img = qr.make_image(fill_color="#0B3D91", back_color="white").convert("RGB")
        elif mode == "custom":
            qr_img = qr.make_image(fill_color=self.custom_color, back_color="white").convert("RGB")
        elif mode == "gradient":
            base = qr.make_image(fill_color="black", back_color="white").convert("RGB")
            gradient = self._create_gradient(base.size, self.gradient_color1, self.gradient_color2)
            mask = base.convert("L").point(lambda px: 255 if px == 0 else 0)
            qr_img = Image.composite(gradient, Image.new("RGB", base.size, "white"), mask)
        else:
            qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

        if self.logo_path:
            qr_img = self._add_logo(qr_img, self.logo_path)

        return qr_img

    def _create_gradient(self, size, start_color, end_color):
        width, height = size
        gradient = Image.new("RGB", (width, height), start_color)
        draw = ImageDraw.Draw(gradient)
        start_rgb = self._hex_to_rgb(start_color)
        end_rgb = self._hex_to_rgb(end_color)

        for y in range(height):
            ratio = y / max(height - 1, 1)
            r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * ratio)
            g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * ratio)
            b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b))

        return gradient

    @staticmethod
    def _hex_to_rgb(hex_color):
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))

    def _add_logo(self, qr_img, logo_path):
        try:
            logo = Image.open(logo_path).convert("RGBA")
        except Exception as exc:
            raise ValueError(f"Unable to open logo image: {exc}")

        qr_width, qr_height = qr_img.size
        max_logo_size = int(min(qr_width, qr_height) * 0.22)
        logo.thumbnail((max_logo_size, max_logo_size), Image.LANCZOS)

        logo_width, logo_height = logo.size
        pos = ((qr_width - logo_width) // 2, (qr_height - logo_height) // 2)

        combined = qr_img.convert("RGBA")
        combined.paste(logo, pos, logo)
        return combined.convert("RGB")

    def _display_preview(self, image):
        preview_size = 320
        preview = image.copy()
        preview.thumbnail((preview_size, preview_size), Image.LANCZOS)
        self.preview_image = ImageTk.PhotoImage(preview)
        self.preview_label.config(image=self.preview_image, text="")


if __name__ == "__main__":
    root = tk.Tk()
    app = QRGeneratorApp(root)
    root.mainloop()
