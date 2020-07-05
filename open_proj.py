import sys
from PyQt5.QtWidgets import *
from Resource.UI_open_proj import Ui_Form

"""
打开菜单弹出对话框
"""


class OpenProject(QWidget, Ui_Form):
    """初始化方法"""
    def __init__(self):
        super().__init__()
        self.setupUi(self)

    def open_dialog(self):
        print("打开文件对话框")

    def open_project(self):
        print("打开项目")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    np = OpenProject()
    np.show()
    sys.exit(app.exec_())
