import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *


class ThicknessSel(QWidget):
    t_sel_signal = pyqtSignal(list, list)
    # tst_design_signal = pyqtSignal(list)

    def __init__(self,parent=None):
        super(ThicknessSel, self).__init__(parent)
        self.setWindowTitle("设计板厚选择")
        self.setFixedSize(250,400)
        self.setupUI()
        # 绑定芯板板厚选择按钮点击信号到槽
        self.tc_btn_sel.clicked.connect(self.tc_selection)
        # 绑定套筒板厚选择按钮点击信号到槽
        self.tst_btn_sel.clicked.connect(self.tst_selection)
        # 绑定芯板板厚取消选择按钮点击信号到槽
        self.tc_btn_unsel.clicked.connect(self.tc_unselection)
        # 绑定套筒板厚取消选择按钮点击信号到槽
        self.tst_btn_unsel.clicked.connect(self.tst_unselection)
        # 绑定确定钮点击信号到槽
        self.btn_ok.clicked.connect(self.on_ok_clicked)

    def setupUI(self):
        # 创建芯板组布局
        qgbox_tc = QGroupBox("芯板设计板厚")
        self.tc_list = [6,8,10,12,14,15,16,18,20,22,25,28,30,32,35,40,45,50,55,60,65,70,75,80]
        self.tst_list = [4,6,8,10,12,14,16,18,20,22,25]
        # 创建套筒组布局
        qgbox_tst = QGroupBox("套筒设计板厚")
        # 创建竖向布局
        vbox_layout = QVBoxLayout()
        # 创建底部确定按钮
        self.btn_ok = QPushButton("确定")
        # 创建水平布局
        hbox_layout = QHBoxLayout()
        # 设置底部水平布局确定按钮四周边距
        hbox_layout.setContentsMargins(2, 10, 2, 2)
        # 添加确定按钮到底部水平布局
        hbox_layout.addWidget(self.btn_ok, 0, Qt.AlignRight)
        # 添加芯板组布局到整体竖向布局
        vbox_layout.addWidget(qgbox_tc, 0, Qt.AlignTop)
        # 添加套筒组到整体竖向布局
        vbox_layout.addWidget(qgbox_tst, 0, Qt.AlignTop)
        # 添加底部水平布局到整体竖向布局
        vbox_layout.addLayout(hbox_layout)
        # 创建芯板水平布局
        hbox_layout_tc = QHBoxLayout()
        # 创建套筒水平布局
        hbox_layout_tst = QHBoxLayout()

        # 创建芯板选择、未选择列表控件
        self.tc_sel_widget = QListWidget()
        self.tc_unsel_widget = QListWidget()
        # 创建选择芯板为未选择控件
        self.tst_sel_widget = QListWidget()
        self.tst_unsel_widget = QListWidget()

        # 创建芯板选择、取消按钮中间竖向布局
        tc_qvbox = QVBoxLayout()
        # 创建套筒选择、取消按钮中间竖向布局
        tst_qvbox = QVBoxLayout()
        # 创建芯板选择按钮
        self.tc_btn_sel = QPushButton(">>")
        # 创建套筒选择按钮
        self.tst_btn_sel = QPushButton(">>")
        # 创建芯板取消选择按钮
        self.tc_btn_unsel = QPushButton("<<")
        # 创建套筒取消选择按钮
        self.tst_btn_unsel = QPushButton("<<")
        # 将芯板选择、取消按钮加入中间竖向布局
        tc_qvbox.addWidget(self.tc_btn_sel,0, Qt.AlignCenter)
        tc_qvbox.addWidget(self.tc_btn_unsel,0, Qt.AlignCenter)
        # 将套筒选择、取消按钮加入中间竖向布局
        tst_qvbox.addWidget(self.tst_btn_sel, 0, Qt.AlignCenter)
        tst_qvbox.addWidget(self.tst_btn_unsel,0, Qt.AlignCenter)
        # 将板厚列表加入未选择列表控件
        self.tc_unsel_widget.addItems(str(i) for i in self.tc_list)
        self.tst_unsel_widget.addItems(str(i) for i in self.tst_list)

        # 设置选择模式，按住ctrl或shift可以多选
        self.tc_unsel_widget.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.tst_unsel_widget.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.tc_sel_widget.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.tst_sel_widget.setSelectionMode(QAbstractItemView.ExtendedSelection)
        # 将相应控件加入芯板水平布局
        hbox_layout_tc.addWidget(self.tc_unsel_widget, 0, Qt.AlignCenter)
        hbox_layout_tc.addLayout(tc_qvbox)
        hbox_layout_tc.addWidget(self.tc_sel_widget, 0, Qt.AlignCenter)
        # 将相应控件加入套筒水平布局
        hbox_layout_tst.addWidget(self.tst_unsel_widget, 0, Qt.AlignCenter)
        hbox_layout_tst.addLayout(tst_qvbox)
        hbox_layout_tst.addWidget(self.tst_sel_widget, 0, Qt.AlignCenter)
        # 将芯板水平布局加入芯板组布局
        qgbox_tc.setLayout(hbox_layout_tc)
        # 将套筒水平布局加入芯板组布局
        qgbox_tst.setLayout(hbox_layout_tst)
        # 将整体竖向布局添加到窗口
        self.setLayout(vbox_layout)

    def tc_selection(self):
        """芯板板厚选择槽函数"""
        item_sel = self.tc_unsel_widget.selectedItems()
        self.tc_sel_widget.addItems(i.text() for i in item_sel)
        for i in item_sel:
            row = self.tc_unsel_widget.row(i)
            self.tc_unsel_widget.takeItem(row)
            # 设置排序模式
        # self.tc_sel_widget.sortItems(Qt.AscendingOrder)

    def tc_unselection(self):
        """芯板板厚未选择槽函数"""
        item_sel = self.tc_sel_widget.selectedItems()
        self.tc_unsel_widget.addItems(i.text() for i in item_sel)
        for i in item_sel:
            row = self.tc_sel_widget.row(i)
            self.tc_sel_widget.takeItem(row)
        # self.tc_unsel_widget.sortItems(Qt.AscendingOrder)

    def tst_selection(self):
        """套筒板厚选择槽函数"""
        item_sel = self.tst_unsel_widget.selectedItems()
        self.tst_sel_widget.addItems(i.text() for i in item_sel)
        for i in item_sel:
            row = self.tst_unsel_widget.row(i)
            self.tst_unsel_widget.takeItem(row)
            # 设置排序模式
        # self.tst_sel_widget.sortItems(Qt.AscendingOrder)

    def tst_unselection(self):
        """套筒板厚未选择槽函数"""
        item_sel = self.tst_sel_widget.selectedItems()
        self.tst_unsel_widget.addItems(i.text() for i in item_sel)
        for i in item_sel:
            row = self.tst_sel_widget.row(i)
            self.tst_sel_widget.takeItem(row)
        # self.tst_unsel_widget.sortItems(Qt.AscendingOrder)

    def on_ok_clicked(self):
        """底部确定按钮槽函数"""
        self.close()
        tc_design_list = []
        tst_design_list = []
        tc_num = self.tc_sel_widget.count()
        tst_num = self.tst_sel_widget.count()
        for i in range(tc_num):
            tc_design_list.append(self.tc_sel_widget.item(i).text())
        for i in range(tst_num):
            tst_design_list.append(self.tst_sel_widget.item(i).text())
        self.t_sel_signal.emit(tc_design_list, tst_design_list)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = ThicknessSel()
    win.t_sel_signal.connect(lambda tc, tst: print(tc, tst))
    win.show()
    sys.exit(app.exec_())

