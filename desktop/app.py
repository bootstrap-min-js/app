import tkinter as tk
from tkinter import ttk, messagebox
import requests
import uuid
import json
from datetime import datetime

class SubscriptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Subscription Manager")
        self.root.geometry("600x500")
        
        # API Configuration
        self.api_url = "http://localhost:5000/api"
        
        # Get local MAC address
        self.mac_address = self.get_mac_address()
        
        self.setup_ui()
        self.check_subscription_status()
    
    def get_mac_address(self):
        """Get the MAC address of the current machine"""
        mac = ':'.join(['{:02x}'.format((uuid.getnode() >> ele) & 0xff) 
                       for ele in range(0,8*6,8)][::-1])
        return mac.upper()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Subscription Manager", 
                               font=('Helvetica', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # MAC Address Display
        mac_frame = ttk.LabelFrame(main_frame, text="Device Information", padding="10")
        mac_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Label(mac_frame, text="MAC Address:").grid(row=0, column=0, sticky=tk.W)
        self.mac_label = ttk.Label(mac_frame, text=self.mac_address, font=('Courier', 12))
        self.mac_label.grid(row=0, column=1, sticky=tk.W, padx=10)
        
        # Status Display
        status_frame = ttk.LabelFrame(main_frame, text="Subscription Status", padding="10")
        status_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Label(status_frame, text="Status:").grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(status_frame, text="Checking...", font=('Helvetica', 12, 'bold'))
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=10)
        
        ttk.Label(status_frame, text="End Date:").grid(row=1, column=0, sticky=tk.W)
        self.end_date_label = ttk.Label(status_frame, text="-")
        self.end_date_label.grid(row=1, column=1, sticky=tk.W, padx=10)
        
        ttk.Label(status_frame, text="Days Remaining:").grid(row=2, column=0, sticky=tk.W)
        self.days_label = ttk.Label(status_frame, text="-")
        self.days_label.grid(row=2, column=1, sticky=tk.W, padx=10)
        
        # Action Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        self.subscribe_btn = ttk.Button(button_frame, text="Subscribe", 
                                        command=self.create_subscription)
        self.subscribe_btn.grid(row=0, column=0, padx=5)
        
        self.extend_btn = ttk.Button(button_frame, text="Extend Subscription", 
                                     command=self.extend_subscription)
        self.extend_btn.grid(row=0, column=1, padx=5)
        
        self.refresh_btn = ttk.Button(button_frame, text="Refresh", 
                                      command=self.check_subscription_status)
        self.refresh_btn.grid(row=0, column=2, padx=5)
        
        # Extend Dialog
        self.extend_dialog = None
        
        # Subscription History
        history_frame = ttk.LabelFrame(main_frame, text="Details", padding="10")
        history_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        self.details_text = tk.Text(history_frame, height=8, width=70)
        self.details_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, 
                                 command=self.details_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.details_text.configure(yscrollcommand=scrollbar.set)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
    
    def check_subscription_status(self):
        """Check the current subscription status"""
        try:
            response = requests.get(
                f"{self.api_url}/subscription/{self.mac_address}/verify",
                timeout=5
            )
            data = response.json()
            
            if data.get('is_valid'):
                self.status_label.config(text="ACTIVE", foreground="green")
                self.end_date_label.config(text=data.get('end_date', '-')[:10])
                self.days_label.config(text=str(data.get('days_remaining', 0)))
                self.subscribe_btn.config(state='disabled')
            else:
                self.status_label.config(text="INACTIVE", foreground="red")
                self.end_date_label.config(text="-")
                self.days_label.config(text="-")
                self.subscribe_btn.config(state='normal')
            
            self.details_text.insert(tk.END, f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ")
            self.details_text.insert(tk.END, f"Status: {data.get('message', 'Unknown')}\n")
            
        except requests.exceptions.RequestException as e:
            self.status_label.config(text="ERROR", foreground="orange")
            self.details_text.insert(tk.END, f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ")
            self.details_text.insert(tk.END, f"Connection Error: {str(e)}\n")
            messagebox.showerror("Error", f"Cannot connect to server: {str(e)}")
    
    def create_subscription(self):
        """Create a new subscription"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Create Subscription")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Duration (days):").grid(row=0, column=0, padx=10, pady=10)
        duration_var = tk.StringVar(value="30")
        duration_entry = ttk.Entry(dialog, textvariable=duration_var, width=20)
        duration_entry.grid(row=0, column=1, padx=10, pady=10)
        duration_entry.focus()
        
        def submit():
            try:
                days = int(duration_var.get())
                if days <= 0:
                    raise ValueError("Days must be positive")
                
                response = requests.post(
                    f"{self.api_url}/subscription",
                    json={"mac_address": self.mac_address, "duration_days": days},
                    timeout=5
                )
                
                if response.status_code == 201:
                    messagebox.showinfo("Success", "Subscription created successfully!")
                    self.check_subscription_status()
                    dialog.destroy()
                else:
                    error = response.json().get('error', 'Unknown error')
                    messagebox.showerror("Error", error)
                    
            except ValueError as e:
                messagebox.showerror("Error", str(e))
            except requests.exceptions.RequestException as e:
                messagebox.showerror("Error", f"Connection error: {str(e)}")
        
        ttk.Button(dialog, text="Create", command=submit).grid(row=1, column=0, pady=10)
        ttk.Button(dialog, text="Cancel", command=dialog.destroy).grid(row=1, column=1, pady=10)
    
    def extend_subscription(self):
        """Extend existing subscription"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Extend Subscription")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Extend by (days):").grid(row=0, column=0, padx=10, pady=10)
        duration_var = tk.StringVar(value="30")
        duration_entry = ttk.Entry(dialog, textvariable=duration_var, width=20)
        duration_entry.grid(row=0, column=1, padx=10, pady=10)
        duration_entry.focus()
        
        def submit():
            try:
                days = int(duration_var.get())
                if days <= 0:
                    raise ValueError("Days must be positive")
                
                response = requests.put(
                    f"{self.api_url}/subscription/{self.mac_address}",
                    json={"duration_days": days},
                    timeout=5
                )
                
                if response.status_code == 200:
                    messagebox.showinfo("Success", "Subscription extended successfully!")
                    self.check_subscription_status()
                    dialog.destroy()
                else:
                    error = response.json().get('error', 'Unknown error')
                    messagebox.showerror("Error", error)
                    
            except ValueError as e:
                messagebox.showerror("Error", str(e))
            except requests.exceptions.RequestException as e:
                messagebox.showerror("Error", f"Connection error: {str(e)}")
        
        ttk.Button(dialog, text="Extend", command=submit).grid(row=1, column=0, pady=10)
        ttk.Button(dialog, text="Cancel", command=dialog.destroy).grid(row=1, column=1, pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = SubscriptionApp(root)
    root.mainloop()
