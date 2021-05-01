import math
import sqlite3
import pymysql
from design_summary import DesignSummary
from PyQt5.QtSql import QSqlDatabase, QSqlTableModel, QSqlRecord
from PyQt5.QtWidgets import  (QApplication, QMainWindow,QFileDialog,
                         QAbstractItemView,  QMessageBox,QDataWidgetMapper)

from PyQt5.QtCore import  (pyqtSlot, Qt,QItemSelectionModel,
                         QModelIndex,QFile,QIODevice)

class Calculation:
    """数值计算"""
    def __init__(self):
        super().__init__()
        self.ds = DesignSummary()
        self.e = int(self.ds.e_le.text())
        self.ρs = int(self.ds.density_le.text())
        self.ls = int(self.ds.ls_le.text())
        self.ln = int(self.ds.ln_le.text())
        self.th = int(self.ds.th_le.text())
        self.α = int(self.ds.alpha_le.text())
        self.tp = float(self.ds.tp_le.text())
        self.uw = int(self.ds.unit_wei_le.text())
        self.st_mat = self.ds.st_material_cb.currentText()
        self.mod_len = int(self.ds.mod_len_le.text())
        self.mod_outlook = int(self.ds.mod_outlook_le.text())
        self.iterations_brb = int(self.ds.iterations_brb_le.text())
        self.interval_brb = int(self.ds.interval_brb_le.text())
        # self.tsf = int(self.ds.tsf_le.text())
        # self.wsf = int(self.ds.wsf_le.text())
        self.size_c = int(self.ds.size_c_le.text())
        # self.gap_c = int(self.ds.gap_c_le.text())
        self.d_min = int(self.ds.d_min_le.text())
        self.lc_min = int(self.ds.lc_min_le.text())
        # self.gusset_mat = self.ds.gusset_marterial_cb.currentText()
        # self.frame_action = self.ds.frame_action_cb.currentText()
        # self.iterations_gusset = int(self.ds.iterations_gusset_le.text())
        # self.interval_gusset = int(self.ds.interval_gusset_le.text())

    def project_directory(self, pro_name, pro_type, pro_path):
        self.pro_name = pro_name
        self.pro_dir = pro_path + "/data.db"

    def unit_price(self, mat):
        """材料单价"""
        conn = sqlite3.connect("./Resource/UI/design_summary.db")
        cur = conn.cursor()
        cur.execute("select * from design_summary")
        ds = cur.fetchone()
        cur.close()
        conn.close()
        # price_235 = int(self.ds.steel_table.item(0, 2).text())
        price_235 = ds[23]
        # price_345 = int(self.ds.steel_table.item(1, 2).text())
        price_345 = ds[24]
        # price_100 = int(self.ds.steel_table.item(2, 2).text())
        price_100 = ds[25]
        # price_160 = int(self.ds.steel_table.item(3, 2).text())
        price_160 = ds[26]
        # price_225 = int(self.ds.steel_table.item(4, 2).text())
        price_225 = ds[27]
        # price_400 = int(self.ds.steel_table.item(5, 2).text())
        price_400 = ds[28]
        # price_filler = int(self.ds.other_table.item(0, 2).text())
        price_filler = ds[29]
        # price_paint = int(self.ds.other_table.item(1, 2).text())
        price_paint = ds[30]
        # price_stud = int(self.ds.other_table.item(2, 2).text())
        price_stud = ds[31]
        # price_iso = int(self.ds.other_table.item(3, 2).text())
        price_iso = ds[32]
        if mat == "Q235":
            up = price_235
        elif mat == "Q345":
            up = price_345
        elif mat == "LY100":
            up = price_100
        elif mat == "LY160":
            up = price_160
        elif mat == "LY225":
            up = price_225
        elif mat == "HRB400":
            up = price_400
        elif mat == "灌浆料":
            up = price_filler
        elif mat == "涂料":
            up = price_paint
        elif mat == "栓钉":
            up = price_stud
        else:
            up = price_iso
        return up

    def calculation_brb(self):
        """brb尺寸计算"""
        self.brb_out_list = []
        for tc in self.tc_list:
            # 从数据库获取对应板厚的强度和系数参数
            conn = pymysql.connect(
                host='localhost',
                user='root',
                port=3306,
                password='0026',
                database='damping_project'
            )

            cur = conn.cursor()
            sql_core = "select 屈服强度,超强系数,强化系数 from material_yield_strength where 牌号 = (%s)"
            sql_joint = "select 抗拉强度,抗剪强度 from material_design_strength where 牌号 = (%s) " \
                        "and 厚度下<= (%s)<厚度上"
            try:
                cur.execute(sql_core, self.core_material)
            except Exception as e:
                print(e)
            result_core = cur.fetchone()
            fy = result_core[0]
            η = result_core[1]
            ω = result_core[2]

            try:
                cur.execute(sql_joint, (self.joint_material, tc))
            except Exception as e:
                print(e)
            finally:
                cur.close()
            result_joint = cur.fetchone()
            ft = result_joint[0]
            fv = result_joint[1]

            conn.close()
            # 计算设计承载力
            if self.brb_type == "耗能型":
                nd = ω * self.nby
            else:
                nd = self.nby

            # 计算brb核心面积
            ac = self.nby * 1000 / η / fy
            # 计算接头面积
            aj = self.beta * nd * 1000 / ft

            for tst in self.tst_list:
                tc = int(tc)
                tst = int(tst)
                # 设置接头与套筒内壁距离，以保证接头尺寸为10的模数
                if tst in [6, 16]:
                    c = 8
                elif tst in [8, 18]:
                    c = 9
                elif tst in [10, 20, 25]:
                    c = 10
                elif tst in [12, 22]:
                    c = 11
                else:
                    c = 12

                # 芯板缩进尺寸，整板不限制，拼板取1.5倍板厚且不小于40
                if self.core_material == self.joint_material:
                    x_min = 0
                else:
                    x_min = max(1.5 * tc, 40)

                # 十字接头，一字芯板
                if self.joint_form == "十字" and self.core_form == "一字":
                    wc = 0
                    dc = round(ac / tc)
                    # 宽厚比不小于2
                    if dc / tc < 2:
                        continue
                    x_h = 0
                    x_v = max(round((aj - 2 * ac + tc ** 2) / 4 / tc), x_min)
                    dj = math.ceil((dc + 2 * x_v)/5)*5
                    wj = dj
                    w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                    d = w
                    # wj = w - 2 * tst - c
                    # dj = d - 2 * tst - c
                    # x_v = (dj - dc) / 2
                    # 外观不限制
                    if self.w_lim == '' and self.d_lim == '':
                        pass
                    # 宽度限制，高度不限
                    elif self.w_lim != '' and self.d_lim == '':
                        if w <= int(self.w_lim):
                            pass
                        else:
                            w = int(self.w_lim)
                            wj = w - 2 * tst - c
                            dj = math.ceil(max(round((aj - tc ** 2) / tc - wj), dc + 2 * x_min)/5)*5
                            d = math.ceil((dj + 2 * tst + 8) / self.mod_outlook) * self.mod_outlook
                            # dj = d - 2 * tst - c
                            x_v = (dj - dc) / 2
                    # 宽度不限，高度限制
                    elif self.w_lim == '' and self.d_lim != '':
                        if d <= int(self.d_lim):
                            pass
                        else:
                            dc = 0
                            wc = round(ac / tc)
                            # 宽厚比不小于2
                            if wc / tc < 2:
                                continue
                            d = int(self.d_lim)
                            dj = d - 2 * tst - c
                            wj = math.ceil(max(round((aj - tc ** 2) / tc - dj), wc + 2 * x_min)/5)*5
                            w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                            # wj = w - 2 * tst - c
                            x_h = (wj - wc) / 2
                            x_v = 0
                    # 宽度高度均限制
                    else:
                        # 外观不超限
                        if w <= int(self.w_lim) and d <= int(self.d_lim):
                            pass
                        # 宽度超限，高度不超
                        elif w > int(self.w_lim) and d <= int(self.d_lim):
                            w = int(self.w_lim)
                            wj = w - 2 * tst - c
                            dj = math.ceil(max(round((aj - tc ** 2) / tc - wj), dc + 2 * x_min)/5)*5
                            d = math.ceil((dj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                            if d > int(self.d_lim):
                                continue
                            # dj = d - 2 * tst - c
                            x_v = (dj - dc) / 2
                        # 宽度不超，高度超限
                        elif w <= int(self.w_lim) and d > int(self.d_lim):
                            dc = 0
                            wc = round(ac / tc)
                            # 宽厚比不小于2
                            if wc / tc < 2:
                                continue
                            d = int(self.d_lim)
                            dj = d - 2 * tst - c
                            wj = math.ceil(max(round(aj - tc ** 2) / tc - dj, wc + 2 * x_min)/5)*5
                            w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                            if w > int(self.w_lim):
                                continue
                            # wj = w - 2 * tst - c
                            x_h = (wj - wc) / 2
                            x_v = 0
                        # 均超限
                        else:
                            continue

                # 十字接头，十字芯板
                elif self.joint_form == "十字" and self.core_form == "十字":
                    wc = round(ac / 2 / tc + tc / 2)
                    x_h = max(round((aj - ac) / 4 / tc), x_min)
                    x_v = x_h
                    wj = math.ceil((wc + 2 * x_h)/5)*5
                    w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                    # wj = w - 2 * tst - c
                    dc = wc
                    dj = wj
                    d = w
                    # 芯板为十字型
                    if self.core_form == '十字':
                        # 外观不限制
                        if self.w_lim == '' and self.d_lim == '':
                            pass

                        # 宽度限制,高度不限制
                        elif self.w_lim != '' and self.d_lim == '':
                            # 不超过限值
                            if w <= int(self.w_lim):
                                pass
                            # 超过限制
                            else:
                                w = int(self.w_lim)
                                wj = w - 2 * tst - c
                                wc = wj - 2 * x_min
                                dc = ac / tc + tc - wc
                                dj = math.ceil(max(aj / tc + tc - wj, dc + 2 * x_min)/5)*5
                                d = math.ceil((dj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                                # dj = d - 2 * tst - c

                        # 宽度不限制，高度限制
                        elif self.w_lim == '' and self.d_lim != '':
                            if d <= int(self.d_lim):
                                pass
                            else:
                                d = int(self.d_lim)
                                dj = d - 2 * tst - c
                                dc = dj - 2 * x_min
                                wc = ac / tc + tc - dc
                                wj = math.ceil(max(aj / tc + tc - dj, wc + 2 * x_min)/5)*5
                                w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                                # wj = w - 2 * tst - c

                        # 宽度和高度均限制
                        else:
                            # 宽度超限,高度不超限
                            if w > int(self.w_lim) and d <= int(self.d_lim):
                                w = int(self.w_lim)
                                wj = w - 2 * tst - c
                                wc = wj - 2 * x_min
                                dc = ac / tc + tc - wc
                                dj = math.ceil(max(aj / tc + tc - wj, dc + 2 * x_min)/5)*5
                                d = math.ceil((dj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                                if d > int(self.d_lim):
                                    continue
                                # dj = d - 2 * tst - c
                            # 宽度不超限,高度超限
                            elif w <= int(self.w_lim) and d > int(self.d_lim):
                                d = int(self.d_lim)
                                dj = d - 2 * tst - c
                                dc = dj - 2 * x_min
                                wc = ac / tc + tc - dc
                                wj = math.ceil(max(aj / tc + tc - dj, wc + 2 * x_min)/5)*5
                                w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                                if w > int(self.w_lim):
                                    continue
                                # wj = w - 2 * tst - c
                            # 宽高均不超限
                            elif w <= int(self.w_lim) and d <= int(self.d_lim):
                                pass
                            else:
                                continue
                        x_h = (wj - wc) / 2
                        x_v = (dj - dc) / 2
                else:
                    dc = math.ceil(round(aj / 3 / tc + 2 / 3 * tc)/5)*5
                    wc = round(ac / 2 / tc - aj / 6 / tc + 2 / 3 * tc)
                    x_h = max(round((aj - ac) / 4 / tc), x_min)
                    x_v = 0
                    wj = math.ceil((wc + 2 * x_h)/5)*5
                    dj = dc
                    w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                    d = math.ceil((dj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                    # wj = w - 2 * tst - c
                    # dj = d - 2 * tst - c
                    dc = dj
                    # x_h = (wj - wc) / 2
                    # 外观不限制
                    if self.w_lim == '' and self.d_lim == '':
                        pass
                    # 宽度限制，高度不限
                    elif self.w_lim != '' and self.d_lim == '':
                        # 不超过限值
                        if w <= int(self.w_lim):
                            pass
                        # 超过限值
                        else:
                            w = int(self.w_lim)
                            wj = w - 2 * tst - c
                            wc = wj - 2 * x_min
                            dc = math.ceil(round((ac + 2 * tc ** 2) / tc - 2 * wc)/5)*5
                            dj = dc
                            d = math.ceil((dj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                            # dj = d - 2 * tst - c
                            x_h = (wj - wc) / 2
                    # 宽度不限，高度限制
                    elif self.w_lim == '' and self.d_lim != '':
                        # 不超过限值
                        if d <= int(self.d_lim):
                            pass
                        # 超过限值
                        else:
                            d = int(self.d_lim)
                            dj = d - 2 * tst - c
                            dc = dj
                            wc = round((ac + 2 * tc ** 2) / 2 / tc - dc / 2)
                            wj = math.ceil(max((aj + 2 * tc ** 2) / 2 / tc - dj / 2, wc + 2 * x_min)/5)*5
                            w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                            # wj = w - 2 * tst - c
                            x_h = (wj - wc) / 2
                    # 宽度高度均有限制
                    else:
                        # 宽度超限，高度未超限
                        if w > int(self.w_lim) and d <= int(self.d_lim):
                            w = int(self.w_lim)
                            wj = w - 2 * tst - c
                            wc = wj - 2 * x_min
                            dc = math.ceil(round((ac + 2 * tc ** 2) / tc - 2 * wc)/5)*5
                            dj = dc
                            d = math.ceil((dj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                            if d > int(self.d_lim):
                                continue
                            # dj = d - 2 * tst - c
                            x_h = (wj - wc) / 2
                        # 宽度未超限，高度超限
                        elif w <= int(self.w_lim) and d > int(self.d_lim):
                            d = int(self.d_lim)
                            dj = d - 2 * tst - c
                            dc = dj
                            wc = round((ac + 2 * tc ** 2) / 2 / tc - dc / 2)
                            wj = math.ceil(max((aj + 2 * tc ** 2) / 2 / tc - dj / 2, wc + 2 * x_min)/5)*5
                            w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                            if w > int(self.w_lim):
                                continue
                            # wj = w - 2 * tst - c
                            x_h = (wj - wc) / 2
                        # 宽度高度均未超限
                        elif w <= int(self.w_lim) and d <= int(self.d_lim):
                            pass
                        # 宽度高度均超限
                        else:
                            continue

                # 芯板单边缩进尺寸
                x = max(x_h, x_v)

                # 芯板宽厚比不小于2
                if self.core_form != '一字':
                    if wc / tc < 2 or dc / tc < 2:
                        continue
                # 支撑芯板尺寸非负
                if wc < 0 or dc < 0:
                    continue

                # 套筒惯性矩验算
                i_cal_h = 1 / 12 * (w * d ** 3 - (w - 2 * tst) * (d - 2 * tst) ** 3)
                i_cal_v = 1 / 12 * (d * w ** 3 - (d - 2 * tst) * (w - 2 * tst) ** 3)
                i_req = 1.2 * nd * 1000 * self.l_brb ** 2 / (3.14 ** 2 * self.e)
                if i_cal_h <= i_req or i_cal_v <= i_req:
                    continue

                # 过渡段长度lt和拼接段长度lx
                if self.joint_material == self.core_material:
                    lt = round(x / math.tan(self.α * math.pi / 180))
                    lx = 0
                else:
                    lt = round((x - 30) / math.tan(self.α * math.pi / 180))
                    lx = math.ceil((1000 * self.nby - 0.9 * ac * fy) / (4 * 0.9 * 0.58 * fy * tc))

                # 核心段长度
                lc = self.l_brb - 2 * (self.ls + self.ln + lt + lx)
                if lc < 0.5 * self.l_brb:
                    continue
                # 套筒长度
                lst = self.l_brb - 2 * self.th - 2 * self.ls

                # 用钢量（kg）
                wei_c = round(2 * self.ρs * lc * ac / 10 ** 9)
                wei_j = round(2 * self.ρs * (self.ls + self.ln + lt + lx) * aj / 10 ** 9)
                wei_st = round(self.ρs * ((w * d - (w - 2 * tst) * (d - 2 * tst)) * lst + 2 * w * d * self.th) / 10 ** 9)
                wei_steel = round(wei_c + wei_j + wei_st)

                # 灌浆料
                v_con = round(((w - 2 * tst) * (d - 2 * tst) * lst - 2 * (self.ln + lx - self.th) * aj - 2 * lt * (
                            aj + ac) / 2 - lc * ac) / 10 ** 9, 3)
                wei_con = round(self.uw * v_con*100)
                wei_total = round(wei_steel + wei_con)
                # BRB造价
                price = round(self.unit_price(self.core_material)*wei_c/1000 + self.unit_price(self.joint_material)*\
                        wei_j/1000 + self.unit_price(self.st_mat)*wei_st/1000 + self.unit_price("灌浆料")*v_con)
                brb_out = [self.brb_num, tc, tst, self.th, wj, dj, wc, dc, w, d,
                           self.ls, self.ln, lt, lx, lc, lst, wei_c, wei_j, wei_st, wei_steel, wei_con, wei_total, price]

                if brb_out:
                    self.brb_out_list.append(brb_out)
        if not self.brb_out_list:
            print("%s没有满足条件的解" % self.brb_num)


    def calculation_brb_only_all(self):
        """计算全部BRB（不带节点），均返回最优结果"""
        # 从数据库获取BRB设计数据
        conn = sqlite3.connect(self.pro_dir)
        cur = conn.cursor()
        sql = "select * from input_brb"

        sql_create = "create table if not exists output_brb(id INTEGER primary key autoincrement, " \
                     "brb_num varchar(10),tc int, tst int, th int,wj int,dj int,wc int, dc int, w int, d int, " \
                     "ls int, ln int, lt int, lx int, lc int, lst int, wei_c float, wei_j float, wei_st float," \
                     " wei_steel float,wei_con float, wei_total float, price float)"
        try:
            cur.execute(sql_create)
        except Exception as ex:
            print(ex)
        cur.execute(sql)
        brb_list = cur.fetchall()
        cur.close()
        conn.close()
        brb_out_best_list = []
        for brb_in in brb_list:
            self.brb_num = brb_in[0]
            self.brb_type = brb_in[1]
            self.nby = brb_in[2]
            self.l_brb = brb_in[3]
            self.outlook = brb_in[4]
            self.connect_form = brb_in[5]
            self.joint_form = brb_in[6]
            self.joint_material = brb_in[7]
            self.core_form = brb_in[8]
            self.core_material = brb_in[9]
            self.w_lim = brb_in[10]
            self.d_lim = brb_in[11]
            self.tst_list = brb_in[12].split(',')
            self.tst_list.pop()
            self.tc_list = brb_in[13].split(',')
            self.tc_list.pop()
            self.beta = brb_in[14]

            self.calculation_brb()

            # 按用钢量排序，并取第一条结果（用钢量最少）
            if self.brb_out_list:
                brb_out_best = sorted(self.brb_out_list, key=(lambda item: item[19]))[0]
                print(brb_out_best)
                brb_out_best_list.append(brb_out_best)

        sql_insert = "insert into output_brb (brb_num, tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, lc, lst, " \
                     "wei_c, wei_j, wei_st, wei_steel, wei_con, wei_total, price) " \
                     "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        sql_truncate = "delete from output_brb"     # 清空output_brb表
        conn = sqlite3.connect(self.pro_dir)
        cur =conn.cursor()
        cur.execute(sql_truncate)
        if brb_out_best_list:
            for item in brb_out_best_list:
                cur.execute(sql_insert, (item[0],item[1],item[2],item[3],item[4],
                                         item[5],item[6],item[7],item[8],item[9],item[10],item[11],item[12],item[13],
                                         item[14],item[15],item[16],item[17],item[18],item[19],item[20],item[21],item[22]))
                conn.commit()

        cur.close()
        conn.close()

    def calculation_brb_only_sel(self, brb_num):
        """计算选择项的结果"""

        # 从数据库获取BRB设计数据
        conn = sqlite3.connect(self.pro_dir)
        cur = conn.cursor()
        sql = "select * from input_brb where BRB编号 = (?) "

        sql_create = "create table if not exists output_brb (id INTEGER primary key autoincrement, " \
                     "brb_num varchar(10),tc int, tst int, th int,wj int,dj int,wc int, dc int, w int, d int, " \
                     "ls int, ln int, lt int, lx int, lc int, lst int, wei_c float, wei_j float, wei_st float," \
                     " wei_steel float,wei_con float, wei_total float, price float)"
        try:
            cur.execute(sql_create)
        except Exception as ex:
            print(ex)

        cur.execute(sql, [brb_num])
        brb_in = cur.fetchone()
        cur.close()
        conn.close()

        self.brb_num = brb_in[0]
        self.brb_type = brb_in[1]
        self.nby = brb_in[2]
        self.l_brb = brb_in[3]
        self.outlook = brb_in[4]
        self.connect_form = brb_in[5]
        self.joint_form = brb_in[6]
        self.joint_material = brb_in[7]
        self.core_form = brb_in[8]
        self.core_material = brb_in[9]
        self.w_lim = brb_in[10]
        self.d_lim = brb_in[11]
        self.tst_list = brb_in[12].split(',')
        self.tst_list.pop()
        self.tc_list = brb_in[13].split(',')
        self.tc_list.pop()
        self.beta = brb_in[14]
        self.calculation_brb()

        sql_create = "create table if not exists output_temp (id INTEGER primary key autoincrement, " \
                     "brb_num varchar(10),tc int, tst int, th int,wj int,dj int,wc int, dc int, w int, d int, " \
                     "ls int, ln int, lt int, lx int, lc int, lst int, wei_c float, wei_j float, wei_st float," \
                     " wei_steel float,wei_con float, wei_total float, price float )"

        sql_insert = "insert into output_temp (brb_num, tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, lc, lst, " \
                     "wei_c, wei_j, wei_st, wei_steel, wei_con, wei_total, price) " \
                     "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        sql_truncate = "delete from output_temp"     # 清空output表
        conn = sqlite3.connect(self.pro_dir)
        cur =conn.cursor()
        cur.execute(sql_create)
        cur.execute(sql_truncate)
        conn.commit()
        if self.brb_out_list:
            for item in self.brb_out_list:
                cur.execute(sql_insert, (item[0],item[1],item[2],item[3],item[4],
                                         item[5],item[6],item[7],item[8],item[9],item[10],item[11],item[12],item[13],
                                         item[14],item[15],item[16],item[17],item[18],item[19],item[20],item[21],item[22]))
                conn.commit()
        cur.close()
        conn.close()


if __name__ == "__main__":
    cal = Calculation()
    cal.calculation_brb_only_all()

