from PyQt5.QtSql import QSqlTableModel, QSqlDatabase
from PyQt5.QtWidgets import QAbstractItemView, QHeaderView
from PyQt5.QtCore import Qt
import sqlite3


class ShowResult:
    
    def showOutputTempBRBOnly(self, view, dir):
        db = QSqlDatabase.addDatabase("QSQLITE")
        db.setDatabaseName(dir)
        self.model_output_temp = QSqlTableModel()
        self.model_output_temp.setTable('output_temp')
        view.setModel(self.model_output_temp)
        self.model_output_temp.select()
        # 设置选择模式，整行选择
        view.setSelectionBehavior(QAbstractItemView.SelectRows)

        # # 列宽自适应充满表格
        # view.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        view.setColumnHidden(0, True)
        self.model_output_temp.setHeaderData(1, Qt.Horizontal, 'BRB编号')
        self.model_output_temp.setHeaderData(2, Qt.Horizontal, '芯板厚度\n（mm）')
        self.model_output_temp.setHeaderData(3, Qt.Horizontal, '套筒壁厚\n（mm）')
        self.model_output_temp.setHeaderData(4, Qt.Horizontal, '封头板厚度\n（mm）')
        self.model_output_temp.setHeaderData(5, Qt.Horizontal, '接头宽度\n（mm）')
        self.model_output_temp.setHeaderData(6, Qt.Horizontal, '接头高度\n（mm）')
        self.model_output_temp.setHeaderData(7, Qt.Horizontal, '芯板宽度\n（mm）')
        self.model_output_temp.setHeaderData(8, Qt.Horizontal, '芯板高度\n（mm）')
        self.model_output_temp.setHeaderData(9, Qt.Horizontal, '外观宽度\n（mm）')
        self.model_output_temp.setHeaderData(10, Qt.Horizontal, '外观高度\n（mm）')
        self.model_output_temp.setHeaderData(11, Qt.Horizontal, 'ls（mm）')
        self.model_output_temp.setHeaderData(12, Qt.Horizontal, 'ln（mm）')
        self.model_output_temp.setHeaderData(13, Qt.Horizontal, 'lt（mm）')
        self.model_output_temp.setHeaderData(14, Qt.Horizontal, 'lx（mm）')
        self.model_output_temp.setHeaderData(15, Qt.Horizontal, 'lc（mm）')
        self.model_output_temp.setHeaderData(16, Qt.Horizontal, 'lst（mm）')
        self.model_output_temp.setHeaderData(17, Qt.Horizontal, '接头用钢量\n（ton）')
        self.model_output_temp.setHeaderData(18, Qt.Horizontal, '芯板用钢量\n（ton）')
        self.model_output_temp.setHeaderData(19, Qt.Horizontal, '套筒用钢量\n（ton）')
        self.model_output_temp.setHeaderData(20, Qt.Horizontal, '钢材总重量\n（ton）')
        self.model_output_temp.setHeaderData(21, Qt.Horizontal, '混凝土重量\n（ton）')
        self.model_output_temp.setHeaderData(22, Qt.Horizontal, 'BRB总重量\n（ton）')
        self.model_output_temp.setHeaderData(23, Qt.Horizontal, 'BRB造价\n（元）')

    def showOutputTempBRBConStory(self, view, dir):
        db = QSqlDatabase.addDatabase("QSQLITE")
        db.setDatabaseName(dir)
        self.model_output_temp = QSqlTableModel()
        self.model_output_temp.setTable('output_con_temp')
        view.setModel(self.model_output_temp)
        self.model_output_temp.select()
        # 设置选择模式，整行选择
        view.setSelectionBehavior(QAbstractItemView.SelectRows)
        view.setColumnHidden(0, True)

    def showOutputTempBRBStlStory(self, view, dir):
        db = QSqlDatabase.addDatabase("QSQLITE")
        db.setDatabaseName(dir)
        self.model_output_temp = QSqlTableModel()
        self.model_output_temp.setTable('output_steel_temp')
        view.setModel(self.model_output_temp)
        self.model_output_temp.select()
        # 设置选择模式，整行选择
        view.setSelectionBehavior(QAbstractItemView.SelectRows)
        view.setColumnHidden(0, True)
