# Import required modules
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk  # For background image resizing


# Define the RestaurantOrderManagement class
class RestaurantOrderManagement:
    def __init__(self, root):
        self.root = root
        self.root.title("Restaurant Management App")

        # Menu items with prices in USD
        self.menu_items = {
            "FRIES MEAL": 2.0,
            "LUNCH MEAL": 2.0,
            "BURGER MEAL": 3.0,
            "PIZZA MEAL": 4.0,
            "CHEESE BURGER": 2.5,
            "DRINKS": 1.0
        }

        self.exchange_rate = 82.0  # USD to INR

        # Setup UI
        self.setup_background()
        self.create_widgets()

        # Bind window resize
        self.root.bind("<Configure>", self.on_resize)

    def setup_background(self):
        # Create canvas for background
        self.canvas = tk.Canvas(self.root)
        self.canvas.pack(fill="both", expand=True)

        try:
            # Load and resize background image
            original_image = Image.open("image.jpg")
            self.bg_image = ImageTk.PhotoImage(original_image)  # Keep reference
            self.canvas.create_image(0, 0, anchor=tk.NW, image=self.bg_image)
        except Exception as e:
            print(f"Background image not found: {e}")
            self.canvas.configure(bg="#f4f4f4")  # Fallback color

    def create_widgets(self):
        # Create centered frame
        self.frame = ttk.Frame(self.root, padding="20")
        self.frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Title
        ttk.Label(
            self.frame,
            text="Restaurant Order Management",
            font=("Arial", 20, "bold")
        ).grid(row=0, columnspan=3, pady=(0, 20))

        # Dictionaries to store references
        self.menu_labels = {}
        self.menu_quantities = {}

        # Validation command for entries
        vcmd = (self.root.register(self.validate_quantity), '%P')

        # Create menu items
        for i, (item, price) in enumerate(self.menu_items.items(), start=1):
            # Label: Item name and price
            label = ttk.Label(self.frame, text="", font=("Arial", 12))
            label.grid(row=i, column=0, sticky="w", padx=(0, 10), pady=5)
            self.menu_labels[item] = label

            # Entry: Quantity
            entry = ttk.Entry(self.frame, width=8, justify="center", validate='key', validatecommand=vcmd)
            entry.grid(row=i, column=1, padx=5, pady=5)
            self.menu_quantities[item] = entry

        # Currency selection
        ttk.Label(self.frame, text="Currency:", font=("Arial", 12)).grid(
            row=len(self.menu_items) + 1, column=0, sticky="w", padx=(0, 10), pady=(15, 5)
        )

        self.currency_var = tk.StringVar(value="USD")
        currency_combo = ttk.Combobox(
            self.frame,
            textvariable=self.currency_var,
            values=['USD', 'INR'],
            state="readonly",
            width=10
        )
        currency_combo.grid(row=len(self.menu_items) + 1, column=1, pady=(15, 5), sticky="w")
        currency_combo.bind("<<ComboboxSelected>>", lambda e: self.update_menu_prices())

        # Buttons
        button_frame = ttk.Frame(self.frame)
        button_frame.grid(row=len(self.menu_items) + 2, columnspan=3, pady=20)

        ttk.Button(
            button_frame,
            text="Place Order",
            command=self.place_order
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Clear",
            command=self.clear_order
        ).pack(side="left", padx=5)

        # Initial price update
        self.update_menu_prices()

    def validate_quantity(self, new_value):
        """Allow empty or digits only"""
        return new_value == "" or new_value.isdigit()

    def update_menu_prices(self):
        """Update displayed prices based on selected currency"""
        currency = self.currency_var.get()
        symbol = "₹" if currency == "INR" else "$"
        rate = self.exchange_rate if currency == "INR" else 1.0

        for item, label in self.menu_labels.items():
            price = self.menu_items[item] * rate
            label.config(text=f"{item} ({symbol}{price:.2f}):")

    def on_resize(self, event):
        """Keep frame centered and resize background"""
        if event.widget == self.root:
            # Resize background image
            try:
                width, height = event.width, event.height
                resized = self.bg_image._PhotoImage__photo.zoom(
                    width // self.bg_image.width(),
                    height // self.bg_image.height()
                ) if hasattr(self.bg_image, 'width') else self.bg_image

                # Better: reload and resize image
                img = Image.open("background.png").resize((width, height), Image.Resampling.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(img)
                self.canvas.delete("all")
                self.canvas.create_image(0, 0, anchor=tk.NW, image=self.bg_photo)
            except:
                pass  # Skip if image not available

            # Keep frame centered
            self.frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def place_order(self):
        """Calculate total and show order summary"""
        total_cost = 0.0
        order_summary = "Order Summary:\n\n"
        currency = self.currency_var.get()
        symbol = "₹" if currency == "INR" else "$"
        rate = self.exchange_rate if currency == "INR" else 1.0
        has_items = False

        for item, entry in self.menu_quantities.items():
            qty_text = entry.get().strip()
            if qty_text.isdigit() and int(qty_text) > 0:
                quantity = int(qty_text)
                price = self.menu_items[item] * rate
                cost = quantity * price
                total_cost += cost
                has_items = True
                order_summary += f"{item}: {quantity} × {symbol}{price:.2f} = {symbol}{cost:.2f}\n"

        if has_items:
            order_summary += f"\n{'='*30}\nTotal: {symbol}{total_cost:.2f}"
            messagebox.showinfo("Order Placed Successfully!", saved_message=order_summary)
            self.clear_order()  # Optional: auto-clear after order
        else:
            messagebox.showerror("No Items", "Please order at least one item.")

    def clear_order(self):
        """Clear all quantity fields"""
        for entry in self.menu_quantities.values():
            entry.delete(0, tk.END)


# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    root.state('zoomed')  # Fullscreen (or use geometry("1000x700"))
    # root.geometry("1000x700")  # Alternative fixed size
    app = RestaurantOrderManagement(root)
    root.mainloop()