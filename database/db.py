import pymysql

class Database:
    def __init__(self):
        self.connection = pymysql.connect(
            host='localhost', user='root', password='',
            database='demo2', cursorclass=pymysql.cursors.DictCursor
        )


    def _execute(self, query, params=None, fetchone=False, fetchall=False):
        with self.connection.cursor() as cursor:
            cursor.execute(query, params or ())
            if fetchone:
                return cursor.fetchone()
            if fetchall:
                return cursor.fetchall()
            self.connection.commit()

    def _get_name_by_id(self, table, id_field, name_field, value):
        if value is None:
            return ''
        res = self._execute(
            f'select {name_field} from {table} where {id_field}=%s',
            (value, ), fetchone=True
        )
        return res[name_field] if res else ''

    def get_user(self, username,password):
        return self._execute(
            'select * from users where username=%s and password=%s',
            (username,password), fetchone=True
        )

    def get_role_name(self, role_id):
        return self._get_name_by_id(
            'roles', 'id_role', 'role_name', role_id
        )

    def get_all_products(self):
        product = self._execute(
            'select * from products order by id_product', fetchall=True
        )
        for p in product:
            p['category_name'] = self._get_name_by_id(
                'categories', 'id_category', 'category_name', p.get('category_id')
            )
            p['manufacturer_name'] = self._get_name_by_id(
                'manufacturers', 'id_manufacturer', 'manufacturer_name', p.get('manufacturer_id')
            )
            p['supplier_name'] = self._get_name_by_id(
                'suppliers', 'id_supplier', 'supplier_name', p.get('supplier_id')
            )
            p['unit_name'] = self._get_name_by_id(
                'units', 'id_unit', 'unit_name', p.get('unit_id')
            )
        return product

    def get_all_categories(self):
        return self._execute(
            'select * from categories', fetchall=True
        )

    def get_all_manufacturers(self):
        return self._execute(
            'select * from manufacturers', fetchall=True
        )

    def get_all_suppliers(self):
        return self._execute(
            'select * from suppliers', fetchall=True
        )

    def get_all_units(self):
        return self._execute(
            'select * from units', fetchall=True
        )

    def get_next_product_id(self):
        res = self._execute(
            'select max(id_product) as max_id from products', fetchone=True
        )
        max_id = res['max_id'] if res and res['max_id'] else 0
        return max_id + 1

    def add_product(self, name, desc, price, quantity, discount, image_path, cat, manufacturer, supplier, unit):
        self._execute(
            'insert into products(product_name, description, price, quantity_in_stock, '
            'discount, image_path, category_id, manufacturer_id, supplier_id, unit_id)'
            'values'
            '(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
            (name, desc, price, quantity, discount, image_path, cat, manufacturer, supplier, unit)
        )

    def update_products(self, product_id, name, desc, price, quantity, discount, image_path, cat,
                        manufacturer, supplier, unit):
        self._execute(
            'update products set product_name=%s, description=%s, price=%s, quantity_in_stock=%s, '
            'discount=%s, image_path=%s, category_id=%s, manufacturer_id=%s, supplier_id=%s, unit_id=%s '
            'where id_product=%s',
            (name, desc, price, quantity, discount, image_path, cat,
                        manufacturer, supplier, unit, product_id)
        )

    def delete_products(self, product_id):
        self._execute(
            'delete from products where id_product=%s',
            (product_id,)
        )

    def products_in_orders(self, product_id):
        res = self._execute(
            'select count(*) as cnt from order_items where product_id=%s',
            (product_id,), fetchone=True
        )
        return res['cnt'] > 0

    def get_all_orders(self):
        orders = self._execute('SELECT * FROM orders ORDER BY order_date DESC', fetchall=True)
        for o in orders:
            o['status_name'] = self._get_name_by_id('order_statuses', 'id_status', 'status_name', o.get('status_id'))
        return orders

    def get_orders_by_user(self, user_id):
        orders = self._execute(
            'SELECT * FROM orders WHERE user_id=%s ORDER BY order_date DESC',
            (user_id,), fetchall=True
        )
        for o in orders:
            o['status_name'] = self._get_name_by_id('order_statuses', 'id_status', 'status_name', o.get('status_id'))
        return orders

    def get_all_order_statuses(self):
        return self._execute('SELECT * FROM order_statuses', fetchall=True)

    def add_order(self, article, status_id, pickup_adress, order_date,
                  delivery_date, user_id=None):
        self._execute(
            '''INSERT INTO orders (article, status_id, pickup_adress,
               order_date, delivery_date, user_id)
               VALUES (%s, %s, %s, %s, %s, %s)''',
            (article, status_id, pickup_adress, order_date,
             delivery_date, user_id)
        )
        res = self._execute('SELECT LAST_INSERT_ID() AS lid', fetchone=True)
        return res['lid'] if res else None

    def add_order_item(self, order_id, product_id, quantity):
        self._execute(
            '''INSERT INTO order_items (order_id, product_id, quantity)
               VALUES (%s, %s, %s)''',
            (order_id, product_id, quantity)
        )

    def update_order(self, order_id, article, status_id, pickup_adress,
                     order_date, delivery_date):
        self._execute(
            '''UPDATE orders SET article=%s, status_id=%s,
               pickup_adress=%s, order_date=%s, delivery_date=%s
               WHERE id_order=%s''',
            (article, status_id, pickup_adress, order_date,
             delivery_date, order_id)
        )

    def delete_order(self, order_id):
        self._execute('DELETE FROM order_items WHERE order_id=%s', (order_id,))
        self._execute('DELETE FROM orders WHERE id_order=%s', (order_id,))

    def get_next_article(self):
        res = self._execute('SELECT MAX(id_order) AS max_id FROM orders', fetchone=True)
        return f"ART-{(res['max_id'] or 0) + 1:03d}"
