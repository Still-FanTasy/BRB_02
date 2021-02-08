# encoding:utf-8

import sys
from PyQt5.QtWidgets import QWidget, QApplication, QMessageBox
from PyQt5.QtCore import Qt,pyqtSignal
from Resource.UI_brb_design_only import Ui_brbDesign
from thickness_sel import ThicknessSel
from new_proj import NewProject
import pymysql
import sqlite3


class BRBDesignOnly(QWidget, Ui_brbDesign):
    # 新建BRB项目信号
    new_brb_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        # 实例化板厚选择窗口
        self.thickness = ThicknessSel()
        # 设置选择窗口对话框模态
        self.thickness.setWindowModality(Qt.ApplicationModal)
        # 绑定选择板厚对话框窗口发射带板厚参数信号与接收计算参数的槽
        self.thickness.t_sel_signal.connect(self.thickness_sel)
        # 设定接头形式和芯板形式关系
        self.joint_form_cb.currentIndexChanged.connect(self.core_form_setting)

    def thickness_sel_show(self):
        """点击选择板厚按钮显示板厚选择对话框槽函数"""
        self.thickness.show()

    def thickness_sel(self, tc_list, tst_list):
        """选择板厚对话框确定按钮点击槽函数"""
        self.tc_le.clear()
        self.tst_le.clear()
        self.tc_list = tc_list
        self.tst_list = tst_list
        for tc in tc_list:
            self.tc_le.insert(tc + ',')
        for tst in tst_list:
            self.tst_le.insert(tst + ',')

    def input_clear(self):
        """点击关闭按钮，清空输入"""
        self.num_le.clear()
        self.nby_le.clear()
        self.lenth_le.clear()
        self.wlim_le.clear()
        self.dlim_le.clear()
        self.tc_le.clear()
        self.tst_le.clear()

    def get_dir(self, name, type, path):
        """获取项目目录"""
        self.pro_type = type
        self.path = path
        self.dir = path + "/data.db"
        self.new_database()

    def core_form_setting(self):
        # 设定接头形式和芯板形式关系
        if self.joint_form_cb.currentText() == "十字":
            # self.core_form_cb.model().setData(2, 0, Qt.UserRole - 1)
            self.core_form_cb.setCurrentIndex(0)
        else:
            self.core_form_cb.setCurrentIndex(2)

    def new_database(self):
        """接受新建对话框信息"""
        # self.dir = path + "/data.db"
        sql_create = "create table if not exists input_brb(BRB编号 varchar(10) primary key unique ," \
                     "BRB类型 varchar(10)," \
                     "屈服承载力（kN） int," \
                     "长度（mm） integer ," \
                     "外观形状 varchar(10)," \
                     "连接形式 varchar(10)," \
                     "接头形式 varchar(10)," \
                     "接头材料 varchar(10)," \
                     "芯板形式 varchar(10)," \
                     "芯板材料 varchar(10)," \
                     "外观限宽（mm） varchar(10)," \
                     "外观限高（mm） varchar(10)," \
                     "套筒壁厚（mm） varchar (30)," \
                     "芯板厚度（mm） varchar (20)," \
                     "接头强度系数 float)"
        sql_02 = "UPDATE sqlite_sequence SET seq = 0 WHERE name = 'input_brb'"
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        # 创建信息输入表
        try:
            # cur.execute(sql_02)
            cur.execute(sql_create)
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

    def append(self):
        """应用按钮点击槽函数"""
        # 材料类型
        core_material = self.core_material_cb.currentText()
        joint_material = self.joint_material_cb.currentText()
        # 接头形式
        joint_form = self.joint_form_cb.currentText()
        # 芯板形式
        core_form = self.core_form_cb.currentText()
        # 外观形状
        outlook = self.outlook_cb.currentText()
        # 外观限宽
        w_lim = self.wlim_le.text()
        # 外观限高
        d_lim = self.dlim_le.text()
        # 连接形式
        connect_form = self.connect_form_cb.currentText()
        # brb类型
        brb_type = self.brb_type_cb.currentText()
        # brb屈服承载力
        nby = self.nby_le.text()
        # brb长度
        l_brb = self.lenth_le.text()
        # brb编号
        brb_num = self.num_le.text()
        # 套筒设计板厚
        tst_list = self.tst_le.text()
        # 芯板设计板厚
        tc_list = self.tc_le.text()
        # 接头强度系数
        beta = self.strength_factor_le.text()


        # 将数据存储到sqlite数据库
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        sql_qurey = "select * from input_brb where BRB编号 = (?)"
        sql_insert = "insert into input_brb (BRB编号,BRB类型,屈服承载力（kN）,长度（mm）,外观形状,连接形式,接头形式," \
                     "接头材料,芯板形式,芯板材料,外观限宽（mm）,外观限高（mm）,套筒壁厚（mm）,芯板厚度（mm）,接头强度系数) " \
                     "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        sql_update = "update input_brb set BRB类型=(?), 屈服承载力（kN）=(?), 长度（mm）=(?), 外观形状=(?), " \
                     "连接形式=(?), 接头形式=(?), 接头材料=(?), 芯板形式=(?), 芯板材料=(?),外观限宽（mm）=(?), " \
                     "外观限高（mm）=(?), 套筒壁厚（mm）=(?), 芯板厚度（mm）=(?), 接头强度系数=(?) where BRB编号 = (?)"
        # 录入用户输入数据
        cur.execute(sql_qurey, [brb_num])
        try:
            if cur.fetchall():
                QMessageBox.information(self, "提示", "BRB已存在！", QMessageBox.Ok)
                return
                # cur.execute(sql_update, (brb_type,nby,l_brb,outlook,connect_form,joint_form,joint_material,
                #                          core_form,core_material,w_lim,d_lim,tst_list,tc_list,beta,brb_num))
            else:
                cur.execute(sql_insert, (brb_num,brb_type,nby,l_brb,outlook,connect_form,joint_form,
                                         joint_material,core_form,core_material,w_lim,d_lim,tst_list,tc_list,beta))
            conn.commit()
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()


        # 发送新建BRB信号
        self.new_brb_signal.emit(brb_num)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = BRBDesignOnly()
    win.show()
    sys.exit(app.exec_())