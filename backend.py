import psycopg2
from psycopg2 import sql

class Backend:
    def __init__(self, dbname, user, password, host='localhost', port=5432):
        self.conn = None
        self.cursor = None
        self.dbname = dbname
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.connect()

    def connect(self):
        try:
            self.conn = psycopg2.connect(
                dbname=self.dbname,
                user=self.user,
                password=self.password,
                host=self.host,
                port=self.port
            )
            self.cursor = self.conn.cursor()
            print("Database connection successful.")
        except Exception as e:
            print(f"Error connecting to database: {e}")
            self.conn = None
            self.cursor = None

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("Database connection closed.")

    # CRUD operations for users and assets
    
    def create_user(self, username):
        try:
            self.cursor.execute(
                "INSERT INTO users (username) VALUES (%s) RETURNING user_id;",
                (username,)
            )
            user_id = self.cursor.fetchone()[0]
            self.conn.commit()
            return user_id
        except Exception as e:
            self.conn.rollback()
            return f"Error creating user: {e}"

    def get_user_id(self, username):
        try:
            self.cursor.execute(
                "SELECT user_id FROM users WHERE username = %s;",
                (username,)
            )
            user_id = self.cursor.fetchone()
            return user_id[0] if user_id else None
        except Exception as e:
            print(f"Error getting user ID: {e}")
            return None

    def create_asset(self, user_id, ticker, asset_class, shares, purchase_date, cost_basis):
        try:
            self.cursor.execute(
                "INSERT INTO assets (user_id, ticker, asset_class, shares, purchase_date, cost_basis) VALUES (%s, %s, %s, %s, %s, %s);",
                (user_id, ticker, asset_class, shares, purchase_date, cost_basis)
            )
            self.conn.commit()
            return "Asset created successfully."
        except Exception as e:
            self.conn.rollback()
            return f"Error creating asset: {e}"

    def get_assets(self, user_id):
        try:
            self.cursor.execute(
                "SELECT ticker, asset_class, shares, purchase_date, cost_basis FROM assets WHERE user_id = %s;",
                (user_id,)
            )
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error retrieving assets: {e}")
            return []

    def update_asset(self, user_id, old_ticker, new_ticker, new_shares, new_cost_basis):
        try:
            self.cursor.execute(
                "UPDATE assets SET ticker = %s, shares = %s, cost_basis = %s WHERE user_id = %s AND ticker = %s;",
                (new_ticker, new_shares, new_cost_basis, user_id, old_ticker)
            )
            self.conn.commit()
            return "Asset updated successfully."
        except Exception as e:
            self.conn.rollback()
            return f"Error updating asset: {e}"

    def delete_asset(self, user_id, ticker):
        try:
            self.cursor.execute(
                "DELETE FROM assets WHERE user_id = %s AND ticker = %s;",
                (user_id, ticker)
            )
            self.conn.commit()
            return "Asset deleted successfully."
        except Exception as e:
            self.conn.rollback()
            return f"Error deleting asset: {e}"

    def create_transaction(self, user_id, asset_id, transaction_type, transaction_date, amount):
        try:
            self.cursor.execute(
                "INSERT INTO transactions (user_id, asset_id, transaction_type, transaction_date, amount) VALUES (%s, %s, %s, %s, %s);",
                (user_id, asset_id, transaction_type, transaction_date, amount)
            )
            self.conn.commit()
            return "Transaction created successfully."
        except Exception as e:
            self.conn.rollback()
            return f"Error creating transaction: {e}"
    
    # Business Insights Section
    
    def count_assets_by_class(self, user_id):
        self.cursor.execute(
            "SELECT asset_class, COUNT(*) FROM assets WHERE user_id = %s GROUP BY asset_class;",
            (user_id,)
        )
        return self.cursor.fetchall()

    def sum_shares_by_class(self, user_id):
        self.cursor.execute(
            "SELECT asset_class, SUM(shares) FROM assets WHERE user_id = %s GROUP BY asset_class;",
            (user_id,)
        )
        return self.cursor.fetchall()

    def avg_cost_basis_by_class(self, user_id):
        self.cursor.execute(
            "SELECT asset_class, AVG(cost_basis) FROM assets WHERE user_id = %s GROUP BY asset_class;",
            (user_id,)
        )
        return self.cursor.fetchall()

    def min_cost_basis_by_class(self, user_id):
        self.cursor.execute(
            "SELECT asset_class, MIN(cost_basis) FROM assets WHERE user_id = %s GROUP BY asset_class;",
            (user_id,)
        )
        return self.cursor.fetchall()
        
    def max_cost_basis_by_class(self, user_id):
        self.cursor.execute(
            "SELECT asset_class, MAX(cost_basis) FROM assets WHERE user_id = %s GROUP BY asset_class;",
            (user_id,)
        )
        return self.cursor.fetchall()