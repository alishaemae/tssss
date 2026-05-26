import os
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from forms.guest import Ui_Guest
from windows.base_window import BaseWindow


class GuestWindow(BaseWindow):
    def __init__(self, user, login_win=None):
        super().__init__(user, login_win)
        self.ui = Ui_Guest()
        self.ui.setupUi(self)

        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'Icon.JPG')
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path).scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.ui.logo_label.setPixmap(pixmap)

        self.ui.label_full_name_2.setText(self.user.get('full_name', 'Гость'))
        self.ui.pushButton_go_back_2.clicked.connect(self.go_back)
        self._refresh_products()

    def _refresh_products(self):
        self.load_products(self.ui.product_scroll_guest)