import customtkinter as ctk
import csv
from tkinter import filedialog, messagebox
from typing import List, Set
from src.generator import SerialGenerator
import threading

class SerialApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Hex Serial Generator")
        self.geometry("800x600")
        
        # Set theme
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.generator = SerialGenerator()
        self.current_batch: List[str] = []
        self.all_generated_raw: Set[str] = set() # Store raw hex to ensure uniqueness

        self.create_widgets()

    def create_widgets(self):
        # Configuration Frame
        self.config_frame = ctk.CTkFrame(self)
        self.config_frame.pack(pady=20, padx=20, fill="x")

        # Column 1
        self.count_label = ctk.CTkLabel(self.config_frame, text="Count (Max 65535):")
        self.count_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.count_entry = ctk.CTkEntry(self.config_frame)
        self.count_entry.grid(row=0, column=1, padx=10, pady=5)
        self.count_entry.insert(0, "100")

        self.length_label = ctk.CTkLabel(self.config_frame, text="Serial Length:")
        self.length_label.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.length_entry = ctk.CTkEntry(self.config_frame)
        self.length_entry.grid(row=1, column=1, padx=10, pady=5)
        self.length_entry.insert(0, "12")

        self.interval_label = ctk.CTkLabel(self.config_frame, text="Delimiter Interval (0 for None):")
        self.interval_label.grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.interval_entry = ctk.CTkEntry(self.config_frame)
        self.interval_entry.grid(row=2, column=1, padx=10, pady=5)
        self.interval_entry.insert(0, "4")

        # Column 2
        self.delimiter_label = ctk.CTkLabel(self.config_frame, text="Delimiter Char:")
        self.delimiter_label.grid(row=0, column=2, padx=10, pady=5, sticky="w")
        self.delimiter_entry = ctk.CTkEntry(self.config_frame)
        self.delimiter_entry.grid(row=0, column=3, padx=10, pady=5)
        self.delimiter_entry.insert(0, "-")

        self.prefix_label = ctk.CTkLabel(self.config_frame, text="Prefix:")
        self.prefix_label.grid(row=1, column=2, padx=10, pady=5, sticky="w")
        self.prefix_entry = ctk.CTkEntry(self.config_frame)
        self.prefix_entry.grid(row=1, column=3, padx=10, pady=5)
        self.prefix_entry.insert(0, "sn-")

        self.suffix_label = ctk.CTkLabel(self.config_frame, text="Suffix:")
        self.suffix_label.grid(row=2, column=2, padx=10, pady=5, sticky="w")
        self.suffix_entry = ctk.CTkEntry(self.config_frame)
        self.suffix_entry.grid(row=2, column=3, padx=10, pady=5)
        self.suffix_entry.insert(0, "")

        # Buttons Frame
        self.btn_frame = ctk.CTkFrame(self)
        self.btn_frame.pack(pady=10, padx=20, fill="x")

        self.generate_btn = ctk.CTkButton(self.btn_frame, text="Generate Batch", command=self.generate_serials)
        self.generate_btn.pack(side="left", padx=10, pady=10)

        self.append_btn = ctk.CTkButton(self.btn_frame, text="Append Next Batch", command=self.append_batch, state="disabled")
        self.append_btn.pack(side="left", padx=10, pady=10)

        self.export_btn = ctk.CTkButton(self.btn_frame, text="Export CSV", command=self.export_csv, state="disabled", fg_color="green", hover_color="darkgreen")
        self.export_btn.pack(side="right", padx=10, pady=10)
        
        self.clear_btn = ctk.CTkButton(self.btn_frame, text="Clear All", command=self.clear_all, fg_color="red", hover_color="darkred")
        self.clear_btn.pack(side="right", padx=10, pady=10)

        # Status Label
        self.status_label = ctk.CTkLabel(self, text="Ready", text_color="gray")
        self.status_label.pack(pady=5)

        # Output Area
        self.textbox = ctk.CTkTextbox(self, width=760, height=350)
        self.textbox.pack(pady=10, padx=20)
        self.textbox.configure(state="disabled")

    def get_config(self):
        try:
            count = int(self.count_entry.get())
            if count > 65535:
                messagebox.showerror("Error", "Count cannot exceed 65535")
                return None
            if count <= 0:
                messagebox.showerror("Error", "Count must be positive")
                return None
                
            length = int(self.length_entry.get())
            if length <= 0:
                messagebox.showerror("Error", "Length must be positive")
                return None

            interval_str = self.interval_entry.get()
            interval = int(interval_str) if interval_str else 0
            
            return {
                "count": count,
                "length": length,
                "delimiter_interval": interval,
                "delimiter_char": self.delimiter_entry.get(),
                "prefix": self.prefix_entry.get(),
                "suffix": self.suffix_entry.get()
            }
        except ValueError:
            messagebox.showerror("Error", "Invalid input values")
            return None

    def generate_serials(self, append=False):
        cfg = self.get_config()
        if not cfg:
            return

        if not append:
            self.current_batch = []
            self.all_generated_raw = set()
            self.textbox.configure(state="normal")
            self.textbox.delete("1.0", "end")
            self.textbox.configure(state="disabled")

        self.status_label.configure(text="Generating...", text_color="blue")
        self.update_idletasks()

        try:
            # We need to extract the raw part if we want to ensure global uniqueness correctly
            # But the generator logic handles "existing_serials" as raw hex strings if we modify it slightly 
            # or we just pass the raw set.
            # In my generator implementation: existing_serials expects raw hex strings if I recall correctly.
            # Let's check generator.py implementation again. 
            # Yes: `if raw_serial in existing_serials: continue`
            # So passing self.all_generated_raw is correct.
            
            new_serials = self.generator.generate_batch(
                count=cfg["count"],
                length=cfg["length"],
                delimiter_interval=cfg["delimiter_interval"],
                delimiter_char=cfg["delimiter_char"],
                prefix=cfg["prefix"],
                suffix=cfg["suffix"],
                existing_serials=self.all_generated_raw
            )
            
            self.current_batch.extend(new_serials)
            
            # Update UI
            self.textbox.configure(state="normal")
            # If appending, maybe add a separator or just list them? 
            # "Append last batch" usually means add more to the list.
            for serial in new_serials:
                self.textbox.insert("end", serial + "\n")
            self.textbox.configure(state="disabled")
            
            self.status_label.configure(text=f"Generated {len(new_serials)} serials (Total: {len(self.current_batch)})", text_color="green")
            
            self.append_btn.configure(state="normal")
            self.export_btn.configure(state="normal")
            
        except ValueError as e:
            messagebox.showerror("Generation Error", str(e))
            self.status_label.configure(text="Error", text_color="red")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")
            self.status_label.configure(text="Error", text_color="red")

    def append_batch(self):
        self.generate_serials(append=True)

    def export_csv(self):
        if not self.current_batch:
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(["Serial Number"])
                    for serial in self.current_batch:
                        writer.writerow([serial])
                messagebox.showinfo("Success", "Export successful!")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export: {e}")

    def clear_all(self):
        self.current_batch = []
        self.all_generated_raw = set()
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.configure(state="disabled")
        self.status_label.configure(text="Ready", text_color="gray")
        self.append_btn.configure(state="disabled")
        self.export_btn.configure(state="disabled")

if __name__ == "__main__":
    app = SerialApp()
    app.mainloop()
