import json
from datetime import datetime, date
from pathlib import Path

class BudgetPlanner:
    def __init__(self):
        self.plans_file = Path('budget_plans.json')
        self.plans = self.load_plans()
        
        # Default categories with typical percentage allocations
        self.default_categories = {
            "Housing": 30,  # Rent/Mortgage, utilities, maintenance
            "Food": 15,    # Groceries and dining out
            "Transport": 10, # Car payments, fuel, public transit
            "Healthcare": 10, # Medical expenses, insurance
            "Utilities": 10, # Electricity, water, internet, phone
            "Entertainment": 5, # Movies, hobbies, leisure
            "Shopping": 5,   # Clothing, personal items
            "Savings": 10,   # Emergency fund, investments
            "Others": 5      # Miscellaneous expenses
        }
    
    def load_plans(self):
        """Load budget plans from JSON file"""
        if self.plans_file.exists():
            try:
                with open(self.plans_file, 'r') as f:
                    plans = json.load(f)
                    # Convert string dates to date objects
                    for plan in plans:
                        plan['date'] = datetime.strptime(plan['date'], '%Y-%m').date()
                    return plans
            except Exception:
                return []
        return []
    
    def save_plans(self):
        """Save budget plans to JSON file"""
        plans_to_save = []
        for plan in self.plans:
            plan_copy = plan.copy()
            plan_copy['date'] = plan_copy['date'].strftime('%Y-%m')
            plans_to_save.append(plan_copy)
            
        with open(self.plans_file, 'w') as f:
            json.dump(plans_to_save, f, indent=4)
    
    def create_plan(self, year, month, total_budget, category_allocations=None):
        """Create a new budget plan for a specific month"""
        # If no category allocations provided, use default percentages
        if category_allocations is None:
            category_allocations = {}
            for category, percentage in self.default_categories.items():
                category_allocations[category] = (total_budget * percentage) / 100
        
        plan = {
            'date': date(year, month, 1),
            'total_budget': total_budget,
            'categories': category_allocations,
            'notes': []  # For storing planning notes
        }
        
        # Remove any existing plan for the same month
        self.plans = [p for p in self.plans if not (p['date'].year == year and p['date'].month == month)]
        self.plans.append(plan)
        self.save_plans()
        return plan
    
    def get_plan(self, year, month):
        """Get budget plan for a specific month"""
        return next((plan for plan in self.plans 
                    if plan['date'].year == year and plan['date'].month == month), None)
    
    def update_plan(self, year, month, updates):
        """Update an existing budget plan"""
        plan = self.get_plan(year, month)
        if plan:
            for key, value in updates.items():
                if key == 'categories':
                    plan[key].update(value)
                else:
                    plan[key] = value
            self.save_plans()
            return True
        return False
    
    def add_note(self, year, month, note):
        """Add a planning note to a specific month's budget"""
        plan = self.get_plan(year, month)
        if plan:
            if 'notes' not in plan:
                plan['notes'] = []
            plan['notes'].append({
                'date': date.today().strftime('%Y-%m-%d'),
                'text': note
            })
            self.save_plans()
            return True
        return False
    
    def get_category_spending(self, year, month, actual_expenses):
        """Compare planned vs actual spending by category"""
        plan = self.get_plan(year, month)
        if not plan:
            return None
            
        result = {
            'planned': plan['categories'],
            'actual': {},
            'differences': {}
        }
        
        # Calculate actual spending by category
        for expense in actual_expenses:
            expense_date = expense['date']
            if expense_date.year == year and expense_date.month == month:
                category = expense['category']
                if category not in result['actual']:
                    result['actual'][category] = 0
                result['actual'][category] += expense['amount']
        
        # Calculate differences and percentages
        for category in set(list(plan['categories'].keys()) + list(result['actual'].keys())):
            planned = plan['categories'].get(category, 0)
            actual = result['actual'].get(category, 0)
            difference = actual - planned
            result['differences'][category] = {
                'amount': difference,
                'percentage': (difference / planned * 100) if planned > 0 else 100
            }
        
        return result
    
    def get_monthly_summary(self, year, month, actual_expenses):
        """Get a summary of planned vs actual spending for a month"""
        plan = self.get_plan(year, month)
        if not plan:
            return None
            
        # Calculate total actual spending
        actual_total = sum(expense['amount'] for expense in actual_expenses
                         if expense['date'].year == year and expense['date'].month == month)
        
        return {
            'planned_total': plan['total_budget'],
            'actual_total': actual_total,
            'difference': actual_total - plan['total_budget'],
            'percentage_used': (actual_total / plan['total_budget'] * 100) 
                             if plan['total_budget'] > 0 else 0,
            'categories': self.get_category_spending(year, month, actual_expenses),
            'notes': plan.get('notes', [])
        }
