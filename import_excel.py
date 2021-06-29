# encoding=utf-8
import math
import os
import sqlite3
import sys
import xlrd
from PyQt5.QtCore import pyqtSignal

from Resource.UI_import_excel import Ui_widget
from PyQt5.QtWidgets import QApplication, QWidget, QFileDialog


class ImportExcel(QWidget, Ui_widget):
    import_signal = pyqtSignal(str, str, str)

    def __init__(self):
        super(ImportExcel, self).__init__()
        self.setupUi(self)

    def get_dir(self, name, tp, path):
        """获取项目目录"""
        self.pro_name = name
        self.pro_type = tp
        self.path = path
        self.dir = path + "/data.db"

    def on_okbtn_clicked(self):
        file_path = self.excel_dir_le.text()
        structure_type = self.stru_type_cb.currentText()
        workbook = xlrd.open_workbook(file_path)
        worksheets = workbook.sheet_names()
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        # 创建结构总信息表
        cur.execute("create table if not exists structure_summary (序号 integer primary key autoincrement,"
                    "所在轴线 varchar not null unique,结构类型 varchar,减震类型 varchar,跨距（mm） int,底层标高（m） float)")
        # 创建预埋件信息表
        if structure_type == "钢筋混凝土结构":
            cur.execute('create table if not exists embed_steel_info (id integer primary key autoincrement,层号 int,'
                        '钢板材料 varchar,腹板形式 varchar,栓钉直径 int,梁砼 varchar,柱砼 varchar,b1 int,b2 int,b3 int,t1 int,'
                        't2 int,t3 int,c int,d int,h1_l int,h2_l int,h_c int,h1_r int,h2_r int,梁左共用 int,梁右共用 int,'
                        '梁中共用 int,柱左共用 int,柱右共用 int, 所在轴线 varchar)')

            cur.execute('create table if not exists embed_rebar_info(id integer primary key autoincrement,层号 int ,'
                        '锚板材料 varchar,锚筋材料 varchar,锚筋直径 int,梁砼 varchar,柱砼 varchar,锚筋排数 int,锚板厚度 int,'
                        '锚筋形状系数 float,锚板弯曲变形系数 float, 锚筋层数影响系数 float,b int,b1 int,c int,c1 int,b_ int,'
                        'la int,梁左共用 int,梁右共用 int,梁中共用 int,柱左共用 int,柱右共用 int, 所在轴线 varchar )')

        for worksheet in worksheets:
            try:
                table_input = 'input_' + worksheet
                cur.execute("create table if not exists "
                            + table_input + "(层号 integer primary key ,层高（mm） int,"
                                            "下梁高（mm） int,上梁高（mm） int,下层板厚（mm） int,"
                                            "上层板厚（mm） int,左柱宽（mm） int,右柱宽（mm） int,"
                                            "左柱偏心（mm） int,右柱偏心（mm） int,等效截面积（mm²） int,"
                                            "支撑内力（kN） float,支撑设计长度（mm） int,屈服承载力（kN） float,"
                                            "接头强度系数 float,外观限宽（mm） varchar(10),外观限高（mm） varchar(10),"
                                            "预埋件形式 varchar(10),外观形状 varchar(10),刚度匹配 varchar(10),BRB类型 varchar(10),"
                                            "布置形式 varchar(10),接头材料 varchar(10),芯板材料 varchar(10),接头形式 varchar(10),"
                                            "芯板形式 varchar(10),连接形式 varchar(10),芯板厚度（mm） varchar(20),"
                                            "套筒厚度（mm） varchar(20),所在轴线 varchar not null,屈服力上限（kN） int,"
                                            "屈服力下限（kN） int)")
                if structure_type == "钢筋混凝土结构":
                    table_output = 'con_output_' + worksheet
                    cur.execute("create table if not exists " + table_output +
                                " (id INTEGER primary key autoincrement,层号 int unique,所在轴线 varchar,Nby（kN） int,"
                                "BRB长度（mm） int,tc（mm） int,tst（mm） int,th（mm） int,W（mm） int,D（mm） int,Wj（mm） int,"
                                "Dj（mm） int,Wc（mm） int,Dc（mm） int,Ls（mm） int,Ln（mm） int,Lx（mm） int,Lt（mm） int,"
                                "Lst（mm） int,Lc（mm） int,BRB用钢量（kg） int,BRB填充料（kg） int,BRB总重（kg） int,数量 int,"
                                "lgh_l（mm） int,lgv_l（mm） int,lsfh_l（mm） int,lsfv_l（mm） int,lgh_r（mm） int,"
                                "lgv_r（mm） int,lsfh_r（mm） int,lsfv_r（mm） int,lgh_c（mm） int,lgv_c（mm） int,"
                                "lsfh_c（mm） int,lsfv_c（mm） int,tsf（mm） int,Wsf（mm） int,节点板重量（kg） int,lem1_l（mm） "
                                "int,lem1_r（mm） int,lem2_l（mm） int,lem2_r（mm） int,lem_c（mm） int,预埋件重量（kg） int, "
                                "BRB造价（元） int, 节点板造价（元） int, 预埋件造价（元） int, size_c int,gap_c int,l_rib_l int,"
                                "l_rib_r int,l_rib_c int)")
                else:
                    table_output = 'steel_output_' + worksheet
                    cur.execute("create table if not exists " + table_output +
                                " (id INTEGER primary key autoincrement,层号 int unique,所在轴线 varchar,Nby（kN） int,"
                                "BRB长度（mm） int,tc（mm） int,tst（mm） int,th（mm） int,W（mm） int,D（mm） int,Wj（mm） int,"
                                "Dj（mm） int,Wc（mm） int,Dc（mm） int,Ls（mm） int,Ln（mm） int,Lx（mm） int,Lt（mm） int,"
                                "Lc（mm） int,Lst（mm） int,BRB用钢量（kg） int,BRB填充料（kg） int,BRB总重（kg） int,数量 int,"
                                "lgh_l（mm） int,lgv_l（mm） int,lsfh_l（mm） int,lsfv_l（mm） int,lgh_r（mm） int,lgv_r（mm） "
                                "int,lsfh_r（mm） int,lsfv_r（mm） int,lgh_c（mm） int,lgv_c（mm） int,lsfh_c（mm） int,"
                                "lsfv_c（mm） int,tsf（mm） int,Wsf（mm） int,节点板重量（kg） int, BRB造价（元） int, "
                                "节点板造价（元） int, size_c int,gap_c int,l_rib_l int,l_rib_r int,l_rib_c int)")

                sheet_content = workbook.sheet_by_name(worksheet)
                row_count = sheet_content.nrows
                i = 0

                for r in range(row_count-1):
                    storey_num = int(sheet_content.cell(r + 1, 0).value)
                    axis = sheet_content.cell(r + 1, 1).value
                    ele_bottom = float(sheet_content.cell(r + 1, 2).value)
                    storey_height = int(sheet_content.cell(r + 1, 3).value)
                    db_low = int(sheet_content.cell(r + 1, 4).value)
                    db_up = int(sheet_content.cell(r + 1, 5).value)
                    tf_low = int(sheet_content.cell(r + 1, 6).value)
                    tf_up = int(sheet_content.cell(r + 1, 7).value)
                    wc_l = int(sheet_content.cell(r + 1, 8).value)
                    wc_r = int(sheet_content.cell(r + 1, 9).value)
                    ec_l = int(sheet_content.cell(r + 1, 10).value)
                    ec_r = int(sheet_content.cell(r + 1, 11).value)
                    nby = int(sheet_content.cell(r + 1, 12).value)
                    core_mat = sheet_content.cell(r + 1, 13).value
                    config_type = sheet_content.cell(r + 1, 14).value
                    span = sheet_content.cell(r + 1, 15).value
                    # structure_type = sheet_content.cell(r + 1, 16).value

                    if core_mat == "Q235":
                        tc, w, joint_form, joint_mat = self.initial_design(nby)
                    else:
                        tc, w, joint_form, joint_mat = "20,25,30,35,", '', '十字', core_mat
                    core_form = joint_form

                    # 插入框架数据到sqlite数据表
                    if i == 0:
                        cur.execute("insert into structure_summary (所在轴线,结构类型,减震类型,跨距（mm）,底层标高（m）) "
                                    "values(?,?,?,?,?)", (axis, structure_type, "屈曲约束支撑", span, ele_bottom))
                    i += 1

                    if structure_type == "钢筋混凝土结构":
                        embed_form = sheet_content.cell(r + 1, 17).value
                    else:
                        embed_form = "无"

                    # 插入楼层数据到sqlite数据表
                    cur.execute("insert into " + table_input +
                                " (层号,层高（mm）,下梁高（mm）,上梁高（mm）,下层板厚（mm）,上层板厚（mm）,左柱宽（mm）,右柱宽（mm）,"
                                "左柱偏心（mm）,右柱偏心（mm）,等效截面积（mm²）,屈服承载力（kN）,接头强度系数,外观限宽（mm）,外观限高（mm）,"
                                "预埋件形式,外观形状,刚度匹配,BRB类型,布置形式,接头材料,芯板材料,接头形式,芯板形式,连接形式,芯板厚度（mm）,"
                                "套筒厚度（mm）,所在轴线) values " + "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                (storey_num, storey_height, db_low, db_up, tf_low, tf_up, wc_l, wc_r, ec_l, ec_r, 0, nby,
                                 1.2, w, w, embed_form, "矩形", "不考虑", "耗能型", config_type, joint_mat, core_mat, joint_form,
                                 core_form, "焊接", tc, "6,8,10,", axis))

                    if structure_type == "钢筋混凝土结构":
                        embed_height = sheet_content.cell(r + 1, 18).value
                        con_bm = sheet_content.cell(r + 1, 19).value
                        con_col = sheet_content.cell(r + 1, 20).value

                        # 插入预埋件数据到sqlite数据表
                        # 创建预埋件信息表
                        if embed_form == "开缝H钢":
                            # 预埋件高度计算
                            if embed_height == "通高":
                                if config_type == "人字":
                                    h1_l, h1_r, h2_l, h2_r, h_c = db_low, db_low, wc_l, wc_r, db_up
                                elif config_type == "V字":
                                    h1_l, h1_r, h2_l, h2_r, h_c = db_up, db_up, wc_l, wc_r, db_low
                                elif config_type == "/型":
                                    h1_l, h1_r, h2_l, h2_r, h_c = db_low, db_up, wc_l, wc_r, 0
                                else:
                                    h1_l, h1_r, h2_l, h2_r, h_c = db_up, db_low, wc_l, wc_r, 0
                            else:
                                if config_type == "人字" or config_type == "V字":
                                    h1_l, h1_r, h2_l, h2_r, h_c = int(embed_height), int(embed_height), int(embed_height), \
                                                                  int(embed_height), int(embed_height)
                                else:
                                    h1_l, h1_r, h2_l, h2_r, h_c = int(embed_height), int(embed_height), int(embed_height), \
                                                                  int(embed_height), 0
                            if nby < 3000:
                                web_form = "单腹板"
                                b1, b2, b3, t1, t2, t3, c, d = 200, 70, 100, 20, 20, 10, 30, 0
                            elif nby < 4000:
                                web_form = "单腹板"
                                b1, b2, b3, t1, t2, t3, c, d = 200, 70, 100, 20, 30, 15, 30, 0
                            elif nby < 5000:
                                web_form = "单腹板"
                                b1, b2, b3, t1, t2, t3, c, d = 200, 70, 100, 20, 35, 20, 30, 0
                            elif nby < 6000:
                                web_form = "单腹板"
                                b1, b2, b3, t1, t2, t3, c, d = 200, 70, 100, 20, 40, 20, 30, 0
                            elif nby < 7000:
                                web_form = "单腹板"
                                b1, b2, b3, t1, t2, t3, c, d = 200, 70, 100, 25, 45, 25, 30, 0
                            elif nby < 8000:
                                web_form = "单腹板"
                                b1, b2, b3, t1, t2, t3, c, d = 200, 70, 100, 25, 50, 25, 30, 0
                            else:
                                web_form = "双腹板"
                                b1, b2, b3, t1, t2, t3, c, d = 200, 70, 100, 20, 20, 10, 30, 0

                            cur.execute("insert into embed_steel_info(层号,钢板材料,腹板形式,栓钉直径,梁砼,柱砼,b1,b2,b3,t1,t2,t3,c,"
                                        "d,h1_l,h2_l,h_c,h1_r,h2_r,梁左共用,梁右共用,梁中共用,柱左共用,柱右共用,所在轴线) values "
                                        "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                        (storey_num, 'Q345', web_form, 19, con_bm, con_col, b1, b2, b3, t1, t2, t3, c, d,
                                         h1_l, h2_l, h_c, h1_r, h2_r, 0, 0, 0, 0, 0, axis))
                        else:
                            cur.execute("insert into embed_rebar_info(层号,锚板材料,锚筋材料,锚筋直径,梁砼,柱砼,锚筋排数,锚板厚度,"
                                        "锚筋形状系数,锚板弯曲变形系数, 锚筋层数影响系数,b,b1,c,c1,b_,la,梁左共用,梁右共用,梁中共用,"
                                        "柱左共用,柱右共用,所在轴线) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                        (storey_num, 'Q345', 'HRB400', 20, con_bm, con_col, 3, 20, 0.85, 0.85, 65, 120, 60,
                                         40, 250, 650, 0, 0, 0, 0, 0, 0, axis))

            except Exception as e:
                print(e)
                print("出错表格：%s" % worksheet)
                continue

        conn.commit()
        cur.close()
        conn.close()
        self.close()
        self.import_signal.emit(self.pro_name, self.pro_type, self.path)

    def excel_path(self):
        file_name, flt = QFileDialog.getOpenFileName(self, "打开文件", self.path, "Excel file(*.xls)")
        self.excel_dir_le.setText(file_name)

    def initial_design(self, nby):
        """
        BRB参数初步设计
        :param nby:
        :return:
        """
        conn = sqlite3.connect("brb_data.db")
        cur = conn.cursor()
        cur.execute("select * from 'brb_initial' where nby>(?) and nby<=(?)",
                    (math.ceil((nby-500)/500)*500, math.ceil(nby/500)*500))
        res = cur.fetchone()
        if res:
            tc = res[1]
            w = res[2]
            joint_form = res[3]
            joint_mat = res[4]
        else:
            tc = "60,65,70,75,80,"
            w = ''
            joint_form = '工字'
            joint_mat = 'Q345'

        return tc, w, joint_form, joint_mat

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = ImportExcel()
    win.show()
    sys.exit(app.exec_())
