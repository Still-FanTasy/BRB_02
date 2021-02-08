import sys
from PyQt5.QtWidgets import QWidget, QApplication, QTableWidget, QMessageBox
from Resource.UI_data_summarize import Ui_Form
import xlwt
import os


class DataSummarize(QWidget, Ui_Form):
    """显示汇总数据到窗口，导出EXCEL文件"""

    def __init__(self):
        super(DataSummarize, self).__init__()
        self.setupUi(self)

    def get_dir(self, path):
        self.path = path

    def to_excel(self):
        """把数据写到excel"""
        # 获得tab标签个数
        tab_count = self.tabWidget.count()
        workbook = xlwt.Workbook()
        workbook_name = self.path + "/产品信息表.xls"
        style = xlwt.XFStyle()
        borders = xlwt.Borders()
        borders.left = xlwt.Borders.THIN
        borders.right = xlwt.Borders.THIN
        borders.bottom = xlwt.Borders.THIN
        borders.top = xlwt.Borders.THIN
        style.borders = borders
        try:
            for n in range(tab_count):
                # 获得表
                table = self.tabWidget.widget(n)
                # 获得tab标签文字
                tabText = self.tabWidget.tabText(n)
                worksheet = workbook.add_sheet(tabText)
                for i in range(table.columnCount()):
                    header = table.horizontalHeaderItem(i).text()
                    worksheet.write(0, i, header, style)
                    for j in range(table.rowCount()):
                        item = table.item(j, i).text()
                        worksheet.write(j + 1, i, item, style)
        except Exception as e:
            print(e)
        try:
            workbook.save(workbook_name)
        except Exception as e:
            QMessageBox.information(self, "错误", "保存数据出错，错误原因:%s"%e, QMessageBox.Ok)

    def remove_tab(self):
        """退出时删除tabwidget中的所有页面"""
        # tab_count = self.tabWidget.count()
        # for i in range(tab_count):
        #     self.tabWidget.removeTab(i)
        self.tabWidget.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = DataSummarize()
    win.show()
    sys.exit(app.exec_())
