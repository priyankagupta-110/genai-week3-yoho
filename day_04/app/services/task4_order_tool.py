import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Optional
from app.config import settings

def _get_db_connection():
    return psycopg2.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        dbname=settings.DB_NAME,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )

def make_order_tools(logged_in_customer_id: Optional[int] = None):
    """Creates order lookup tools bound to the optional logged_in_customer_id for access control."""

    def get_order_status(order_id: int) -> dict:
        """Fetch the status, total amount, order date, and items for a specific order ID."""
        conn = None
        try:
            conn = _get_db_connection()
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT order_id, customer_id, status, total_amount::float AS total_amount, order_date::text AS order_date
                    FROM orders
                    WHERE order_id = %s;
                    """,
                    (order_id,),
                )
                order = cur.fetchone()
                if not order:
                    return {"error": f"Order #{order_id} was not found."}

                # Bonus Challenge: Enforce ownership check if a logged-in customer ID is provided
                if logged_in_customer_id is not None and order["customer_id"] != logged_in_customer_id:
                    return {
                        "error": f"Access denied: Order #{order_id} does not belong to customer {logged_in_customer_id}."
                    }

                cur.execute(
                    """
                    SELECT product_name, quantity, unit_price::float AS unit_price
                    FROM order_items
                    WHERE order_id = %s;
                    """,
                    (order_id,),
                )
                items = cur.fetchall()
                result = dict(order)
                result["items"] = [dict(item) for item in items]
                return result
        except Exception as exc:
            return {"error": f"Database query failed: {str(exc)}"}
        finally:
            if conn:
                conn.close()

    def get_customer_orders(customer_id: int) -> dict:
        """Fetch all orders placed by a given customer ID, including status, total amount, and date."""
        # Bonus Challenge: Refuse to reveal orders of another customer
        if logged_in_customer_id is not None and customer_id != logged_in_customer_id:
            return {
                "error": f"Access denied: You are logged in as customer {logged_in_customer_id} and cannot view orders for customer {customer_id}."
            }

        conn = None
        try:
            conn = _get_db_connection()
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT order_id, customer_id, status, total_amount::float AS total_amount, order_date::text AS order_date
                    FROM orders
                    WHERE customer_id = %s
                    ORDER BY order_date DESC;
                    """,
                    (customer_id,),
                )
                orders = cur.fetchall()
                if not orders:
                    return {"message": f"No orders found for customer {customer_id}."}
                return {"customer_id": customer_id, "orders": [dict(o) for o in orders]}
        except Exception as exc:
            return {"error": f"Database query failed: {str(exc)}"}
        finally:
            if conn:
                conn.close()

    return [get_order_status, get_customer_orders]
