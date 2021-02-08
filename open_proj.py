import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import pyqtSignal
from Resource.UI_open_proj import Ui_Form
import pymysql

"""
打开菜单弹出对话框
"""


class OpenProject(QWidget, Ui_Form):
    """打开项目"""
    open_signal = pyqtSignal(str,str,str)

    def __init__(self):
        super().__init__()
        self.setupUi(self)

    def open_dialog(self):
        """打开菜单弹出打开对话框"""
        self.path = QFileDialog.getExistingDirectory(self, "打开项目", "C:\\Users\Administrator\Documents")
        self.dir = self.path + "/data.db"
        if self.path != "":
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
            sql = "select 项目名称 from project_list where 文件路径=%s"
            cur.execute(sql, self.path)
            proj_name = cur.fetchone()
            self.proj_name = proj_name[0]
            if not proj_name:
                print('项目文件不存在')
            else:
                self.proj_name_le.setText(self.proj_name)
                self.proj_dir_le.setText(self.path)

    def open_project(self):
        """点击打开对话框确定按钮"""
        type = self.proj_type_cb.currentText()
        self.open_signal.emit(self.proj_name, type, self.path)
        self.input_clear()

    def input_clear(self):
        self.proj_name_le.clear()
        self.proj_dir_le.clear()
        self.proj_type_cb.setCurrentIndex(0)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    op = OpenProject()
    op.open_signal.connect(lambda a, b, c :print(a, b, c))
    op.show()
    sys.exit(app.exec_())
