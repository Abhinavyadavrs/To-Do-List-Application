import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PyTask - To-Do List")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Configure styles
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Data storage
        self.tasks = []
        self.load_data()
        
        # Create UI
        self.create_widgets()
        self.refresh_task_list()
        
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="PyTask", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # Input frame
        input_frame = ttk.LabelFrame(main_frame, text="Add New Task", padding="5")
        input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(1, weight=1)
        
        # Task description
        ttk.Label(input_frame, text="Task:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5), pady=2)
        self.task_var = tk.StringVar()
        task_entry = ttk.Entry(input_frame, textvariable=self.task_var, width=40)
        task_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5), pady=2)
        
        # Due date
        ttk.Label(input_frame, text="Due Date:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5), pady=2)
        self.due_date_var = tk.StringVar()
        due_date_entry = ttk.Entry(input_frame, textvariable=self.due_date_var, width=40)
        due_date_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 5), pady=2)
        ttk.Label(input_frame, text="(YYYY-MM-DD)").grid(row=1, column=2, sticky=tk.W, pady=2)
        
        # Priority level
        ttk.Label(input_frame, text="Priority:").grid(row=2, column=0, sticky=tk.W, padx=(0, 5), pady=2)
        self.priority_var = tk.StringVar(value="Medium")
        priority_combo = ttk.Combobox(input_frame, textvariable=self.priority_var, 
                                     values=["Low", "Medium", "High"], state="readonly", width=15)
        priority_combo.grid(row=2, column=1, sticky=tk.W, padx=(0, 5), pady=2)
        
        # Add task button
        add_btn = ttk.Button(input_frame, text="Add Task", command=self.add_task)
        add_btn.grid(row=2, column=2, sticky=tk.E, pady=2)
        
        # Task list frame
        list_frame = ttk.Frame(main_frame)
        list_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Task list with scrollbar
        self.tree = ttk.Treeview(list_frame, columns=("due_date", "priority", "status"), show="headings", selectmode="browse")
        self.tree.heading("#0", text="Task")
        self.tree.heading("due_date", text="Due Date")
        self.tree.heading("priority", text="Priority")
        self.tree.heading("status", text="Status")
        
        # Set column widths
        self.tree.column("#0", width=400, anchor=tk.W)
        self.tree.column("due_date", width=100, anchor=tk.W)
        self.tree.column("priority", width=80, anchor=tk.W)
        self.tree.column("status", width=80, anchor=tk.W)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        # Buttons
        delete_btn = ttk.Button(button_frame, text="Delete Task", command=self.delete_task)
        delete_btn.grid(row=0, column=0, padx=(0, 5))
        
        complete_btn = ttk.Button(button_frame, text="Mark Complete", command=self.toggle_task_status)
        complete_btn.grid(row=0, column=1, padx=(0, 5))
        
        clear_btn = ttk.Button(button_frame, text="Clear All", command=self.clear_all_tasks)
        clear_btn.grid(row=0, column=2)
        
        # Bind double click to edit task
        self.tree.bind("<Double-1>", self.edit_task)
        
    def add_task(self):
        task_text = self.task_var.get().strip()
        due_date = self.due_date_var.get().strip()
        priority = self.priority_var.get()
        
        if not task_text:
            messagebox.showwarning("Warning", "Please enter a task description.")
            return
        
        # Validate due date format if provided
        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Warning", "Please enter due date in YYYY-MM-DD format.")
                return
        
        task = {
            "id": len(self.tasks) + 1,
            "text": task_text,
            "due_date": due_date,
            "priority": priority,
            "completed": False,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        
        self.tasks.append(task)
        self.refresh_task_list()
        self.save_data()
        
        # Clear input fields
        self.task_var.set("")
        self.due_date_var.set("")
        self.priority_var.set("Medium")
        
    def refresh_task_list(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Sort tasks: incomplete first, then by priority (High > Medium > Low), then by due date
        high_priority = [t for t in self.tasks if not t['completed'] and t['priority'] == 'High']
        medium_priority = [t for t in self.tasks if not t['completed'] and t['priority'] == 'Medium']
        low_priority = [t for t in self.tasks if not t['completed'] and t['priority'] == 'Low']
        completed_tasks = [t for t in self.tasks if t['completed']]
        
        # Sort each category by due date
        for category in [high_priority, medium_priority, low_priority, completed_tasks]:
            category.sort(key=lambda x: x['due_date'] if x['due_date'] else '9999-99-99')
        
        # Combine all categories
        sorted_tasks = high_priority + medium_priority + low_priority + completed_tasks
        
        # Add tasks to treeview
        for task in sorted_tasks:
            status = "Completed" if task['completed'] else "Pending"
            due_date = task['due_date'] if task['due_date'] else "No due date"
            
            item_id = self.tree.insert("", "end", text=task['text'], 
                                     values=(due_date, task['priority'], status))
            
            # Apply color coding based on priority and status
            if task['completed']:
                self.tree.item(item_id, tags=('completed',))
            elif task['priority'] == 'High':
                self.tree.item(item_id, tags=('high',))
            elif task['priority'] == 'Medium':
                self.tree.item(item_id, tags=('medium',))
            else:
                self.tree.item(item_id, tags=('low',))
        
        # Configure tag colors
        self.tree.tag_configure('high', background='#ffcccc')
        self.tree.tag_configure('medium', background='#fff0cc')
        self.tree.tag_configure('low', background='#e0ffcc')
        self.tree.tag_configure('completed', background='#e0e0e0', foreground='#666666')
        
    def delete_task(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a task to delete.")
            return
            
        task_text = self.tree.item(selected[0])['text']
        result = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{task_text}'?")
        
        if result:
            # Find and remove the task
            for i, task in enumerate(self.tasks):
                if task['text'] == task_text:
                    del self.tasks[i]
                    break
                    
            self.refresh_task_list()
            self.save_data()
            
    def toggle_task_status(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a task to mark as complete/incomplete.")
            return
            
        task_text = self.tree.item(selected[0])['text']
        
        # Find and update the task
        for task in self.tasks:
            if task['text'] == task_text:
                task['completed'] = not task['completed']
                break
                
        self.refresh_task_list()
        self.save_data()
        
    def clear_all_tasks(self):
        if not self.tasks:
            return
            
        result = messagebox.askyesno("Confirm Clear", "Are you sure you want to delete all tasks?")
        if result:
            self.tasks = []
            self.refresh_task_list()
            self.save_data()
            
    def edit_task(self, event):
        selected = self.tree.selection()
        if not selected:
            return
            
        task_text = self.tree.item(selected[0])['text']
        
        # Find the task
        for task in self.tasks:
            if task['text'] == task_text:
                # Create edit dialog
                self.edit_dialog(task)
                break
                
    def edit_dialog(self, task):
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Task")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Dialog frame
        dialog_frame = ttk.Frame(dialog, padding="10")
        dialog_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        dialog.columnconfigure(0, weight=1)
        dialog.rowconfigure(0, weight=1)
        dialog_frame.columnconfigure(1, weight=1)
        
        # Task description
        ttk.Label(dialog_frame, text="Task:").grid(row=0, column=0, sticky=tk.W, pady=5)
        task_var = tk.StringVar(value=task['text'])
        task_entry = ttk.Entry(dialog_frame, textvariable=task_var, width=30)
        task_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        
        # Due date
        ttk.Label(dialog_frame, text="Due Date:").grid(row=1, column=0, sticky=tk.W, pady=5)
        due_date_var = tk.StringVar(value=task['due_date'])
        due_date_entry = ttk.Entry(dialog_frame, textvariable=due_date_var, width=30)
        due_date_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        ttk.Label(dialog_frame, text="(YYYY-MM-DD)").grid(row=2, column=1, sticky=tk.W, pady=(0, 5))
        
        # Priority level
        ttk.Label(dialog_frame, text="Priority:").grid(row=3, column=0, sticky=tk.W, pady=5)
        priority_var = tk.StringVar(value=task['priority'])
        priority_combo = ttk.Combobox(dialog_frame, textvariable=priority_var, 
                                     values=["Low", "Medium", "High"], state="readonly", width=15)
        priority_combo.grid(row=3, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        
        # Status
        ttk.Label(dialog_frame, text="Status:").grid(row=4, column=0, sticky=tk.W, pady=5)
        status_var = tk.BooleanVar(value=task['completed'])
        status_check = ttk.Checkbutton(dialog_frame, text="Completed", variable=status_var)
        status_check.grid(row=4, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        
        # Button frame
        button_frame = ttk.Frame(dialog_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        # Save button
        def save_changes():
            # Validate due date
            due_date = due_date_var.get().strip()
            if due_date:
                try:
                    datetime.strptime(due_date, "%Y-%m-%d")
                except ValueError:
                    messagebox.showwarning("Warning", "Please enter due date in YYYY-MM-DD format.", parent=dialog)
                    return
            
            # Update task
            task['text'] = task_var.get().strip()
            task['due_date'] = due_date
            task['priority'] = priority_var.get()
            task['completed'] = status_var.get()
            
            self.refresh_task_list()
            self.save_data()
            dialog.destroy()
            
        save_btn = ttk.Button(button_frame, text="Save Changes", command=save_changes)
        save_btn.grid(row=0, column=0, padx=(0, 5))
        
        # Cancel button
        cancel_btn = ttk.Button(button_frame, text="Cancel", command=dialog.destroy)
        cancel_btn.grid(row=0, column=1)
        
    def save_data(self):
        with open('tasks.json', 'w') as f:
            json.dump(self.tasks, f, indent=2)
            
    def load_data(self):
        if os.path.exists('tasks.json'):
            try:
                with open('tasks.json', 'r') as f:
                    self.tasks = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                self.tasks = []
        else:
            self.tasks = []

def main():
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()