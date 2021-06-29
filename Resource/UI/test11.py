import sys

from PyQt5.QtWidgets import QApplication, QWidget

from test import Ui_Form

class test(QWidget, Ui_Form):
    def __init__(self):
        super(test, self).__init__()
        self.setupUi(self)

    def read(self):
        a = self.tableWidget.item(1, 1).text()
        print(a)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    form = test()
    form.show()
    sys.exit(app.exec_())