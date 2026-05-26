import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QMessageBox,
                             QInputDialog, QDialog, QFileDialog)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, QDate
from forms.admin import Ui_Admin
from dialogs.product_dialog import Ui_Product_Dialog
from dialogs.order_dialog import Ui_Order_Dialog
from windows.base_window import BaseWindow
from widgets.order_card import OrderCard


class AdminWindow(BaseWindow):
    def __init__(self, user, login_win=None):
        super().__init__(user, login_win)
        self.ui = Ui_Admin()
        self.ui.setupUi(self)
        self.current_sort = ''

        logo = os.path.join(os.path.dirname(__file__),
                            '..', 'images', 'Icon.JPG')
        if os.path.exists(logo):
            self.ui.logo_label.setPixmap(QPixmap(logo).scaled(
                40, 40, Qt.AspectRatioMode.KeepAspectRatio
            ))

        self.ui.label_full_name.setText(user.get('full_name', ''))
        self.ui.pushButton_go_back.clicked.connect(self.go_back)
        self.ui.lineEdit_search_products.textChanged.connect(self._refresh_products)

        self.ui.pushButton_filter_top.clicked.connect(lambda: self._sort('asc'))
        self.ui.pushButton_filter_down.clicked.connect(lambda: self._sort('desc'))
        self.ui.pushButton_add_product.clicked.connect(lambda: self._product_dlg(None))
        self.ui.pushButton_del_product.clicked.connect(self._del_product)
        self.ui.pushButton_add_order.clicked.connect(lambda: self._order_dlg(None))
        self.ui.pushButton_del_order.clicked.connect(self._del_order)

        self.ui.comboBox_products.currentTextChanged.connect(self._refresh_products)
        self.ui.comboBox_products.addItem("Все поставщики")

        for s in self.db.get_all_suppliers():
            self.ui.comboBox_products.addItem(s['supplier_name'])

        self._refresh_products()
        self._refresh_orders()

    def _sort(self, s):
        self.current_sort = s
        self._refresh_products()

    def _refresh_products(self):
        sup = self.ui.comboBox_products.currentText()
        self.load_products(self.ui.product_scroll,
                           search_text=self.ui.lineEdit_search_products.text().strip(),
                           supplier_filter='' if sup == "Все поставщики" else sup,
                           sort_order=self.current_sort,
                           on_card_click=self._product_dlg)

    def _product_dlg(self, product):
        dlg = QDialog(self)
        ui = Ui_Product_Dialog()
        ui.setupUi(dlg)
        ui.doubleSpinBox_price.setMaximum(999999)
        ui.spinBox_quantity.setMaximum(999999)
        ui.doubleSpinBox_discount.setMaximum(100)
        new_img = [None]

        for c in self.db.get_all_categories():
            ui.comboBox_category.addItem(c['category_name'], c['id_category'])
        for m in self.db.get_all_manufacturers():
            ui.comboBox_manufacturer.addItem(m['manufacturer_name'], m['id_manufacturer'])
        for s in self.db.get_all_suppliers():
            ui.comboBox_supplier.addItem(s['supplier_name'], s['id_supplier'])
        for u in self.db.get_all_units():
            ui.comboBox_unit.addItem(u['unit_name'], u['id_unit'])

        if product:
            ui.lineEdit_name.setText(product.get('product_name', ''))
            ui.textEdit_description.setPlainText(product.get('description', ''))
            ui.doubleSpinBox_price.setValue(float(product.get('price', 0)))
            ui.spinBox_quantity.setValue(int(product.get('quantity_in_stock', 0)))
            ui.doubleSpinBox_discount.setValue(float(product.get('discount', 0)))

        def photo():
            p, _ = QFileDialog.getOpenFileName(dlg, "", "", "Images (*.png *.jpg *.jpeg)")
            if p:
                new_img[0] = p
                ui.label_image.setPixmap(QPixmap(p).scaled(200, 140, Qt.AspectRatioMode.KeepAspectRatio))

        def save():
            if not ui.lineEdit_name.text().strip():
                return QMessageBox.warning(dlg, "!", "Введите название.")
            img = product.get('image_path', '') if product else ''
            if new_img[0]:
                img = os.path.basename(new_img[0])
                dest = os.path.join(os.path.dirname(__file__), '..', 'images', img)
                with open(new_img[0], 'rb') as f:
                    data = f.read()
                with open(dest, 'wb') as f:
                    f.write(data)
            a = (ui.lineEdit_name.text().strip(),
                 ui.textEdit_description.toPlainText(),
                 ui.doubleSpinBox_price.value(),
                 ui.spinBox_quantity.value(),
                 ui.doubleSpinBox_discount.value(),
                 img,
                 ui.comboBox_category.currentData(),
                 ui.comboBox_manufacturer.currentData(),
                 ui.comboBox_supplier.currentData(),
                 ui.comboBox_unit.currentData())
            self.db.update_products(product['id_product'], *a) if product else self.db.add_product(*a)
            dlg.accept()

        ui.pushButton_photo.clicked.connect(photo)
        ui.pushButton_save.clicked.connect(save)
        ui.pushButton_cancel.clicked.connect(dlg.reject)
        if dlg.exec():
            self._refresh_products()

    def _del_product(self):
        if not self.all_products:
            return
        names = [f"{p['id_product']} — {p['product_name']}" for p in self.all_products]
        sel, ok = QInputDialog.getItem(self, "Удаление", "Товар:", names, 0, False)
        if not ok:
            return
        pid = int(sel.split(" — ")[0])
        if self.db.products_in_orders(pid):
            return QMessageBox.warning(self, "!", "Товар в заказах.")

        if QMessageBox.question(self, "?", sel) == QMessageBox.StandardButton.Yes:
            self.db.delete_products(pid)
            self._refresh_products()

    def _order_dlg(self, order):
        dlg = QDialog(self)
        ui = Ui_Order_Dialog()
        ui.setupUi(dlg)
        for s in self.db.get_all_order_statuses():
            ui.comboBox_status.addItem(s['status_name'], s['id_status'])
        ui.dateEdit_date_of_order.setDate(QDate.currentDate())
        ui.dateEdit_delivery_date.setDate(QDate.currentDate().addDays(5))

        if order:
            ui.lineEdit_artickle.setText(order.get('article', ''))
            ui.lineEdit_adress.setText(order.get('pickup_adress', ''))
            od, dd = order.get('order_date'), order.get('delivery_date')
            if od: ui.dateEdit_date_of_order.setDate(QDate(od.year, od.month, od.day))
            if dd: ui.dateEdit_delivery_date.setDate(QDate(dd.year, dd.month, dd.day))
        else:
            ui.lineEdit_artickle.setText(self.db.get_next_article())

        def save():
            a, ad = ui.lineEdit_artickle.text().strip(), ui.lineEdit_adress.text().strip()
            if not a or not ad:
                return QMessageBox.warning(dlg, "!", "Заполните поля.")
            d1 = ui.dateEdit_date_of_order.date().toString("yyyy-MM-dd")
            d2 = ui.dateEdit_delivery_date.date().toString("yyyy-MM-dd")
            if order:
                self.db.update_order(order['id_order'], a, ui.comboBox_status.currentData(), ad, d1, d2)
            else:
                self.db.add_order(a, ui.comboBox_status.currentData(), ad, d1, d2)
            dlg.accept()

        ui.pushButton_save.clicked.connect(save)
        ui.pushButton_cancel.clicked.connect(dlg.reject)
        if dlg.exec():
            self._refresh_orders()

    def _refresh_orders(self):
        container = QWidget()
        layout = QVBoxLayout(container)
        for o in self.db.get_all_orders():
            card = OrderCard(o)
            card.mousePressEvent = lambda e, x=o: self._order_dlg(x)
            layout.addWidget(card)
        layout.addStretch()
        self.ui.order_scroll.setWidget(container)

    def _del_order(self):
        orders = self.db.get_all_orders()
        if not orders:
            return
        names = [f"{o['id_order']} — {o['article']}" for o in orders]
        sel, ok = QInputDialog.getItem(self, "Удаление", "Заказ:", names, 0, False)
        if ok and QMessageBox.question(self, "?", sel) == QMessageBox.StandardButton.Yes:
            self.db.delete_order(int(sel.split(" — ")[0]))
            self._refresh_orders()