from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout,QVBoxLayout
from PyQt6.QtCore import Qt

class OrderCard(QWidget):
    def __init__(self, order):
        super().__init__()
        self.order = order
        self.setFixedHeight(110)

        layout = QHBoxLayout(self)
        lbl_style = ('color: black; background: white; border:none')

        info = QVBoxLayout()

        for text in [
            f'<b>Артикул заказа: {order.get('article', '')}</b>',
            f'Статус заказа: {order.get('status_name', '')}',
            f'Адрес пункта выдачи: {order.get('pickup_adress', '')}',
            f'Дата заказа: {order.get('order_date', '')}',
        ]:
            lbl = QLabel(text)
            lbl.setStyleSheet(lbl_style)
            info.addWidget(lbl)

        info.addStretch()
        layout.addLayout(info, stretch=1)

        date_lbl =QLabel(f'Дата\nдоставки\n{order.get('delivery_date','')}')
        date_lbl.setFixedWidth(110)
        date_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(date_lbl)