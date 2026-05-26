import os
from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout
from PyQt6.QtGui import QIcon
from widgets.product_card import ProductCard
from database.db import Database


class BaseWindow(QMainWindow):
    def __init__(self, user, login_win=None):
        super().__init__()
        self.db = Database()
        self.user = user
        self.login_win = login_win
        self.all_products = []

        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 '..', 'images', 'Icon.ico'
                                 )
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

    def go_back(self):
        if self.login_win:
            self.login_win.show()
        self.close()

    def load_products(self, scroll_area, show_cart_button=False,
                      search_text='', supplier_filter='',
                      sort_order='', on_card_click=None):
        self.all_products = self.db.get_all_products()
        filtered = self.all_products

        if search_text:
            search_lower = search_text.lower()
            filtered = [
                p for p in filtered
                if search_lower in (p.get('product_name', '') or '').lower()
                or search_lower in (p.get('description', '') or '').lower()
                or search_lower in (p.get('category_name', '') or '').lower()
                or search_lower in (p.get('supplier_name', '') or '').lower()
                or search_lower in (p.get('manufacturer_name', '') or '').lower()
            ]

        if supplier_filter:
            filtered = [
                p for p in filtered
                if p.get('supplier_name','') == supplier_filter
            ]

        if sort_order == 'asc':
            filtered.sort(key=lambda p: int(p.get('quantity_in_stock', 0)))
        elif sort_order == 'desc':
            filtered.sort(key=lambda p: int(p.get('quantity_in_stock', 0)), reverse=True)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(5)
        layout.setContentsMargins(5,5,5,5)

        for product in filtered:
            card = ProductCard(product, show_cart_button=show_cart_button)
            if on_card_click:
                card.mousePressEvent = (
                    lambda event, p=product: on_card_click(p)
                )
            layout.addWidget(card)
        layout.addStretch()
        scroll_area.setWidget(container)
        return filtered







