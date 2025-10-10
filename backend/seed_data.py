import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.utils.database import SessionLocal, engine, Base
from backend.utils.auth import get_password_hash
from backend.models.user import User, UserRole
from backend.models.customer import Customer
from backend.models.supplier import Supplier
from backend.models.product import Product
from backend.models.transaction import Transaction, TransactionType

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        if db.query(User).first():
            print("Database already seeded!")
            return
        
        admin = User(
            username="admin",
            email="admin@example.com",
            hashed_password=get_password_hash("admin"),
            full_name="System Administrator",
            role=UserRole.ADMIN
        )
        db.add(admin)
        
        accountant = User(
            username="accountant",
            email="accountant@example.com",
            hashed_password=get_password_hash("accountant"),
            full_name="John Accountant",
            role=UserRole.ACCOUNTANT
        )
        db.add(accountant)
        
        inventory_mgr = User(
            username="inventory",
            email="inventory@example.com",
            hashed_password=get_password_hash("inventory"),
            full_name="Jane Inventory",
            role=UserRole.INVENTORY_MANAGER
        )
        db.add(inventory_mgr)
        
        customers = [
            Customer(name="ABC Corporation", email="abc@corp.com", phone="555-0101", company="ABC Corp", address="123 Business St"),
            Customer(name="XYZ Enterprises", email="xyz@ent.com", phone="555-0102", company="XYZ Ent", address="456 Commerce Ave"),
            Customer(name="Global Solutions", email="global@sol.com", phone="555-0103", company="Global Sol", address="789 Trade Blvd"),
            Customer(name="Tech Innovators", email="tech@inn.com", phone="555-0104", company="Tech Inn", address="321 Innovation Dr"),
            Customer(name="Retail Masters", email="retail@mas.com", phone="555-0105", company="Retail Masters", address="654 Market St"),
        ]
        for customer in customers:
            db.add(customer)
        
        suppliers = [
            Supplier(name="Tech Wholesale Inc", email="tech@wholesale.com", phone="555-0201", company="Tech Wholesale", address="111 Supply St"),
            Supplier(name="Office Supplies Co", email="office@supplies.com", phone="555-0202", company="Office Supplies", address="222 Vendor Ave"),
            Supplier(name="Equipment Distributors", email="equip@dist.com", phone="555-0203", company="Equip Dist", address="333 Warehouse Rd"),
            Supplier(name="Global Imports", email="global@imports.com", phone="555-0204", company="Global Imports", address="444 Trade Ln"),
        ]
        for supplier in suppliers:
            db.add(supplier)
        
        products = [
            Product(name="Laptop Computer", sku="TECH-001", description="High-performance laptop", category="Electronics", unit_price=1200.00, cost_price=800.00, quantity=50, reorder_level=10),
            Product(name="Office Chair", sku="FURN-001", description="Ergonomic office chair", category="Furniture", unit_price=250.00, cost_price=150.00, quantity=100, reorder_level=20),
            Product(name="Wireless Mouse", sku="TECH-002", description="Bluetooth wireless mouse", category="Electronics", unit_price=35.00, cost_price=20.00, quantity=200, reorder_level=50),
            Product(name="LED Monitor", sku="TECH-003", description="27-inch LED monitor", category="Electronics", unit_price=350.00, cost_price=220.00, quantity=75, reorder_level=15),
            Product(name="Desk Lamp", sku="FURN-002", description="Adjustable desk lamp", category="Furniture", unit_price=45.00, cost_price=25.00, quantity=150, reorder_level=30),
            Product(name="Keyboard", sku="TECH-004", description="Mechanical keyboard", category="Electronics", unit_price=120.00, cost_price=70.00, quantity=8, reorder_level=10),
            Product(name="USB Cable", sku="TECH-005", description="USB-C cable 6ft", category="Electronics", unit_price=15.00, cost_price=8.00, quantity=5, reorder_level=10),
            Product(name="Notebook", sku="STAT-001", description="Spiral notebook 200 pages", category="Stationery", unit_price=8.00, cost_price=4.00, quantity=300, reorder_level=100),
            Product(name="Pen Set", sku="STAT-002", description="Blue ink pens pack of 10", category="Stationery", unit_price=12.00, cost_price=6.00, quantity=250, reorder_level=75),
            Product(name="Filing Cabinet", sku="FURN-003", description="4-drawer filing cabinet", category="Furniture", unit_price=280.00, cost_price=180.00, quantity=30, reorder_level=5),
        ]
        for product in products:
            db.add(product)
        
        base_date = datetime.now() - timedelta(days=30)
        
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=5000.00, category="Sales", description="Product sales - Q1", transaction_date=base_date + timedelta(days=1)),
            Transaction(type=TransactionType.INCOME, amount=3500.00, category="Sales", description="Product sales - Week 2", transaction_date=base_date + timedelta(days=7)),
            Transaction(type=TransactionType.INCOME, amount=7200.00, category="Sales", description="Bulk order from ABC Corp", transaction_date=base_date + timedelta(days=10)),
            Transaction(type=TransactionType.EXPENSE, amount=2000.00, category="Inventory", description="Stock purchase", transaction_date=base_date + timedelta(days=2)),
            Transaction(type=TransactionType.EXPENSE, amount=800.00, category="Rent", description="Office rent - Monthly", transaction_date=base_date + timedelta(days=1)),
            Transaction(type=TransactionType.EXPENSE, amount=450.00, category="Utilities", description="Electricity and water", transaction_date=base_date + timedelta(days=3)),
            Transaction(type=TransactionType.EXPENSE, amount=1200.00, category="Salaries", description="Staff salaries", transaction_date=base_date + timedelta(days=5)),
            Transaction(type=TransactionType.INCOME, amount=4800.00, category="Sales", description="Retail sales - Week 3", transaction_date=base_date + timedelta(days=14)),
            Transaction(type=TransactionType.EXPENSE, amount=350.00, category="Marketing", description="Online advertising", transaction_date=base_date + timedelta(days=8)),
            Transaction(type=TransactionType.INCOME, amount=6500.00, category="Sales", description="Enterprise contract", transaction_date=base_date + timedelta(days=20)),
        ]
        for transaction in transactions:
            db.add(transaction)
        
        db.commit()
        print("Database seeded successfully!")
        print("\nTest Users:")
        print("Admin - Username: admin, Password: admin")
        print("Accountant - Username: accountant, Password: accountant")
        print("Inventory Manager - Username: inventory, Password: inventory")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
