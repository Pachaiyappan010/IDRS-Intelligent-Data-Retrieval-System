"""
nlp_to_sql.py  —  IDRS
Rule-based NLP → SQL converter.
Supports: customers, orders, products, categories, order_items
"""

import re

def _first(pattern, text, group=1):
    m = re.search(pattern, text)
    return m.group(group) if m else None

# Words that can NEVER be a customer name
_NOT_A_NAME = {
    "from","in","with","the","all","list","show","of","for",
    "order","orders","product","products","item","items",
    "customer","customers","date","amount","status","by","and",
    "above","below","after","before","between","total","sales",
    "name","country","city","stock","price","category",
}

def convert(question: str) -> str:
    q = question.lower().strip()

    # ══════════════════════════════════════════════════════════
    # ⓪  BEST-SELLING / ORDER ITEMS  — MUST BE FIRST
    # ══════════════════════════════════════════════════════════

    if re.search(r"(best.?sell|most\s+(sold|popular|ordered|bought)|top.+sell)", q):
        return (
            "SELECT p.name, SUM(oi.quantity) AS total_sold "
            "FROM order_items oi JOIN products p ON oi.product_id = p.id "
            "GROUP BY p.name ORDER BY total_sold DESC LIMIT 5;"
        )

    if re.search(r"(order items?|items?\s+in\s+orders?|what.*ordered|products?\s+ordered)", q):
        return (
            "SELECT o.id AS order_id, c.name AS customer, p.name AS product, "
            "oi.quantity, oi.unit_price "
            "FROM order_items oi "
            "JOIN orders o ON oi.order_id = o.id "
            "JOIN customers c ON o.customer_id = c.id "
            "JOIN products p ON oi.product_id = p.id;"
        )

    # ══════════════════════════════════════════════════════════
    # ①  PRODUCTS
    # ══════════════════════════════════════════════════════════

    if re.search(r"\bproducts?\b.*(electronics|clothing|books|home|kitchen|sports)", q):
        cat = re.search(r"(electronics|clothing|books|home|kitchen|sports)", q).group(1)
        return (
            f"SELECT p.name, p.price, p.stock "
            f"FROM products p JOIN categories c ON p.category_id = c.id "
            f"WHERE lower(c.name) LIKE '%{cat}%';"
        )

    if re.search(r"\bproducts?\b.*(?:above|greater than|more than|over)\s+(\d+)", q):
        amt = _first(r"(?:above|greater than|more than|over)\s+(\d+)", q)
        return f"SELECT * FROM products WHERE price > {amt};"

    if re.search(r"\bproducts?\b.*(?:below|less than|under|cheaper than)\s+(\d+)", q):
        amt = _first(r"(?:below|less than|under|cheaper than)\s+(\d+)", q)
        return f"SELECT * FROM products WHERE price < {amt};"

    if re.search(r"(cheapest|least expensive|lowest price)\s+product", q):
        return "SELECT * FROM products ORDER BY price ASC LIMIT 1;"
    if re.search(r"(most expensive|highest price|costliest)\s+product", q):
        return "SELECT * FROM products ORDER BY price DESC LIMIT 1;"

    # "out of stock" means stock = 0 exactly
    if re.search(r"out of stock", q):
        return "SELECT * FROM products WHERE stock = 0;"

    # "low stock" or "stock below X" — default threshold 100 suits this dataset
    if re.search(r"(low.?stock|stock.{0,10}below)", q):
        val = _first(r"(\d+)", q) or "100"
        return f"SELECT * FROM products WHERE stock < {val} ORDER BY stock ASC;"

    if re.search(r"products?.*(sort|order|list).*(price.*asc|cheapest first|low.{0,5}high)", q):
        return "SELECT * FROM products ORDER BY price ASC;"
    if re.search(r"products?.*(sort|order|list).*(price.*desc|expensive first|high.{0,5}low)", q):
        return "SELECT * FROM products ORDER BY price DESC;"

    if re.search(r"\ball\s+products?\b", q) or (re.search(r"\bproducts?\b", q) and "category" not in q):
        return (
            "SELECT p.name, c.name AS category, p.price, p.stock "
            "FROM products p JOIN categories c ON p.category_id = c.id;"
        )

    # ══════════════════════════════════════════════════════════
    # ②  CATEGORIES
    # ══════════════════════════════════════════════════════════
    if re.search(r"\bcategor(y|ies)\b", q):
        return "SELECT * FROM categories;"

    # ══════════════════════════════════════════════════════════
    # ③  AGGREGATIONS
    # ══════════════════════════════════════════════════════════

    if re.search(r"how many (customers|users|clients)", q):
        return "SELECT COUNT(*) AS total_customers FROM customers;"

    # BUG 3 FIX: per-customer check moved ABOVE generic count-orders check
    if re.search(r"(how many|number of) orders (per|for each|by) customer", q):
        return (
            "SELECT c.name, COUNT(o.id) AS order_count "
            "FROM customers c LEFT JOIN orders o ON c.id = o.customer_id "
            "GROUP BY c.name ORDER BY order_count DESC;"
        )

    if re.search(r"how many (orders|purchases).*(completed|pending|cancelled)", q):
        status = re.search(r"(completed|pending|cancelled)", q).group(1)
        return f"SELECT COUNT(*) AS count FROM orders WHERE lower(status) = '{status}';"

    if re.search(r"how many (orders|purchases|transactions)", q):
        return "SELECT COUNT(*) AS total_orders FROM orders;"

    if re.search(r"(total sales|revenue).*(by country|per country|each country)", q):
        return (
            "SELECT c.country, SUM(o.amount) AS total_sales, COUNT(o.id) AS order_count "
            "FROM orders o JOIN customers c ON o.customer_id = c.id "
            "GROUP BY c.country ORDER BY total_sales DESC;"
        )

    if re.search(r"(total sales|total revenue|total order amount|sum of orders)", q):
        return "SELECT SUM(amount) AS total_sales FROM orders;"

    if re.search(r"average (order|purchase|amount|transaction)", q):
        return "SELECT ROUND(AVG(amount), 2) AS avg_order_value FROM orders;"

    if re.search(r"(highest|maximum|max|largest)\s+(order|purchase|amount)", q):
        return "SELECT MAX(amount) AS max_order FROM orders;"
    if re.search(r"(lowest|minimum|min|smallest)\s+(order|purchase|amount)", q):
        return "SELECT MIN(amount) AS min_order FROM orders;"

    if re.search(r"(how many|count of|number of) customers.*(by country|per country|each country)", q):
        return (
            "SELECT country, COUNT(*) AS customer_count "
            "FROM customers GROUP BY country ORDER BY customer_count DESC;"
        )

    # ══════════════════════════════════════════════════════════
    # ④  STATUS FILTER
    # ══════════════════════════════════════════════════════════
    if re.search(r"\b(pending|completed|cancelled)\b.*(orders?|purchases?)", q) or \
       re.search(r"(orders?|purchases?).*(pending|completed|cancelled)", q):
        status = re.search(r"\b(pending|completed|cancelled)\b", q).group(1)
        return (
            f"SELECT o.id, c.name, o.amount, o.order_date "
            f"FROM orders o JOIN customers c ON o.customer_id = c.id "
            f"WHERE lower(o.status) = '{status}';"
        )

    # ══════════════════════════════════════════════════════════
    # ⑤  AMOUNT + DATE COMBO  — MOVED ABOVE date-only checks
    # ══════════════════════════════════════════════════════════
    combo_m = re.search(
        r"(?:above|greater than|over|more than)\s+(\d+).*?(?:from|after|since)\s+(\d{4}-\d{2}-\d{2})", q
    )
    if combo_m:
        amt, date = combo_m.groups()
        return f"SELECT * FROM orders WHERE amount > {amt} AND order_date >= '{date}';"

    # ══════════════════════════════════════════════════════════
    # ⑥  DATE FILTERS  (now safely below combo check)
    # ══════════════════════════════════════════════════════════

    on_m = re.search(r"\bon\s+(\d{4}-\d{2}-\d{2})", q)
    if on_m and "order" in q:
        return f"SELECT * FROM orders WHERE order_date = '{on_m.group(1)}';"

    bet_m = re.search(r"between\s+(\d{4}-\d{2}-\d{2})\s+and\s+(\d{4}-\d{2}-\d{2})", q)
    if bet_m:
        return f"SELECT * FROM orders WHERE order_date BETWEEN '{bet_m.group(1)}' AND '{bet_m.group(2)}';"

    rng_m = re.search(r"from\s+(\d{4}-\d{2}-\d{2})\s+to\s+(\d{4}-\d{2}-\d{2})", q)
    if rng_m:
        return f"SELECT * FROM orders WHERE order_date BETWEEN '{rng_m.group(1)}' AND '{rng_m.group(2)}';"

    bef_m = re.search(r"before\s+(\d{4}-\d{2}-\d{2})", q)
    if bef_m:
        return f"SELECT * FROM orders WHERE order_date < '{bef_m.group(1)}';"

    aft_m = re.search(r"after\s+(\d{4}-\d{2}-\d{2})", q)
    if aft_m:
        return f"SELECT * FROM orders WHERE order_date > '{aft_m.group(1)}';"

    month_m = re.search(
        r"(in|during|for)\s+(january|february|march|april|may|june|july|august"
        r"|september|october|november|december)(?:\s+(\d{4}))?", q
    )
    if month_m and "order" in q:
        months = {
            "january":"01","february":"02","march":"03","april":"04",
            "may":"05","june":"06","july":"07","august":"08",
            "september":"09","october":"10","november":"11","december":"12",
        }
        mm   = months[month_m.group(2)]
        year = month_m.group(3) or "2024"
        return f"SELECT * FROM orders WHERE strftime('%Y-%m', order_date) = '{year}-{mm}';"

    # ══════════════════════════════════════════════════════════
    # ⑦  AMOUNT ONLY
    # ══════════════════════════════════════════════════════════
    if re.search(r"(above|greater than|more than|over)\s+(\d+)", q) and "order" in q:
        amt = _first(r"(?:above|greater than|more than|over)\s+(\d+)", q)
        return f"SELECT * FROM orders WHERE amount > {amt};"

    if re.search(r"(below|less than|under)\s+(\d+)", q) and "order" in q:
        amt = _first(r"(?:below|less than|under)\s+(\d+)", q)
        return f"SELECT * FROM orders WHERE amount < {amt};"

    # ══════════════════════════════════════════════════════════
    # ⑧  TOP-N QUERIES
    # ══════════════════════════════════════════════════════════
    top_m = re.search(r"top\s+(\d+)\s+(customers?|orders?|products?)", q)
    if top_m:
        n, entity = top_m.group(1), top_m.group(2)
        if "customer" in entity:
            return (
                f"SELECT c.name, SUM(o.amount) AS total_spent "
                f"FROM customers c JOIN orders o ON c.id = o.customer_id "
                f"GROUP BY c.name ORDER BY total_spent DESC LIMIT {n};"
            )
        if "order" in entity:
            return (
                f"SELECT o.id, c.name, o.amount, o.order_date "
                f"FROM orders o JOIN customers c ON o.customer_id = c.id "
                f"ORDER BY o.amount DESC LIMIT {n};"
            )
        if "product" in entity:
            return f"SELECT * FROM products ORDER BY price DESC LIMIT {n};"

    # ══════════════════════════════════════════════════════════
    # ⑨  JOIN QUERIES
    # ══════════════════════════════════════════════════════════

    # BUG 5 FIX: 'Orders by date' — 'date' was captured as a name.
    # _NOT_A_NAME blacklist now blocks all non-name words.
    name_m = re.search(r"orders?\s+(?:of|by|for|placed by)\s+(?!customers?\b)([a-z]+)", q)
    if name_m and name_m.group(1) not in _NOT_A_NAME:
        name = name_m.group(1).capitalize()
        return (
            f"SELECT o.id, c.name, o.amount, o.status, o.order_date "
            f"FROM orders o JOIN customers c ON o.customer_id = c.id "
            f"WHERE c.name LIKE '%{name}%';"
        )

    if re.search(r"(customer name|name.*order|order.*name)", q):
        return (
            "SELECT c.name, c.country, o.amount, o.status, o.order_date "
            "FROM orders o JOIN customers c ON o.customer_id = c.id;"
        )

    country_order_m = re.search(
        r"orders?\s+(?:of customers?|placed by customers?|from customers?)?\s*from\s+([a-z ]+)", q
    )
    if country_order_m and "order" in q:
        country = country_order_m.group(1).strip().title()
        return (
            f"SELECT c.name, o.amount, o.status, o.order_date "
            f"FROM orders o JOIN customers c ON o.customer_id = c.id "
            f"WHERE lower(c.country) = '{country.lower()}';"
        )

    if re.search(
        r"customers?.*(total purchase|total spent|total order)"
        r".*(above|greater than|over|more than)\s+(\d+)", q
    ):
        amt = _first(r"(?:above|greater than|over|more than)\s+(\d+)", q)
        return (
            f"SELECT c.name, c.country, SUM(o.amount) AS total_spent "
            f"FROM orders o JOIN customers c ON o.customer_id = c.id "
            f"GROUP BY c.name HAVING total_spent > {amt} ORDER BY total_spent DESC;"
        )

    # ══════════════════════════════════════════════════════════
    # ⑩  SORTING
    # ══════════════════════════════════════════════════════════
    if re.search(r"(sort|order|list).*orders?.*(amount|price).*(desc|high.*low|decreasing|largest first)", q) \
       or re.search(r"amount\s+descending", q):
        return "SELECT * FROM orders ORDER BY amount DESC;"

    if re.search(r"(sort|order|list).*orders?.*(amount|price).*(asc|low.*high|increasing|smallest first)", q) \
       or re.search(r"amount\s+ascending", q):
        return "SELECT * FROM orders ORDER BY amount ASC;"

    # BUG 5 FIX (part 2): explicit 'orders by date' pattern added
    if re.search(r"sorted.*(by\s+)?date", q) \
       or re.search(r"orders.*(by|sort).*date", q) \
       or re.search(r"orders\s+by\s+date", q):
        return "SELECT * FROM orders ORDER BY order_date DESC;"

    if re.search(r"sorted.*(by\s+)?name", q) or re.search(r"customers.*(by|sort).*name", q):
        return "SELECT * FROM customers ORDER BY name ASC;"

    if re.search(r"sorted.*(by\s+)?country", q):
        return "SELECT * FROM customers ORDER BY country ASC, name ASC;"

    # ══════════════════════════════════════════════════════════
    # ⑪  CUSTOMER FILTERS
    # ══════════════════════════════════════════════════════════

    single_name_m = re.search(
        r"(?:customer|detail|info|profile|show)\s+"
        r"(?:of\s+|for\s+)?"
        r"(?:customers?\s+)?"      # skip 'customer'/'customers' if present
        r"([a-z]+)"
        r"(?:\s|$)",
        q
    )
    if single_name_m and single_name_m.group(1) not in _NOT_A_NAME:
        name = single_name_m.group(1).capitalize()
        return f"SELECT * FROM customers WHERE name LIKE '%{name}%';"

    country_m = re.search(
        r"customers?\s+(?:from|in|of)\s+([a-z ]+?)(?:\s+(?:who|that|with|where|order|have|placed|$)|$)", q
    )
    if country_m:
        country = country_m.group(1).strip().title()
        return f"SELECT * FROM customers WHERE lower(country) = '{country.lower()}';"

    join_year_m = re.search(r"customers?.*(joined|registered|signed up).*(\d{4})", q)
    if join_year_m:
        year = join_year_m.group(2)
        return f"SELECT * FROM customers WHERE strftime('%Y', join_date) = '{year}';"

    # ══════════════════════════════════════════════════════════
    # ⑫  GENERIC FALLBACKS
    # ══════════════════════════════════════════════════════════
    if re.search(r"\bcustomers?\b", q):
        return "SELECT * FROM customers;"

    if re.search(r"\borders?\b", q):
        return "SELECT * FROM orders;"

    if re.search(r"\bproducts?\b", q):
        return (
            "SELECT p.name, c.name AS category, p.price, p.stock "
            "FROM products p JOIN categories c ON p.category_id = c.id;"
        )

    return "UNKNOWN"
