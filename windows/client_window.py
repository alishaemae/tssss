import os
from datetime import date, timedelta
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QMessageBox,
                              QDialog, QLineEdit, QDialogButtonBox,
                              QTableWidgetItem, QSpinBox, QLabel)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt
from forms.client import Ui_Client
from windows.base_window import BaseWindow
from widgets.order_card import OrderCard


class ClientWindow(BaseWindow):
    def __init__(self, user, login_win=None):
        super().__init__(user, login_win)
        self.ui = Ui_Client()
        self.ui.setupUi(self)
        self.cart = []

        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'Icon.JPG')
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path).scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.ui.logo_label.setPixmap(pixmap)

        self.ui.label_full_name.setText(self.user.get('full_name', ''))

        self.ui.pushButton_go_back.clicked.connect(self.go_back)
        self.ui.pushButton_remove.clicked.connect(self._remove_from_cart)
        self.ui.pushButton_clear_cart.clicked.connect(self._clear_cart)
        self.ui.pushButton_order.clicked.connect(self._place_order)

        self._refresh_products()
        self._refresh_my_orders()

    def _refresh_products(self):
        self.load_products(self.ui.product_scroll_client, show_cart_button=True)
        container = self.ui.product_scroll_client.widget()
        if container:
            from widgets.product_card import ProductCard
            for card in container.findChildren(ProductCard):
                card.add_to_cart_signal.connect(self._add_to_cart)

    def _add_to_cart(self, product):
        max_qty = int(product.get('quantity_in_stock', 0))
        if max_qty <= 0:
            QMessageBox.information(self, "Нет в наличии", "Этого товара нет на складе.")
            return
        for item in self.cart:
            if item['product']['id_product'] == product['id_product']:
                remaining = max_qty - item['quantity']
                if remaining <= 0:
                    QMessageBox.information(self, "Максимум", f"Максимум этого товара ({max_qty}).")
                    return
                max_qty = remaining
                break

        dlg = QDialog(self)
        dlg.setWindowTitle("Добавить в корзину")
        dlg.setFixedSize(300, 150)
        layout = QVBoxLayout(dlg)
        layout.addWidget(QLabel(f"Товар: {product.get('product_name', '')}"))
        layout.addWidget(QLabel(f"Доступно: {max_qty}"))
        spin = QSpinBox()
        spin.setMinimum(1)
        spin.setMaximum(max_qty)
        layout.addWidget(spin)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        layout.addWidget(btns)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            qty = spin.value()
            found = False
            for item in self.cart:
                if item['product']['id_product'] == product['id_product']:
                    item['quantity'] += qty
                    found = True
                    break
            if not found:
                self.cart.append({'product': product, 'quantity': qty})
            self._refresh_cart_table()
            QMessageBox.information(self, "Добавлено", f"«{product.get('product_name', '')}» x{qty} в корзине.")

    def _refresh_cart_table(self):
        self.ui.tableWidget_cart_client.setRowCount(len(self.cart))
        total = 0.0
        for i, item in enumerate(self.cart):
            p = item['product']
            qty = item['quantity']
            price = float(p.get('price', 0))
            discount = float(p.get('discount', 0))
            final = price * (1 - discount / 100)
            line_total = final * qty
            total += line_total
            self.ui.tableWidget_cart_client.setItem(i, 0, QTableWidgetItem(p.get('product_name', '')))
            self.ui.tableWidget_cart_client.setItem(i, 1, QTableWidgetItem(f"{price:.2f}"))
            self.ui.tableWidget_cart_client.setItem(i, 2, QTableWidgetItem(f"{discount:.0f}%" if discount > 0 else "—"))
            self.ui.tableWidget_cart_client.setItem(i, 3, QTableWidgetItem(str(qty)))
            self.ui.tableWidget_cart_client.setItem(i, 4, QTableWidgetItem(f"{line_total:.2f}"))
        self.ui.label_2.setText(f"Итого: {total:.2f} руб.")

    def _remove_from_cart(self):
        row = self.ui.tableWidget_cart_client.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите товар для удаления.")
            return
        name = self.cart[row]['product'].get('product_name', '')
        reply = QMessageBox.question(self, "Подтверждение", f"Удалить «{name}»?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.cart.pop(row)
            self._refresh_cart_table()

    def _clear_cart(self):
        if not self.cart:
            return
        reply = QMessageBox.question(self, "Подтверждение", "Очистить корзину?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.cart.clear()
            self._refresh_cart_table()

    def _place_order(self):
        if not self.cart:
            QMessageBox.warning(self, "Корзина пуста", "Добавьте товары.")
            return
        dlg = QDialog(self)
        dlg.setWindowTitle("Оформление заказа")
        dlg.setFixedSize(400, 180)
        layout = QVBoxLayout(dlg)
        layout.addWidget(QLabel("Адрес пункта выдачи:"))
        address_edit = QLineEdit()
        address_edit.setPlaceholderText("Введите адрес...")
        layout.addWidget(address_edit)
        total = sum(float(item['product'].get('price', 0)) * (1 - float(item['product'].get('discount', 0)) / 100) * item['quantity'] for item in self.cart)
        layout.addWidget(QLabel(f"<b>Сумма: {total:.2f} руб.</b>"))
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        layout.addWidget(btns)

        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        address = address_edit.text().strip()
        if not address:
            QMessageBox.warning(self, "Ошибка", "Укажите адрес.")
            return
        try:
            article = self.db.get_next_article()
            order_date = date.today()
            delivery_date = order_date + timedelta(days=5)
            order_id = self.db.add_order(article, 1, address, order_date.strftime('%Y-%m-%d'), delivery_date.strftime('%Y-%m-%d'), self.user.get('id_user'))
            for item in self.cart:
                self.db.add_order_item(order_id, item['product']['id_product'], item['quantity'])
            self.cart.clear()
            self._refresh_cart_table()
            self._refresh_my_orders()
            self.ui.tabWidget.setCurrentIndex(2)
            QMessageBox.information(self, "Заказ оформлен", f"Заказ {article} создан!")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка:\n{e}")

    def _refresh_my_orders(self):
        user_id = self.user.get('id_user', 0)
        if user_id == 0:
            return
        orders = self.db.get_orders_by_user(user_id)
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(5)
        layout.setContentsMargins(5, 5, 5, 5)
        if not orders:
            lbl = QLabel("У вас пока нет заказов.")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(lbl)
        else:
            for order in orders:
                layout.addWidget(OrderCard(order))
        layout.addStretch()
        self.ui.scrollArea_orders_client.setWidget(container)