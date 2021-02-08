from PyQt5.QtWidgets import QDialog, QApplication
from PyQt5.QtSql import QSqlTableModel, QSqlRecord
from Resource.UI_table_output_temp import Ui_Dialog
import sys
from PyQt5.QtCore import Qt


class TableOutputTemp(QDialog, Ui_Dialog):

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        # 右上角只显示关闭按钮
        self.setWindowFlags(Qt.WindowCloseButtonHint)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    tb = TableOutputTemp()
    tb.ok_btn.clicked.connect(lambda :print("OK被点击了"))
    tb.show()
    sys.exit(app.exec_())
