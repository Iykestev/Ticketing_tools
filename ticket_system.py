import json
import os
from datetime import datetime
from typing import List, Dict, Optional

class Ticket:
    """Represents a support/issue ticket"""
    
    def __init__(self, ticket_id: int, title: str, description: str, 
                 priority: str, created_by: str, category: str):
        self.ticket_id = ticket_id
        self.title = title
        self.description = description
        self.priority = priority  # low, medium, high, critical
        self.status = "open"  # open, in_progress, resolved, closed
        self.created_by = created_by
        self.assigned_to = None
        self.category = category  # technical, billing, general, feature_request
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
        self.comments = []
    
    def to_dict(self) -> Dict:
        """Convert ticket to dictionary"""
        return {
            'ticket_id': self.ticket_id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'status': self.status,
            'created_by': self.created_by,
            'assigned_to': self.assigned_to,
            'category': self.category,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'comments': self.comments
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Ticket':
        """Create ticket from dictionary"""
        ticket = Ticket(
            data['ticket_id'], data['title'], data['description'],
            data['priority'], data['created_by'], data['category']
        )
        ticket.status = data['status']
        ticket.assigned_to = data['assigned_to']
        ticket.created_at = data['created_at']
        ticket.updated_at = data['updated_at']
        ticket.comments = data['comments']
        return ticket


class TicketingSystem:
    """Main ticketing system manager"""
    
    def __init__(self, data_file: str = 'tickets.json'):
        self.data_file = data_file
        self.tickets: List[Ticket] = []
        self.next_id = 1
        self.load_tickets()
    
    def load_tickets(self):
        """Load tickets from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.tickets = [Ticket.from_dict(t) for t in data['tickets']]
                    self.next_id = data.get('next_id', 1)
            except Exception as e:
                print(f"Error loading tickets: {e}")
    
    def save_tickets(self):
        """Save tickets to JSON file"""
        try:
            data = {
                'tickets': [t.to_dict() for t in self.tickets],
                'next_id': self.next_id
            }
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving tickets: {e}")
    
    def create_ticket(self, title: str, description: str, priority: str, 
                     created_by: str, category: str) -> Ticket:
        """Create a new ticket"""
        ticket = Ticket(self.next_id, title, description, priority, created_by, category)
        self.tickets.append(ticket)
        self.next_id += 1
        self.save_tickets()
        return ticket
    
    def get_ticket(self, ticket_id: int) -> Optional[Ticket]:
        """Get a ticket by ID"""
        for ticket in self.tickets:
            if ticket.ticket_id == ticket_id:
                return ticket
        return None
    
    def update_status(self, ticket_id: int, status: str) -> bool:
        """Update ticket status"""
        ticket = self.get_ticket(ticket_id)
        if ticket:
            ticket.status = status
            ticket.updated_at = datetime.now().isoformat()
            self.save_tickets()
            return True
        return False
    
    def assign_ticket(self, ticket_id: int, assignee: str) -> bool:
        """Assign ticket to a user"""
        ticket = self.get_ticket(ticket_id)
        if ticket:
            ticket.assigned_to = assignee
            ticket.updated_at = datetime.now().isoformat()
            self.save_tickets()
            return True
        return False
    
    def add_comment(self, ticket_id: int, user: str, comment: str) -> bool:
        """Add a comment to a ticket"""
        ticket = self.get_ticket(ticket_id)
        if ticket:
            ticket.comments.append({
                'user': user,
                'comment': comment,
                'timestamp': datetime.now().isoformat()
            })
            ticket.updated_at = datetime.now().isoformat()
            self.save_tickets()
            return True
        return False
    
    def list_tickets(self, status: Optional[str] = None, 
                    assigned_to: Optional[str] = None,
                    priority: Optional[str] = None) -> List[Ticket]:
        """List tickets with optional filters"""
        filtered = self.tickets
        
        if status:
            filtered = [t for t in filtered if t.status == status]
        if assigned_to:
            filtered = [t for t in filtered if t.assigned_to == assigned_to]
        if priority:
            filtered = [t for t in filtered if t.priority == priority]
        
        return filtered
    
    def get_statistics(self) -> Dict:
        """Get ticket statistics"""
        total = len(self.tickets)
        by_status = {}
        by_priority = {}
        
        for ticket in self.tickets:
            by_status[ticket.status] = by_status.get(ticket.status, 0) + 1
            by_priority[ticket.priority] = by_priority.get(ticket.priority, 0) + 1
        
        return {
            'total': total,
            'by_status': by_status,
            'by_priority': by_priority
        }


def display_menu():
    """Display main menu"""
    print("\n" + "="*50)
    print("BUSINESS TICKETING SYSTEM")
    print("="*50)
    print("1. Create New Ticket")
    print("2. View Ticket Details")
    print("3. List All Tickets")
    print("4. Update Ticket Status")
    print("5. Assign Ticket")
    print("6. Add Comment")
    print("7. View Statistics")
    print("8. Filter Tickets")
    print("9. Exit")
    print("="*50)


def display_ticket(ticket: Ticket):
    """Display ticket details"""
    print(f"\n{'='*50}")
    print(f"Ticket ID: {ticket.ticket_id}")
    print(f"Title: {ticket.title}")
    print(f"Description: {ticket.description}")
    print(f"Priority: {ticket.priority.upper()}")
    print(f"Status: {ticket.status.upper()}")
    print(f"Category: {ticket.category}")
    print(f"Created By: {ticket.created_by}")
    print(f"Assigned To: {ticket.assigned_to or 'Unassigned'}")
    print(f"Created: {ticket.created_at}")
    print(f"Updated: {ticket.updated_at}")
    
    if ticket.comments:
        print(f"\nComments ({len(ticket.comments)}):")
        for i, comment in enumerate(ticket.comments, 1):
            print(f"  {i}. [{comment['user']}] {comment['comment']}")
            print(f"     ({comment['timestamp']})")
    print("="*50)


def main():
    """Main application loop"""
    system = TicketingSystem()
    
    while True:
        display_menu()
        choice = input("\nSelect an option (1-9): ").strip()
        
        if choice == '1':
            print("\n--- Create New Ticket ---")
            title = input("Title: ").strip()
            description = input("Description: ").strip()
            priority = input("Priority (low/medium/high/critical): ").strip().lower()
            created_by = input("Your Name: ").strip()
            category = input("Category (technical/billing/general/feature_request): ").strip().lower()
            
            ticket = system.create_ticket(title, description, priority, created_by, category)
            print(f"\n✓ Ticket #{ticket.ticket_id} created successfully!")
        
        elif choice == '2':
            ticket_id = int(input("\nEnter Ticket ID: "))
            ticket = system.get_ticket(ticket_id)
            if ticket:
                display_ticket(ticket)
            else:
                print("✗ Ticket not found!")
        
        elif choice == '3':
            print("\n--- All Tickets ---")
            tickets = system.list_tickets()
            if tickets:
                for ticket in tickets:
                    print(f"#{ticket.ticket_id} | {ticket.title[:30]} | "
                          f"{ticket.priority.upper()} | {ticket.status.upper()}")
            else:
                print("No tickets found.")
        
        elif choice == '4':
            ticket_id = int(input("\nEnter Ticket ID: "))
            print("Status options: open, in_progress, resolved, closed")
            status = input("New Status: ").strip().lower()
            if system.update_status(ticket_id, status):
                print("✓ Status updated successfully!")
            else:
                print("✗ Failed to update status!")
        
        elif choice == '5':
            ticket_id = int(input("\nEnter Ticket ID: "))
            assignee = input("Assign to: ").strip()
            if system.assign_ticket(ticket_id, assignee):
                print("✓ Ticket assigned successfully!")
            else:
                print("✗ Failed to assign ticket!")
        
        elif choice == '6':
            ticket_id = int(input("\nEnter Ticket ID: "))
            user = input("Your Name: ").strip()
            comment = input("Comment: ").strip()
            if system.add_comment(ticket_id, user, comment):
                print("✓ Comment added successfully!")
            else:
                print("✗ Failed to add comment!")
        
        elif choice == '7':
            stats = system.get_statistics()
            print("\n--- Ticket Statistics ---")
            print(f"Total Tickets: {stats['total']}")
            print("\nBy Status:")
            for status, count in stats['by_status'].items():
                print(f"  {status.upper()}: {count}")
            print("\nBy Priority:")
            for priority, count in stats['by_priority'].items():
                print(f"  {priority.upper()}: {count}")
        
        elif choice == '8':
            print("\n--- Filter Tickets ---")
            status = input("Status (or press Enter to skip): ").strip().lower() or None
            assigned_to = input("Assigned to (or press Enter to skip): ").strip() or None
            priority = input("Priority (or press Enter to skip): ").strip().lower() or None
            
            tickets = system.list_tickets(status, assigned_to, priority)
            print(f"\nFound {len(tickets)} ticket(s):")
            for ticket in tickets:
                print(f"#{ticket.ticket_id} | {ticket.title[:30]} | "
                      f"{ticket.priority.upper()} | {ticket.status.upper()}")
        
        elif choice == '9':
            print("\nThank you for using the Ticketing System!")
            break
        
        else:
            print("\n✗ Invalid option. Please try again.")


if __name__ == "__main__":
    main()