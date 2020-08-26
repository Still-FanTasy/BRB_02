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
from brb_design_with_gusset import BRBDesignWithGusset
from calculation_brb_only import Calculation as CalBrbOnly
from open_proj import OpenProject
from showResult import ShowResult
from table_output_temp import TableOutputTemp


class MainWindow(QMainWindow):

    def __init__(self, parent=None):
        super(MainWindow, self).__init__(parent)
        self.setupUi(self)
        self.retranslateUi(self)
        self.np = NewProject()
        self.open = OpenProject()
        self.brb_design_only = BRBDesignOnly()
        self.brb_design_with_gusset = BRBDesignWithGusset()
        self.cal_brb = CalBrbOnly()
        self.show_result = ShowResult()
        self.tab_out_temp = TableOutputTemp()
        # 设置新建项目对话框模态
        self.np.setWindowModality(Qt.ApplicationModal)
        # 绑定新建项目类信号与新建树形菜单槽函数和新建数据库槽函数
        self.np.signal.connect(self.new_tree_root)
        # if self.np.proj_type_cb.currentText() == "BRB设计（仅产品）":
        #     self.np.signal.connect(self.brb_design_only.new_database)
        # else:
        #     self.np.signal.connect(self.brb_design_with_gusset.new_database)
        self.np.signal.connect(self.cal_brb.project_directory)
        # 新建brb对话框apply按钮点击信号连接相应槽函数
        self.brb_design_only.new_brb_signal.connect(self.showBRBOnlyInput)
        # 打开项目对话框确定按钮点击信号连接相应槽函数
        self.open.open_signal.connect(self.openProject)
        self.open.open_signal.connect(self.brb_design_only.new_database)
        self.open.open_signal.connect(self.cal_brb.project_directory)
        # 临时结果对话框确定按钮点击信号连接相应槽函数
        self.tab_out_temp.ok_btn.clicked.connect(self.updateOutputTable)

        # 绑定主界面中菜单点击信号与对应的槽函数
        self.menu_file.triggered[QAction].connect(self.file_action_trigger)
        self.menu_edit.triggered[QAction].connect(self.edit_action_trigger)
        self.menu_design.triggered[QAction].connect(self.design_action_trigger)
        self.menu_calculation.triggered[QAction].connect(self.calculation_action_trigger)

    def setupUi(self, mainWindow):
        self.menubar = mainWindow.menuBar()
        # 文件菜单
        self.menu_file = self.menubar.addMenu("文件")
        self.newAct = QAction(QIcon('./Resource/Images/Add.ico'), "新建项目")
        self.openAct = QAction(QIcon('./Resource/Images/Open.ico'), "打开项目")
        # self.saveasAct = QAction(QIcon('./Resource/Images/save as.png'), "另存为...")
        self.saveAct = QAction(QIcon('./Resource/Images/Save.ico'), "保存")
        # self.saveAct.setEnabled(False)
        self.exitAct = QAction(QIcon('./Resource/Images/Log Out.ico'), "退出")

        self.menu_file.addAction(self.newAct)
        self.menu_file.addAction(self.openAct)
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
        self.menu_engineer_cost = self.menubar.addMenu("工程报价")
        # 工程报价菜单按钮初始状态不可用
        self.menu_engineer_cost.setEnabled(False)
        # 绘图菜单
        self.menu_drawing = self.menubar.addMenu("制图")
        # 绘图菜单按钮初始状态不可用
        self.menu_drawing.setEnabled(False)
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
        self.tree.setHeaderLabel('项目列表')
        # 将树控件加入树形菜单
        self.dock_left.setWidget(self.tree)

        # 创建底部菜单
        self.dock_bottom = QDockWidget("信息窗口",self)
        # 设置浮动菜单宽度
        self.dock_left.setMinimumSize(200, 600)
        self.dock_left.setFloating(False)
        self.dock_bottom.setMinimumSize(800, 150)
        self.dock_bottom.setFloating(False)

        #设置中心控件
        self.tab = QTabWidget()
        self.setCentralWidget(self.tab)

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

        # 设置底部菜单
        self.addDockWidget(Qt.BottomDockWidgetArea, self.dock_bottom)

        # 设置左侧菜单
        self.addDockWidget(Qt.LeftDockWidgetArea, self.dock_left)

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
        elif action.text() == "保存":
            self.model_input.submitAll()
            self.model_output.submitAll()

        else:
            self.close()
        # 设置菜单可用状态，当未成功创建或打开项目前，设计、计算书、报价、制图等功能才能不可用
        if self.np.signal:
            self.menu_edit.setEnabled(True)
            self.menu_design.setEnabled(True)
            self.menu_engineer_cost.setEnabled(True)
            self.menu_drawing.setEnabled(True)

    def edit_action_trigger(self, action):
        """编辑菜单点击动作"""
        if action.text() == "撤销":
            print("撤销")
        elif action.text() == "重做":
            print("重做")
        elif action.text() == "复制":
            print("复制")
        elif action.text() == "编辑":
            self.editItem()
        else:
            self.deleteInputItem()
            self.deleteOutputItem()

    def design_action_trigger(self, action):
        """设计菜单的点击窗口"""
        if action.text() == "BRB(仅产品)":
            self.brb_design_only.show()

        elif action.text() == "BRB(带节点)":
            self.brb_design_with_gusset.show()

    def calculation_action_trigger(self, action):
        """计算菜单的点击窗口"""
        if action.text() == "计算全部":
            self.cal_brb.calculation_brb_only_all()
            self.showBRBOnlyOutput()

        elif action.text() == "计算选定项":
            # 获得当前选定项
            curIndex = self.table_view_input.currentIndex()
            curRec = self.model_input.record(curIndex.row())
            brb_num = curRec.value("BRB编号")
            # 将选定项BRB编号传入计算函数
            self.cal_brb.calculation_brb_only_sel(brb_num)
            # 显示所有满足条件的解
            self.tab_out_temp.show()
            self.show_result.showOutputTempBRBOnly(self.tab_out_temp.tableView_temp, self.dir)

        else:
            pass

    def get_loginInfo(self, account, password, group):
        self.account = account

    def new_tree_root(self, name, tp, path):
        """新建对话框确定按钮点击事件"""
        # 获取项目名称和路径
        self.name = name
        self.pro_type = tp
        self.path = path
        # # 创建树控件
        # self.tree = QTreeWidget()
        # # 为树控件指定列数
        # self.tree.setColumnCount(1)
        # # 为树控件指点列标签
        # self.tree.setHeaderLabel('项目列表')
        self.root = QTreeWidgetItem(self.tree)
        self.root.setText(0, self.name)
        #
        # # 将树控件加入树形菜单
        # self.dock_left.setWidget(self.tree)
        # 添加Tab控件
        self.tab.addTab(self.splitter,self.name)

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
            self.brb_design_only.new_database(name, tp, path)
        else:
            self.brb_design_with_gusset.new_database(name, tp, path)

    def showBRBOnlyInput(self, dir):
        """将新建BRB（仅产品）显示到树形菜单，并显示到表格视图中"""
        child_count = self.root.childCount()
        if child_count != 0:
            for i in range(child_count):
                item = self.root.child(0)
                self.root.removeChild(item)
        #
        # # 获取数据路径
        self.dir = dir
        sql = "select BRB编号 from input"
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute(sql)
        brb_num_list = cur.fetchall()
        for brb_num in brb_num_list:

            child = QTreeWidgetItem(self.root)
            child.setText(0, brb_num[0])

        # 展开所有节点
        self.tree.expandAll()

        db = QSqlDatabase.addDatabase("QSQLITE")
        db.setDatabaseName(self.dir)
        self.model_input = QSqlTableModel()
        # self.selModel_input = QItemSelectionModel(self.model_input)
        self.model_input.setTable('input')
        self.model_input.setEditStrategy(QSqlTableModel.OnManualSubmit)

        # self.selModel_input = QItemSelectionModel(self.model_input)  # 选择模型
        # self.selModel_input.currentChanged.connect(self.saveData)  # 当前项变化时触发

        self.table_view_input.setModel(self.model_input)
        self.model_input.select()
        self.model_input.setHeaderData(0, Qt.Horizontal, '序号')
        self.model_input.setHeaderData(1, Qt.Horizontal, 'BRB编号')
        self.model_input.setHeaderData(2, Qt.Horizontal, 'BRB类型')
        self.model_input.setHeaderData(3, Qt.Horizontal, '屈服承载力\n（kN）')
        self.model_input.setHeaderData(4, Qt.Horizontal, '长度\n（mm）')
        self.model_input.setHeaderData(5, Qt.Horizontal, '外观形状')
        self.model_input.setHeaderData(6, Qt.Horizontal, '连接形式')
        self.model_input.setHeaderData(7, Qt.Horizontal, '接头形式')
        self.model_input.setHeaderData(8, Qt.Horizontal, '接头材料')
        self.model_input.setHeaderData(9, Qt.Horizontal, '芯板材料')
        self.model_input.setHeaderData(10, Qt.Horizontal, '芯板形式')
        self.model_input.setHeaderData(11, Qt.Horizontal, '外观限宽\n（mm）')
        self.model_input.setHeaderData(12, Qt.Horizontal, '外观限高\n（mm）')

        self.table_view_input.setColumnHidden(0, True)
        # 显示颜色相间
        self.table_view_input.setAlternatingRowColors(True)
        # 设置选择模式，整行选择
        self.table_view_input.setSelectionBehavior(QAbstractItemView.SelectRows)
        # 设置选择模式，单选
        self.table_view_input.setSelectionMode(QAbstractItemView.SingleSelection)
        # self.table_view_input.setSizePolicy(QSizePolicy.Expanding)
        self.menu_calculation.setEnabled(True)

    def showBRBOnlyOutput(self):
        # 获取数据路径
        db = QSqlDatabase.addDatabase("QSQLITE")
        db.setDatabaseName(self.dir)
        self.model_output = QSqlTableModel()

        # self.selModel_output = QItemSelectionModel(self.model_output)
        # self.selModel_output.currentChanged.connect(self.saveData)  # 当前项变化时触发

        self.model_output.setTable('output')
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
        # 隐藏第一列
        self.table_view_output.setColumnHidden(0, True)

    def openProject(self, name, type, path):
        self.name = name
        self.type = type
        self.dir = path + "/data.db"
        # # 创建树控件
        # self.tree = QTreeWidget()
        # # 为树控件指定列数
        # self.tree.setColumnCount(1)
        # # 为树控件指点列标签
        # self.tree.setHeaderLabel('项目列表')
        #
        # # 将树控件加入树形菜单
        # self.dock_left.setWidget(self.tree)
        if self.type == "BRB设计（仅产品）":
            # 添加Tab控件
            self.tab.addTab(self.splitter, self.name)
            self.root = QTreeWidgetItem(self.tree)
            self.root.setText(0, self.name)
            self.showBRBOnlyInput(self.dir)
            self.showBRBOnlyOutput()
        else:
            pass

    # def saveData(self):
    #     # 保存数据
    #     self.saveAct.setEnabled(self.model_input.isDirty())
    #     self.saveAct.setEnabled(self.model_output.isDirty())

    def deleteInputItem(self):
        # 删除输入项
        row_sel = self.table_view_input.selectionModel().selectedRows()  # 获取被选中行
        curIndex = self.table_view_input.currentIndex()
        # if curIndex.row() == -1:
        #     return
        if row_sel:
            self.model_input.removeRow(curIndex.row())
            self.model_output.removeRow(curIndex.row())
        # item = self.tree.currentItem()
        # itemName = item.text(0)
        # print(itemName)
        # parItem = item.parent()
        # parItem.removeChild(item)
        # curRec = self.model_input.record(curIndex.row())
        # itemName = curRec.value("BRB编号")
    def deleteOutputItem(self):
        # 删除输出项
        curIndex = self.table_view_output.currentIndex()
        if curIndex.row() == -1:
            return
        self.model_output.removeRow(curIndex.row())

    def getFieldNames(self):  ##获取所有字段名称
        emptyRec = self.model_input.record()  # 获取空记录，只有字段名
        self.fldNum = {}  # 字段名与序号的字典
        for i in range(emptyRec.count()):
            fieldName = emptyRec.fieldName(i)
            self.fldNum.setdefault(fieldName)
            self.fldNum[fieldName] = i

    def editItem(self):
        # 编辑输入项
        curIndex = self.table_view_input.currentIndex()
        if curIndex.row() == -1:
            return
        self.getFieldNames()
        self.brb_design_only.show()
        self.mapper = QDataWidgetMapper()
        self.mapper.setModel(self.model_input)
        self.mapper.setSubmitPolicy(QDataWidgetMapper.AutoSubmit)
        self.mapper.addMapping(self.brb_design_only.num_le, self.fldNum["BRB编号"])
        self.mapper.addMapping(self.brb_design_only.nby_le, self.fldNum["屈服承载力（kN）"])
        self.mapper.addMapping(self.brb_design_only.lenth_le, self.fldNum["长度（mm）"])
        self.mapper.addMapping(self.brb_design_only.wlim_le, self.fldNum["外观限宽（mm）"])
        self.mapper.addMapping(self.brb_design_only.dlim_le, self.fldNum["外观限高（mm）"])
        self.mapper.addMapping(self.brb_design_only.strength_factor_le, self.fldNum["接头强度系数"])
        self.mapper.addMapping(self.brb_design_only.tc_le, self.fldNum["芯板厚度（mm）"])
        self.mapper.addMapping(self.brb_design_only.tst_le, self.fldNum["套筒壁厚（mm）"])
        self.mapper.addMapping(self.brb_design_only.brb_type_cb, self.fldNum["BRB类型"])
        self.mapper.addMapping(self.brb_design_only.outlook_cb, self.fldNum["外观形状"])
        self.mapper.addMapping(self.brb_design_only.joint_material_cb, self.fldNum["接头材料"])
        self.mapper.addMapping(self.brb_design_only.core_material_cb, self.fldNum["芯板材料"])
        self.mapper.addMapping(self.brb_design_only.joint_form_cb, self.fldNum["接头形式"])
        self.mapper.addMapping(self.brb_design_only.core_form_cb, self.fldNum["芯板形式"])
        self.mapper.addMapping(self.brb_design_only.connect_form_cb, self.fldNum["连接形式"])
        self.mapper.setCurrentIndex(curIndex.row())  # 更新数据映射的行号
        curRec = self.model_input.record(curIndex.row())
        cur_brb_num = curRec.value("BRB编号")
        print("%s设计信息已更新，请重新计算"%cur_brb_num)

    def updateOutputTable(self):
        # 插入或更新输入表
        # 拿到选定解的值
        curIndex_temp = self.tab_out_temp.tableView_temp.currentIndex()
        self.curRec_temp = self.show_result.model_output_temp.record(curIndex_temp.row())
        brb_num = self.curRec_temp.value("brb_num")
        tc = self.curRec_temp.value("tc")
        tst = self.curRec_temp.value('tst')
        th = self.curRec_temp.value('th')
        wj = self.curRec_temp.value('wj')
        dj = self.curRec_temp.value('dj')
        wc = self.curRec_temp.value('wc')
        dc = self.curRec_temp.value('dc')
        w = self.curRec_temp.value('w')
        d = self.curRec_temp.value('d')
        ls = self.curRec_temp.value('ls')
        ln = self.curRec_temp.value('ln')
        lt = self.curRec_temp.value('lt')
        lx = self.curRec_temp.value('lx')
        lc = self.curRec_temp.value('lc')
        lst = self.curRec_temp.value('lst')
        wei_j = self.curRec_temp.value('wei_j')
        wei_c = self.curRec_temp.value('wei_c')
        wei_st = self.curRec_temp.value('wei_st')
        wei_steel = self.curRec_temp.value('wei_steel')
        wei_con = self.curRec_temp.value('wei_con')
        wei_total = self.curRec_temp.value('wei_total')

        sql_query = "select * from output where brb_num = (?)"

        sql_insert = "insert into output(brb_num, tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, " \
                     "lc, lst, wei_c, wei_j, wei_st, wei_steel, wei_con, wei_total) " \
                     "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"

        sql_update = "update output set tc=(?), tst=(?), th=(?), wj=(?), dj=(?), wc=(?), dc=(?), w=(?), d=(?), " \
                     "ls=(?), ln=(?), lt=(?), lx=(?), lc=(?), lst=(?), wei_c=(?), wei_j=(?), wei_st=(?), " \
                     "wei_steel=(?), wei_con=(?), wei_total=(?) where brb_num = (?)"
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute(sql_query, [brb_num])
        try:
            if cur.fetchall():
                cur.execute(sql_update, (tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, lc, lst,
                                         wei_j, wei_c, wei_st, wei_steel, wei_con, wei_total, brb_num))
            else:
                cur.execute(sql_insert, (brb_num, tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, lc, lst,
                                         wei_j, wei_c, wei_st, wei_steel, wei_con, wei_total))
            conn.commit()
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()
        # 更新表视图
        self.showBRBOnlyOutput()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = MainWindow()
    ui.show()
    sys.exit(app.exec_())
