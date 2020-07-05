from PyQt5.QtWidgets import *
from PyQt5.QtCore import QRect, QSize, Qt, pyqtSignal
import sys
from PyQt5.QtSql import QSqlDatabase, QSqlQuery
import sqlite3
import pymysql

class Register(QWidget):
    """注册页面UI设计"""
    # registerInfo_signal = pyqtSignal(list)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("注册")
        self.setFixedSize(400, 300)
        self.setupUI()
        self.btn_register.clicked.connect(self.on_register_click)


    def setupUI(self):
        account_lb = QLabel("用户名：")
        self.account_le = QLineEdit()
        # self.account_le.setMaximumWidth(100)
        group_lb = QLabel("组   别：")
        self.group_cb = QComboBox(self)
        # self.group_cb.setMaximumWidth(100)
        self.group_cb.addItem("方案设计")
        self.group_cb.addItem("产品设计")
        self.group_cb.addItem("商务销售")

        # self.account_le.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        pwd_lb = QLabel("请输入密码：")
        self.pwd_le = QLineEdit()
        self.pwd_le.setEchoMode(QLineEdit.Password)
        # self.pwd_le.setMaximumWidth(100)
        # self.pwd_le.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        pwd_confirm_lb = QLabel("确认输入密码：")
        self.pwd_le_confirm = QLineEdit()
        self.pwd_le_confirm.setEchoMode(QLineEdit.Password)
        # self.pwd_le_confirm.setMaximumWidth(100)
        # self.pwd_le_confirm.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.btn_register = QPushButton("注册")
        # self.btn_register.setMaximumWidth(100)

        formlayout = QFormLayout()
        # formlayout.setFormAlignment()
        formlayout.setFormAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        formlayout.setSpacing(20)
        formlayout.setContentsMargins(100,30,100,10)

        # formlayout.minimumSize()
        formlayout.addRow(account_lb, self.account_le)
        formlayout.addRow(group_lb, self.group_cb)
        formlayout.addRow(pwd_lb, self.pwd_le)
        formlayout.addRow(pwd_confirm_lb, self.pwd_le_confirm)
        formlayout.addRow(self.btn_register)

        self.setLayout(formlayout)

    def on_register_click(self):

        account = self.account_le.text()
        user_group = self.group_cb.currentText()
        pwd = self.pwd_le.text()
        pwd_confirm = self.pwd_le_confirm.text()

        # 用户登录
        conn = pymysql.connect(
            host='localhost',
            user='root',
            password='0026',
            port=3306,
            database='damping_project',
            charset='utf8'
        )
        cur = conn.cursor()

        sql_query = "select * from register_users where 用户名=(%s)"
        cur.execute(sql_query,(account))
        register_info = cur.fetchone()
        if register_info:
            QMessageBox.information(self, "注册失败", "用户名已存在\n请重试", QMessageBox.Ok)
        else:
            sql_insert = "insert into register_users (用户名,密码,所在组) values (%s,%s,%s)"
            # register_info = [account, pwd, pwd_confirm, user_group]
            if pwd == pwd_confirm and (len(pwd) != 0 or len(pwd_confirm) != 0):
                cur.execute(sql_insert,(account, pwd, user_group))
                conn.commit()
                # self.registerInfo_signal.emit(register_info)
                QMessageBox.information(self,"注册成功","恭喜你！\n注册成功啦！",QMessageBox.Ok)
                self.close()
            else:
                QMessageBox.information(self,"注册失败","两次输入密码不一致，请重试！",QMessageBox.Ok)

        # 关闭数据库
        cur.close()
        conn.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    rg = Register()
    rg.show()
    sys.exit(app.exec_())


