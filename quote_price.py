from PyQt5.QtWidgets import QWidget, QApplication
from Resource.UI_quote_price import Ui_Form
import sys


class QuotePrice(QWidget, Ui_Form):
    """工程报价"""
    def __init__(self):
        super(QuotePrice, self).__init__()
        self.setupUi(self)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = QuotePrice()
    win.show()
    sys.exit(app.exec_())

