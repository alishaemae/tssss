# import os
# from PyQt6.QtWidgets import QWidget, QMessageBox
# from PyQt6.QtCore import Qt
# from PyQt6.QtGui import QPixmap, QIcon
# from forms.auth import Ui_Auth
# from database.db import Database
#
#
# class LoginWindow(QWidget):
#     def __init__(self):
#         super().__init__()
#         self.ui = Ui_Auth()
#         self.ui.setupUi(self)
#         self.db = Database()
#
#         icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
#                                  '..', 'images', 'Icon.ico'
#                                  )
#         if os.path.exists(icon_path):
#             self.setWindowIcon(QIcon(icon_path))
#
#         logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
#                                  '..', 'images', 'Icon.JPG'
#                                  )
#         if os.path.exists(logo_path):
#             pixmap = QPixmap(logo_path).scaled(
#                 70, 70, Qt.AspectRatioMode.KeepAspectRatio,
#                 Qt.TransformationMode.SmoothTransformation
#             )
#             self.ui.logo_label.setPixmap(pixmap)
#
#         self.ui.pushButton_auth.clicked.connect(self.login)
#         self.ui.pushButton_auth_as_guest.clicked.connect(self.guest)
#
#     def login(self):
#         username = self.ui.lineEdit_username.text()
#         password = self.ui.lineEdit_password.text()
#
#         if not username or not password:
#             QMessageBox.warning(
#                 self, 'Ошибка ввода', 'Заполните все поля: логин и пароль'
#             )
#             return
#
#         user = self.db.get_user(username, password)
#         if user:
#             role_name = self.db.get_role_name(user['role_id'])
#             user['role_name'] = role_name
#             self.open_window(user, self)
#
#         else:
#             QMessageBox.critical(
#                 self, 'Ошибка авторизации', 'Неправильный логин или пароль'
#             )
#
#     def guest(self):
#         self.open_window({'id_user': 0, 'role_id': 4, 'role_name': 'Гость', 'full_name': 'Гость'})
#
#     def open_window(self, user):
#         role_id = user.get('role_id', 4)
#         if role_id == 1:
#             from windows.admin_window import AdminWindow
#             self.w = AdminWindow(user, self)
#         elif role_id == 2:
#             from windows.client_window import ClientWindow
#             self.w = ClientWindow(user, self)
#         elif role_id == 3:
#             from windows.manager_window import ManagerWindow
#             self.w = ManagerWindow(user, self)
#         else:
#             from windows.guest_window import GuestWindow
#             self.w = GuestWindow(user, self)
#         self.w.show()
#         self.hide()
import os
from PyQt6.QtWidgets import QWidget, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QIcon
from forms.auth import Ui_Auth
from database.db import Database



class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_Auth()
        self.ui.setupUi(self)
        self.db = Database()


        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 '..', 'images', 'Icon.ico'
                                 )
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 '..', 'images', 'Icon.JPG'
                                 )
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path).scaled(
                70, 70, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.ui.logo_label.setPixmap(pixmap)

        self.ui.pushButton_auth.clicked.connect(self.login)
        self.ui.pushButton_auth_as_guest.clicked.connect(self.guest)

    def login(self):
        username= self.ui.lineEdit_username.text()
        password= self.ui.lineEdit_password.text()

        if not username or not password:
            QMessageBox.warning(
                self, 'Ошибка ввода','Заполните все поля: логин и пароль'
            )
            return

        user = self.db.get_user(username, password)
        if user:
            role_name = self.db.get_role_name(user['role_id'])
            user['role_name'] = role_name
            self.open_window(user)
        else:
            QMessageBox.critical(
                self, 'Ошибка авторизации','Неправильный логин или пароль'
            )


    def guest(self):
        self.open_window({'id_user': 0, 'role_id': 4, 'role_name': 'Гость', 'full_name': 'Гость'})

    def open_window(self, user):
        role_id = user.get('role_id', 4)
        if role_id == 1:
            from windows.admin_window import AdminWindow
            self.w = AdminWindow(user, self)
        elif role_id == 2:
            from windows.client_window import ClientWindow
            self.w = ClientWindow(user, self)
        elif role_id == 3:
            from windows.manager_window import ManagerWindow
            self.w = ManagerWindow(user, self)
        else:
            from windows.guest_window import GuestWindow
            self.w = GuestWindow(user, self)
        self.w.show()
        self.hide()