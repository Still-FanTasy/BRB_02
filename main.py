from login import LoginUi
from main_window import *
import sys


class Main(QWidget):
    def __init__(self):
        super().__init__()
        # 注册界面实例化
        self.logUI = LoginUi()
        # 显示登录界面
        self.logUI.show()
        # 实例化主界面类
        self.main_window = MainWindow()
        # 绑定登录界面中登录按钮点击信号与主业务中登录的槽
        self.logUI.loginPb_signal.connect(self.main_window_show)
        self.logUI.loginPb_signal.connect(self.main_window.get_loginInfo)

    def main_window_show(self):
        if self.logUI.loginPb_signal:
            self.main_window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    # 实例化主业务类
    main = Main()
    sys.exit(app.exec_())
