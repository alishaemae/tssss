import os
from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout, QVBoxLayout, QPushButton
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QPixmap


class ProductCard(QWidget):
    add_to_cart_signal = pyqtSignal(dict)

    def __init__(self, product, show_cart_button=False):
        super().__init__()
        self.product = product
        self.setFixedHeight(140)

        price = float(product.get('price', 0))
        discount = float(product.get('discount', 0))
        quantity = int(product.get('quantity_in_stock', 0))

        layout = QHBoxLayout(self)

        photo = QLabel()
        photo.setFixedSize(110, 110)
        photo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        path = self._image_path(product.get('image_path', ''))
        if path:
            photo.setPixmap(QPixmap(path).scaled(
                70, 70, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        else:
            photo.setText('Фото')
        layout.addWidget(photo)

        info = QVBoxLayout()
        info.setSpacing(1)

        cat = product.get('category_name', '')
        name = product.get('product_name', '')
        lbl_style = ('color: black; background: white; border: none')

        title = QLabel(f'<b>{cat} | {name}</b>')
        title.setStyleSheet(lbl_style)
        info.addWidget(title)

        for text in [
            f'Описание товара: {product.get('description', '')}',
            f'Поставщик: {product.get('supplier_name', '')}',
            f'Производитель: {product.get('manufacturer_name', '')}',
        ]:
            lbl = QLabel(text)
            lbl.setStyleSheet(lbl_style)
            info.addWidget(lbl)

        if discount > 0:
            final = price * (1 - discount / 100)
            price_html = (f'Цена: <span style="color:red;text-decoration:line-through;">'
                          f'{price:.2f} руб. </span> <b> {final:.2f} руб. </b>')
        else:
            price_html = f'Цена: {price:.2f} руб.'

        price_lbl = QLabel(price_html)
        price_lbl.setStyleSheet(lbl_style)
        price_lbl.setTextFormat(Qt.TextFormat.RichText)
        info.addWidget(price_lbl)

        for text in [
            f'Единица измерения:{product.get('unit_name', '')}',
            f'Количество на складе:{quantity}',
        ]:
            lbl = QLabel(text)
            lbl.setStyleSheet(lbl_style)
            info.addWidget(lbl)

        info.addStretch()
        layout.addLayout(info, stretch=1)

        right = QVBoxLayout()
        right.setAlignment(Qt.AlignmentFlag.AlignCenter)

        badge = QLabel()
        badge.setFixedSize(100, 50)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if quantity == 0:
            badge.setText('Нет\nна складе')
            badge.setStyleSheet('background: black; color: white; border: 1px; padding: 5px')
        elif discount > 15:
            badge.setText(f'Скидка:\n{discount:.0f}%')
            badge.setStyleSheet('background: red; color: black; border: 1px; padding: 5px')
        elif discount > 0:
            badge.setText(f'Скидка:\n{discount:.0f}%')
            badge.setStyleSheet('background: orange; color: black; border: 1px; padding: 5px')
        else:
            badge.setText('Без\nскидки')
            badge.setStyleSheet('background: white; color: black; border: 1px; padding: 5px')
        right.addWidget(badge)

        if show_cart_button and quantity > 0:
            btn = QPushButton('В корзину')
            btn.clicked.connect(lambda: self.add_to_cart_signal.emit(self.product))
            right.addWidget(btn)

        layout.addLayout(right)

    def _image_path(self, filename):
        if not filename:
            return ''
        base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'images')
        path = os.path.join(base, filename)
        if os.path.exists(path):
            return path
        stub = os.path.join(base, 'picture.png')
        return stub if os.path.exists(stub) else ''