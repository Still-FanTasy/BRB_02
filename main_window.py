import math
import re
import sqlite3
import sys
import time
import pymysql
from http import client
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtSql import QSqlDatabase, QSqlTableModel, QSqlQuery, QSqlRecord
from new_proj import NewProject
from brb_design_only import BRBDesignOnly
from calculation_brb_only import Calculation as CalBrbOnly
from calculation_brb_with_gusset import Calculation as CalBrbStory
from open_proj import OpenProject
from showResult import ShowResult
from table_output_temp import TableOutputTemp
from design_summary import DesignSummary
from damping_design import DampingDesign
from edit_brb_story import EditBrbStory
from data_select import DataSelect
from drawBrbStory import DrawBrbStory
from calculation_sheet import CalculationSheet
from edit_brb_design import EditBRBDesign
from add_brb_story import AddBrbStory


class MainWindow(QMainWindow):
    edit_story_signal = pyqtSignal(str, str, str, str)
    copy_story_signal = pyqtSignal(list)

    def __init__(self, parent=None):
        super(MainWindow, self).__init__(parent)

        self.setupUi(self)
        self.retranslateUi(self)
        self.np = NewProject()
        self.open = OpenProject()
        self.design_summary = DesignSummary()
        self.damping_design = DampingDesign()
        self.brb_design_only = BRBDesignOnly()
        self.edit_brb_design = EditBRBDesign()
        # self.add_brb_story = AddBrbStory()
        self.edit_brb_story = EditBrbStory()
        self.cal_brb = CalBrbOnly()
        self.cal_brb_story = CalBrbStory()
        self.show_result = ShowResult()
        self.tab_out_temp = TableOutputTemp()
        self.data_sel = DataSelect()
        self.drawings = DrawBrbStory()
        self.cal_sheet = CalculationSheet()
        # 设置新建项目对话框模态
        self.np.setWindowModality(Qt.ApplicationModal)
        # 绑定新建项目类信号与新建树形菜单槽函数和新建数据库槽函数
        self.np.signal.connect(self.new_tree_root)
        self.np.signal.connect(self.brb_design_only.get_dir)
        self.np.signal.connect(self.cal_brb.project_directory)
        self.np.signal.connect(self.cal_brb_story.project_directory)
        self.np.signal.connect(self.damping_design.get_dir)
        self.np.signal.connect(self.data_sel.get_dir)
        self.np.signal.connect(self.drawings.get_dir)
        self.np.signal.connect(self.cal_sheet.get_dir)
        self.np.signal.connect(self.edit_brb_design.get_dir)
        # self.np.signal.connect(self.design_summary.get_dir)
        # 新建brb对话框apply按钮点击信号连接相应槽函数
        self.brb_design_only.new_brb_signal.connect(self.showBRBOnlyInput)
        self.damping_design.new_frame_signal.connect(self.showFrameInput)
        self.damping_design.brb_story.new_story_signal.connect(self.showBRBStoryInput)
        # 打开项目对话框确定按钮点击信号连接相应槽函数
        self.open.open_signal.connect(self.openProject)
        self.open.open_signal.connect(self.brb_design_only.get_dir)
        # self.open.open_signal.connect(self.brb_design_only.new_database)
        self.open.open_signal.connect(self.cal_brb.project_directory)
        self.open.open_signal.connect(self.cal_brb_story.project_directory)
        self.open.open_signal.connect(self.data_sel.get_dir)
        self.open.open_signal.connect(self.damping_design.get_dir)
        self.open.open_signal.connect(self.drawings.get_dir)
        self.open.open_signal.connect(self.cal_sheet.get_dir)
        self.open.open_signal.connect(self.edit_brb_design.get_dir)
        # self.open.open_signal.connect(self.design_summary.get_dir)
        # 临时结果对话框确定按钮点击信号连接相应槽函数
        self.tab_out_temp.ok_btn.clicked.connect(self.updateOutputTable)
        # 删除临时表
        self.tab_out_temp.ok_btn.clicked.connect(self.deletTempTable)

        # 绑定主界面中菜单点击信号与对应的槽函数
        self.menu_file.triggered[QAction].connect(self.file_action_trigger)
        self.menu_edit.triggered[QAction].connect(self.edit_action_trigger)
        self.menu_design.triggered[QAction].connect(self.design_action_trigger)
        self.menu_calculation.triggered[QAction].connect(self.calculation_action_trigger)
        self.menu_engineer.triggered[QAction].connect(self.engineer_action_trigger)
        # 选项卡索引
        self.index = 0
        self.tree.clicked.connect(self.onTreeClicked)
        self.tree.doubleClicked.connect(self.onTreeDoubleClicked)
        # 编辑BRB信号
        self.edit_brb_design.edit_brb_signal.connect(self.updateBRBinput)
        # 编辑楼层信号
        self.edit_story_signal.connect(self.edit_brb_story.pro_info)
        self.edit_brb_story.edit_story_signal.connect(self.updateBRBinput)
        self.edit_brb_story.nby_cal_signal.connect(self.nby_cal_edit)
        # 复制楼层信号
        self.copy_story_signal.connect(self.damping_design.brb_story.pro_info)
        

    def setupUi(self, mainWindow):
        self.menubar = mainWindow.menuBar()
        # 文件菜单
        self.menu_file = self.menubar.addMenu("文件")
        self.newAct = QAction(QIcon('./Resource/Images/Add.ico'), "新建项目")
        self.openAct = QAction(QIcon('./Resource/Images/Open.ico'), "打开项目")
        # self.closeAct = QAction(QIcon('./Resource/Images/Open.ico'), "关闭项目")
        # self.saveasAct = QAction(QIcon('./Resource/Images/save as.png'), "另存为...")
        self.saveAct = QAction(QIcon('./Resource/Images/Save.ico'), "保存")
        # self.saveAct.setEnabled(False)
        self.exitAct = QAction(QIcon('./Resource/Images/Log Out.ico'), "退出")

        self.menu_file.addAction(self.newAct)
        self.menu_file.addAction(self.openAct)
        self.menu_file.addAction("关闭项目")
        # self.menu_file.addAction("管理项目")
        # self.menu_file.addAction(self.saveasAct)
        self.menu_file.addAction(self.saveAct)
        self.menu_file.addAction(self.exitAct)
        # 文件工具栏
        self.fileToolBar = self.addToolBar("文件")
        self.fileToolBar.addAction(self.newAct)
        self.fileToolBar.addAction(self.openAct)
        # self.fileToolBar.addAction(self.saveasAct)
        self.fileToolBar.addAction(self.saveAct)
        self.fileToolBar.addAction(self.exitAct)
        # 编辑菜单
        self.menu_edit = self.menubar.addMenu("编辑")
        # 编辑菜单按钮初始状态不可用
        self.menu_edit.setEnabled(False)
        self.undo = QAction(QIcon('./Resource/Images/Undo.ico'),"撤销")
        self.redo = QAction(QIcon('./Resource/Images/Redo.ico'),"重做")
        self.copy = QAction(QIcon('./Resource/Images/Copy.ico'),"复制")
        self.edit = QAction(QIcon('./Resource/Images/Edit.ico'),"编辑")
        self.delete = QAction(QIcon('./Resource/Images/Delete.ico'),"删除")

        self.menu_edit.addAction(self.undo)
        self.menu_edit.addAction(self.redo)
        self.menu_edit.addAction(self.copy)
        self.menu_edit.addAction(self.edit)
        self.menu_edit.addAction(self.delete)
        # 编辑工具栏
        self.editToolBar = self.addToolBar("编辑")
        self.editToolBar.addAction(self.undo)
        self.editToolBar.addAction(self.redo)
        self.editToolBar.addAction(self.copy)
        self.editToolBar.addAction(self.edit)
        self.editToolBar.addAction(self.delete)

        # 设计菜单
        self.menu_design = self.menubar.addMenu("设计")
        # 设计菜单按钮初始状态不可用
        self.menu_design.setEnabled(False)
        self.menu_design.addAction("设计总信息")
        self.menu_design.addAction("BRB(仅产品)")
        self.menu_design.addAction("BRB(带节点)")
        self.menu_design.addAction("黏滞阻尼器(斜撑式)")
        self.menu_design.addAction("黏滞阻尼器(墙式)")
        self.menu_design.addAction("剪切阻尼器(斜撑式)")
        self.menu_design.addAction("剪切阻尼器(墙式)")

        # 计算菜单
        self.menu_calculation = self.menubar.addMenu("计算")
        # 计算书菜单按钮初始状态不可用
        self.menu_calculation.setEnabled(False)
        self.calAll_Act = QAction(QIcon('./Resource/Images/Play All.ico'),"计算全部")
        self.calSel_Act = QAction(QIcon('./Resource/Images/Play.ico'),"计算选定项")
        self.calSheet_Act = QAction(QIcon('./Resource/Images/Write Document.ico'),"计算书")
        self.menu_calculation.addAction(self.calAll_Act)
        self.menu_calculation.addAction(self.calSel_Act)
        self.menu_calculation.addAction(self.calSheet_Act)
        # 计算工具栏
        self.calToolBar = self.addToolBar("计算")
        self.calToolBar.addAction(self.calAll_Act)
        self.calToolBar.addAction(self.calSel_Act)
        self.calToolBar.addAction(self.calSheet_Act)
        # 工程报价菜单
        self.menu_engineer = self.menubar.addMenu("工程")
        # 工程报价菜单按钮初始状态不可用
        self.menu_engineer.setEnabled(False)
        self.menu_engineer.addAction("汇总")
        self.menu_engineer.addAction("报价")
        self.menu_engineer.addAction("制图")
        # 选项菜单
        self.menu_options = self.menubar.addMenu("选项")
        # 关于菜单
        self.menu_help = self.menubar.addMenu("关于")

        # 添加状态栏
        self.statusBar().showMessage("准备就绪")

        # 创建左侧菜单
        self.dock_left = QDockWidget("工作面板",self)
        # 创建树控件
        self.tree = QTreeWidget()
        # 为树控件指定列数
        self.tree.setColumnCount(1)
        # 为树控件指点列标签
        self.tree.setHeaderLabel('树形菜单')
        # 将树控件加入树形菜单
        self.dock_left.setWidget(self.tree)
        # 设置中心控件
        self.tab = QTabWidget()
        self.setCentralWidget(self.tab)
        # 创建底部菜单
        self.dock_bottom = QDockWidget("信息窗口",self)
        # 设置浮动菜单宽度
        self.dock_left.setMinimumSize(200, 600)
        self.dock_left.setFloating(False)
        self.dock_bottom.setMinimumSize(800, 150)
        self.dock_bottom.setFloating(False)

        # 设置左侧菜单
        self.addDockWidget(Qt.LeftDockWidgetArea, self.dock_left)
        self.dock_left.setAllowedAreas(Qt.LeftDockWidgetArea)
        # 设置底部信息窗口
        self.addDockWidget(Qt.BottomDockWidgetArea, self.dock_bottom)
        self.dock_bottom.setAllowedAreas(Qt.BottomDockWidgetArea)
        self.info_win = QTextBrowser()
        self.dock_bottom.setWidget(self.info_win)

        mainWindow.setWindowModality(Qt.WindowModal)
        mainWindow.resize(1600, 900)
        self.retranslateUi(mainWindow)
        QMetaObject.connectSlotsByName(mainWindow)

    def retranslateUi(self, mainWindow):
        _translate = QCoreApplication.translate
        mainWindow.setWindowTitle(_translate("mainWindow", "BRB设计管理系统"))

    def file_action_trigger(self,action):
        # 文件菜单的点击窗口
        if action.text() == "新建项目":
            # 显示新建对话框
            self.np.show()
            # 获取当前时间
            conn = client.HTTPConnection('www.baidu.com')
            conn.request("GET", "/")
            r = conn.getresponse()
            # 获取所有的http头
            ts = r.getheader('date')  # 获取http头date部分
            # 将GMT时间转换成北京时间
            ltime = time.strptime(ts[5:25], "%d %b %Y %H:%M:%S")
            ttime = time.localtime(time.mktime(ltime) + 8 * 60 * 60)
            self.dat = "%u-%02u-%02u" % (ttime.tm_year, ttime.tm_mon, ttime.tm_mday)

        elif action.text() == "打开项目":
            # 弹出打开项目对话框
            self.open.show()
        elif action.text() == "关闭项目":
            self.close_project()
        elif action.text() == "保存":
            self.model_input.submitAll()
            self.model_output.submitAll()

        else:
            self.close()
        # 设置菜单可用状态，当未成功创建或打开项目前，设计、计算书、报价、制图等功能才能不可用
        if self.np.signal:
            self.menu_edit.setEnabled(True)
            self.menu_design.setEnabled(True)
            self.menu_calculation.setEnabled(True)
            self.menu_engineer.setEnabled(True)

    def edit_action_trigger(self, action):
        """编辑菜单点击动作"""
        if action.text() == "撤销":
            print("撤销")
            self.info_win.append("撤销")
        elif action.text() == "重做":
            print("重做")
        elif action.text() == "复制":
            self.copyItem()
        elif action.text() == "编辑":
            self.editItem()
        else:
            self.deleteItem()
            # self.deleteInputItem()
            # self.deleteOutputItem()

    def design_action_trigger(self, action):
        """设计菜单的点击窗口"""
        if action.text() == "设计总信息":
            self.design_summary.readToForm()
            self.design_summary.show()

        elif action.text() == "BRB(仅产品)":
            self.brb_design_only.show()
        elif action.text() == "BRB(带节点)":
            self.damping_design.show()

    def calculation_action_trigger(self, action):
        """计算菜单的点击窗口"""
        if action.text() == "计算全部":
            if self.pro_type == "BRB设计（仅产品）":
                self.cal_brb.calculation_brb_only_all()
                self.showBRBOutput('output_brb')
            else:
                pass

        elif action.text() == "计算选定项":
            # 获得当前选定项
            item = self.tree.currentItem()
            if self.pro_type == "BRB设计（仅产品）":
                if item:
                    brb_num = item.text(0)
                    # 将选定项BRB编号传入计算函数
                    self.cal_brb.calculation_brb_only_sel(brb_num)
                    # 显示所有满足条件的解
                    self.tab_out_temp.show()
                    self.show_result.showOutputTempBRBOnly(self.tab_out_temp.tableView_temp, self.dir)
            else:
                if item:
                    axis = item.parent().text(0)[2:]
                    name = item.text(0)
                    if "层" in name:
                        self.table_input = "input_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                        story_num = int(name[0:-1])
                        self.cal_brb_story.cal_sel(self.table_input, axis, story_num)
                        # 显示所有满足条件的解
                        self.tab_out_temp.show()
                        if self.cal_brb_story.structure_type == "钢筋混凝土结构":
                            self.table_output = "con_output_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                            self.show_result.showOutputTempBRBConStory(self.tab_out_temp.tableView_temp, self.dir)
                        else:
                            self.table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                            self.show_result.showOutputTempBRBStlStory(self.tab_out_temp.tableView_temp, self.dir)
        else:
            self.cal_sheet.show()

    def engineer_action_trigger(self, action):
        """工程菜单的点击窗口"""

        if action.text() == "汇总":
            self.data_sel.data_select()
            self.data_sel.show()
        elif action.text() == "制图":
            self.drawings.workingDrawing()

    def get_loginInfo(self, account, password, group):
        self.account = account

    def new_tree_root(self, name, pro_type, path):
        """新建对话框确定按钮点击事件"""

        # 获取项目名称和路径
        self.name = name
        self.pro_type = pro_type
        self.path = path
        self.dir = path + "./data.db"
        self.root = QTreeWidgetItem(self.tree)
        self.root.setText(0, self.name)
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

        sql_01 = "insert into project_list (项目名称,文件路径,创建人,创建时间) values (%s,%s,%s,%s)"

        sql_02 = "alter table project_list drop `序号`"
        sql_03 = "alter table project_list add `序号` bigint primary key not null auto_increment first"
        # 将项目创建人写入数据库
        try:
            cur.execute(sql_01, (self.name, self.path, self.account, self.dat))
            cur.execute(sql_02)
            cur.execute(sql_03)
            conn.commit()
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

        # 创建相应项目类型的数据库
        if self.np.proj_type_cb.currentText() == "BRB设计（仅产品）":
            # self.brb_design_only.new_database(name, pro_type, path)
            self.splitter = QSplitter(Qt.Vertical)
            group_input = QGroupBox("输入信息", self.splitter)
            group_output = QGroupBox("输出结果", self.splitter)

            self.table_view_input = QTableView()
            self.table_view_output = QTableView()

            qvbox_input = QVBoxLayout()
            qvbox_output = QVBoxLayout()

            qvbox_input.addWidget(self.table_view_input)
            qvbox_output.addWidget(self.table_view_output)

            group_input.setLayout(qvbox_input)
            group_output.setLayout(qvbox_output)
            self.tab.addTab(self.splitter, self.name)
            self.tab.setCurrentIndex(self.index)
            self.index += 1

    def showBRBOnlyInput(self, num):
        """将新建BRB（仅产品）显示到树形菜单，并显示到表格视图中"""
        # num_exist_lis = []
        # child_count = self.root.childCount()
        # if child_count != 0:
        #     for i in range(child_count):
        #         item = self.root.child(i)
        #         n = item.text(0)
        #         num_exist_lis.append(n)

        # if num in num_exist_lis:
        #     QMessageBox.information(self, "提示","BRB已存在！", QMessageBox.Ok)
        #     return
        # else:
        child = QTreeWidgetItem(self.root)
        child.setText(0, num)

        # 展开所有节点
        self.tree.expandAll()
        self.updateBRBinput('input_brb')

    def showFrameInput(self, lis):
        """显示新建的减震框架"""
        self.child_frame = QTreeWidgetItem(self.root)
        self.child_frame.setText(0, '框架' + lis[0])
        # 展开所有节点
        self.tree.expandAll()

        self.splitter = QSplitter(Qt.Vertical)
        group_input = QGroupBox("输入信息",self.splitter)
        group_output = QGroupBox("输出结果",self.splitter)

        self.table_view_input = QTableView()
        self.table_view_output = QTableView()

        qvbox_input = QVBoxLayout()
        qvbox_output = QVBoxLayout()

        qvbox_input.addWidget(self.table_view_input)
        qvbox_output.addWidget(self.table_view_output)

        group_input.setLayout(qvbox_input)
        group_output.setLayout(qvbox_output)
        # 添加Tab控件
        self.tab.addTab(self.splitter, lis[0])
        self.tab.setCurrentIndex(self.index)
        self.index += 1

    def showBRBStoryInput(self, num, table):
        """将BRB楼层显示到树形菜单，并显示到表格视图中"""
        num_exist_lis = []
        child_count = self.child_frame.childCount()
        if child_count != 0:
            for i in range(child_count):
                item = self.child_frame.child(i)
                n = item.text(0)[0:1]
                num_exist_lis.append(n)
        if num in num_exist_lis:
            QMessageBox.information(self, "提示","楼层已存在！", QMessageBox.Ok)
        else:
            child = QTreeWidgetItem(self.child_frame)
            child.setText(0, num + '层')
        # 更新视图
        self.updateBRBinput(table)

    def showBRBOutput(self, table):
        # 获取数据路径
        db = QSqlDatabase.addDatabase("QSQLITE")
        db.setDatabaseName(self.dir)
        self.model_output = QSqlTableModel()

        # self.selModel_output = QItemSelectionModel(self.model_output)
        # self.selModel_output.currentChanged.connect(self.saveData)  # 当前项变化时触发
        if self.pro_type == "BRB设计（仅产品）":
            self.model_output.setTable(table)
            self.model_output.setEditStrategy(QSqlTableModel.OnManualSubmit)
            self.table_view_output.setModel(self.model_output)
            self.model_output.select()
            self.model_output.setHeaderData(0, Qt.Horizontal, '序号')
            self.model_output.setHeaderData(1, Qt.Horizontal, 'BRB编号')
            self.model_output.setHeaderData(2, Qt.Horizontal, '芯板厚度\n（mm）')
            self.model_output.setHeaderData(3, Qt.Horizontal, '套筒壁厚\n（mm）')
            self.model_output.setHeaderData(4, Qt.Horizontal, '封头板厚度\n（mm）')
            self.model_output.setHeaderData(5, Qt.Horizontal, '接头宽度\n（mm）')
            self.model_output.setHeaderData(6, Qt.Horizontal, '接头高度\n（mm）')
            self.model_output.setHeaderData(7, Qt.Horizontal, '芯板宽度\n（mm）')
            self.model_output.setHeaderData(8, Qt.Horizontal, '芯板高度\n（mm）')
            self.model_output.setHeaderData(9, Qt.Horizontal, '外观宽度\n（mm）')
            self.model_output.setHeaderData(10, Qt.Horizontal, '外观高度\n（mm）')
            self.model_output.setHeaderData(11, Qt.Horizontal, 'ls（mm）')
            self.model_output.setHeaderData(12, Qt.Horizontal, 'ln（mm）')
            self.model_output.setHeaderData(13, Qt.Horizontal, 'lt（mm）')
            self.model_output.setHeaderData(14, Qt.Horizontal, 'lx（mm）')
            self.model_output.setHeaderData(15, Qt.Horizontal, 'lc（mm）')
            self.model_output.setHeaderData(16, Qt.Horizontal, 'lst（mm）')
            self.model_output.setHeaderData(17, Qt.Horizontal, '接头用钢量\n（ton）')
            self.model_output.setHeaderData(18, Qt.Horizontal, '芯板用钢量\n（ton）')
            self.model_output.setHeaderData(19, Qt.Horizontal, '套筒用钢量\n（ton）')
            self.model_output.setHeaderData(20, Qt.Horizontal, '钢材总重量\n（ton）')
            self.model_output.setHeaderData(21, Qt.Horizontal, '混凝土重量\n（ton）')
            self.model_output.setHeaderData(22, Qt.Horizontal, 'BRB总重量\n（ton）')
            self.model_output.setHeaderData(23, Qt.Horizontal, 'BRB造价\n（元）')
        else:
            self.model_output.setTable(table)
            self.model_output.setEditStrategy(QSqlTableModel.OnManualSubmit)
            self.table_view_output.setModel(self.model_output)
            self.model_output.select()
        # 隐藏第一列
        self.table_view_output.setColumnHidden(0, True)

    def openProject(self, name, type, path):
        self.name = name
        self.pro_type = type
        self.dir = path + "/data.db"
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        if self.pro_type == "BRB设计（仅产品）":
            # 添加树控件
            self.root = QTreeWidgetItem(self.tree)
            self.root.setText(0, self.name)
            # 添加表视图控件
            self.splitter = QSplitter(Qt.Vertical)
            group_input = QGroupBox("输入信息", self.splitter)
            group_output = QGroupBox("输出结果", self.splitter)
            self.table_view_input = QTableView()
            self.table_view_output = QTableView()
            qvbox_input = QVBoxLayout()
            qvbox_output = QVBoxLayout()
            qvbox_input.addWidget(self.table_view_input)
            qvbox_output.addWidget(self.table_view_output)
            group_input.setLayout(qvbox_input)
            group_output.setLayout(qvbox_output)
            try:
                cur.execute("select BRB编号 from input_brb")
                brbNum_lis = cur.fetchall()
                for item in brbNum_lis:
                    num = item[0]
                    self.showBRBOnlyInput(num)
                # 添加tab控件到中心控件
                self.tab.addTab(self.splitter, self.name)
            except Exception as e:
                print(e)
                self.tree.takeTopLevelItem(0)
                return
            finally:
                cur.close()
                conn.close()

            self.showBRBOutput('output_brb')
        else:
            # 添加Tab控件
            self.root = QTreeWidgetItem(self.tree)
            self.root.setText(0, self.name)
            try:
                cur.execute("select * from structure_summary")
                framList = cur.fetchall()
                for item in framList:
                    axis = item[1]
                    structure_type = item[2]
                    damping_type = item[3]
                    framInfo = [axis, structure_type, damping_type, self.dir]
                    self.showFrameInput(framInfo)
                    table_input = "input_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                    if structure_type == "钢筋混凝土结构":
                        table_output = "con_output_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                    else:
                        table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号]

                    cur.execute("select count(*) from sqlite_master where type='table' and name=(?)", [table_input])
                    table_input_count = cur.fetchone()[0]
                    cur.execute("select count(*) from sqlite_master where type='table' and name=(?)", [table_output])
                    table_output_count = cur.fetchone()[0]
                    if table_input_count > 0:
                        cur.execute("select 层号 from " + table_input)
                        storyList = cur.fetchall()
                        for item in storyList:
                            num = str(item[0])
                            self.showBRBStoryInput(num, table_input)
                    if table_output_count > 0:
                        self.showBRBOutput(table_output)
            except Exception as e:
                print(e)
                # self.tree.takeTopLevelItem(0)
            finally:
                cur.close()
                conn.close()
    # def deleteInputItem(self):
    #     # 删除输入项
    #     row_sel = self.table_view_input.selectionModel().selectedRows()  # 获取被选中行
    #     curIndex = self.table_view_input.currentIndex()
    #     # if curIndex.row() == -1:
    #     #     return
    #     if row_sel:
    #         self.model_input.removeRow(curIndex.row())
    #         self.model_output.removeRow(curIndex.row())
    #     # item = self.tree.currentItem()
    #     # itemName = item.text(0)
    #     # print(itemName)
    #     # parItem = item.parent()
    #     # parItem.removeChild(item)
    #     # curRec = self.model_input.record(curIndex.row())
        # itemName = curRec.value("BRB编号")
    # def deleteOutputItem(self):
    #     # 删除输出项
    #     curIndex = self.table_view_output.currentIndex()
    #     if curIndex.row() == -1:
    #         return
    #     self.model_output.removeRow(curIndex.row())

    def getFieldNames(self):  ##获取所有字段名称
        emptyRec = self.model_input.record()  # 获取空记录，只有字段名
        self.fldNum = {}  # 字段名与序号的字典
        for i in range(emptyRec.count()):
            fieldName = emptyRec.fieldName(i)
            self.fldNum.setdefault(fieldName)
            self.fldNum[fieldName] = i

    def editItem(self):
        # 编辑输入项
        self.onTreeDoubleClicked()
        # curIndex = self.table_view_input.currentIndex()
        # if curIndex.row() == -1:
        #     return
        # self.getFieldNames()
        # self.brb_design_only.show()
        # self.mapper = QDataWidgetMapper()
        # self.mapper.setModel(self.model_input)
        # self.mapper.setSubmitPolicy(QDataWidgetMapper.AutoSubmit)
        # self.mapper.addMapping(self.brb_design_only.num_le, self.fldNum["BRB编号"])
        # self.mapper.addMapping(self.brb_design_only.nby_le, self.fldNum["屈服承载力（kN）"])
        # self.mapper.addMapping(self.brb_design_only.lenth_le, self.fldNum["长度（mm）"])
        # self.mapper.addMapping(self.brb_design_only.wlim_le, self.fldNum["外观限宽（mm）"])
        # self.mapper.addMapping(self.brb_design_only.dlim_le, self.fldNum["外观限高（mm）"])
        # self.mapper.addMapping(self.brb_design_only.strength_factor_le, self.fldNum["接头强度系数"])
        # self.mapper.addMapping(self.brb_design_only.tc_le, self.fldNum["芯板厚度（mm）"])
        # self.mapper.addMapping(self.brb_design_only.tst_le, self.fldNum["套筒壁厚（mm）"])
        # self.mapper.addMapping(self.brb_design_only.brb_type_cb, self.fldNum["BRB类型"])
        # self.mapper.addMapping(self.brb_design_only.outlook_cb, self.fldNum["外观形状"])
        # self.mapper.addMapping(self.brb_design_only.joint_material_cb, self.fldNum["接头材料"])
        # self.mapper.addMapping(self.brb_design_only.core_material_cb, self.fldNum["芯板材料"])
        # self.mapper.addMapping(self.brb_design_only.joint_form_cb, self.fldNum["接头形式"])
        # self.mapper.addMapping(self.brb_design_only.core_form_cb, self.fldNum["芯板形式"])
        # self.mapper.addMapping(self.brb_design_only.connect_form_cb, self.fldNum["连接形式"])
        # self.mapper.setCurrentIndex(curIndex.row())  # 更新数据映射的行号
        # curRec = self.model_input.record(curIndex.row())
        # cur_brb_num = curRec.value("BRB编号")
        # print("%s设计信息已更新，请重新计算"%cur_brb_num)

    def updateOutputTable(self):
        # 插入或更新输入表
        # 拿到选定解的值
        curIndex_temp = self.tab_out_temp.tableView_temp.currentIndex()
        if curIndex_temp.row() == -1:
            return
        curRec_temp = self.show_result.model_output_temp.record(curIndex_temp.row())
        if self.pro_type == "BRB设计（仅产品）":
            brb_num = curRec_temp.value("brb_num")
            tc = curRec_temp.value("tc")
            tst = curRec_temp.value('tst')
            th = curRec_temp.value('th')
            wj = curRec_temp.value('wj')
            dj = curRec_temp.value('dj')
            wc = curRec_temp.value('wc')
            dc = curRec_temp.value('dc')
            w = curRec_temp.value('w')
            d = curRec_temp.value('d')
            ls = curRec_temp.value('ls')
            ln = curRec_temp.value('ln')
            lt = curRec_temp.value('lt')
            lx = curRec_temp.value('lx')
            lc = curRec_temp.value('lc')
            lst = curRec_temp.value('lst')
            wei_j = curRec_temp.value('wei_j')
            wei_c = curRec_temp.value('wei_c')
            wei_st = curRec_temp.value('wei_st')
            wei_steel = curRec_temp.value('wei_steel')
            wei_con = curRec_temp.value('wei_con')
            wei_total = curRec_temp.value('wei_total')
            price = curRec_temp.value('price')

            sql_query = "select * from output_brb where brb_num = (?)"

            sql_insert = "insert into output_brb (brb_num, tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, " \
                         "lc, lst, wei_c, wei_j, wei_st, wei_steel, wei_con, wei_total,price) " \
                         "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"

            sql_update = "update output_brb set tc=(?), tst=(?), th=(?), wj=(?), dj=(?), wc=(?), dc=(?), w=(?), d=(?), " \
                         "ls=(?), ln=(?), lt=(?), lx=(?), lc=(?), lst=(?), wei_c=(?), wei_j=(?), wei_st=(?), " \
                         "wei_steel=(?), wei_con=(?), wei_total=(?),price=(?) where brb_num = (?)"
            conn = sqlite3.connect(self.dir)
            cur = conn.cursor()
            cur.execute(sql_query, [brb_num])
            try:
                if cur.fetchall():
                    cur.execute(sql_update, (tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, lc, lst,
                                             wei_j, wei_c, wei_st, wei_steel, wei_con, wei_total,price,brb_num))
                else:
                    cur.execute(sql_insert, (brb_num, tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, lc, lst,
                                             wei_j, wei_c, wei_st, wei_steel, wei_con, wei_total,price))
                conn.commit()
            except Exception as e:
                print(e)
            finally:
                cur.close()
                conn.close()
            # 更新表视图
            self.showBRBOutput('output_brb')
        else:
            story_num = curRec_temp.value("层号")
            axis = curRec_temp.value("所在轴线")
            nby = curRec_temp.value("Nby（kN）")
            l_brb = curRec_temp.value("BRB长度（mm）")
            tc = curRec_temp.value("tc（mm）")
            tst = curRec_temp.value("tst（mm）")
            th = curRec_temp.value("th（mm）")
            w = curRec_temp.value("W（mm）")
            d = curRec_temp.value("D（mm）")
            wj = curRec_temp.value("Wj（mm）")
            dj = curRec_temp.value("Dj（mm）")
            wc = curRec_temp.value("Wc（mm）")
            dc = curRec_temp.value("Dc（mm）")
            ls = curRec_temp.value("Ls（mm）")
            ln = curRec_temp.value("Ln（mm）")
            lx = curRec_temp.value("Lx（mm）")
            lt = curRec_temp.value("Lt（mm）")
            lc = curRec_temp.value("Lc（mm）")
            lst = curRec_temp.value("Lst（mm）")
            wei_stl = curRec_temp.value("BRB用钢量（kg）")
            wei_con = curRec_temp.value("BRB填充料（kg）")
            wei_brb = curRec_temp.value("BRB总重（kg）")
            brb_count = curRec_temp.value("数量")
            lgh_l = curRec_temp.value("lgh_l（mm）")
            lgv_l = curRec_temp.value("lgv_l（mm）")
            lsfh_l = curRec_temp.value("lsfh_l（mm）")
            lsfv_l = curRec_temp.value("lsfv_l（mm）")
            lgh_r = curRec_temp.value("lgh_r（mm）")
            lgv_r = curRec_temp.value("lgv_r（mm）")
            lsfh_r = curRec_temp.value("lsfh_r（mm）")
            lsfv_r = curRec_temp.value("lsfv_r（mm）")
            lgh_c = curRec_temp.value("lgh_c（mm）")
            lgv_c = curRec_temp.value("lgv_c（mm）")
            lsfh_c = curRec_temp.value("lsfh_c（mm）")
            lsfv_c = curRec_temp.value("lsfv_c（mm）")
            tsf = curRec_temp.value("tsf（mm）")
            wsf = curRec_temp.value("Wsf（mm）")
            wei_gusset = curRec_temp.value("节点板重量（kg）")
            brb_price = curRec_temp.value("BRB造价（元）")
            gusset_price = curRec_temp.value("节点板造价（元）")
            size_c = curRec_temp.value("size_c")
            gap_c = curRec_temp.value("gap_c")
            l_rib_l = curRec_temp.value("l_rib_l")
            l_rib_r = curRec_temp.value("l_rib_r")
            l_rib_c = curRec_temp.value("l_rib_c")

            conn = sqlite3.connect(self.dir)
            cur = conn.cursor()

            if self.cal_brb_story.structure_type == "钢结构":
                sql_insert = "insert into " + self.table_output + \
                             " (层号,所在轴线,Nby（kN）,BRB长度（mm）,tc（mm）,tst（mm）,th（mm）,W（mm）,D（mm）," \
                             "Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）,Ls（mm）,Ln（mm）,Lx（mm）,Lt（mm）,Lc（mm）," \
                             "Lst（mm）,BRB用钢量（kg）,BRB填充料（kg）,BRB总重（kg）,数量,lgh_l（mm）,lgv_l（mm）," \
                             "lsfh_l（mm）,lsfv_l（mm）,lgh_r（mm）,lgv_r（mm）,lsfh_r（mm）,lsfv_r（mm）," \
                             "lgh_c（mm）,lgv_c（mm）,lsfh_c（mm）,lsfv_c（mm）,tsf（mm）,Wsf（mm）," \
                             "节点板重量（kg）,BRB造价（元）,节点板造价（元）,size_c,gap_c,l_rib_l,l_rib_r,l_rib_c)" \
                             " values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?," \
                             "?,?,?,?,?,?,?,?)"
                sql_update = "update " + self.table_output + " set Nby（kN）=(?)," \
                             "BRB长度（mm）=(?),tc（mm）=(?),tst（mm）=(?),th（mm）=(?),W（mm）=(?),D（mm）=(?)," \
                             "Wj（mm）=(?),Dj（mm）=(?),Wc（mm）=(?),Dc（mm）=(?),Ls（mm）=(?),Ln（mm）=(?)," \
                             "Lx（mm）=(?),Lt（mm）=(?),Lc（mm）=(?),Lst（mm）=(?),BRB用钢量（kg）=(?)," \
                             "BRB填充料（kg）=(?),BRB总重（kg）=(?),数量=(?),lgh_l（mm）=(?),lgv_l（mm）=(?)," \
                             "lsfh_l（mm）=(?),lsfv_l（mm）=(?),lgh_r（mm）=(?),lgv_r（mm）=(?),lsfh_r（mm）=(?)," \
                             "lsfv_r（mm）=(?),lgh_c（mm）=(?),lgv_c（mm）=(?),lsfh_c（mm）=(?),lsfv_c（mm）=(?)," \
                             "tsf（mm）=(?),Wsf（mm）=(?),节点板重量（kg）=(?),BRB造价（元）=(?),节点板造价（元）=(?)," \
                             "size_c=(?),gap_c=(?),l_rib_l=(?),l_rib_r=(?),l_rib_c=(?) where 层号=(?) and 所在轴线=(?)"
                sql_query = "select * from " + self.table_output + " where 层号=(?) and 所在轴线=(?)"

                try:
                    cur.execute(sql_query, (story_num, axis))
                    if cur.fetchone():
                        cur.execute(sql_update, (nby, l_brb, tc, tst, th, w, d, wj, dj, wc, dc, ls, ln, lx, lt, lc,
                                                 lst, wei_stl, wei_con, wei_brb, brb_count, lgh_l, lgv_l,lsfh_l,
                                                 lsfv_l, lgh_r, lgv_r, lsfh_r, lsfv_r, lgh_c, lgv_c, lsfh_c,lsfv_c,
                                                 tsf, wsf, wei_gusset, brb_price, gusset_price,size_c,gap_c,l_rib_l,
                                                 l_rib_r,l_rib_c,story_num, axis))
                    else:
                        cur.execute(sql_insert,(story_num, axis, nby, l_brb, tc, tst, th, w, d, wj, dj, wc, dc, ls,
                                                ln, lx, lt, lc,lst, wei_stl, wei_con, wei_brb, brb_count, lgh_l, lgv_l,
                                                lsfh_l, lsfv_l, lgh_r, lgv_r, lsfh_r, lsfv_r, lgh_c, lgv_c, lsfh_c,
                                                lsfv_c, tsf, wsf, wei_gusset, brb_price, gusset_price,size_c,gap_c,l_rib_l,
                                                l_rib_r,l_rib_c))
                    conn.commit()
                except Exception as e:
                    print(e)
            else:
                self.table_output = "con_output_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                lem1_l = curRec_temp.value("lem1_l（mm）")
                lem1_r = curRec_temp.value("lem1_r（mm）")
                lem2_l = curRec_temp.value("lem2_l（mm）")
                lem2_r = curRec_temp.value("lem2_r（mm）")
                lem_c = curRec_temp.value("lem_c（mm）")
                wei_embed = curRec_temp.value("预埋件重量（kg）")
                embed_price = curRec_temp.value("预埋件造价（元）")
                sql_insert = "insert into " + self.table_output + " (层号,所在轴线,Nby（kN）,BRB长度（mm）,tc（mm）,tst（mm）," \
                             "th（mm）,W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）,Ls（mm）,Ln（mm）,Lx（mm）," \
                             "Lt（mm）,Lc（mm）,Lst（mm）,BRB用钢量（kg）,BRB填充料（kg）,BRB总重（kg）,数量,lgh_l（mm）," \
                             "lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）,lgh_r（mm）,lgv_r（mm）,lsfh_r（mm）," \
                             "lsfv_r（mm）,lgh_c（mm）,lgv_c（mm）,lsfh_c（mm）,lsfv_c（mm）,tsf（mm）,Wsf（mm）," \
                             "节点板重量（kg）,lem1_l（mm）,lem1_r（mm）,lem2_l（mm）,lem2_r（mm）,lem_c（mm）," \
                             "预埋件重量（kg）,BRB造价（元）,节点板造价（元）,预埋件造价（元）,size_c,gap_c,l_rib_l,l_rib_r,l_rib_c) " \
                             "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?," \
                             "?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
                sql_update = "update " + self.table_output + " set Nby（kN）=(?)," \
                             "BRB长度（mm）=(?),tc（mm）=(?),tst（mm）=(?),th（mm）=(?),W（mm）=(?),D（mm）=(?)," \
                             "Wj（mm）=(?),Dj（mm）=(?),Wc（mm）=(?),Dc（mm）=(?),Ls（mm）=(?),Ln（mm）=(?),Lx（mm）=(?)," \
                             "Lt（mm）=(?),Lc（mm）=(?),Lst（mm）=(?),BRB用钢量（kg）=(?),BRB填充料（kg）=(?)," \
                             "BRB总重（kg）=(?),数量=(?),lgh_l（mm）=(?),lgv_l（mm）=(?),lsfh_l（mm）=(?),lsfv_l（mm）=(?)," \
                             "lgh_r（mm）=(?),lgv_r（mm）=(?),lsfh_r（mm）=(?),lsfv_r（mm）=(?),lgh_c（mm）=(?)," \
                             "lgv_c（mm）=(?),lsfh_c（mm）=(?),lsfv_c（mm）=(?),tsf（mm）=(?),Wsf（mm）=(?)," \
                             "节点板重量（kg）=(?),lem1_l（mm）=(?),lem1_r（mm）=(?),lem2_l（mm）=(?),lem2_r（mm）=(?)," \
                             "lem_c（mm）=(?),预埋件重量（kg）=(?),BRB造价（元）=(?),节点板造价（元）=(?)," \
                             "预埋件造价（元）=(?),size_c=(?),gap_c=(?),l_rib_l=(?),l_rib_r=(?),l_rib_c=(?) " \
                             "where 层号=(?) and 所在轴线=(?)"
                sql_query = "select * from " + self.table_output + " where 层号=(?) and 所在轴线=(?)"
                try:
                    cur.execute(sql_query, (story_num, axis))
                    if cur.fetchone():
                        cur.execute(sql_update, (nby, l_brb, tc, tst, th, w, d, wj, dj, wc, dc, ls,
                                                 ln, lx, lt, lc, lst, wei_stl, wei_con, wei_brb, brb_count, lgh_l,
                                                 lgv_l,lsfh_l, lsfv_l, lgh_r, lgv_r, lsfh_r, lsfv_r, lgh_c, lgv_c, lsfh_c,
                                                 lsfv_c, tsf, wsf, wei_gusset, lem1_l, lem1_r, lem2_l, lem2_r, lem_c,
                                                 wei_embed, brb_price, gusset_price, embed_price, size_c, gap_c,
                                                 l_rib_l, l_rib_r, l_rib_c,story_num, axis))
                    else:
                        cur.execute(sql_insert, (story_num, axis, nby, l_brb, tc, tst, th, w, d, wj, dj, wc, dc, ls,
                                                 ln, lx, lt, lc,lst, wei_stl, wei_con, wei_brb, brb_count, lgh_l, lgv_l,
                                                 lsfh_l, lsfv_l, lgh_r, lgv_r, lsfh_r, lsfv_r, lgh_c, lgv_c, lsfh_c,
                                                 lsfv_c, tsf, wsf, wei_gusset, lem1_l, lem1_r, lem2_l, lem2_r, lem_c,
                                                 wei_embed, brb_price, gusset_price, embed_price,size_c,gap_c,l_rib_l,
                                                 l_rib_r,l_rib_c))
                    conn.commit()
                except Exception as e:
                    print(e)

            # 更新表视图
            self.tree.clear()       # 清除树形菜单所有内容
            self.tab.clear()        # 清除选项卡所有内容
            self.root = QTreeWidgetItem(self.tree)
            self.root.setText(0, self.name)
            cur.execute("select * from structure_summary")
            framList = cur.fetchall()
            i = 0
            for item in framList:
                axis_ = item[1]
                structure_type = item[2]
                damping_type = item[3]
                framInfo = [axis_, structure_type, damping_type, self.dir]
                self.showFrameInput(framInfo)
                table_input = "input_" + '_'.join(re.split('[-*]', axis_))  # 正则表达式分隔轴线号
                if structure_type == "钢筋混凝土结构":
                    table_output = "con_output_" + '_'.join(re.split('[-*]', axis_))  # 正则表达式分隔轴线号
                else:
                    table_output = "steel_output_" + '_'.join(re.split('[-*]', axis_))  # 正则表达式分隔轴线号
                cur.execute("select 层号 from " + table_input)
                storyList = cur.fetchall()
                for item in storyList:
                    num = str(item[0])
                    self.showBRBStoryInput(num, table_input)
                self.showBRBOutput(table_output)
                if axis == axis_:
                    self.tab.setCurrentIndex(i)     # 设置当前选项卡
                i += 1

            cur.close()
            conn.close()

    def onTreeClicked(self, index):
        """单击树节点响应事件"""
        item = self.tree.currentItem()
        # axis = item.parent().text(0)[2:]
        name = item.text(0)
        if "框架" in name:
            tabCount = self.tab.count()
            if tabCount != 0:
                self.tab.setCurrentIndex(index.row())
        # if "层" in name:
        #     table = "input_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
        #     story_num = int(name[0:1])

    def onTreeDoubleClicked(self):
        """双击节点响应事件"""
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        item = self.tree.currentItem()
        parItem = item.parent()
        if parItem:     # 如果点击的是顶层节点，没有响应
            if self.pro_type == "BRB设计（仅产品）":
                brb_num = item.text(0)
                cur.execute("select * from input_brb where BRB编号=(?)", [brb_num])
                brb_info = cur.fetchone()
                self.edit_brb_design.num_le.setText(brb_info[0])
                self.edit_brb_design.brb_type_cb.setCurrentText(brb_info[1])
                self.edit_brb_design.nby_le.setText(str(brb_info[2]))
                self.edit_brb_design.lenth_le.setText(str(brb_info[3]))
                self.edit_brb_design.outlook_cb.setCurrentText(brb_info[4])
                self.edit_brb_design.connect_form_cb.setCurrentText(brb_info[5])
                self.edit_brb_design.joint_form_cb.setCurrentText(brb_info[6])
                self.edit_brb_design.joint_material_cb.setCurrentText(brb_info[7])
                self.edit_brb_design.core_form_cb.setCurrentText(brb_info[8])
                self.edit_brb_design.core_material_cb.setCurrentText(brb_info[9])
                self.edit_brb_design.wlim_le.setText(brb_info[10])
                self.edit_brb_design.dlim_le.setText(brb_info[11])
                self.edit_brb_design.tst_le.setText(brb_info[12])
                self.edit_brb_design.tc_le.setText(brb_info[13])
                self.edit_brb_design.strength_factor_le.setText(str(brb_info[14]))
                self.edit_brb_design.show()
            else:
                axis = item.parent().text(0)[2:]
                name = item.text(0)
                if "层" in name:
                    table = "input_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                    story_num = int(name[0:-1])
                    # 从数据库查询对应框架和楼层的层数据，并建立映射
                    sql_story = "select * from " + table + " where 层号 = (?)"
                    cur.execute(sql_story, [story_num])
                    story_info = cur.fetchone()
                    cur.execute("select 结构类型 from structure_summary where 所在轴线=(?)", [axis])
                    structure_type = cur.fetchone()[0]

                    self.edit_story_signal.emit(table, axis, self.dir, structure_type)

                    if structure_type == "钢结构":
                        self.edit_brb_story.apply_btn.setEnabled(True)
                        self.edit_brb_story.parameter_design_pb.setEnabled(False)
                        self.edit_brb_story.embed_form_cb.setEnabled(False)

                    self.edit_brb_story.story_num_le.setText(str(story_info[0]))
                    self.edit_brb_story.h_stroy_le.setText(str(story_info[1]))
                    self.edit_brb_story.db_low_le.setText(str(story_info[2]))
                    self.edit_brb_story.db_up_le.setText(str(story_info[3]))
                    self.edit_brb_story.tf_low_le.setText(str(story_info[4]))
                    self.edit_brb_story.tf_up_le.setText(str(story_info[5]))
                    self.edit_brb_story.wc_l_le.setText(str(story_info[6]))
                    self.edit_brb_story.wc_r_le.setText(str(story_info[7]))
                    self.edit_brb_story.ec_l_le.setText(str(story_info[8]))
                    self.edit_brb_story.ec_r_le.setText(str(story_info[9]))
                    self.edit_brb_story.ae_le.setText(str(story_info[10]))
                    if story_info[11] != '':
                        self.edit_brb_story.force_le.setText(str(story_info[11]))
                    if story_info[12] != '':
                        self.edit_brb_story.l_brb_le.setText(str(story_info[12]))
                    self.edit_brb_story.nby_le.setText(str(story_info[13]))
                    self.edit_brb_story.strength_factor_le.setText(str(story_info[14]))
                    if story_info[15] != '':
                        self.edit_brb_story.wlim_le.setText(str(story_info[15]))
                    if story_info[16] != '':
                        self.edit_brb_story.dlim_le.setText(str(story_info[16]))
                    self.edit_brb_story.embed_form_cb.setCurrentText(story_info[17])
                    self.edit_brb_story.outlook_cb.setCurrentText(story_info[18])
                    self.edit_brb_story.stiffness_match_cb.setCurrentText(story_info[19])
                    self.edit_brb_story.brb_type_cb.setCurrentText(story_info[20])
                    self.edit_brb_story.config_form_cb.setCurrentText(story_info[21])
                    self.edit_brb_story.joint_material_cb.setCurrentText(story_info[22])
                    self.edit_brb_story.core_material_cb.setCurrentText(story_info[23])
                    self.edit_brb_story.joint_form_cb.setCurrentText(story_info[24])
                    self.edit_brb_story.core_form_cb.setCurrentText(story_info[25])
                    self.edit_brb_story.connect_form_cb.setCurrentText(story_info[26])
                    self.edit_brb_story.tc_le.setText(story_info[27])
                    self.edit_brb_story.tst_le.setText(story_info[28])
                    self.edit_brb_story.nby_low_le.setText(str(story_info[30]))
                    self.edit_brb_story.nby_up_le.setText(str(story_info[31]))
                    self.edit_brb_story.show()
            cur.close()
            conn.close()

    def updateBRBinput(self, table):
        """更新输入视图"""
        db = QSqlDatabase.addDatabase("QSQLITE")
        db.setDatabaseName(self.dir)
        self.model_input = QSqlTableModel()
        self.model_input.setTable(table)
        self.model_input.setEditStrategy(QSqlTableModel.OnManualSubmit)
        self.table_view_input.setModel(self.model_input)
        self.model_input.select()
        # 设置选择模式，整行选择
        self.table_view_input.setSelectionBehavior(QAbstractItemView.SelectRows)
        # 设置选择模式，单选
        self.table_view_input.setSelectionMode(QAbstractItemView.SingleSelection)

    def deletTempTable(self):
        """删除临时表"""
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        if self.pro_type == "BRB设计（仅产品）":
            sql = "drop table if exists output_temp"
        else:
            if self.cal_brb_story.structure_type == "钢筋混凝土结构":
                sql = "drop table if exists output_con_temp"
            else:
                sql = "drop table if exists output_steel_temp"
        cur.execute(sql)
        conn.commit()
        cur.close()
        conn.close()

    def deleteItem(self):
        """删除项"""
        item = self.tree.currentItem()
        if item:
            parItem = item.parent()
            if parItem:
                parItem.removeChild(item)

            conn = sqlite3.connect(self.dir)
            cur = conn.cursor()
            if self.pro_type == "BRB设计（仅产品）":
                brb_num = item.text(0)
                cur.execute("delete from input_brb where BRB编号=(?)", [brb_num])
                cur.execute("delete from output_brb where brb_num=(?)", [brb_num])
                conn.commit()
                self.updateBRBinput("input_brb")
                self.showBRBOutput("output_brb")
            else:
                name = item.text(0)
                if '层' in name:
                    axis = parItem.text(0)[2:]
                    table_input = "input_" + '_'.join(re.split('[-*]', axis))
                    cur.execute("select 结构类型 from structure_summary where 所在轴线=(?)", [axis])
                    structure_type = cur.fetchone()[0]
                    if structure_type == "钢筋混凝土结构":
                        table_output = "con_output_" + '_'.join(re.split('[-*]', axis))
                    else:
                        table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))
                    story_num = int(name[0:1])
                    conn = sqlite3.connect(self.dir)
                    cur = conn.cursor()
                    cur.execute("delete from " + table_input + " where 层号=(?)", [story_num])
                    cur.execute("delete from " + table_output + " where 层号=(?)", [story_num])
                    conn.commit()
                    self.updateBRBinput(table_input)
                    self.showBRBOutput(table_output)
                if '框架' in name:
                    axis = item.text(0)[2:]
                    table_input = "input_" + '_'.join(re.split('[-*]', axis))
                    cur.execute("select 结构类型 from structure_summary where 所在轴线=(?)", [axis])
                    structure_type = cur.fetchone()[0]
                    if structure_type == "钢筋混凝土结构":
                        table_output = "con_output_" + '_'.join(re.split('[-*]', axis))
                    else:
                        table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))
                    cur.execute("drop table if exists " + table_input)
                    cur.execute("drop table if exists " + table_output)
                    index = self.tab.currentIndex()
                    self.tab.removeTab(index)
                    cur.execute("delete from structure_summary where 所在轴线=(?)", [axis])
                    conn.commit()
            cur.close()
            conn.close()
                    # self.updateBRBinput(table_input)
                    # self.showBRBOutput(table_output)

    def nby_cal_edit(self, lis):
        h = lis[0]
        db_up = lis[1]
        db_low = lis[2]
        wc_l = lis[3]
        wc_r = lis[4]
        ec_l = lis[5]
        ec_r = lis[6]
        tf_up = lis[7]
        tf_low = lis[8]
        stiff_match = lis[9]
        config_form = lis[10]
        core_material = lis[11]
        ae = lis[12]
        axis = lis[13]
        self.d_min = int(self.design_summary.d_min_le.text())
        self.lc_min = int(self.design_summary.lc_min_le.text())
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute("select 跨距（mm） from structure_summary where 所在轴线=(?)", [axis])
        s= cur.fetchone()[0]
        cur.close()
        conn.close()

        s_ = s - ec_l + ec_r
        h_ = h - tf_up - db_up / 2 + tf_low + db_low / 2
        conn = pymysql.connect(
            host='localhost',
            user='root',
            port=3306,
            password='0026',
            database='damping_project'
        )

        cur = conn.cursor()
        sql_core = "select 屈服强度,超强系数,强化系数 from material_yield_strength where 牌号 = (%s)"
        try:
            cur.execute(sql_core, core_material)
        except Exception as e:
            print(e)
        result_core = cur.fetchone()
        fy = result_core[0]
        η = result_core[1]

        if config_form == '人字':
            db_l = db_low / 2
            db_r = db_low / 2
            db_c = db_up / 2
            la = math.sqrt(s_ ** 2 / 4 + h_ ** 2)
            θ = math.atan(2 * h_ / s_) * 180 / math.pi
        elif config_form == 'V字':
            db_l = db_up / 2
            db_r = db_up / 2
            db_c = db_low / 2
            la = math.sqrt(s_ ** 2 / 4 + h_ ** 2)
            θ = math.atan(2 * h_ / s_) * 180 / math.pi
        elif config_form == '/型':
            db_l = db_low / 2
            db_r = db_up / 2
            db_c = 0
            la = math.sqrt(s_ ** 2 + h_ ** 2)
            θ = math.atan(h_ / s_) * 180 / math.pi
        else:
            db_l = db_up / 2
            db_r = db_low / 2
            db_c = 0
            la = math.sqrt(s_ ** 2 + h_ ** 2)
            θ = math.atan(h_ / s_) * 180 / math.pi

        # 控制角度计算
        θ_l = math.atan(2 * db_l / wc_l) * 180 / math.pi
        θ_r = math.atan(2 * db_r / wc_r) * 180 / math.pi

        # 计算支撑最小长度
        if config_form == '人字' or config_form == 'V字':
            if θ_l >= θ:
                l_brb_l = la - (db_l + self.d_min) / math.sin(θ * math.pi / 180) - (db_c + self.d_min) / math.sin(
                    θ * math.pi / 180) - self.lc_min * 2
            else:
                l_brb_l = la - (0.5 * wc_l + self.d_min) / math.cos(θ * math.pi / 180) - (
                            db_c + self.d_min) / math.sin(
                    θ * math.pi / 180) - self.lc_min * 2

            if θ_r >= θ:
                l_brb_r = la - (db_r + self.d_min) / math.sin(θ * math.pi / 180) - (db_c + self.d_min) / math.sin(
                    θ * math.pi / 180) - self.lc_min * 2
            else:
                l_brb_r = la - (0.5 * wc_r + self.d_min) / math.cos(θ * math.pi / 180) - (
                            db_c + self.d_min) / math.sin(
                    θ * math.pi / 180) - self.lc_min * 2

            l_brb = min(l_brb_l, l_brb_r)
        else:
            if θ_l > θ and θ_r > θ:
                l_brb = la - (db_l + self.d_min) / math.sin(θ * math.pi / 180) - (db_r + self.d_min) / math.sin(
                    θ * math.pi / 180) - self.lc_min * 2
            elif θ_r <= θ < θ_l:
                l_brb = la - (db_l + self.d_min) / math.sin(θ * math.pi / 180) - (
                            0.5 * wc_r + self.d_min) / math.cos(
                    θ * math.pi / 180) - self.lc_min * 2
            elif θ_l <= θ < θ_r:
                l_brb = la - (0.5 * wc_l + self.d_min) / math.cos(θ * math.pi / 180) - (
                            db_r + self.d_min) / math.sin(
                    θ * math.pi / 180) - self.lc_min * 2
            else:
                l_brb = la - (0.5 * wc_l + self.d_min) / math.cos(θ * math.pi / 180) - (
                            0.5 * wc_r + self.d_min) / math.cos(
                    θ * math.pi / 180) - self.lc_min * 2

        self.edit_brb_story.l_brb_le.setText(str(int(l_brb)))
        # 计算承载力折减系数
        if l_brb <= 3000:
            ζ = 0.85
        elif 3000 < l_brb <= 6000:
            ζ = 0.90
        elif 6000 < l_brb <= 9000:
            ζ = 0.95
        else:
            ζ = 0.99

        if stiff_match == "考虑":
            if self.edit_brb_story.force_le.text() != '':
                nb = int(self.edit_brb_story.force_le.text()) * η / 0.9
                if nb >= int(0.9 * ae * η * fy * ζ / 1000):
                    QMessageBox.information(self, "输入有误", "输入内力超过截面承载力上限", QMessageBox.Ok)
                    self.edit_brb_story.force_le.clear()
                    nb = 0
            else:
                nb = 0
            # 计算屈服承载力上限和下限
            nby_up = int(0.95 * ae * η * fy * ζ / 1000)
            nby_low = int(max(l_brb / la * ae * η * fy * ζ / 1000, nb))
            self.edit_brb_story.nby_up_le.setText(str(nby_up))
            self.edit_brb_story.nby_low_le.setText(str(nby_low))

    def copyItem(self):
        """复制项"""
        item = self.tree.currentItem()
        if item:
            itemText = item.text(0)
            conn = sqlite3.connect(self.dir)
            cur = conn.cursor()
            if self.pro_type == "BRB设计（仅产品）":
                brb_num = itemText
                brb_num_copy = itemText + '-副本'
                cur.execute("select * from input_brb where BRB编号=(?)", [brb_num])
                brb_info = cur.fetchone()
                self.brb_design_only.num_le.setText(brb_num_copy)
                self.brb_design_only.brb_type_cb.setCurrentText(brb_info[1])
                self.brb_design_only.nby_le.setText(str(brb_info[2]))
                self.brb_design_only.lenth_le.setText(str(brb_info[3]))
                self.brb_design_only.outlook_cb.setCurrentText(brb_info[4])
                self.brb_design_only.connect_form_cb.setCurrentText(brb_info[5])
                self.brb_design_only.joint_form_cb.setCurrentText(brb_info[6])
                self.brb_design_only.joint_material_cb.setCurrentText(brb_info[7])
                self.brb_design_only.core_form_cb.setCurrentText(brb_info[8])
                self.brb_design_only.core_material_cb.setCurrentText(brb_info[9])
                self.brb_design_only.wlim_le.setText(brb_info[10])
                self.brb_design_only.dlim_le.setText(brb_info[11])
                self.brb_design_only.tst_le.setText(brb_info[12])
                self.brb_design_only.tc_le.setText(brb_info[13])
                self.brb_design_only.strength_factor_le.setText(str(brb_info[14]))
                self.brb_design_only.num_le.setFocus()
                self.brb_design_only.show()
            else:
                if '框架' in itemText:
                    pass
                if '层' in itemText:
                    parItem = item.parent()
                    axis = parItem.text(0)[2:]
                    table_input = "input_" + '_'.join(re.split('[-*]', axis))
                    cur.execute("select 结构类型,减震类型,跨距（mm） from structure_summary where 所在轴线=(?)", [axis])
                    frame_info = cur.fetchone()
                    structure_type = frame_info[0]
                    damping_type = frame_info[1]
                    span = frame_info[2]
                    self.damping_design.span_le.setText(str(span))
                    frame_info_lis = [axis, structure_type, damping_type, self.dir]
                    self.copy_story_signal.emit(frame_info_lis)
                    story_num = int(itemText[0:-1])
                    story_num_copy = str(story_num) + '-副本'
                    cur.execute("select * from " + table_input + " where 层号=(?)", [story_num])
                    story_info = cur.fetchone()
                    self.damping_design.brb_story.story_num_le.setText(story_num_copy)
                    self.damping_design.brb_story.h_stroy_le.setText(str(story_info[1]))
                    self.damping_design.brb_story.db_low_le.setText(str(story_info[2]))
                    self.damping_design.brb_story.db_up_le.setText(str(story_info[3]))
                    self.damping_design.brb_story.tf_low_le.setText(str(story_info[4]))
                    self.damping_design.brb_story.tf_up_le.setText(str(story_info[5]))
                    self.damping_design.brb_story.wc_l_le.setText(str(story_info[6]))
                    self.damping_design.brb_story.wc_r_le.setText(str(story_info[7]))
                    self.damping_design.brb_story.ec_l_le.setText(str(story_info[8]))
                    self.damping_design.brb_story.ec_r_le.setText(str(story_info[9]))
                    self.damping_design.brb_story.ae_le.setText(str(story_info[10]))
                    if story_info[11] != '':
                        self.damping_design.brb_story.force_le.setText(str(story_info[11]))
                    if story_info[12] != '':
                        self.damping_design.brb_story.l_brb_le.setText(str(story_info[12]))
                    self.damping_design.brb_story.nby_le.setText(str(story_info[13]))
                    self.damping_design.brb_story.strength_factor_le.setText(str(story_info[14]))
                    if story_info[15] != '':
                        self.damping_design.brb_story.wlim_le.setText(str(story_info[15]))
                    if story_info[16] != '':
                        self.damping_design.brb_story.dlim_le.setText(str(story_info[16]))
                    self.damping_design.brb_story.embed_form_cb.setCurrentText(story_info[17])
                    self.damping_design.brb_story.outlook_cb.setCurrentText(story_info[18])
                    self.damping_design.brb_story.stiffness_match_cb.setCurrentText(story_info[19])
                    self.damping_design.brb_story.brb_type_cb.setCurrentText(story_info[20])
                    self.damping_design.brb_story.config_form_cb.setCurrentText(story_info[21])
                    self.damping_design.brb_story.joint_material_cb.setCurrentText(story_info[22])
                    self.damping_design.brb_story.core_material_cb.setCurrentText(story_info[23])
                    self.damping_design.brb_story.joint_form_cb.setCurrentText(story_info[24])
                    self.damping_design.brb_story.core_form_cb.setCurrentText(story_info[25])
                    self.damping_design.brb_story.connect_form_cb.setCurrentText(story_info[26])
                    self.damping_design.brb_story.tc_le.setText(story_info[27])
                    self.damping_design.brb_story.tst_le.setText(story_info[28])
                    self.damping_design.brb_story.nby_low_le.setText(str(story_info[30]))
                    self.damping_design.brb_story.nby_up_le.setText(str(story_info[31]))
                    if structure_type == "钢结构":
                        self.damping_design.brb_story.parameter_design_pb.setEnabled(False)
                        self.damping_design.brb_story.embed_form_cb.setEnabled(False)
                        self.damping_design.brb_story.apply_btn.setEnabled(True)
                    self.damping_design.brb_story.show()
            cur.close()
            conn.close()

    def close_project(self):
        """关闭项目"""
        self.tree.takeTopLevelItem(0)
        # self.tree.clear()  # 清除树形菜单所有内容
        self.tab.clear()  # 清除选项卡所有内容

    def showInfomation(self, info):
        self.info_win.clear()
        self.info_win.append(info)

    def updateFrameInput(self):
        """编辑树节点，更新输入视图"""
        self.tree.clear()




if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = MainWindow()
    ui.show()
    sys.exit(app.exec_())
