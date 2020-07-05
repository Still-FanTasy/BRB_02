import sys

import pymysql
from PyQt5.QtWidgets import QWidget, QApplication, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QFormLayout, \
    QPushButton, QComboBox, QMessageBox
from PyQt5.QtCore import *
from PyQt5 import QtGui
from register import Register, QDesktopWidget


class LoginUi(QWidget):
    loginPb_signal = pyqtSignal(str, str, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("系统登录")
        self.setFixedSize(400, 300)
        self.setupUI()
        # 绑定登录界面中登录按钮点击信号与主业务中登录槽函数
        self.login_pb.clicked.connect(self.login)
        # 实例化注册界面
        self.reg = Register()
        # 绑定登录界面中注册按钮点击信号与主业务中注册的槽
        self.register_qb.clicked.connect(self.register)
        # 设置注册对话框模态
        self.reg.setWindowModality(Qt.ApplicationModal)


    def setupUI(self):
        v_box = QVBoxLayout()
        h_box = QHBoxLayout()
        title_lb = QLabel("减震设计系统")
        image_lb = QLabel()
        image_lb.setStyleSheet("background-color:rgb(50, 50, 50)")
        img = QtGui.QImage("./srim.png")
        img_scaled=img.scaled(232,60,Qt.IgnoreAspectRatio,Qt.SmoothTransformation)

        image_lb.setPixmap(QtGui.QPixmap.fromImage(img_scaled))
        font = QtGui.QFont()
        font.setFamily("Microsoft JhengHei")
        font.setPointSize(30)
        font.setBold(False)
        font.setWeight(50)
        title_lb.setFont(font)

        self.register_qb = QPushButton("注 册")
        self.register_qb.setFlat(True)
        formLayout = QFormLayout()
        account_lb = QLabel("用户名：")
        self.account_le = QLineEdit()
        password_lb = QLabel("密  码：")
        self.password_le = QLineEdit()
        self.password_le.setEchoMode(QLineEdit.Password)
        group_lb = QLabel("所在组：")
        self.group_cb = QComboBox()
        self.group_cb.addItem("方案设计")
        self.group_cb.addItem("产品设计")
        self.group_cb.addItem("商务销售")
        self.login_pb = QPushButton("登录")
        # self.login_pb.setEnabled(False)
        # self.login_pb.setStyleSheet("background-color:gray;")
        formLayout.addRow(account_lb, self.account_le)
        formLayout.addRow(password_lb, self.password_le)
        formLayout.addRow(group_lb, self.group_cb)
        formLayout.addRow(self.login_pb)
        formLayout.setHorizontalSpacing(20)
        formLayout.setVerticalSpacing(15)

        h_box.addWidget(self.register_qb, 2, Qt.AlignBottom)
        h_box.addItem(formLayout)
        h_box.addStretch(2)
        h_box.setAlignment(Qt.AlignCenter | Qt.AlignBottom)

        v_box.addWidget(image_lb, 2, Qt.AlignCenter)
        v_box.addWidget(title_lb, 3, Qt.AlignCenter)
        v_box.addLayout(h_box, 2)
        self.setLayout(v_box)

    def register(self):
        # 显示注册界面
        desktop = QDesktopWidget()
        self.reg.move(desktop.screenGeometry().width()/2-self.width()/2-9,
                      desktop.screenGeometry().height()/2+self.height()/2)
        self.reg.show()

        # 设置注册窗口动画
        animation = QPropertyAnimation(self.reg)
        animation.setTargetObject(self.reg)
        animation.setPropertyName(b"pos")
        animation.setStartValue(self.reg.pos())
        animation.setEndValue(QPoint(desktop.screenGeometry().width()/2-self.width()/2-9,
                      desktop.screenGeometry().height()/2-self.height()/2-50))
        animation.setDuration(500)
        animation.start(QAbstractAnimation.DeleteWhenStopped)

    def login(self):
        """登录槽函数"""
        self.account = self.account_le.text()
        self.password = self.password_le.text()
        self.group = self.group_cb.currentText()


        # 连接减震工程数据库
        conn = pymysql.connect(
            host='localhost',
            user='root',
            password='0026',
            port=3306,
            database='damping_project',
            charset='utf8'
        )
        cur = conn.cursor()

        sql = "select * from register_users where 用户名=(%s)"
        try:
            cur.execute(sql, (self.account))
            # 取出登录用户信息
            user_info = cur.fetchone()
            # 验证用户是否存在
            if not user_info:
                QMessageBox.information(self, "登录失败", "用户名不存在，\n请注册后重试！", QMessageBox.Ok)
            else:
                # 验证用户密码和组信息是否匹配
                if self.password == user_info[2] and self.group == user_info[3]:
                    self.loginPb_signal.emit(self.account, self.password, self.group)
                    self.close()
                    print("登录成功")
                else:
                    QMessageBox.information(self, "登录失败", "密码错误或身份信息不匹配，\n请核对后重试！", QMessageBox.Ok)
        except Exception as e:
            QMessageBox.information("登录失败",e,QMessageBox.Ok)
        finally:
            cur.close()
            conn.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = LoginUi()
    win.loginPb_signal.connect(lambda a, p, g: print(a, p, g))
    win.show()
    sys.exit(app.exec_())