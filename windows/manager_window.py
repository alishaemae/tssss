import os
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt
from forms.manager import Ui_Manager
from windows.base_window import BaseWindow
from widgets.order_card import OrderCard


class ManagerWindow(BaseWindow):
    def __init__(self, user, login_win=None):
        super().__init__(user, login_win)
        self.ui = Ui_Manager()
        self.ui.setupUi(self)
        self.current_sort = ''

        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'Icon.JPG')
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path).scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.ui.logo_label.setPixmap(pixmap)

        self.ui.label_full_name.setText(self.user.get('full_name', ''))

        self.ui.pushButton_go_back.clicked.connect(self.go_back)
        self.ui.lineEdit_search_products.textChanged.connect(self._refresh_products)
        self.ui.comboBox_products.currentTextChanged.connect(self._refresh_products)
        self.ui.pushButton_filter_top.clicked.connect(lambda: self._set_sort('asc'))
        self.ui.pushButton_filter_down.clicked.connect(lambda: self._set_sort('desc'))

        self._load_supplier_filter()
        self._refresh_products()
        self._refresh_orders()

    def _load_supplier_filter(self):
        self.ui.comboBox_products.blockSignals(True)
        self.ui.comboBox_products.clear()
        self.ui.comboBox_products.addItem("Все поставщики")
        for s in self.db.get_all_suppliers():
            self.ui.comboBox_products.addItem(s['supplier_name'])
        self.ui.comboBox_products.blockSignals(False)

    def _set_sort(self, order):
        self.current_sort = order
        self._refresh_products()

    def _refresh_products(self):
        search = self.ui.lineEdit_search_products.text().strip()
        supplier = self.ui.comboBox_products.currentText()
        if supplier == "Все поставщики":
            supplier = ''
        self.load_products(self.ui.product_scroll, search_text=search, supplier_filter=supplier, sort_order=self.current_sort)

    def _refresh_orders(self):
        orders = self.db.get_all_orders()
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(5)
        layout.setContentsMargins(5, 5, 5, 5)
        if not orders:
            lbl = QLabel("Нет заказов.")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(lbl)
        else:
            for order in orders:
                layout.addWidget(OrderCard(order))
        layout.addStretch()
        self.ui.order_scroll.setWidget(container)