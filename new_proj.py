import sys
import os, os.path
from PyQt5.QtCore import QRect, QSize, Qt, pyqtSignal
from PyQt5.QtWidgets import *
from Resource.UI_new_proj import Ui_Form
import sqlite3
import pymysql


"""
新建菜单弹出对话框
"""


class NewProject(QWidget, Ui_Form):
    """新建项目类，继承相应ui文件的Ui_Form类"""
    # 创建信号，发射新建项目名称和项目所在路径
    signal = pyqtSignal(str,str,str)

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.ok_btn.clicked.connect(self.new_and_save)

    def open_dialog(self):
        self.path = QFileDialog.getExistingDirectory(self, "选择项目目录")
        # self.root = path.split('/')[-1]
        # print(self.root)
        # print(path)
        self.save_to_le.setText(self.path)

    def new_and_save(self):
        self.signal.emit(self.proj_name_le.text(), self.proj_type_cb.currentText(), self.path)
        self.close()
        self.proj_name_le.clear()
        self.save_to_le.clear()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    np = NewProject()
    np.signal.connect(lambda name:(print(name)))
    np.show()

    sys.exit(app.exec_())
