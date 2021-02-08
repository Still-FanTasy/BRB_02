import re
import sqlite3
import sys

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QTableWidgetItem, QTableWidget
from Resource.UI_data_select import Ui_Form
from data_summary import DataSummarize


class DataSelect(QWidget, Ui_Form):
    signal = pyqtSignal(str)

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
                count_item = QTableWidgetItem("1")
                self.tableWidget.setItem(i, 0, axis_item)
                self.tableWidget.setItem(i, 1, type_item)
                self.tableWidget.setItem(i, 2, count_item)
                i += 1
            cur.close()
            conn.close()

    def data_to_summarize(self):
        """汇总数据"""
        self.signal.emit(self.path)
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        # cur.execute("select name from sqlite_master where type = 'table'")
        # table_list = cur.fetchall()
        # for name_list in table_list:
        #     for table_name in name_list:
        if self.pro_type == "BRB设计（仅产品）":
            cur.execute("select BRB编号,屈服承载力（kN）,长度（mm）,外观形状,接头形式,接头材料,芯板形式,芯板材料,"
                        "tc,tst,th, w, d, wj, dj, wc, dc, ls, ln, lt, lx, lc, lst, "
                        "wei_steel, wei_con, wei_total, price from input_brb i left join output_brb o on "
                        "i.BRB编号=o.brb_num")
            brb_list = cur.fetchall()
            brb_class = len(brb_list)
            brb_table = QTableWidget()
            brb_table.setRowCount(brb_class)
            brb_table.setColumnCount(28)
            head_brb = ["BRB编号", "Nby（kN）", "长度（mm）", "外观形状", "接头形式", "接头材料","芯板形式", "芯板材料",
                        "tc（mm）", "tst（mm）", "th（mm）", "W（mm）", "D（mm）", "Wj（mm）", "Dj（mm）", "Wc（mm）",
                        "Dc（mm）", "Ls（mm）", "Ln（mm）", "Lx（mm）", "Lt（mm）", "Lc（mm）","Lst（mm）",
                        "BRB用钢量（kg）", "BRB填充料（kg）", "BRB总重（kg）", "BRB造价（元）", "数量"]
            brb_table.setHorizontalHeaderLabels(head_brb)
            self.data_sum.tabWidget.addTab(brb_table, "BRB信息表")
            i = 0
            for item in brb_list:
                brb_num = item[0]
                nby = item[1]
                l_brb = item[2]
                out_look = item[3]
                joint_form = item[4]
                joint_mat = item[5]
                core_form = item[6]
                core_mat = item[7]
                tc = item[8]
                tst = item[9]
                th = item[10]
                w = item[11]
                d = item[12]
                wj = item[13]
                dj = item[14]
                wc = item[15]
                dc = item[16]
                ls = item[17]
                ln = item[18]
                lx = item[19]
                lt = item[20]
                lc = item[21]
                lst = item[22]
                wei_stl = item[23]
                wei_con = item[24]
                wei_total = item[25]
                price = item[26]
                brb_count = self.tableWidget.item(i, 1).text()
                item_brb_num = QTableWidgetItem(brb_num)
                item_nby = QTableWidgetItem(str(nby))
                item_l_brb = QTableWidgetItem(str(l_brb))
                item_outlook = QTableWidgetItem(out_look)
                item_joint_form = QTableWidgetItem(joint_form)
                item_joint_mat = QTableWidgetItem(joint_mat)
                item_core_form = QTableWidgetItem(core_form)
                item_core_mat = QTableWidgetItem(core_mat)
                item_tc = QTableWidgetItem(str(tc))
                item_tst = QTableWidgetItem(str(tst))
                item_th = QTableWidgetItem(str(th))
                item_w = QTableWidgetItem(str(w))
                item_d = QTableWidgetItem(str(d))
                item_wj = QTableWidgetItem(str(wj))
                item_dj = QTableWidgetItem(str(dj))
                item_wc = QTableWidgetItem(str(wc))
                item_dc = QTableWidgetItem(str(dc))
                item_ls = QTableWidgetItem(str(ls))
                item_ln = QTableWidgetItem(str(ln))
                item_lx = QTableWidgetItem(str(lx))
                item_lt = QTableWidgetItem(str(lt))
                item_lc = QTableWidgetItem(str(lc))
                item_lst = QTableWidgetItem(str(lst))
                item_wei_stl = QTableWidgetItem(str(wei_stl))
                item_wei_con = QTableWidgetItem(str(wei_con))
                item_wei_tol = QTableWidgetItem(str(wei_total))
                item_price_brb = QTableWidgetItem(str(price))
                item_count_brb = QTableWidgetItem(brb_count)
                brb_table.setItem(i, 0, item_brb_num)
                brb_table.setItem(i, 1, item_nby)
                brb_table.setItem(i, 2, item_l_brb)
                brb_table.setItem(i, 3, item_outlook)
                brb_table.setItem(i, 4, item_joint_form)
                brb_table.setItem(i, 5, item_joint_mat)
                brb_table.setItem(i, 6, item_core_form)
                brb_table.setItem(i, 7, item_core_mat)
                brb_table.setItem(i, 8, item_tc)
                brb_table.setItem(i, 9, item_tst)
                brb_table.setItem(i, 10, item_th)
                brb_table.setItem(i, 11, item_w)
                brb_table.setItem(i, 12, item_d)
                brb_table.setItem(i, 13, item_wj)
                brb_table.setItem(i, 14, item_dj)
                brb_table.setItem(i, 15, item_wc)
                brb_table.setItem(i, 16, item_dc)
                brb_table.setItem(i, 17, item_ls)
                brb_table.setItem(i, 18, item_ln)
                brb_table.setItem(i, 19, item_lx)
                brb_table.setItem(i, 20, item_lt)
                brb_table.setItem(i, 21, item_lc)
                brb_table.setItem(i, 22, item_lst)
                brb_table.setItem(i, 23, item_wei_stl)
                brb_table.setItem(i, 24, item_wei_con)
                brb_table.setItem(i, 25, item_wei_tol)
                brb_table.setItem(i, 26, item_price_brb)
                brb_table.setItem(i, 27, item_count_brb)
                i += 1
        else:
            cur.execute("select 所在轴线, 结构类型 from structure_summary")
            frame_list = cur.fetchall()
            i = 0
            input_lis = []
            con_output_lis = []
            steel_output_lis = []
            for item in frame_list:
                axis = item[0]
                structure_type = item[1]
                i += 1
                table_input = "input_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                input_lis.append(table_input)
                if structure_type == "钢筋混凝土结构":
                    table_output = "con_output_" + '_'.join(re.split('[-*]', axis))
                    con_output_lis.append(table_output)
                else:
                    table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))
                    steel_output_lis.append(table_output)
            # 合并所有结果表
            cur.execute("drop table if exists input_summary")
            for j in range(len(input_lis)):
                if j == 0:
                    cur.execute("create table input_summary as select * from " + input_lis[j])
                else:
                    cur.execute("insert into input_summary select * from " + input_lis[j])
                    conn.commit()
            cur.execute("drop table if exists con_output_summary")
            for k in range(len(con_output_lis)):
                if "con_output" in con_output_lis[k]:
                    if k == 0:
                        cur.execute("create table con_output_summary as select * from " + con_output_lis[k])
                    else:
                        cur.execute("insert into con_output_summary select * from " + con_output_lis[k])
                        conn.commit()
            cur.execute("drop table if exists steel_output_summary")
            for l in range(len(steel_output_lis)):
                if "steel_output" in steel_output_lis[l]:
                    if l == 0:
                        cur.execute("create table steel_output_summary as select * from " + steel_output_lis[l])
                    else:
                        cur.execute("insert into steel_output_summary select * from " + steel_output_lis[l])
                        conn.commit()
            # 合并统计同类数据
            if con_output_lis:
                # BRB汇总
                sql1 = "select Nby（kN）,BRB长度（mm）,外观形状,接头形式,接头材料,芯板形式,芯板材料,tc（mm）,tst（mm）,th（mm）," \
                       "W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）,Ls（mm）,Ln（mm）,Lx（mm）," \
                       "Lt（mm）,Lc（mm）,Lst（mm）,BRB用钢量（kg）,BRB填充料（kg）,BRB总重（kg）,sum(数量)," \
                       "avg(节点板重量（kg）),avg(预埋件重量（kg）),BRB造价（元）,avg(节点板造价（元）)," \
                       "avg(预埋件造价（元）) from con_output_summary o left join input_summary i on " \
                       "o.所在轴线=i.所在轴线 and o.层号=i.层号 group by Nby（kN）,BRB长度（mm）,接头形式,芯板形式," \
                       "tc（mm）,tst（mm）,th（mm）,W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）," \
                       "Ls（mm）,Ln（mm）,Lx（mm）,Lt（mm）,Lc（mm）,BRB造价（元） order by Nby（kN）," \
                       "BRB长度（mm）,接头形式,芯板形式"
                sql1_ = "create table brb_con_summary as select Nby（kN）,BRB长度（mm）,外观形状,接头形式,接头材料,芯板形式,芯板材料," \
                        "tc（mm）,tst（mm）,th（mm）,W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）," \
                        "Ls（mm）,Ln（mm）,Lx（mm）,Lt（mm）,Lc（mm）,Lst（mm）,BRB用钢量（kg）,BRB填充料（kg）," \
                        "BRB总重（kg）,sum(数量),avg(节点板重量（kg）),avg(预埋件重量（kg）),BRB造价（元）," \
                        "avg(节点板造价（元）),avg(预埋件造价（元）) from con_output_summary o left join " \
                        "input_summary i on o.所在轴线=i.所在轴线 and o.层号=i.层号 group by Nby（kN）," \
                        "BRB长度（mm）,接头形式,芯板形式,tc（mm）,tst（mm）,th（mm）,W（mm）,D（mm）,Wj（mm）," \
                        "Dj（mm）,Wc（mm）,Dc（mm）,Ls（mm）,Ln（mm）,Lx（mm）,Lt（mm）,Lc（mm）,BRB造价（元） " \
                        "order by Nby（kN）,BRB长度（mm）,接头形式,芯板形式"
                cur.execute(sql1)
                con_output_select = cur.fetchall()
                cur.execute("drop table if exists brb_con_sum")
                cur.execute(sql1_)
                brb_con_table = QTableWidget()
                self.data_sum.tabWidget.addTab(brb_con_table, "BRB信息表（C）")

                brb_con_table.setRowCount(len(con_output_select))
                cur.execute("alter table brb_con_summary add column BRB编号 varchar")
                # 节点板汇总
                sql2 = "create table gusset_con_sum as select tc（mm）,tsf（mm）,Wsf（mm）," \
                       "lgh_l（mm）,lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）,l_rib_l,接头形式,Wj（mm）,Dj（mm） from con_output_summary o " \
                       "left join input_summary i on o.所在轴线=i.所在轴线 and o.层号=i.层号 group by tc（mm）," \
                       "tsf（mm）,Wsf（mm）,lgh_l（mm）,lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）,l_rib_l,接头形式,Wj（mm）," \
                       "Dj（mm）"
                cur.execute("drop table if exists gusset_con_sum")
                cur.execute(sql2)
                sql3 = "insert into gusset_con_sum select tc（mm）,tsf（mm）,Wsf（mm）,lgh_r（mm）,lgv_r（mm）," \
                       "lsfh_r（mm）,lsfv_r（mm）,l_rib_r,接头形式,Wj（mm）,Dj（mm） from con_output_summary o left join input_summary i " \
                       "on o.所在轴线=i.所在轴线 and o.层号=i.层号 group by tc（mm）,tsf（mm）," \
                       "Wsf（mm）,lgh_r（mm）,lgv_r（mm）,lsfh_r（mm）,lsfv_r（mm）,l_rib_r,接头形式,Wj（mm）,Dj（mm）"
                cur.execute(sql3)
                conn.commit()

                cur.execute("drop table if exists gusset_con_summary")
                cur.execute("create table gusset_con_summary(编号 varchar, tc int ,tsf int, Wsf int,lgh int,"
                            "lgv int,lsfh int,lsfv int,l_rib int,接头形式 varchar,wj int,dj int,位置 varchar)")
                conn.commit()
                cur.execute("insert into gusset_con_summary (tc,tsf, Wsf,lgh,lgv,lsfh,lsfv,l_rib,接头形式,wj,dj) select "
                            "tc（mm）,tsf（mm）, Wsf（mm）,lgh_l（mm）,lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）,l_rib_l,"
                            "接头形式,Wj（mm）,Dj（mm） from gusset_con_sum group by tc（mm）,tsf（mm）,Wsf（mm）,lgh_l（mm）,lgv_l（mm）,"
                            "lsfh_l（mm）,lsfv_l（mm）,l_rib_l,接头形式,Wj（mm）,Dj（mm）")
                conn.commit()
                cur.execute("select count(*) from gusset_con_summary")
                corner_gusset_count = cur.fetchone()[0]

                sql4 = "insert into gusset_con_summary (tc,tsf, Wsf,lgh,lgv,lsfh,lsfv,l_rib,接头形式,wj,dj) select " \
                       "tc（mm）,tsf（mm）,Wsf（mm）,lgh_c（mm）,lgv_c（mm）,lsfh_c（mm）,lsfv_c（mm）,l_rib_c," \
                       "接头形式,Wj（mm）,Dj（mm） from con_output_summary o left join input_summary i " \
                       "on o.所在轴线=i.所在轴线 and o.层号=i.层号  where lgh_c（mm）!='' group by tc（mm）,tsf（mm）,Wsf（mm）,lgh_c（mm）," \
                       "lgv_c（mm）,lsfh_c（mm）,lsfv_c（mm）,l_rib_c,接头形式,Wj（mm）,Dj（mm）"
                cur.execute(sql4)
                conn.commit()
                cur.execute("select count(*) from gusset_con_summary")
                total_gusset_count = cur.fetchone()[0]
                cur.execute("drop table gusset_con_sum")

                for a in range(1, total_gusset_count + 1):
                    jdb_id = "JD-" + str(a)
                    cur.execute("update gusset_con_summary set 编号=(?) where ROWID=(?)", (jdb_id, a))
                    if a <= corner_gusset_count:
                        cur.execute("update gusset_con_summary set 位置=(?) where ROWID=(?)", ("角部", a))
                    else:
                        cur.execute("update gusset_con_summary set 位置=(?) where ROWID=(?)", ("中部", a))
                    a += 1
                    conn.commit()

                # 预埋件汇总
                cur.execute("select count(*) from sqlite_master where type='table' and name='embed_steel_info'")
                embed_stl_count = cur.fetchone()[0]
                cur.execute("select count(*) from sqlite_master where type='table' and name='embed_rebar_info'")
                embed_rba_count = cur.fetchone()[0]
                if embed_stl_count == 1:
                    sql6 = "create table embed_stl_sum as select lem1_l（mm）,b1, b2, b3, t1, t2, t3, c, d, " \
                           "h1_l,预埋件形式,梁左共用 from con_output_summary o left join embed_steel_info s on o.所在轴线=s.所在轴线 " \
                           "and o.层号=s.层号 left join input_summary i on s.所在轴线=i.所在轴线 and s.层号=i.层号 " \
                           "where i.预埋件形式=(?) group by lem1_l（mm）,b1, b2, b3, t1, t2, t3, " \
                           "c, d, h1_l,梁左共用 order by lem1_l（mm）"
                    sql7 = "insert into embed_stl_sum select lem2_l（mm）,b1, b2, b3, t1, t2, t3, c, d, " \
                           "h2_l,预埋件形式,柱左共用 from con_output_summary o left join embed_steel_info s on o.所在轴线=s.所在轴线 " \
                           "and o.层号=s.层号 left join input_summary i on s.所在轴线=i.所在轴线 and s.层号=i.层号 " \
                           "where i.预埋件形式=(?) group by lem2_l（mm）,b1, b2, b3, t1, t2, t3, " \
                           "c, d, h2_l,柱左共用 order by lem2_l（mm）"
                    sql8 = "insert into embed_stl_sum select lem1_r（mm）,b1, b2, b3, t1, t2, t3, c, d, " \
                           "h1_r,预埋件形式,梁右共用 from con_output_summary o left join embed_steel_info s on o.所在轴线=s.所在轴线 " \
                           "and o.层号=s.层号 left join input_summary i on s.所在轴线=i.所在轴线 and s.层号=i.层号 " \
                           "where i.预埋件形式=(?) group by lem1_r（mm）,b1, b2, b3, t1, t2, t3, " \
                           "c, d, h1_r,梁右共用 order by lem1_r（mm）"
                    sql9 = "insert into embed_stl_sum select lem2_r（mm）,b1, b2, b3, t1, t2, t3, c, d, " \
                           "h2_r,预埋件形式,柱右共用 from con_output_summary o left join embed_steel_info s on o.所在轴线=s.所在轴线 " \
                           "and o.层号=s.层号 left join input_summary i on s.所在轴线=i.所在轴线 and s.层号=i.层号 " \
                           "where i.预埋件形式=(?) group by lem2_r（mm）,b1, b2, b3, t1, t2, t3, " \
                           "c, d, h2_r,柱右共用 order by lem2_r（mm）"
                    sql10 = "insert into embed_stl_sum select lem_c（mm）,b1, b2, b3, t1, t2, t3, c, d, " \
                            "h_c,预埋件形式,梁中共用 from con_output_summary o left join embed_steel_info s on o.所在轴线=s.所在轴线 " \
                            "and o.层号=s.层号 left join input_summary i on s.所在轴线=i.所在轴线 and s.层号=i.层号 " \
                            "where i.预埋件形式=(?) and lem_c（mm）!='' group by lem_c（mm）,b1, b2, b3, t1, t2, t3, " \
                            "c, d, h_c,梁中共用 order by lem_c（mm）"
                    sql11 = "create table embed_stl_summary as select * from embed_stl_sum group by lem1_l（mm）," \
                            "b1, b2, b3, t1, t2, t3, c, d, h1_l,梁左共用 order by lem1_l（mm）"
                    cur.execute(sql6, ["开缝H钢"])
                    cur.execute(sql7, ["开缝H钢"])
                    conn.commit()
                    cur.execute(sql8, ["开缝H钢"])
                    conn.commit()
                    cur.execute(sql9, ["开缝H钢"])
                    conn.commit()
                    cur.execute(sql10, ["开缝H钢"])
                    conn.commit()
                    cur.execute(sql11)
                    cur.execute("select count(*) from embed_stl_summary")
                    embed_count = cur.fetchone()[0]
                    cur.execute("alter table embed_stl_summary add column 编号 varchar")
                    for b in range(1, embed_count + 1):
                        ymj_id = "YMJ-S-" + str(b)
                        cur.execute("update embed_stl_summary set 编号=(?) where rowid=(?)", (ymj_id, b))
                        b += 1
                        conn.commit()
                    cur.execute("drop table embed_stl_sum")
                    cur.execute("create table embed_stl_sum(编号 varchar,预埋件形式 varchar,lem int,b1 int, b2 int, b3 int, "
                                "t1 int, t2 int, t3 int, c int, d int, h int, 共用 int)")
                    cur.execute("insert into embed_stl_sum select 编号,预埋件形式,lem1_l（mm）,b1, b2, b3,t1, t2, "
                                "t3, c, d, h1_l,梁左共用 from embed_stl_summary")
                    conn.commit()
                    cur.execute("drop table embed_stl_summary")
                    # 将预埋件信息写到表格控件中
                    cur.execute("select * from embed_stl_sum")
                    embed_stl_select = cur.fetchall()
                    embed_stl_table = QTableWidget()
                    embed_stl_table.setRowCount(len(embed_stl_select))
                    embed_stl_table.setColumnCount(13)
                    head_embed_stl = ["编号", "形式", "长度（mm）", "b1（mm）", "b2（mm）", "b3（mm）",
                                      "t1（mm）", "t2（mm）", "t3（mm）", "c（mm）", "d（mm）", "h（mm）","共用"]
                    embed_stl_table.setHorizontalHeaderLabels(head_embed_stl)
                    self.data_sum.tabWidget.addTab(embed_stl_table, "预埋件（H钢）信息表")
                    n = 0
                    for embed_stl in embed_stl_select:
                        id = embed_stl[0]
                        form = embed_stl[1]
                        lem = embed_stl[2]
                        b1 = embed_stl[3]
                        b2 = embed_stl[4]
                        b3 = embed_stl[5]
                        t1 = embed_stl[6]
                        t2 = embed_stl[7]
                        t3 = embed_stl[8]
                        c = embed_stl[9]
                        d = embed_stl[10]
                        h = embed_stl[11]
                        share = embed_stl[12]
                        if share == 0:
                            share_ = "否"
                        else:
                            share_ = "是"
                        item_id = QTableWidgetItem(id)
                        item_form = QTableWidgetItem(form)
                        item_lem = QTableWidgetItem(str(lem))
                        item_b1 = QTableWidgetItem(str(b1))
                        item_b2 = QTableWidgetItem(str(b2))
                        item_b3 = QTableWidgetItem(str(b3))
                        item_t1 = QTableWidgetItem(str(t1))
                        item_t2 = QTableWidgetItem(str(t2))
                        item_t3 = QTableWidgetItem(str(t3))
                        item_c = QTableWidgetItem(str(c))
                        item_d = QTableWidgetItem(str(d))
                        item_h = QTableWidgetItem(str(h))
                        item_share = QTableWidgetItem(share_)
                        embed_stl_table.setItem(n, 0, item_id)
                        embed_stl_table.setItem(n, 1, item_form)
                        embed_stl_table.setItem(n, 2, item_lem)
                        embed_stl_table.setItem(n, 3, item_b1)
                        embed_stl_table.setItem(n, 4, item_b2)
                        embed_stl_table.setItem(n, 5, item_b3)
                        embed_stl_table.setItem(n, 6, item_t1)
                        embed_stl_table.setItem(n, 7, item_t2)
                        embed_stl_table.setItem(n, 8, item_t3)
                        embed_stl_table.setItem(n, 9, item_c)
                        embed_stl_table.setItem(n, 10, item_d)
                        embed_stl_table.setItem(n, 11, item_h)
                        embed_stl_table.setItem(n, 12, item_share)
                        n += 1
                if embed_rba_count == 1:
                    sql6 = "create table embed_rba_sum as select lem1_l（mm）,锚筋直径,锚板厚度,b,b1,c,c1," \
                           "b_,la,预埋件形式,梁左共用 from con_output_summary o left join embed_rebar_info " \
                           "s on o.所在轴线=s.所在轴线 and o.层号=s.层号 left join input_summary i on " \
                           "s.所在轴线=i.所在轴线 and s.层号=i.层号 where i.预埋件形式=(?)  group by lem1_l（mm）,锚板材料," \
                           "锚筋材料,锚筋直径,锚板厚度,b,b1,c,c1,b_,la,梁左共用 order by lem1_l（mm）"
                    sql7 = "insert into embed_rba_sum select lem2_l（mm）,锚筋直径,锚板厚度,b,b1,c,c1," \
                           "b_,la,预埋件形式,柱左共用 from con_output_summary o left join embed_rebar_info s on o.所在轴线=s.所在轴线 " \
                           "and o.层号=s.层号 left join input_summary i on s.所在轴线=i.所在轴线 and s.层号=i.层号 " \
                           "where i.预埋件形式=(?) group by lem2_l（mm）,锚筋直径,锚板厚度,b,b1,c," \
                           "c1,b_,la,柱左共用 order by lem2_l（mm）"
                    sql8 = "insert into embed_rba_sum select lem1_r（mm）,锚筋直径,锚板厚度,b,b1,c,c1," \
                           "b_,la,预埋件形式,梁右共用 from con_output_summary o left join embed_rebar_info s on o.所在轴线=s.所在轴线 " \
                           "and o.层号=s.层号 left join input_summary i on s.所在轴线=i.所在轴线 and s.层号=i.层号 " \
                           "where i.预埋件形式=(?) group by lem1_r（mm）,锚筋直径,锚板厚度,b,b1,c," \
                           "c1,b_,la,柱右共用 order by lem1_r（mm）"
                    sql9 = "insert into embed_rba_sum select lem2_r（mm）,锚筋直径,锚板厚度,b,b1,c,c1," \
                           "b_,la,预埋件形式,柱右共用 from con_output_summary o left join embed_rebar_info s on o.所在轴线=s.所在轴线 " \
                           "and o.层号=s.层号 left join input_summary i on s.所在轴线=i.所在轴线 and s.层号=i.层号 " \
                           "where i.预埋件形式=(?) group by lem2_r（mm）,锚筋直径,锚板厚度,b,b1,c," \
                           "c1,b_,la,柱右共用 order by lem2_r（mm）"
                    sql10 = "insert into embed_rba_sum select lem_c（mm）,锚筋直径,锚板厚度,b,b1,c,c1," \
                            "b_,la,预埋件形式,梁中共用 from con_output_summary o left join embed_rebar_info s on o.所在轴线=s.所在轴线 " \
                            "and o.层号=s.层号 left join input_summary i on s.所在轴线=i.所在轴线 and s.层号=i.层号 " \
                            "where i.预埋件形式=(?) group by lem_c（mm）,锚筋直径,锚板厚度,b,b1,c," \
                            "c1,b_,la,梁中共用 order by lem_c（mm）"
                    sql11 = "create table embed_rba_summary as select * from embed_rba_sum group by " \
                            "lem1_l（mm）,锚筋直径,锚板厚度,b,b1,c,c1,b_,la,梁左共用 order by lem1_l（mm）"
                    cur.execute(sql6, ["预埋锚筋"])
                    cur.execute(sql7, ["预埋锚筋"])
                    conn.commit()
                    cur.execute(sql8, ["预埋锚筋"])
                    conn.commit()
                    cur.execute(sql9, ["预埋锚筋"])
                    conn.commit()
                    cur.execute(sql10, ["预埋锚筋"])
                    conn.commit()
                    cur.execute(sql11)
                    cur.execute("select count(*) from embed_rba_summary")
                    embed_count = cur.fetchone()[0]
                    cur.execute("alter table embed_rba_summary add column 编号 varchar")
                    for c in range(1, embed_count + 1):
                        ymj_id = "YMJ-R-" + str(c)
                        cur.execute("update embed_rba_summary set 编号=(?) where rowid=(?)", (ymj_id, c))
                        c += 1
                        conn.commit()
                    cur.execute("drop table embed_rba_sum")
                    cur.execute("create table embed_rba_sum(编号 varchar, 预埋件形式 varchar,锚筋直径 int,"
                                "锚板厚度 int,lem int,b int,b1 int,c int,c1 int,b_ int,la int,共用 int)")
                    cur.execute("insert into embed_rba_sum select 编号,预埋件形式,锚筋直径,锚板厚度,"
                                "lem1_l（mm）,b,b1,c,c1,b_,la,梁左共用 from embed_rba_summary")
                    conn.commit()
                    cur.execute("drop table embed_rba_summary")
                    # 将汇总信息写到表格控件中
                    cur.execute("select * from embed_rba_sum")
                    embed_rba_select = cur.fetchall()
                    embed_rba_table = QTableWidget()
                    embed_rba_table.setRowCount(len(embed_rba_select))
                    embed_rba_table.setColumnCount(12)
                    head_embed_rba = ["编号", "形式", "d（mm）", "t（mm）", "长度（mm）", "b（mm）",
                                      "b1（mm）", "c（mm）", "c1（mm）", "B（mm）", "la（mm）","共用"]
                    embed_rba_table.setHorizontalHeaderLabels(head_embed_rba)
                    self.data_sum.tabWidget.addTab(embed_rba_table, "预埋件（锚筋）信息表")
                    n = 0
                    for embed_rba in embed_rba_select:
                        id = embed_rba[0]
                        form = embed_rba[1]
                        dim_rebar = embed_rba[2]
                        t = embed_rba[3]
                        lem = embed_rba[4]
                        b = embed_rba[5]
                        b1 = embed_rba[6]
                        c = embed_rba[7]
                        c1 = embed_rba[8]
                        b_ = embed_rba[9]
                        la = embed_rba[10]
                        share = embed_rba[11]
                        if share == 0:
                            share_ = "否"
                        else:
                            share_ = "是"
                        item_id = QTableWidgetItem(id)
                        item_form = QTableWidgetItem(form)
                        item_dim_rebar = QTableWidgetItem(str(dim_rebar))
                        item_t = QTableWidgetItem(str(t))
                        item_lem = QTableWidgetItem(str(lem))
                        item_b = QTableWidgetItem(str(b))
                        item_b1 = QTableWidgetItem(str(b1))
                        item_c = QTableWidgetItem(str(c))
                        item_c1 = QTableWidgetItem(str(c1))
                        item_b_ = QTableWidgetItem(str(b_))
                        item_la = QTableWidgetItem(str(la))
                        item_share = QTableWidgetItem(share_)
                        embed_rba_table.setItem(n, 0, item_id)
                        embed_rba_table.setItem(n, 1, item_form)
                        embed_rba_table.setItem(n, 2, item_dim_rebar)
                        embed_rba_table.setItem(n, 3, item_t)
                        embed_rba_table.setItem(n, 4, item_lem)
                        embed_rba_table.setItem(n, 5, item_b)
                        embed_rba_table.setItem(n, 6, item_b1)
                        embed_rba_table.setItem(n, 7, item_c)
                        embed_rba_table.setItem(n, 8, item_c1)
                        embed_rba_table.setItem(n, 9, item_b_)
                        embed_rba_table.setItem(n, 10, item_la)
                        embed_rba_table.setItem(n, 11, item_share)
                        n += 1

                # 将汇总的BRB信息写到控件中
                m, n = 1, 0
                brb_con_table.setColumnCount(32)
                head_brb = ["BRB编号", "Nby（kN）", "长度（mm）","外观形状", "接头形式", "接头材料","芯板形式",
                            "芯板材料", "tc（mm）","tst（mm）", "th（mm）", "W（mm）", "D（mm）", "Wj（mm）",
                            "Dj（mm）", "Wc（mm）","Dc（mm）", "Ls（mm）", "Ln（mm）", "Lx（mm）", "Lt（mm）",
                            "Lc（mm）","Lst（mm）","BRB用钢量（kg）", "BRB填充料（kg）", "BRB总重（kg）", "数量",
                            "节点板总重（kg）","预埋件总重（kg）", "BRB造价（元）", "节点板造价（元）", "预埋件造价（元）"]
                brb_con_table.setHorizontalHeaderLabels(head_brb)
                for output in con_output_select:
                    brb_num = "BRB-" + str(m)
                    cur.execute("update brb_con_summary set BRB编号=(?) where rowid=(?)", (brb_num, m))
                    conn.commit()
                    nby = output[0]
                    l_brb = output[1]
                    outlook = output[2]
                    joint_form = output[3]
                    joint_mat = output[4]
                    core_form = output[5]
                    core_mat = output[6]
                    tc = output[7]
                    tst = output[8]
                    th = output[9]
                    w = output[10]
                    d = output[11]
                    wj = output[12]
                    dj = output[13]
                    wc = output[14]
                    dc = output[15]
                    ls = output[16]
                    ln = output[17]
                    lx = output[18]
                    lt = output[19]
                    lc = output[20]
                    lst = output[21]
                    wei_stl = output[22]
                    wei_con = output[23]
                    wei_tol = output[24]
                    count_brb = output[25]
                    wei_gusset = output[26]
                    wei_embed = output[27]
                    price_brb = output[28]
                    price_gusset = output[29]
                    price_embed = output[30]
                    m += 1
                    item_brb_num = QTableWidgetItem(brb_num)
                    item_nby = QTableWidgetItem(str(nby))
                    item_l_brb = QTableWidgetItem(str(l_brb))
                    item_outlook = QTableWidgetItem(outlook)
                    item_joint_form = QTableWidgetItem(joint_form)
                    item_joint_mat = QTableWidgetItem(joint_mat)
                    item_core_form = QTableWidgetItem(core_form)
                    item_core_mat = QTableWidgetItem(core_mat)
                    item_tc = QTableWidgetItem(str(tc))
                    item_tst = QTableWidgetItem(str(tst))
                    item_th = QTableWidgetItem(str(th))
                    item_w = QTableWidgetItem(str(w))
                    item_d = QTableWidgetItem(str(d))
                    item_wj = QTableWidgetItem(str(wj))
                    item_dj = QTableWidgetItem(str(dj))
                    item_wc = QTableWidgetItem(str(wc))
                    item_dc = QTableWidgetItem(str(dc))
                    item_ls = QTableWidgetItem(str(ls))
                    item_ln = QTableWidgetItem(str(ln))
                    item_lx = QTableWidgetItem(str(lx))
                    item_lt = QTableWidgetItem(str(lt))
                    item_lc = QTableWidgetItem(str(lc))
                    item_lst = QTableWidgetItem(str(lst))
                    item_wei_stl = QTableWidgetItem(str(wei_stl))
                    item_wei_con = QTableWidgetItem(str(wei_con))
                    item_wei_tol = QTableWidgetItem(str(wei_tol))
                    item_count_brb = QTableWidgetItem(str(count_brb))
                    item_wei_gusset = QTableWidgetItem(str(wei_gusset))
                    item_wei_embed = QTableWidgetItem(str(wei_embed))
                    item_price_brb = QTableWidgetItem(str(price_brb))
                    item_price_gusset = QTableWidgetItem(str(price_gusset))
                    item_price_embed = QTableWidgetItem(str(price_embed))
                    brb_con_table.setItem(n, 0, item_brb_num)
                    brb_con_table.setItem(n, 1, item_nby)
                    brb_con_table.setItem(n, 2, item_l_brb)
                    brb_con_table.setItem(n, 3, item_outlook)
                    brb_con_table.setItem(n, 4, item_joint_form)
                    brb_con_table.setItem(n, 5, item_joint_mat)
                    brb_con_table.setItem(n, 6, item_core_form)
                    brb_con_table.setItem(n, 7, item_core_mat)
                    brb_con_table.setItem(n, 8, item_tc)
                    brb_con_table.setItem(n, 9, item_tst)
                    brb_con_table.setItem(n, 10, item_th)
                    brb_con_table.setItem(n, 11, item_w)
                    brb_con_table.setItem(n, 12, item_d)
                    brb_con_table.setItem(n, 13, item_wj)
                    brb_con_table.setItem(n, 14, item_dj)
                    brb_con_table.setItem(n, 15, item_wc)
                    brb_con_table.setItem(n, 16, item_dc)
                    brb_con_table.setItem(n, 17, item_ls)
                    brb_con_table.setItem(n, 18, item_ln)
                    brb_con_table.setItem(n, 19, item_lx)
                    brb_con_table.setItem(n, 20, item_lt)
                    brb_con_table.setItem(n, 21, item_lst)
                    brb_con_table.setItem(n, 22, item_lc)
                    brb_con_table.setItem(n, 23, item_wei_stl)
                    brb_con_table.setItem(n, 24, item_wei_con)
                    brb_con_table.setItem(n, 25, item_wei_tol)
                    brb_con_table.setItem(n, 26, item_count_brb)
                    brb_con_table.setItem(n, 27, item_wei_gusset)
                    brb_con_table.setItem(n, 28, item_wei_embed)
                    brb_con_table.setItem(n, 29, item_price_brb)
                    brb_con_table.setItem(n, 30, item_price_gusset)
                    brb_con_table.setItem(n, 31, item_price_embed)
                    n += 1
                # 将节点板汇总信息写入表格控件
                cur.execute("select * from gusset_con_summary")
                gusset_select = cur.fetchall()
                gusset_con_table = QTableWidget()
                self.data_sum.tabWidget.addTab(gusset_con_table, "节点板信息表（C）")
                gusset_con_table.setRowCount(len(gusset_select))
                gusset_con_table.setColumnCount(13)
                head_gusset = ["编号", "tg（mm）", "tsf（mm）", "wsf（mm）","lgh（mm）", "lgv（mm）","lsfh（mm）",
                               "lsfv（mm）","l_rib（mm）","接头形式", "wj（mm）","dj（mm）","位置"]
                gusset_con_table.setHorizontalHeaderLabels(head_gusset)
                n = 0
                for gusset in gusset_select:
                    id = gusset[0]
                    tc = gusset[1]
                    tsf = gusset[2]
                    wsf = gusset[3]
                    lgh = gusset[4]
                    lgv = gusset[5]
                    lsfh = gusset[6]
                    lsfv = gusset[7]
                    l_rib = gusset[8]
                    joint = gusset[9]
                    wj = gusset[10]
                    dj = gusset[11]
                    loc = gusset[12]
                    item_id = QTableWidgetItem(id)
                    item_tc = QTableWidgetItem(str(tc))
                    item_tsf = QTableWidgetItem(str(tsf))
                    item_wsf = QTableWidgetItem(str(wsf))
                    item_lgh = QTableWidgetItem(str(lgh))
                    item_lgv = QTableWidgetItem(str(lgv))
                    item_lsfh = QTableWidgetItem(str(lsfh))
                    item_lsfv = QTableWidgetItem(str(lsfv))
                    item_l_rib = QTableWidgetItem(str(l_rib))
                    item_joint = QTableWidgetItem(joint)
                    item_wj = QTableWidgetItem(str(wj))
                    item_dj = QTableWidgetItem(str(dj))
                    item_loc = QTableWidgetItem(loc)
                    gusset_con_table.setItem(n, 0, item_id)
                    gusset_con_table.setItem(n, 1, item_tc)
                    gusset_con_table.setItem(n, 2, item_tsf)
                    gusset_con_table.setItem(n, 3, item_wsf)
                    gusset_con_table.setItem(n, 4, item_lgh)
                    gusset_con_table.setItem(n, 5, item_lgv)
                    gusset_con_table.setItem(n, 6, item_lsfh)
                    gusset_con_table.setItem(n, 7, item_lsfv)
                    gusset_con_table.setItem(n, 8, item_l_rib)
                    gusset_con_table.setItem(n, 9, item_joint)
                    gusset_con_table.setItem(n, 10, item_wj)
                    gusset_con_table.setItem(n, 11, item_dj)
                    gusset_con_table.setItem(n, 12, item_loc)
                    n += 1

            if steel_output_lis:
                sql1 = "select Nby（kN）,BRB长度（mm）,外观形状,接头形式,接头材料,芯板形式,芯板材料,tc（mm）,tst（mm）,th（mm）," \
                       "W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）,Ls（mm）,Ln（mm）,Lx（mm）," \
                       "Lt（mm）,Lc（mm）,Lst（mm）,BRB用钢量（kg）,BRB填充料（kg）,BRB总重（kg）,sum(数量)," \
                       "avg(节点板重量（kg）),BRB造价（元）,avg(节点板造价（元）)  from steel_output_summary o " \
                       "left join input_summary i on o.所在轴线=i.所在轴线 and o.层号=i.层号 group by " \
                       "Nby（kN）,BRB长度（mm）,接头形式,芯板形式,tc（mm）,tst（mm）,th（mm）,W（mm）,D（mm）," \
                       "Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）,Ls（mm）,Ln（mm）,Lx（mm）,Lt（mm）,Lc（mm）," \
                       "BRB造价（元） order by Nby（kN）,BRB长度（mm）,接头形式, 芯板形式"
                sql1_ = "create table brb_stl_summary as select Nby（kN）,BRB长度（mm）,外观形状,接头形式,接头材料,芯板形式,芯板材料," \
                        "tc（mm）,tst（mm）,th（mm）,W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）," \
                        "Ls（mm）,Ln（mm）,Lx（mm）,Lt（mm）,Lc（mm）,Lst（mm）,BRB用钢量（kg）,BRB填充料（kg）," \
                        "BRB总重（kg）,sum(数量),avg(节点板重量（kg）),BRB造价（元）,avg(节点板造价（元）) " \
                        "from steel_output_summary o left join input_summary i on o.所在轴线=i.所在轴线 " \
                        "and o.层号=i.层号 group by Nby（kN）,BRB长度（mm）,接头形式,芯板形式,tc（mm）," \
                        "tst（mm）,th（mm）,W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）,Ls（mm）," \
                        "Ln（mm）,Lx（mm）,Lt（mm）,Lc（mm）,BRB造价（元） order by Nby（kN）,BRB长度（mm）," \
                        "接头形式, 芯板形式"
                cur.execute(sql1)
                steel_output_select = cur.fetchall()
                cur.execute("drop table if exists brb_stl_sum")
                cur.execute(sql1_)
                brb_stl_table = QTableWidget()
                self.data_sum.tabWidget.addTab(brb_stl_table, "BRB信息表（S）")

                brb_stl_table.setRowCount(len(steel_output_select))
                cur.execute("alter table brb_stl_summary add column BRB编号 varchar")
                # 节点板汇总
                sql2 = "create table gusset_stl_sum as select tc（mm）,tsf（mm）,Wsf（mm）," \
                       "lgh_l（mm）,lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）,l_rib_l,接头形式,Wj（mm）,Dj（mm） from steel_output_summary o " \
                       "left join input_summary i on o.所在轴线=i.所在轴线 and o.层号=i.层号 group by tc（mm）," \
                       "tsf（mm）,Wsf（mm）,lgh_l（mm）,lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）,l_rib_l,接头形式,Wj（mm）,Dj（mm）"
                cur.execute("drop table if exists gusset_stl_sum")
                cur.execute(sql2)
                sql3 = "insert into gusset_stl_sum select tc（mm）,tsf（mm）,Wsf（mm）,lgh_r（mm）,lgv_r（mm）," \
                       "lsfh_r（mm）,lsfv_r（mm）,l_rib_r,接头形式,Wj（mm）,Dj（mm） from steel_output_summary o " \
                       "left join input_summary i on o.所在轴线=i.所在轴线 and o.层号=i.层号 group by tc（mm）,tsf（mm）," \
                       "Wsf（mm）,lgh_r（mm）,lgv_r（mm）,lsfh_r（mm）,lsfv_r（mm）,l_rib_r,接头形式,Wj（mm）,Dj（mm）"
                cur.execute(sql3)
                cur.execute("drop table if exists gusset_stl_summary")
                cur.execute("create table gusset_stl_summary(编号 varchar, tc int ,tsf int, wsf int,lgh int,"
                            "lgv int,lsfh int,lsfv int, l_rib int, 接头形式 varchar,wj int,dj int,位置 varchar)")
                cur.execute("insert into gusset_stl_summary (tc,tsf, Wsf,lgh,lgv,lsfh,lsfv,l_rib,接头形式,wj,dj) "
                            "select tc（mm）,tsf（mm）, Wsf（mm）,lgh_l（mm）,lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）,"
                            "l_rib_l,接头形式,Wj（mm）,Dj（mm） from gusset_stl_sum group by tc（mm）,tsf（mm）, Wsf（mm）,lgh_l（mm）,lgv_l（mm）,"
                            "lsfh_l（mm）,lsfv_l（mm）,l_rib_l,接头形式,Wj（mm）,Dj（mm）")
                conn.commit()
                cur.execute("select count(*) from gusset_stl_summary")
                corner_gusset_count = cur.fetchone()[0]
                cur.execute("insert into gusset_stl_summary (tc,tsf, Wsf,lgh,lgv,lsfh,lsfv,l_rib,接头形式,wj,dj) "
                            "select tc（mm）,tsf（mm）,Wsf（mm）,lgh_c（mm）,lgv_c（mm）,lsfh_c（mm）,lsfv_c（mm）,"
                            "l_rib_c,接头形式,Wj（mm）,Dj（mm） from steel_output_summary o " \
                            "left join input_summary i on o.所在轴线=i.所在轴线 and o.层号=i.层号 where lgh_c（mm）!='' "
                            "group by tc（mm）,tsf（mm）,Wsf（mm）,lgh_c（mm）,lgv_c（mm）,lsfh_c（mm）,lsfv_c（mm）,l_rib_c,"
                            "接头形式,Wj（mm）,Dj（mm）")
                conn.commit()
                cur.execute("select count(*) from gusset_stl_summary")
                total_gusset_count = cur.fetchone()[0]
                cur.execute("drop table gusset_stl_sum")
                # cur.execute("alter table gusset_stl_summary add column 编号 varchar 位置 varchar")
                for a in range(1, total_gusset_count + 1):
                    jdb_id = "JD-" + str(a)
                    cur.execute("update gusset_stl_summary set 编号=(?) where ROWID=(?)", (jdb_id, a))
                    if a <= corner_gusset_count:
                        cur.execute("update gusset_stl_summary set 位置=(?) where ROWID=(?)", ("角部", a))
                    else:
                        cur.execute("update gusset_stl_summary set 位置=(?) where ROWID=(?)", ("中部", a))
                    a += 1
                    conn.commit()
                p, q = 1, 0
                brb_stl_table.setColumnCount(30)
                head = ["BRB编号", "Nby（kN）", "长度（mm）", "外观形状", "接头形式", "接头材料","芯板形式","芯板材料",
                        "tc（mm）", "tst（mm）", "th（mm）","W（mm）", "D（mm）", "Wj（mm）", "Dj（mm）", "Wc（mm）",
                        "Dc（mm）", "Ls（mm）", "Ln（mm）", "Lx（mm）","Lt（mm）", "Lc（mm）", "Lst（mm）","BRB用钢量（kg）",
                        "BRB填充料（kg）", "BRB总重（kg）", "数量", "节点板总重（kg）","BRB造价（元）", "节点板造价（元）"]
                brb_stl_table.setHorizontalHeaderLabels(head)
                for output in steel_output_select:
                    brb_num = "BRB-" + str(p)
                    cur.execute("update brb_stl_summary set BRB编号=(?) where rowid=(?)", (brb_num, p))
                    conn.commit()
                    nby = output[0]
                    l_brb = output[1]
                    outlook = output[2]
                    joint_form = output[3]
                    joint_mat = output[4]
                    core_form = output[5]
                    core_mat = output[6]
                    tc = output[7]
                    tst = output[8]
                    th = output[9]
                    w = output[10]
                    d = output[11]
                    wj = output[12]
                    dj = output[13]
                    wc = output[14]
                    dc = output[15]
                    ls = output[16]
                    ln = output[17]
                    lx = output[18]
                    lt = output[19]
                    lc = output[20]
                    lst = output[21]
                    wei_stl = output[22]
                    wei_con = output[23]
                    wei_tol = output[24]
                    count_brb = output[25]
                    wei_gusset = output[26]
                    price_brb = output[27]
                    price_gusset = output[28]
                    p += 1

                    item_brb_num = QTableWidgetItem(brb_num)
                    item_nby = QTableWidgetItem(str(nby))
                    item_l_brb = QTableWidgetItem(str(l_brb))
                    item_outlook = QTableWidgetItem(outlook)
                    item_joint_form = QTableWidgetItem(joint_form)
                    item_joint_mat = QTableWidgetItem(joint_mat)
                    item_core_form = QTableWidgetItem(core_form)
                    item_core_mat = QTableWidgetItem(core_mat)
                    item_tc = QTableWidgetItem(str(tc))
                    item_tst = QTableWidgetItem(str(tst))
                    item_th = QTableWidgetItem(str(th))
                    item_w = QTableWidgetItem(str(w))
                    item_d = QTableWidgetItem(str(d))
                    item_wj = QTableWidgetItem(str(wj))
                    item_dj = QTableWidgetItem(str(dj))
                    item_wc = QTableWidgetItem(str(wc))
                    item_dc = QTableWidgetItem(str(dc))
                    item_ls = QTableWidgetItem(str(ls))
                    item_ln = QTableWidgetItem(str(ln))
                    item_lx = QTableWidgetItem(str(lx))
                    item_lt = QTableWidgetItem(str(lt))
                    item_lc = QTableWidgetItem(str(lc))
                    item_lst = QTableWidgetItem(str(lst))
                    item_wei_stl = QTableWidgetItem(str(wei_stl))
                    item_wei_con = QTableWidgetItem(str(wei_con))
                    item_wei_tol = QTableWidgetItem(str(wei_tol))
                    item_count_brb = QTableWidgetItem(str(count_brb))
                    item_wei_gusset = QTableWidgetItem(str(wei_gusset))
                    item_price_brb = QTableWidgetItem(str(price_brb))
                    item_price_gusset = QTableWidgetItem(str(price_gusset))
                    brb_stl_table.setItem(q, 0, item_brb_num)
                    brb_stl_table.setItem(q, 1, item_nby)
                    brb_stl_table.setItem(q, 2, item_l_brb)
                    brb_stl_table.setItem(q, 3, item_outlook)
                    brb_stl_table.setItem(q, 4, item_joint_form)
                    brb_stl_table.setItem(q, 5, item_joint_mat)
                    brb_stl_table.setItem(q, 6, item_core_form)
                    brb_stl_table.setItem(q, 7, item_core_mat)
                    brb_stl_table.setItem(q, 8, item_tc)
                    brb_stl_table.setItem(q, 9, item_tst)
                    brb_stl_table.setItem(q, 10, item_th)
                    brb_stl_table.setItem(q, 11, item_w)
                    brb_stl_table.setItem(q, 12, item_d)
                    brb_stl_table.setItem(q, 13, item_wj)
                    brb_stl_table.setItem(q, 14, item_dj)
                    brb_stl_table.setItem(q, 15, item_wc)
                    brb_stl_table.setItem(q, 16, item_dc)
                    brb_stl_table.setItem(q, 17, item_ls)
                    brb_stl_table.setItem(q, 18, item_ln)
                    brb_stl_table.setItem(q, 19, item_lx)
                    brb_stl_table.setItem(q, 20, item_lt)
                    brb_stl_table.setItem(q, 21, item_lst)
                    brb_stl_table.setItem(q, 22, item_lc)
                    brb_stl_table.setItem(q, 23, item_wei_stl)
                    brb_stl_table.setItem(q, 24, item_wei_con)
                    brb_stl_table.setItem(q, 25, item_wei_tol)
                    brb_stl_table.setItem(q, 26, item_count_brb)
                    brb_stl_table.setItem(q, 27, item_wei_gusset)
                    brb_stl_table.setItem(q, 28, item_price_brb)
                    brb_stl_table.setItem(q, 29, item_price_gusset)
                    q += 1
                # 将节点板汇总信息写入表格控件
                cur.execute("select * from gusset_stl_summary")
                gusset_select = cur.fetchall()
                gusset_stl_table = QTableWidget()
                self.data_sum.tabWidget.addTab(gusset_stl_table, "节点板信息表（S）")
                gusset_stl_table.setRowCount(len(gusset_select))
                gusset_stl_table.setColumnCount(13)
                head_gusset = ["编号", "tg（mm）", "tsf（mm）", "wsf（mm）","lgh（mm）", "lgv（mm）","lsfh（mm）",
                               "lsfv（mm）","l_rib（mm）", "接头形式", "wj（mm）","dj（mm）", "位置"]
                gusset_stl_table.setHorizontalHeaderLabels(head_gusset)
                n = 0
                for gusset in gusset_select:
                    id = gusset[0]
                    tc = gusset[1]
                    tsf = gusset[2]
                    wsf = gusset[3]
                    lgh = gusset[4]
                    lgv = gusset[5]
                    lsfh = gusset[6]
                    lsfv = gusset[7]
                    l_rib = gusset[8]
                    joint = gusset[9]
                    wj = gusset[10]
                    dj = gusset[11]
                    loc = gusset[12]
                    item_id = QTableWidgetItem(id)
                    item_tc = QTableWidgetItem(str(tc))
                    item_tsf = QTableWidgetItem(str(tsf))
                    item_wsf = QTableWidgetItem(str(wsf))
                    item_lgh = QTableWidgetItem(str(lgh))
                    item_lgv = QTableWidgetItem(str(lgv))
                    item_lsfh = QTableWidgetItem(str(lsfh))
                    item_lsfv = QTableWidgetItem(str(lsfv))
                    item_l_rib = QTableWidgetItem(str(l_rib))
                    item_joint = QTableWidgetItem(joint)
                    item_wj = QTableWidgetItem(str(wj))
                    item_dj = QTableWidgetItem(str(dj))
                    item_loc = QTableWidgetItem(loc)
                    gusset_stl_table.setItem(n, 0, item_id)
                    gusset_stl_table.setItem(n, 1, item_tc)
                    gusset_stl_table.setItem(n, 2, item_tsf)
                    gusset_stl_table.setItem(n, 3, item_wsf)
                    gusset_stl_table.setItem(n, 4, item_lgh)
                    gusset_stl_table.setItem(n, 5, item_lgv)
                    gusset_stl_table.setItem(n, 6, item_lsfh)
                    gusset_stl_table.setItem(n, 7, item_lsfv)
                    gusset_stl_table.setItem(n, 8, item_l_rib)
                    gusset_stl_table.setItem(n, 9, item_joint)
                    gusset_stl_table.setItem(n, 10, item_wj)
                    gusset_stl_table.setItem(n, 11, item_dj)
                    gusset_stl_table.setItem(n, 12, item_loc)
                    n += 1
        cur.close()
        conn.close()
        self.data_sum.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = DataSelect()
    win.show()
    sys.exit(app.exec_())

