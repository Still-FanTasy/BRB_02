import sqlite3
import sys
import time
import pymysql
from http import client
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtSql import QSqlDatabase, QSqlTableModel, QSqlQuery
from new_proj import NewProject
from brb_design_only import BRBDesignOnly
from calculation import Calculation


class MainWindow(QMainWindow):

    def __init__(self, parent=None):
        super(MainWindow, self).__init__(parent)
        self.setupUi(self)
        self.retranslateUi(self)
        self.np = NewProject()
        self.brb_design_only = BRBDesignOnly()
        self.cal = Calculation()
        # 设置新建项目对话框模态
        self.np.setWindowModality(Qt.ApplicationModal)
        # 绑定新建项目类信号与新建树形菜单槽函数和新建数据库槽函数
        self.np.signal.connect(self.new_tree_root)
        self.np.signal.connect(self.brb_design_only.new_database)
        self.np.signal.connect(self.cal.project_directory)
        # 新建brb对话框apply按钮点击连接相应槽函数
        self.brb_design_only.new_brb_signal.connect(self.new_tree_item)

        # 绑定主界面中菜单点击信号与对应的槽函数
        self.menu_file.triggered[QAction].connect(self.file_action_trigger)
        self.menu_design.triggered[QAction].connect(self.design_action_trigger)
        self.menu_calculation.triggered[QAction].connect(self.calculation_action_trigger)




    def setupUi(self, mainWindow):
        self.menubar = mainWindow.menuBar()
        # 文件菜单
        self.menu_file = self.menubar.addMenu("文件")
        self.newAct = QAction(QIcon('./Resource/Images/append.bmp'), "新建项目")
        self.openAct = QAction(QIcon('./Resource/Images/open.bmp'), "打开项目")
        self.saveasAct = QAction(QIcon('./Resource/Images/save as.png'), "另存为...")
        self.saveAct = QAction(QIcon('./Resource/Images/save.bmp'), "保存")
        self.exitAct = QAction(QIcon('./Resource/Images/exit.bmp'), "退出")

        self.menu_file.addAction(self.newAct)
        self.menu_file.addAction(self.openAct)
        # self.menu_file.addAction("管理项目")
        self.menu_file.addAction(self.saveasAct)
        self.menu_file.addAction(self.saveAct)
        self.menu_file.addAction(self.exitAct)
        # 文件工具栏
        self.fileToolBar = self.addToolBar("文件")
        self.fileToolBar.addAction(self.newAct)
        self.fileToolBar.addAction(self.openAct)
        self.fileToolBar.addAction(self.saveasAct)
        self.fileToolBar.addAction(self.saveAct)
        self.fileToolBar.addAction(self.exitAct)
        # 编辑菜单
        self.menu_edit = self.menubar.addMenu("编辑")
        # 编辑菜单按钮初始状态不可用
        self.menu_edit.setEnabled(False)
        self.menu_edit.addAction("复制")
        self.menu_edit.addAction("编辑")
        self.menu_edit.addAction("删除")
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
        # 全部计算
        self.menu_calculation.addAction("计算全部")
        self.menu_calculation.addAction("计算选定项")
        self.menu_calculation.addAction("计算书...")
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
        self.dock_left = QDockWidget("树形菜单",self)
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
            print("弹出打开项目对话框")
        else:
            self.close()
        # 设置菜单可用状态，当未成功创建或打开项目前，设计、计算书、报价、制图等功能才能不可用
        if self.np.signal:
            self.menu_edit.setEnabled(True)
            self.menu_design.setEnabled(True)
            self.menu_engineer_cost.setEnabled(True)
            self.menu_drawing.setEnabled(True)

    def design_action_trigger(self, action):
        """设计菜单的点击窗口"""
        if action.text() == "BRB(仅产品)":
            self.brb_design_only.show()
        elif action.text() == "BRB(带节点)":
            print("打开BRB带节点设计对话框")

    def calculation_action_trigger(self, action):
        """计算菜单的点击窗口"""
        if action.text() == "计算全部":
            self.cal.calculation_brb_all()
        elif action.text() == "计算选定项":
            pass
        else:
            pass

    def new_tree_root(self, name, path):
        """新建对话框确定按钮点击事件"""
        # 获取项目名称和路径
        self.name = name
        self.path = path
        # 创建树控件
        self.tree = QTreeWidget()
        # 为树控件指定列数
        self.tree.setColumnCount(1)
        # 为树控件指点列标签
        self.tree.setHeaderLabel('项目列表')
        self.root = QTreeWidgetItem(self.tree)
        self.root.setText(0, self.name)

        # 将树控件加入树形菜单
        self.dock_left.setWidget(self.tree)

        splitter = QSplitter(Qt.Vertical)

        group_input = QGroupBox("输入信息",splitter)
        group_output = QGroupBox("输出结果",splitter)

        self.table_view_input = QTableView()
        self.table_view_output = QTableView()

        qvbox_input = QVBoxLayout()
        qvbox_output = QVBoxLayout()

        qvbox_input.addWidget(self.table_view_input)
        qvbox_output.addWidget(self.table_view_output)

        group_input.setLayout(qvbox_input)
        group_output.setLayout(qvbox_output)

        # 添加Tab控件
        self.tab.addTab(splitter,self.name)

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

        sql = "insert into project_list (项目名称,文件路径,创建人,创建时间) values (%s,%s,%s,%s)"
        # 将项目创建人写入数据库
        try:
            cur.execute(sql, (self.name, self.path, self.account, self.dat))
            conn.commit()
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

    def new_tree_item(self, brbnum, dir):
        """将新建BRB（仅产品）显示到树形菜单，并显示到表格视图中"""
        child = QTreeWidgetItem(self.root)
        child.setText(0,brbnum)
        # 展开所有节点
        self.tree.expandAll()
        # 获取数据路径
        self.dir = dir
        db = QSqlDatabase.addDatabase("QSQLITE")
        db.setDatabaseName(self.dir)
        model = QSqlTableModel()
        model.setTable('input')
        model.setEditStrategy(QSqlTableModel.OnFieldChange)

        self.table_view_input.setModel(model)
        model.select()
        model.setHeaderData(0, Qt.Horizontal, '序号')
        model.setHeaderData(1, Qt.Horizontal, 'BRB编号')
        model.setHeaderData(2, Qt.Horizontal, 'BRB类型')
        model.setHeaderData(3, Qt.Horizontal, '屈服承载力\n（kN）')
        model.setHeaderData(4, Qt.Horizontal, '长度\n（mm）')
        model.setHeaderData(5, Qt.Horizontal, '外观形状')
        model.setHeaderData(6, Qt.Horizontal, '连接形式')
        model.setHeaderData(7, Qt.Horizontal, '接头形式')
        model.setHeaderData(8, Qt.Horizontal, '接头材料')
        model.setHeaderData(9, Qt.Horizontal, '芯板材料')
        model.setHeaderData(10, Qt.Horizontal, '芯板形式')
        model.setHeaderData(11, Qt.Horizontal, '外观限宽\n（mm）')
        model.setHeaderData(12, Qt.Horizontal, '外观限高\n（mm）')

        self.table_view_input.setColumnHidden(0, True)
        # self.table_view_input.setAlternatingRowColors(True)
        # self.table_view_input.setSizePolicy(QSizePolicy.Expanding)
        self.menu_calculation.setEnabled(True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = MainWindow()
    ui.show()
    sys.exit(app.exec_())
