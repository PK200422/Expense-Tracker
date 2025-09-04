import json
from datetime import datetime, date
from pathlib import Path

class BillReminder:
    def __init__(self):
        self.reminders_file = Path('reminders.json')
        self.reminders = self.load_reminders()
    
    def load_reminders(self):
        """Load reminders from JSON file"""
        if self.reminders_file.exists():
            try:
                with open(self.reminders_file, 'r') as f:
                    reminders = json.load(f)
                    # Convert string dates back to datetime objects
                    for reminder in reminders:
                        reminder['due_date'] = datetime.strptime(reminder['due_date'], '%Y-%m-%d').date()
                    return reminders
            except Exception:
                return []
        return []
    
    def save_reminders(self):
        """Save reminders to JSON file"""
        # Convert datetime objects to strings for JSON serialization
        reminders_to_save = []
        for reminder in self.reminders:
            reminder_copy = reminder.copy()
            reminder_copy['due_date'] = reminder_copy['due_date'].strftime('%Y-%m-%d')
            reminders_to_save.append(reminder_copy)
            
        with open(self.reminders_file, 'w') as f:
            json.dump(reminders_to_save, f, indent=4)
    
    def add_reminder(self, description, amount, due_date, category="Bills", recurring=False, frequency=None):
        """Add a new bill reminder"""
        if isinstance(due_date, str):
            due_date = datetime.strptime(due_date, '%Y-%m-%d').date()
            
        reminder = {
            'id': self._generate_id(),
            'description': description,
            'amount': amount,
            'due_date': due_date,
            'category': category,
            'recurring': recurring,
            'frequency': frequency,  # 'monthly', 'quarterly', 'yearly'
            'paid': False
        }
        
        self.reminders.append(reminder)
        self.save_reminders()
        return reminder
    
    def update_reminder(self, reminder_id, **kwargs):
        """Update an existing reminder"""
        for reminder in self.reminders:
            if reminder['id'] == reminder_id:
                for key, value in kwargs.items():
                    if key == 'due_date' and isinstance(value, str):
                        value = datetime.strptime(value, '%Y-%m-%d').date()
                    reminder[key] = value
                self.save_reminders()
                return True
        return False
    
    def delete_reminder(self, reminder_id):
        """Delete a reminder"""
        self.reminders = [r for r in self.reminders if r['id'] != reminder_id]
        self.save_reminders()
    
    def get_reminders(self, include_paid=False):
        """Get all reminders, optionally including paid ones"""
        if include_paid:
            return self.reminders
        return [r for r in self.reminders if not r['paid']]
    
    def get_due_reminders(self, days_ahead=7):
        """Get reminders due within the specified number of days"""
        today = date.today()
        return [r for r in self.reminders 
                if not r['paid'] and 
                (r['due_date'] - today).days <= days_ahead]
    
    def mark_as_paid(self, reminder_id):
        """Mark a reminder as paid and handle recurring reminders"""
        for reminder in self.reminders:
            if reminder['id'] == reminder_id:
                reminder['paid'] = True
                paid_date = date.today()
                
                # If it's a recurring reminder, create the next one
                if reminder['recurring'] and reminder['frequency']:
                    # Calculate next due date based on the current due date
                    next_due_date = self._calculate_next_due_date(
                        reminder['due_date'],
                        reminder['frequency']
                    )
                    
                    # If the calculated next due date is in the past, 
                    # keep calculating until we get a future date
                    while next_due_date <= paid_date:
                        next_due_date = self._calculate_next_due_date(
                            next_due_date,
                            reminder['frequency']
                        )
                    
                    # Create the next reminder
                    new_reminder = self.add_reminder(
                        reminder['description'],
                        reminder['amount'],
                        next_due_date,
                        reminder['category'],
                        reminder['recurring'],
                        reminder['frequency']
                    )
                    
                    # Confirm creation of next reminder
                    print(f"Created next {reminder['frequency']} reminder due on {next_due_date}")
                    
                self.save_reminders()
                return True
        return False
    
    def _generate_id(self):
        """Generate a unique ID for a new reminder"""
        existing_ids = [r['id'] for r in self.reminders]
        if not existing_ids:
            return 1
        return max(existing_ids) + 1
    
    def _calculate_next_due_date(self, current_due_date, frequency):
        """Calculate the next due date based on frequency"""
        if frequency == 'monthly':
            if current_due_date.month == 12:
                return date(current_due_date.year + 1, 1, current_due_date.day)
            return date(current_due_date.year, current_due_date.month + 1, current_due_date.day)
        elif frequency == 'quarterly':
            if current_due_date.month >= 10:
                return date(current_due_date.year + 1, (current_due_date.month + 3) % 12 or 12, current_due_date.day)
            return date(current_due_date.year, current_due_date.month + 3, current_due_date.day)
        elif frequency == 'yearly':
            return date(current_due_date.year + 1, current_due_date.month, current_due_date.day)
