import tkinter as tk
from tkinter import ttk, messagebox
from track import ExpenseTracker
from reminder import BillReminder
from budget_planner import BudgetPlanner
import datetime as dt
import json
from pathlib import Path

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.widget.bind('<Enter>', self.enter)
        self.widget.bind('<Leave>', self.leave)

    def enter(self, event=None):
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 20
        
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        
        label = ttk.Label(self.tooltip, text=self.text, background="#ffffe0", 
                         relief='solid', borderwidth=1)
        label.pack()

    def leave(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

class ExpenseTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.tracker = ExpenseTracker()
        
        # Configure window
        self.root.minsize(900, 700)
        self.root.geometry("1024x768")
        self.root.configure(bg='#f5f5f5')
        
        # Currency configuration with static conversion rates
        self.currencies = {
            'INR': {'symbol': '₹', 'name': 'Indian Rupee', 'rate': 1.0},
            'USD': {'symbol': '$', 'name': 'US Dollar', 'rate': 0.012},  # 1 INR = 0.012 USD
            'EUR': {'symbol': '€', 'name': 'Euro', 'rate': 0.011},       # 1 INR = 0.011 EUR
            'GBP': {'symbol': '£', 'name': 'British Pound', 'rate': 0.0096}, # 1 INR = 0.0096 GBP
            'JPY': {'symbol': '¥', 'name': 'Japanese Yen', 'rate': 1.77},    # 1 INR = 1.77 JPY
            'AUD': {'symbol': 'A$', 'name': 'Australian Dollar', 'rate': 0.019}, # 1 INR = 0.019 AUD
            'CAD': {'symbol': 'C$', 'name': 'Canadian Dollar', 'rate': 0.016},  # 1 INR = 0.016 CAD
            'SGD': {'symbol': 'S$', 'name': 'Singapore Dollar', 'rate': 0.016}  # 1 INR = 0.016 SGD
        }
        
        # Set default currency
        self.current_currency = 'INR'
        
        # Create preferences directory if it doesn't exist
        self.config_dir = Path('preferences')
        self.config_dir.mkdir(exist_ok=True)
        self.config_file = self.config_dir / 'currency_preference.json'
import datetime as dt
import json
from pathlib import Path

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.widget.bind('<Enter>', self.enter)
        self.widget.bind('<Leave>', self.leave)

    def enter(self, event=None):
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 20
        
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        
        label = ttk.Label(self.tooltip, text=self.text, background="#ffffe0", 
                         relief='solid', borderwidth=1)
        label.pack()

    def leave(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

class ExpenseTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.tracker = ExpenseTracker()
        
        # Configure window
        self.root.minsize(900, 700)
        self.root.geometry("1024x768")
        self.root.configure(bg='#f5f5f5')
        
        # Currency configuration
        self.currencies = {
            'INR': {'symbol': '₹', 'name': 'Indian Rupee', 'rate': 1.0},
            'USD': {'symbol': '$', 'name': 'US Dollar', 'rate': 0.012},
            'EUR': {'symbol': '€', 'name': 'Euro', 'rate': 0.011},
            'GBP': {'symbol': '£', 'name': 'British Pound', 'rate': 0.0096},
            'JPY': {'symbol': '¥', 'name': 'Japanese Yen', 'rate': 1.77},
            'AUD': {'symbol': 'A$', 'name': 'Australian Dollar', 'rate': 0.019},
            'CAD': {'symbol': 'C$', 'name': 'Canadian Dollar', 'rate': 0.016},
            'SGD': {'symbol': 'S$', 'name': 'Singapore Dollar', 'rate': 0.016}
        }
        
        # Load configuration
        self.config_file = Path('config.json')
        self.config = self.load_config()
        
        # Set default currency and load preferences
        self.current_currency = 'INR'
        self.load_preferences()
        
        # Set window icon (if available)
        try:
            self.root.iconbitmap('expense_icon.ico')
        except:
            pass
            
        # Configure styles
        self.setup_styles()
        
        # Main container with weight configuration for responsiveness
        self.main_frame = ttk.Frame(root, padding="20", style='Main.TFrame')
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for responsiveness
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        # Setup UI components
        self.setup_input_frame()
        self.setup_expense_list()
        self.setup_summary_frame()
        
        # Initial update
        self.update_expense_list()
        self.update_summary()
        
        # Set focus to description entry
        self.description_entry.focus()
        
    def create_tooltips(self):
        """Create tooltips for input widgets"""
        ToolTip(self.description_entry, "Enter a description for the expense")
        ToolTip(self.amount_entry, "Enter the amount spent")
        ToolTip(self.category_combo, "Select or enter a category")
        ToolTip(self.add_button, "Click to add the expense (or press Enter)")

    def setup_styles(self):
        # Configure custom styles for widgets
        style = ttk.Style()
        
        # Configure theme
        if 'vista' in style.theme_names():
            style.theme_use('vista')
        elif 'winnative' in style.theme_names():
            style.theme_use('winnative')
            
        # Frame styles
        style.configure('Main.TFrame', background='#f5f5f5')
        style.configure('Secondary.TFrame', background='#ffffff')
        
        # Label styles
        style.configure('Header.TLabel', 
                       font=('Segoe UI', 12, 'bold'),
                       padding=5)
        style.configure('Summary.TLabel',
                       font=('Segoe UI', 11),
                       padding=5)
        style.configure('Budget.TLabel',
                       font=('Segoe UI', 11, 'bold'),
                       foreground='green',
                       padding=5)
                       
        # Entry style
        style.configure('Input.TEntry', 
                       padding=8,
                       font=('Segoe UI', 10))
        
        # Button styles
        style.configure('Add.TButton', 
                       padding=(15, 8),
                       font=('Segoe UI', 10, 'bold'))
        style.configure('Delete.TButton',
                       padding=8,
                       foreground='red')
                       
        # Combobox style
        style.configure('TCombobox',
                       padding=5,
                       font=('Segoe UI', 10))
        
        # Treeview styles
        style.configure('Expense.Treeview',
                       rowheight=30,
                       font=('Segoe UI', 10),
                       background='#ffffff',
                       fieldbackground='#ffffff')
        style.configure('Expense.Treeview.Heading',
                       font=('Segoe UI', 10, 'bold'),
                       padding=5)
                       
        # Configure Treeview selection colors
        style.map('Expense.Treeview',
                 background=[('selected', '#007acc')],
                 foreground=[('selected', '#ffffff')])

    def setup_input_frame(self):
        input_frame = ttk.LabelFrame(self.main_frame, text="Add New Expense", padding="15", style='Secondary.TFrame')
        input_frame.grid(row=0, column=0, columnspan=2, padx=5, pady=(0, 15), sticky=(tk.W, tk.E))
        
        # Configure grid weights for responsive layout
        for i in range(7):  # We have 7 columns
            input_frame.grid_columnconfigure(i, weight=1, uniform='column')
            
        # Description
        ttk.Label(input_frame, text="Description:", style='Header.TLabel').grid(row=0, column=0, padx=(5, 10), pady=10)
        self.description_var = tk.StringVar()
        self.description_entry = ttk.Entry(input_frame, textvariable=self.description_var, style='Input.TEntry', width=30)
        self.description_entry.grid(row=0, column=1, padx=5, pady=10, sticky=(tk.W, tk.E))
        
        # Amount
        ttk.Label(input_frame, text="Amount:", style='Header.TLabel').grid(row=0, column=2, padx=(15, 10), pady=10)
        self.amount_var = tk.StringVar()
        self.amount_entry = ttk.Entry(input_frame, textvariable=self.amount_var, style='Input.TEntry', width=15)
        self.amount_entry.grid(row=0, column=3, padx=5, pady=10, sticky=(tk.W, tk.E))
        
        # Category with Combobox for common categories
        ttk.Label(input_frame, text="Category:", style='Header.TLabel').grid(row=0, column=4, padx=(15, 10), pady=10)
        self.category_var = tk.StringVar(value="General")
        common_categories = ["General", "Food", "Transport", "Utilities", "Entertainment", "Shopping", "Healthcare"]
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, values=common_categories, width=20)
        self.category_combo.grid(row=0, column=5, padx=5, pady=10, sticky=(tk.W, tk.E))
        
        # Add Button with icon (using Unicode symbol as fallback)
        self.add_button = ttk.Button(input_frame, text="➕ Add Expense", command=self.add_expense, style='Add.TButton')
        self.add_button.grid(row=0, column=6, padx=(15, 5), pady=10)
        
        # Bind Enter key to add expense
        self.description_entry.bind('<Return>', lambda e: self.amount_entry.focus())
        self.amount_entry.bind('<Return>', lambda e: self.category_combo.focus())
        self.category_combo.bind('<Return>', lambda e: self.add_expense())
        
        # Add tooltips
        self.create_tooltips()

    def setup_expense_list(self):
        # Container frame for the list and its header
        list_frame = ttk.LabelFrame(self.main_frame, text="Expense List", padding="15", style='Secondary.TFrame')
        list_frame.grid(row=1, column=0, columnspan=2, padx=5, pady=(0, 15), sticky=(tk.W, tk.E, tk.N, tk.S))
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(1, weight=1)
        
        # Add quick actions bar
        actions_bar = ttk.Frame(list_frame, style='Secondary.TFrame')
        actions_bar.grid(row=0, column=0, columnspan=2, padx=5, pady=(5, 10), sticky=(tk.W, tk.E))
        
        # Left side: Search and filter
        left_frame = ttk.Frame(actions_bar)
        left_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Search with icon (using Unicode as fallback)
        search_frame = ttk.Frame(left_frame)
        search_frame.pack(side=tk.LEFT, padx=(0, 20))
        ttk.Label(search_frame, text="🔍", font=('Segoe UI', 12)).pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, 
                                    style='Input.TEntry', width=30,
                                    font=('Segoe UI', 10))
        self.search_entry.pack(side=tk.LEFT)
        
        # Category filter
        filter_frame = ttk.Frame(left_frame)
        filter_frame.pack(side=tk.LEFT)
        ttk.Label(filter_frame, text="Category:", style='Header.TLabel').pack(side=tk.LEFT, padx=(0, 5))
        self.filter_var = tk.StringVar(value="All")
        self.filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var,
                                       values=["All", "Food", "Transport", "Utilities", 
                                              "Entertainment", "Shopping", "Healthcare", "General"],
                                       width=20, font=('Segoe UI', 10))
        self.filter_combo.pack(side=tk.LEFT, padx=5)
        
        # Right side: View options and Currency
        right_frame = ttk.Frame(actions_bar)
        right_frame.pack(side=tk.RIGHT)
        
        # Currency selector
        currency_frame = ttk.Frame(right_frame)
        currency_frame.pack(side=tk.RIGHT, padx=15)
        ttk.Label(currency_frame, text="Currency:", style='Header.TLabel').pack(side=tk.LEFT, padx=5)
        self.currency_var = tk.StringVar(value=self.current_currency)
        currency_values = [f"{code} ({info['symbol']} - {info['name']})" 
                         for code, info in self.currencies.items()]
        self.currency_combo = ttk.Combobox(currency_frame, textvariable=self.currency_var,
                                         values=currency_values, width=25, font=('Segoe UI', 10))
        self.currency_combo.pack(side=tk.LEFT, padx=5)
        self.currency_combo.bind('<<ComboboxSelected>>', self.on_currency_change)
        
        # Sort order
        sort_frame = ttk.Frame(right_frame)
        sort_frame.pack(side=tk.RIGHT)
        self.sort_var = tk.StringVar(value="Date ▼")
        self.sort_combo = ttk.Combobox(sort_frame, textvariable=self.sort_var,
                                     values=["Date ▼", "Date ▲", "Amount ▼", "Amount ▲"],
                                     width=15, font=('Segoe UI', 10))
        self.sort_combo.pack(side=tk.RIGHT, padx=5)
        ttk.Label(sort_frame, text="Sort by:", style='Header.TLabel').pack(side=tk.RIGHT, padx=5)
        
        # Bind events for live search and filtering
        self.search_var.trace('w', lambda *args: self.filter_expenses())
        self.filter_var.trace('w', lambda *args: self.filter_expenses())
        self.sort_var.trace('w', lambda *args: self.sort_expenses())
        
        # Create Treeview with style
        columns = ("ID", "Description", "Amount", "Category", "Date")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", style='Expense.Treeview')
        
        # Define headings and column widths
        widths = {"ID": 50, "Description": 300, "Amount": 100, "Category": 150, "Date": 100}
        for col, width in widths.items():
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_treeview(c))
            self.tree.column(col, width=width, minwidth=50)
        
        # Add scrollbars
        y_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        x_scrollbar = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scrollbar.set, xscrollcommand=x_scrollbar.set)
        
        # Grid layout for tree and scrollbars
        self.tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        y_scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        x_scrollbar.grid(row=2, column=0, sticky=(tk.W, tk.E))
        
        # Status bar
        status_frame = ttk.Frame(list_frame, style='Secondary.TFrame')
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))
        self.status_label = ttk.Label(status_frame, text="", style='Summary.TLabel')
        self.status_label.pack(side=tk.LEFT, padx=5, pady=2)
        
        # Bind events
        self.tree.bind('<Delete>', self.delete_selected_expense)
        self.tree.bind('<Double-1>', self.edit_expense)
        self.tree.bind('<Control-c>', self.copy_selected)
        self.tree.bind('<Control-f>', lambda e: self.search_entry.focus())
        
        # Configure row appearance
        self.tree.tag_configure('oddrow', background='#f8f9fa')
        self.tree.tag_configure('evenrow', background='#ffffff')
        self.tree.tag_configure('over_budget', foreground='red')
        
        # Create tooltips for controls
        ToolTip(self.search_entry, "Search expenses by description")
        ToolTip(self.filter_combo, "Filter expenses by category")
        ToolTip(self.sort_combo, "Change the sort order")
        ToolTip(self.currency_combo, "Change display currency - will convert all amounts")
        
        # Context menu
        self.setup_context_menu()

    def setup_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Delete", command=lambda: self.delete_selected_expense(None))
        self.tree.bind('<Button-3>', self.show_context_menu)
        
    def setup_reminder_system(self):
        """Set up bill reminder system"""
        reminder_window = tk.Toplevel(self.root)
        reminder_window.title("Bill Reminders")
        reminder_window.geometry("800x600")
        reminder_window.transient(self.root)
        
        # Center the window
        reminder_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (reminder_window.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (reminder_window.winfo_height() // 2)
        reminder_window.geometry(f"+{x}+{y}")
        
        # Create notebook for tabs
        notebook = ttk.Notebook(reminder_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Reminders List Tab
        list_frame = ttk.Frame(notebook, padding=10)
        notebook.add(list_frame, text="Reminders")
        
        # Add reminder button
        add_frame = ttk.Frame(list_frame)
        add_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(add_frame, text="Add Reminder", command=self.add_reminder_dialog).pack(side=tk.RIGHT)
        
        # Reminders treeview
        columns = ("ID", "Description", "Amount", "Due Date", "Category", "Status", "Recurring")
        self.reminder_tree = ttk.Treeview(list_frame, columns=columns, show="headings", style='Expense.Treeview')
        
        # Define headings
        for col in columns:
            self.reminder_tree.heading(col, text=col)
            width = 100 if col not in ("Description", "Category") else 200
            self.reminder_tree.column(col, width=width)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.reminder_tree.yview)
        self.reminder_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack reminder tree and scrollbar
        self.reminder_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind double-click to mark as paid
        self.reminder_tree.bind('<Double-1>', self.toggle_reminder_paid)
        
        # Update reminders list
        self.update_reminders_list()
        
        # Check for due reminders on startup
        self.check_due_reminders()
    
    def add_reminder_dialog(self):
        """Show dialog to add a new reminder"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Bill Reminder")
        dialog.geometry("400x450")
        dialog.transient(self.root)
        dialog.grab_set()
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Description
        ttk.Label(frame, text="Description:", style='Header.TLabel').grid(row=0, column=0, pady=5)
        desc_var = tk.StringVar()
        ttk.Entry(frame, textvariable=desc_var).grid(row=0, column=1, pady=5, sticky='ew')
        
        # Amount
        ttk.Label(frame, text="Amount:", style='Header.TLabel').grid(row=1, column=0, pady=5)
        amount_var = tk.StringVar()
        ttk.Entry(frame, textvariable=amount_var).grid(row=1, column=1, pady=5, sticky='ew')
        
        # Due Date
        ttk.Label(frame, text="Due Date:", style='Header.TLabel').grid(row=2, column=0, pady=5)
        date_var = tk.StringVar(value=dt.date.today().strftime('%Y-%m-%d'))
        ttk.Entry(frame, textvariable=date_var).grid(row=2, column=1, pady=5, sticky='ew')
        
        # Category
        ttk.Label(frame, text="Category:", style='Header.TLabel').grid(row=3, column=0, pady=5)
        cat_var = tk.StringVar(value="Bills")
        categories = ["Bills", "Utilities", "Rent", "Insurance", "Subscription", "Other"]
        ttk.Combobox(frame, textvariable=cat_var, values=categories).grid(row=3, column=1, pady=5, sticky='ew')
        
        # Recurring checkbox
        recurring_var = tk.BooleanVar()
        ttk.Checkbutton(frame, text="Recurring", variable=recurring_var).grid(row=4, column=0, columnspan=2, pady=5)
        
        # Frequency
        ttk.Label(frame, text="Frequency:", style='Header.TLabel').grid(row=5, column=0, pady=5)
        freq_var = tk.StringVar(value="monthly")
        frequencies = ["monthly", "quarterly", "yearly"]
        freq_combo = ttk.Combobox(frame, textvariable=freq_var, values=frequencies, state='disabled')
        freq_combo.grid(row=5, column=1, pady=5, sticky='ew')
        
        # Enable/disable frequency based on recurring checkbox
        def toggle_frequency():
            freq_combo['state'] = 'readonly' if recurring_var.get() else 'disabled'
        recurring_var.trace('w', lambda *args: toggle_frequency())
        
        # Configure grid
        frame.columnconfigure(1, weight=1)
        
        def save_reminder():
            try:
                desc = desc_var.get().strip()
                if not desc:
                    raise ValueError("Description is required")
                    
                try:
                    amount = float(amount_var.get())
                except ValueError:
                    raise ValueError("Amount must be a valid number")
                
                if amount <= 0:
                    raise ValueError("Amount must be greater than zero")
                
                due_date = date_var.get()
                try:
                    # Validate date format
                    dt.datetime.strptime(due_date, '%Y-%m-%d')
                except ValueError:
                    raise ValueError("Invalid date format. Use YYYY-MM-DD")
                
                category = cat_var.get()
                if not category:
                    raise ValueError("Category is required")
                
                recurring = recurring_var.get()
                frequency = freq_var.get() if recurring else None
                
                # Initialize reminder if needed
                if not hasattr(self, 'reminder'):
                    self.reminder = BillReminder()
                
                # Add the reminder and show success message
                self.reminder.add_reminder(desc, amount, due_date, category, recurring, frequency)
                messagebox.showinfo("Success", "Reminder added successfully!")
                
                # Update the list and close dialog
                self.update_reminders_list()
                dialog.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save reminder: {str(e)}")
                print(f"Debug - Error saving reminder: {str(e)}")  # Debug output
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Save", command=save_reminder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def update_reminders_list(self):
        """Update the reminders treeview"""
        # Clear current items
        for item in self.reminder_tree.get_children():
            self.reminder_tree.delete(item)
        
        # Add reminders to treeview
        for reminder in self.reminder.get_reminders(include_paid=True):
            status = "Paid" if reminder['paid'] else "Pending"
            recurring = "Yes" if reminder['recurring'] else "No"
            
            self.reminder_tree.insert("", tk.END, values=(
                reminder["id"],
                reminder["description"],
                f"${reminder['amount']:.2f}",
                reminder["due_date"].strftime("%Y-%m-%d"),
                reminder["category"],
                status,
                recurring
            ))
    
    def toggle_reminder_paid(self, event):
        """Toggle the paid status of a reminder"""
        item = self.reminder_tree.selection()[0]
        reminder_id = int(self.reminder_tree.item(item)['values'][0])
        reminder = next((r for r in self.reminder.get_reminders(include_paid=True) 
                        if r['id'] == reminder_id), None)
        
        if reminder:
            if not reminder['paid']:
                if messagebox.askyesno("Mark as Paid", 
                                     "Do you want to mark this bill as paid?\n" +
                                     "This will also add it as an expense."):
                    # Add as expense
                    self.tracker.add_expense(
                        reminder['description'],
                        reminder['amount'],
                        reminder['category'],
                        date=reminder['due_date']
                    )
                    
                    # Mark reminder as paid
                    self.reminder.mark_as_paid(reminder_id)
                    
                    # Show confirmation message with next reminder info if it's recurring
                    if reminder['recurring']:
                        next_reminder = next(
                            (r for r in self.reminder.get_reminders() 
                             if r['description'] == reminder['description'] and not r['paid']),
                            None
                        )
                        if next_reminder:
                            messagebox.showinfo(
                                "Bill Paid",
                                f"Bill marked as paid!\n\n"
                                f"Next {reminder['frequency']} payment of "
                                f"${next_reminder['amount']:.2f} is scheduled for "
                                f"{next_reminder['due_date']}"
                            )
                        else:
                            messagebox.showinfo("Bill Paid", "Bill marked as paid!")
                    else:
                        messagebox.showinfo("Bill Paid", "Bill marked as paid!")
                    
                    # Update both lists
                    self.update_reminders_list()
                    self.update_expense_list()
                    self.update_summary()
    
    def check_due_reminders(self):
        """Check for bills due soon and show notifications"""
        due_reminders = self.reminder.get_due_reminders(days_ahead=7)
        if due_reminders:
            message = "The following bills are due soon:\n\n"
            for reminder in due_reminders:
                days_left = (reminder['due_date'] - dt.date.today()).days
                message += f"• {reminder['description']}: ${reminder['amount']:.2f} "\
                          f"due in {days_left} days ({reminder['due_date']})\n"
            
            messagebox.showwarning("Bills Due Soon", message)

    def setup_budget_planning(self):
        """Set up budget planning window"""
        if not hasattr(self, 'planner'):
            self.planner = BudgetPlanner()

        plan_window = tk.Toplevel(self.root)
        plan_window.title("Budget Planning")
        plan_window.geometry("1000x700")
        plan_window.transient(self.root)
        
        # Center the window
        plan_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (plan_window.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (plan_window.winfo_height() // 2)
        plan_window.geometry(f"+{x}+{y}")
        
        # Create notebook for tabs
        notebook = ttk.Notebook(plan_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create Plan Tab
        create_frame = ttk.Frame(notebook, padding=10)
        notebook.add(create_frame, text="Create Plan")
        
        # Month selection
        month_frame = ttk.Frame(create_frame)
        month_frame.pack(fill=tk.X, padx=5, pady=5)
        
        current_year = dt.date.today().year
        current_month = dt.date.today().month
        
        ttk.Label(month_frame, text="Year:", style='Header.TLabel').pack(side=tk.LEFT, padx=5)
        year_var = tk.StringVar(value=str(current_year))
        year_entry = ttk.Entry(month_frame, textvariable=year_var, width=6)
        year_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(month_frame, text="Month:", style='Header.TLabel').pack(side=tk.LEFT, padx=5)
        month_var = tk.StringVar(value=str(current_month))
        months = [(str(i), dt.date(2000, i, 1).strftime('%B')) for i in range(1, 13)]
        month_combo = ttk.Combobox(month_frame, textvariable=month_var, 
                                 values=[m[0] for m in months], width=3)
        month_combo.pack(side=tk.LEFT, padx=5)
        
        # Total budget
        budget_frame = ttk.Frame(create_frame)
        budget_frame.pack(fill=tk.X, padx=5, pady=10)
        
        ttk.Label(budget_frame, text="Total Monthly Budget:", style='Header.TLabel').pack(side=tk.LEFT, padx=5)
        budget_var = tk.StringVar()
        budget_entry = ttk.Entry(budget_frame, textvariable=budget_var, width=15)
        budget_entry.pack(side=tk.LEFT, padx=5)
        
        # Category allocation frame
        cat_frame = ttk.LabelFrame(create_frame, text="Category Allocations", padding=10)
        cat_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=10)
        
        # Category entries
        cat_vars = {}
        cat_entries = {}
        cat_labels = {}
        
        def update_category_amounts(total):
            try:
                budget = float(total)
                for cat, percentage in self.planner.default_categories.items():
                    amount = (budget * percentage) / 100
                    if cat in cat_vars:
                        cat_vars[cat].set(f"{amount:.2f}")
            except ValueError:
                pass
        
        def create_category_row(category, row):
            cat_labels[category] = ttk.Label(cat_frame, text=f"{category}:", style='Header.TLabel')
            cat_labels[category].grid(row=row, column=0, padx=5, pady=2, sticky='w')
            
            cat_vars[category] = tk.StringVar()
            cat_entries[category] = ttk.Entry(cat_frame, textvariable=cat_vars[category], width=15)
            cat_entries[category].grid(row=row, column=1, padx=5, pady=2)
            
            percentage = self.planner.default_categories.get(category, 0)
            ttk.Label(cat_frame, text=f"(Default: {percentage}%)").grid(
                row=row, column=2, padx=5, pady=2, sticky='w')
        
        # Create category rows
        for i, category in enumerate(self.planner.default_categories.keys()):
            create_category_row(category, i)
        
        # Bind budget entry to update categories
        budget_var.trace('w', lambda *args: update_category_amounts(budget_var.get()))
        
        # Notes frame
        notes_frame = ttk.LabelFrame(create_frame, text="Planning Notes", padding=10)
        notes_frame.pack(fill=tk.X, padx=5, pady=10)
        
        note_var = tk.StringVar()
        note_entry = ttk.Entry(notes_frame, textvariable=note_var, width=50)
        note_entry.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        def add_note():
            note = note_var.get().strip()
            if note:
                try:
                    year = int(year_var.get())
                    month = int(month_var.get())
                    self.planner.add_note(year, month, note)
                    note_var.set("")
                    show_plan()  # Refresh the display
                except ValueError:
                    messagebox.showerror("Error", "Invalid year or month")
        
        ttk.Button(notes_frame, text="Add Note", command=add_note).pack(side=tk.RIGHT, padx=5)
        
        def save_plan():
            try:
                year = int(year_var.get())
                month = int(month_var.get())
                total_budget = float(budget_var.get())
                
                category_allocations = {}
                for category, var in cat_vars.items():
                    try:
                        amount = float(var.get())
                        category_allocations[category] = amount
                    except ValueError:
                        messagebox.showerror(
                            "Error", 
                            f"Invalid amount for category: {category}"
                        )
                        return
                
                self.planner.create_plan(year, month, total_budget, category_allocations)
                messagebox.showinfo(
                    "Success", 
                    f"Budget plan created for {dt.date(year, month, 1).strftime('%B %Y')}"
                )
                show_plan()  # Refresh the display
                
            except ValueError as e:
                messagebox.showerror("Error", str(e))
        
        # Save button
        save_btn = ttk.Button(create_frame, text="Save Plan", command=save_plan)
        save_btn.pack(pady=10)
        
        # View Plan Tab
        view_frame = ttk.Frame(notebook, padding=10)
        notebook.add(view_frame, text="View Plan")
        
        # Month selection for viewing
        view_month_frame = ttk.Frame(view_frame)
        view_month_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(view_month_frame, text="Select Month:", style='Header.TLabel').pack(side=tk.LEFT, padx=5)
        view_month_var = tk.StringVar(value=str(current_month))
        view_month_combo = ttk.Combobox(view_month_frame, textvariable=view_month_var,
                                      values=[f"{m[0]} - {m[1]}" for m in months], width=20)
        view_month_combo.pack(side=tk.LEFT, padx=5)
        
        # Create Treeview for plan details
        columns = ("Category", "Planned", "Actual", "Difference", "Status")
        plan_tree = ttk.Treeview(view_frame, columns=columns, show="headings", style='Expense.Treeview')
        
        for col in columns:
            plan_tree.heading(col, text=col)
            width = 150 if col in ("Category", "Status") else 100
            plan_tree.column(col, width=width)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(view_frame, orient=tk.VERTICAL, command=plan_tree.yview)
        plan_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack tree and scrollbar
        plan_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
        
        # Summary labels
        summary_frame = ttk.LabelFrame(view_frame, text="Monthly Summary", padding=10)
        summary_frame.pack(fill=tk.X, padx=5, pady=10)
        
        planned_label = ttk.Label(summary_frame, text="Planned: $0.00", style='Summary.TLabel')
        planned_label.pack(side=tk.LEFT, padx=20)
        
        actual_label = ttk.Label(summary_frame, text="Actual: $0.00", style='Summary.TLabel')
        actual_label.pack(side=tk.LEFT, padx=20)
        
        remaining_label = ttk.Label(summary_frame, text="Remaining: $0.00", style='Summary.TLabel')
        remaining_label.pack(side=tk.LEFT, padx=20)
        
        # Notes display
        notes_list = ttk.Frame(view_frame)
        notes_list.pack(fill=tk.BOTH, padx=5, pady=10)
        ttk.Label(notes_list, text="Planning Notes:", style='Header.TLabel').pack(anchor='w')
        notes_text = tk.Text(notes_list, height=4, width=50)
        notes_text.pack(fill=tk.BOTH, expand=True)
        
        def show_plan():
            try:
                month = int(view_month_var.get().split()[0])
                year = int(year_var.get())
                
                # Get plan and actual spending
                summary = self.planner.get_monthly_summary(year, month, self.tracker.expenses)
                if not summary:
                    for item in plan_tree.get_children():
                        plan_tree.delete(item)
                    planned_label.config(text="No plan found for selected month")
                    actual_label.config(text="")
                    remaining_label.config(text="")
                    notes_text.delete('1.0', tk.END)
                    return
                
                # Update tree
                for item in plan_tree.get_children():
                    plan_tree.delete(item)
                
                categories = summary['categories']
                for category in categories['planned'].keys():
                    planned = categories['planned'].get(category, 0)
                    actual = categories['actual'].get(category, 0)
                    diff = actual - planned
                    status = "🟢 Under" if diff <= 0 else "🔴 Over"
                    
                    plan_tree.insert("", tk.END, values=(
                        category,
                        f"${planned:.2f}",
                        f"${actual:.2f}",
                        f"${diff:.2f}",
                        f"{status} ({abs(diff/planned*100):.1f}% {'under' if diff <= 0 else 'over'})" if planned > 0 else "N/A"
                    ))
                
                # Update summary labels
                planned_label.config(
                    text=f"Planned: ${summary['planned_total']:.2f}")
                actual_label.config(
                    text=f"Actual: ${summary['actual_total']:.2f}")
                remaining = summary['planned_total'] - summary['actual_total']
                remaining_label.config(
                    text=f"Remaining: ${remaining:.2f}",
                    foreground="green" if remaining >= 0 else "red")
                
                # Update notes
                notes_text.delete('1.0', tk.END)
                for note in summary.get('notes', []):
                    notes_text.insert(tk.END, f"[{note['date']}] {note['text']}\n")
                
            except ValueError:
                messagebox.showerror("Error", "Invalid month selection")
        
        # Bind month selection to update display
        view_month_var.trace('w', lambda *args: show_plan())
        
        # Show initial plan
        show_plan()

    def copy_selected(self, event=None):
        """Copy selected expense details to clipboard"""
        selected = self.tree.selection()
        if not selected:
            return
            
        # Get the selected item's values
        values = self.tree.item(selected[0])['values']
        text = f"Expense: {values[1]}\nAmount: {values[2]}\nCategory: {values[3]}\nDate: {values[4]}"
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        
    def update_status_bar(self):
        """Update the status bar with current filter and count information"""
        total_count = len(self.tree.get_children())
        filtered_text = f" in category '{self.filter_var.get()}'" if self.filter_var.get() != "All" else ""
        search_text = f" matching '{self.search_var.get()}'" if self.search_var.get() else ""
        self.status_label.config(text=f"Showing {total_count} expense(s){filtered_text}{search_text}")
        
    def setup_summary_frame(self):
        summary_frame = ttk.LabelFrame(self.main_frame, text="Financial Summary", padding="15", style='Secondary.TFrame')
        summary_frame.grid(row=2, column=0, columnspan=2, padx=5, pady=(0, 10), sticky=(tk.W, tk.E))
        summary_frame.grid_columnconfigure(2, weight=1)  # Make the frame expand
        
        # Left section - Total expenses
        totals_frame = ttk.Frame(summary_frame)
        totals_frame.grid(row=0, column=0, padx=20, sticky=tk.W)
        
        ttk.Label(totals_frame, text="Total Expenses:", style='Header.TLabel').grid(row=0, column=0, pady=(0, 5))
        self.total_label = ttk.Label(totals_frame, text="$0.00", style='Summary.TLabel')
        self.total_label.grid(row=0, column=1, padx=(10, 0), pady=(0, 5))
        
        ttk.Label(totals_frame, text="This Month:", style='Header.TLabel').grid(row=1, column=0)
        self.month_total_label = ttk.Label(totals_frame, text="$0.00", style='Summary.TLabel')
        self.month_total_label.grid(row=1, column=1, padx=(10, 0))
        
        # Center section - Budget
        budget_frame = ttk.Frame(summary_frame)
        budget_frame.grid(row=0, column=1, padx=20)
        
        ttk.Label(budget_frame, text="Monthly Budget:", style='Header.TLabel').grid(row=0, column=0, pady=(0, 5))
        self.budget_var = tk.StringVar()
        budget_entry = ttk.Entry(budget_frame, textvariable=self.budget_var, style='Input.TEntry', width=15)
        budget_entry.grid(row=0, column=1, padx=(10, 5), pady=(0, 5))
        ttk.Button(budget_frame, text="Set", command=self.set_budget, style='Add.TButton').grid(row=0, column=2, pady=(0, 5))
        
        self.budget_status_label = ttk.Label(budget_frame, text="", style='Budget.TLabel')
        self.budget_status_label.grid(row=1, column=0, columnspan=3)
        
        # Right section - Actions
        actions_frame = ttk.Frame(summary_frame)
        actions_frame.grid(row=0, column=2, padx=20, sticky=tk.E)
        
        # Export button with icon (you can add an icon here)
        export_btn = ttk.Button(actions_frame, text="Export to CSV", command=self.export_to_csv, style='Add.TButton')
        export_btn.pack(side=tk.RIGHT, padx=5)
        
        # Statistics button
        stats_btn = ttk.Button(actions_frame, text="View Statistics", command=self.show_statistics, style='Add.TButton')
        stats_btn.pack(side=tk.RIGHT, padx=5)
        
        # Bill Reminders button
        reminder_btn = ttk.Button(actions_frame, text="Bill Reminders", command=self.setup_reminder_system, style='Add.TButton')
        reminder_btn.pack(side=tk.RIGHT, padx=5)
        
        # Budget Planning button
        planning_btn = ttk.Button(actions_frame, text="Budget Planning", command=self.setup_budget_planning, style='Add.TButton')
        planning_btn.pack(side=tk.RIGHT, padx=5)

    def add_expense(self):
        try:
            description = self.description_var.get().strip()
            amount = float(self.amount_var.get())
            category = self.category_var.get().strip()
            
            if not description:
                messagebox.showerror("Error", "Description is required")
                return
                
            expense = self.tracker.add_expense(description, amount, category)
            self.update_expense_list()
            self.update_summary()
            
            # Clear inputs
            self.description_var.set("")
            self.amount_var.set("")
            self.category_var.set("General")
            
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def delete_selected_expense(self, event):
        selected_item = self.tree.selection()
        if not selected_item:
            return
            
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this expense?"):
            item = self.tree.item(selected_item[0])
            expense_id = int(item['values'][0])
            if self.tracker.delete_expense(expense_id):
                self.update_expense_list()
                self.update_summary()

    def show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.tk_popup(event.x_root, event.y_root)
            
    def edit_expense(self, event):
        item = self.tree.selection()[0]
        expense_id = int(self.tree.item(item)['values'][0])
        
        # Create edit dialog
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Expense")
        edit_window.geometry("400x250")
        edit_window.transient(self.root)
        edit_window.grab_set()
        
        # Center the window
        edit_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (edit_window.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (edit_window.winfo_height() // 2)
        edit_window.geometry(f"+{x}+{y}")
        
        # Get current values
        current = next((e for e in self.tracker.expenses if e['id'] == expense_id), None)
        if not current:
            return
        
        # Create and pack widgets
        frame = ttk.Frame(edit_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Description
        ttk.Label(frame, text="Description:", style='Header.TLabel').grid(row=0, column=0, pady=5)
        desc_var = tk.StringVar(value=current['description'])
        ttk.Entry(frame, textvariable=desc_var, style='Input.TEntry').grid(row=0, column=1, pady=5, sticky='ew')
        
        # Amount
        ttk.Label(frame, text="Amount:", style='Header.TLabel').grid(row=1, column=0, pady=5)
        amount_var = tk.StringVar(value=str(current['amount']))
        ttk.Entry(frame, textvariable=amount_var, style='Input.TEntry').grid(row=1, column=1, pady=5, sticky='ew')
        
        # Category
        ttk.Label(frame, text="Category:", style='Header.TLabel').grid(row=2, column=0, pady=5)
        cat_var = tk.StringVar(value=current['category'])
        categories = ["General", "Food", "Transport", "Utilities", "Entertainment", "Shopping", "Healthcare"]
        ttk.Combobox(frame, textvariable=cat_var, values=categories).grid(row=2, column=1, pady=5, sticky='ew')
        
        # Date
        ttk.Label(frame, text="Date:", style='Header.TLabel').grid(row=3, column=0, pady=5)
        date_var = tk.StringVar(value=current['date'].strftime('%Y-%m-%d'))
        ttk.Entry(frame, textvariable=date_var, style='Input.TEntry').grid(row=3, column=1, pady=5, sticky='ew')
        
        # Configure grid
        frame.columnconfigure(1, weight=1)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        def save_changes():
            try:
                date = dt.datetime.strptime(date_var.get(), '%Y-%m-%d').date()
                self.tracker.update_expense(
                    expense_id,
                    description=desc_var.get(),
                    amount=float(amount_var.get()),
                    category=cat_var.get(),
                    date=date
                )
                self.update_expense_list()
                self.update_summary()
                edit_window.destroy()
            except ValueError as e:
                messagebox.showerror("Error", str(e))
        
        ttk.Button(btn_frame, text="Save", command=save_changes, style='Add.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=edit_window.destroy).pack(side=tk.LEFT, padx=5)
        
    def show_statistics(self):
        # Create statistics window
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Expense Statistics")
        stats_window.geometry("600x400")
        stats_window.transient(self.root)
        
        # Center the window
        stats_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (stats_window.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (stats_window.winfo_height() // 2)
        stats_window.geometry(f"+{x}+{y}")
        
        # Create notebook for tabs
        notebook = ttk.Notebook(stats_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Category Summary Tab
        cat_frame = ttk.Frame(notebook, padding=10)
        notebook.add(cat_frame, text="Category Summary")
        
        # Calculate category totals
        cat_totals = {}
        for expense in self.tracker.expenses:
            cat = expense['category']
            cat_totals[cat] = cat_totals.get(cat, 0) + expense['amount']
        
        # Create category summary table
        columns = ("Category", "Total", "Percentage")
        tree = ttk.Treeview(cat_frame, columns=columns, show="headings", style='Expense.Treeview')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        total = sum(cat_totals.values())
        for cat, amount in sorted(cat_totals.items(), key=lambda x: x[1], reverse=True):
            percentage = (amount / total * 100) if total > 0 else 0
            tree.insert("", tk.END, values=(cat, f"${amount:.2f}", f"{percentage:.1f}%"))
        
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Monthly Trends Tab
        monthly_frame = ttk.Frame(notebook, padding=10)
        notebook.add(monthly_frame, text="Monthly Trends")
        
        # Calculate monthly totals
        current_year = dt.date.today().year
        monthly_totals = []
        for month in range(1, 13):
            total = self.tracker.total_for_month(current_year, month)
            if total > 0:  # Only show months with expenses
                month_name = dt.date(current_year, month, 1).strftime("%B")
                monthly_totals.append((month_name, total))
        
        # Create monthly trends table
        columns = ("Month", "Total", "vs Previous")
        tree = ttk.Treeview(monthly_frame, columns=columns, show="headings", style='Expense.Treeview')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        prev_total = None
        for month_name, total in monthly_totals:
            if prev_total is not None:
                change = ((total - prev_total) / prev_total * 100) if prev_total > 0 else 0
                change_str = f"{change:+.1f}%" if prev_total > 0 else "N/A"
            else:
                change_str = "N/A"
            
            tree.insert("", tk.END, values=(month_name, f"${total:.2f}", change_str))
            prev_total = total
        
        tree.pack(fill=tk.BOTH, expand=True)
        
    def sort_expenses(self):
        """Sort expenses based on selected criteria"""
        items = [(self.tree.set(k, "Date"), self.tree.set(k, "Amount"), k) 
                for k in self.tree.get_children("")]
        
        sort_type = self.sort_var.get()
        reverse = "▼" in sort_type
        
        if "Date" in sort_type:
            # Convert date strings to datetime for proper sorting
            items.sort(key=lambda x: dt.datetime.strptime(x[0], "%Y-%m-%d"), reverse=reverse)
        else:
            # Sort by amount - remove any currency symbol for comparison
            symbol = self.currencies[self.current_currency]['symbol']
            items.sort(key=lambda x: float(x[1].replace(symbol, '')), reverse=reverse)
        
        # Rearrange items
        for index, (_, _, k) in enumerate(items):
            self.tree.move(k, "", index)
            # Update row tags for striped appearance
            self.tree.item(k, tags=('evenrow' if index % 2 == 0 else 'oddrow',))
            
    def filter_expenses(self):
        """Filter expenses based on search text and category"""
        search_text = self.search_var.get().lower()
        category = self.filter_var.get()
        
        # Clear current display
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Filter and display expenses
        for index, expense in enumerate(self.tracker.get_expenses()):
            if category != "All" and expense["category"] != category:
                continue
            
            if search_text and search_text not in expense["description"].lower():
                continue
                
            self.tree.insert("", tk.END, values=(
                expense["id"],
                expense["description"],
                self.format_amount(expense['amount']),
                expense["category"],
                expense["date"].strftime("%Y-%m-%d")
            ), tags=('evenrow' if index % 2 == 0 else 'oddrow',))

    def set_budget(self):
        try:
            current_month = dt.date.today().month
            budget = float(self.budget_var.get())
            self.tracker.set_budget(current_month, budget)
            self.update_summary()
            messagebox.showinfo("Success", f"Budget set for current month: ${budget:.2f}")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def export_to_csv(self):
        try:
            filename = self.tracker.export_csv()
            messagebox.showinfo("Success", f"Expenses exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {str(e)}")

    def update_expense_list(self):
        # Clear current items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Add expenses to treeview with alternating row colors
        for index, expense in enumerate(self.tracker.get_expenses()):
            amount = expense['amount']
            amount_str = f"${amount:.2f}"
            
            # Format date
            date_str = expense["date"].strftime("%Y-%m-%d")
            
            self.tree.insert("", tk.END, values=(
                expense["id"],
                expense["description"],
                amount_str,
                expense["category"],
                date_str
            ), tags=('evenrow' if index % 2 == 0 else 'oddrow',))
        
        # Update status bar if implemented
        self.update_status_bar()

    def load_preferences(self):
        """Load user preferences from config file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.current_currency = config.get('default_currency', 'INR')
            else:
                self.current_currency = 'INR'
                self.save_preferences()
        except Exception:
            self.current_currency = 'INR'

    def save_preferences(self):
        """Save user preferences to config file"""
        try:
            self.config['default_currency'] = self.current_currency
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Error saving preferences: {e}")

    def save_preferences(self):
        """Save user preferences to config file"""
        try:
            with open('preferences.json', 'w') as f:
                json.dump({
                    'default_currency': self.current_currency
                }, f, indent=4)
        except Exception as e:
            print(f"Error saving preferences: {e}")

    def load_preferences(self):
        """Load user preferences from config file"""
        try:
            if Path('preferences.json').exists():
                with open('preferences.json', 'r') as f:
                    config = json.load(f)
                    self.current_currency = config.get('default_currency', 'INR')
            else:
                self.current_currency = 'INR'
                self.save_preferences()
        except Exception:
            self.current_currency = 'INR'

    def convert_amount(self, amount, from_currency='INR', to_currency=None):
        """Convert amount between currencies"""
        if to_currency is None:
            to_currency = self.current_currency
            
        if from_currency == to_currency:
            return amount
            
        # Convert to INR first if needed
        if from_currency != 'INR':
            amount_inr = amount / self.currencies[from_currency]['rate']
        else:
            amount_inr = amount
            
        # Convert from INR to target currency
        return amount_inr * self.currencies[to_currency]['rate']

    def load_config(self):
        """Load configuration from config.json file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            else:
                # Create default config
                default_config = {
                    "exchange_api_key": "YOUR_API_KEY",
                    "default_currency": "INR"
                }
                with open(self.config_file, 'w') as f:
                    json.dump(default_config, f, indent=4)
                return default_config
        except Exception as e:
            print(f"Error loading config: {e}")
            return {"exchange_api_key": "YOUR_API_KEY", "default_currency": "INR"}

    def format_amount(self, amount, from_currency='INR'):
        """Format amount with current currency symbol and conversion"""
        converted_amount = self.convert_amount(amount, from_currency)
        symbol = self.currencies[self.current_currency]['symbol']
        return f"{symbol}{converted_amount:.2f}"
    
    def on_currency_change(self, event=None):
        """Handle currency change event"""
        selected = self.currency_combo.get()
        self.current_currency = selected.split()[0]  # Get currency code (e.g., 'INR')
        self.update_expense_list()
        self.update_summary()
        
    def update_summary(self):
        # Update total expenses
        total = self.tracker.total_all()
        self.total_label.config(text=self.format_amount(total))
        
        # Update monthly totals and budget status
        current_month = dt.date.today().month
        month_total = self.tracker.total_for_month(dt.date.today().year, current_month)
        self.month_total_label.config(text=self.format_amount(month_total))
        
        if current_month in self.tracker.budget:
            budget = self.tracker.budget[current_month]
            remaining = budget - month_total
            
            if month_total > budget:
                self.month_total_label.config(foreground="red")
                self.budget_status_label.config(
                    text=f"Over budget by ${abs(remaining):.2f}",
                    foreground="red"
                )
            else:
                self.month_total_label.config(foreground="green")
                self.budget_status_label.config(
                    text=f"Under budget by ${remaining:.2f}",
                    foreground="green"
                )
            
            # Update progress bar if it exists
            if hasattr(self, 'budget_progress'):
                progress = (month_total / budget) * 100
                self.budget_progress['value'] = min(progress, 100)

def main():
    root = tk.Tk()
    app = ExpenseTrackerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
