import re
import sqlite3
import sys

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QTableWidgetItem, QTableWidget
from Resource.UI_data_select import Ui_Form
from data_summary import DataSummarize


class DataSelect(QWidget, Ui_Form):
    signal = pyqtSignal(str, str, list)

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.data_sum = DataSummarize()
        self.signal.connect(self.data_sum.get_dir)

    def get_dir(self, name, type, path):
        """获取项目目录"""
        self.pro_type = type
        self.path = path
        self.dir = path + "/data.db"

    def data_select(self):
        """获取项目数据，显示到选择界面，用于数据汇总"""
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        # cur.execute("select name from sqlite_master where type = 'table'")
        # table_list = cur.fetchall()
        cur.execute("drop table if exists input_summary")
        cur.execute("drop table if exists con_output_summary")
        cur.execute("drop table if exists steel_output_summary")
        cur.execute("drop table if exists brb_con_summary")
        cur.execute("drop table if exists brb_stl_summary")
        cur.execute("drop table if exists gusset_con_summary")
        cur.execute("drop table if exists gusset_stl_summary")
        cur.execute("drop table if exists embed_stl_sum")
        cur.execute("drop table if exists embed_rba_sum")
        if self.pro_type == "BRB设计（仅产品）":
            cur.execute("select BRB编号 from input_brb")
            brb_list = cur.fetchall()
            brb_count = len(brb_list)
            self.tableWidget.setRowCount(brb_count)
            self.tableWidget.setColumnCount(2)
            self.tableWidget.setHorizontalHeaderLabels(["编号", "数量"])
            i = 0
            for item in brb_list:
                brb_num = item[0]
                brb_item = QTableWidgetItem(brb_num)
                count_item = QTableWidgetItem("1")
                self.tableWidget.setItem(i, 0, brb_item)
                self.tableWidget.setItem(i, 1, count_item)
                i += 1
        else:
            cur.execute("select 所在轴线, 结构类型 from structure_summary")
            frame_list = cur.fetchall()
            axis_count = len(frame_list)
            self.tableWidget.setRowCount(axis_count)
            self.tableWidget.setColumnCount(3)
            self.tableWidget.setHorizontalHeaderLabels(["框架", "减震构件", "数量"])
            i = 0
            for item in frame_list:
                axis = item[0]
                axis_item = QTableWidgetItem(axis)
                type_item = QTableWidgetItem("BRB")
                # count_item = QTableWidgetItem("1")
                self.tableWidget.setItem(i, 0, axis_item)
                self.tableWidget.setItem(i, 1, type_item)
                # self.tableWidget.setItem(i, 2, count_item)
                i += 1
            cur.close()
            conn.close()
            return axis_count

    def data_to_summarize(self):
        """汇总数据"""

        # 框架数量
        axis_count = self.data_select()
        count_list = []
        for i in range(axis_count):
            frame_count = self.tableWidget.item(i, 2).text()
            count_list.append(frame_count)
        print(count_list)

        self.signal.emit(self.path, self.pro_type, count_list)
        self.data_sum.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = DataSelect()
    win.show()
    sys.exit(app.exec_())

