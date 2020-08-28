import math
import sqlite3
import pymysql
from PyQt5.QtSql import QSqlDatabase, QSqlTableModel, QSqlRecord
from PyQt5.QtWidgets import  (QApplication, QMainWindow,QFileDialog,
                         QAbstractItemView,  QMessageBox,QDataWidgetMapper)

from PyQt5.QtCore import  (pyqtSlot, Qt,QItemSelectionModel,
                         QModelIndex,QFile,QIODevice)

class Calculation:
    """数值计算"""
    def __init__(self):
        super().__init__()

    def project_directory(self, pro_name, pro_type, pro_path):
        self.pro_name = pro_name
        self.pro_dir = pro_path + "/data.db"

    def calculation_brb(self):
        """brb尺寸计算"""
        e = 206000   # 弹性模量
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
                # 设置接头与套筒内壁距离，以保证接头尺寸为5的模数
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
                    dj = dc + 2 * x_v
                    wj = dj
                    w = math.ceil((wj + 2 * tst + c) / 10) * 10
                    d = w
                    wj = w - 2 * tst - c
                    dj = d - 2 * tst - c
                    x_v = (dj - dc) / 2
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
                            dj = max(round((aj - tc ** 2) / tc - wj), dc + 2 * x_min)
                            d = math.ceil((dj + 2 * tst + 8) / 10) * 10
                            dj = d - 2 * tst - c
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
                            wj = max(round((aj - tc ** 2) / tc - dj), wc + 2 * x_min)
                            w = math.ceil((wj + 2 * tst + c) / 10) * 10
                            wj = w - 2 * tst - c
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
                            dj = max(round((aj - tc ** 2) / tc - wj), dc + 2 * x_min)
                            d = math.ceil((dj + 2 * tst + c) / 10) * 10
                            if d > int(self.d_lim):
                                continue
                            dj = d - 2 * tst - c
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
                            wj = max(round(aj - tc ** 2) / tc - dj, wc + 2 * x_min)
                            w = math.ceil((wj + 2 * tst + c) / 10) * 10
                            if w > int(self.w_lim):
                                continue
                            wj = w - 2 * tst - c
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
                    wj = wc + 2 * x_h
                    w = math.ceil((wj + 2 * tst + c) / 10) * 10
                    wj = w - 2 * tst - c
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
                                dj = max(aj / tc + tc - wj, dc + 2 * x_min)
                                d = math.ceil((dj + 2 * tst + c) / 10) * 10
                                dj = d - 2 * tst - c

                        # 宽度不限制，高度限制
                        elif self.w_lim == '' and self.d_lim != '':
                            if d <= int(self.d_lim):
                                pass
                            else:
                                d = int(self.d_lim)
                                dj = d - 2 * tst - c
                                dc = dj - 2 * x_min
                                wc = ac / tc + tc - dc
                                wj = max(aj / tc + tc - dj, wc + 2 * x_min)
                                w = math.ceil((wj + 2 * tst + c) / 10) * 10
                                wj = w - 2 * tst - c

                        # 宽度和高度均限制
                        else:
                            # 宽度超限,高度不超限
                            if w > int(self.w_lim) and d <= int(self.d_lim):
                                w = int(self.w_lim)
                                wj = w - 2 * tst - c
                                wc = wj - 2 * x_min
                                dc = ac / tc + tc - wc
                                dj = max(aj / tc + tc - wj, dc + 2 * x_min)
                                d = math.ceil((dj + 2 * tst + c) / 10) * 10
                                if d > int(self.d_lim):
                                    continue
                                dj = d - 2 * tst - c
                            # 宽度不超限,高度超限
                            elif w <= int(self.w_lim) and d > int(self.d_lim):
                                d = int(self.d_lim)
                                dj = d - 2 * tst - c
                                dc = dj - 2 * x_min
                                wc = ac / tc + tc - dc
                                wj = max(aj / tc + tc - dj, wc + 2 * x_min)
                                w = math.ceil((wj + 2 * tst + c) / 10) * 10
                                if w > int(self.w_lim):
                                    continue
                                wj = w - 2 * tst - c
                            # 宽高均不超限
                            elif w <= int(self.w_lim) and d <= int(self.d_lim):
                                pass
                            else:
                                continue
                        x_h = (wj - wc) / 2
                        x_v = (dj - dc) / 2
                else:
                    dc = round(aj / 3 / tc + 2 / 3 * tc)
                    wc = round(ac / 2 / tc - aj / 6 / tc + 2 / 3 * tc)
                    x_h = max(round((aj - ac) / 4 / tc), x_min)
                    x_v = 0
                    wj = wc + 2 * x_h
                    dj = dc
                    w = math.ceil((wj + 2 * tst + c) / 10) * 10
                    d = math.ceil((dj + 2 * tst + c) / 10) * 10
                    wj = w - 2 * tst - c
                    dj = d - 2 * tst - c
                    dc = dj
                    x_h = (wj - wc) / 2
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
                            dc = round((ac + 2 * tc ** 2) / tc - 2 * wc)
                            dj = dc
                            d = math.ceil((dj + 2 * tst + c) / 10) * 10
                            dj = d - 2 * tst - c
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
                            wj = max((aj + 2 * tc ** 2) / 2 / tc - dj / 2, wc + 2 * x_min)
                            w = math.ceil((wj + 2 * tst + c) / 10) * 10
                            wj = w - 2 * tst - c
                            x_h = (wj - wc) / 2
                    # 宽度高度均有限制
                    else:
                        # 宽度超限，高度未超限
                        if w > int(self.w_lim) and d <= int(self.d_lim):
                            w = int(self.w_lim)
                            wj = w - 2 * tst - c
                            wc = wj - 2 * x_min
                            dc = round((ac + 2 * tc ** 2) / tc - 2 * wc)
                            dj = dc
                            d = math.ceil((dj + 2 * tst + c) / 10) * 10
                            if d > int(self.d_lim):
                                continue
                            dj = d - 2 * tst - c
                            x_h = (wj - wc) / 2
                        # 宽度未超限，高度超限
                        elif w <= int(self.w_lim) and d > int(self.d_lim):
                            d = int(self.d_lim)
                            dj = d - 2 * tst - c
                            dc = dj
                            wc = round((ac + 2 * tc ** 2) / 2 / tc - dc / 2)
                            wj = max((aj + 2 * tc ** 2) / 2 / tc - dj / 2, wc + 2 * x_min)
                            w = math.ceil((wj + 2 * tst + c) / 10) * 10
                            if w > int(self.w_lim):
                                continue
                            wj = w - 2 * tst - c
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
                i_req = 1.2 * nd * 1000 * self.l_brb ** 2 / (3.14 ** 2 * e)
                if i_cal_h <= i_req or i_cal_v <= i_req:
                    continue

                # 过渡段长度lt和拼接段长度lx
                if self.joint_material == self.core_material:
                    lt = round(x / math.tan(15 * math.pi / 180))
                    lx = 0
                else:
                    lt = round((x - 30) / math.tan(15 * math.pi / 180))
                    lx = math.ceil((1000 * self.nby - 0.9 * ac * fy) / (4 * 0.9 * 0.58 * fy * tc))

                if self.config_form == '人字':
                    db_l = self.db_low / 2
                    db_r = self.db_low / 2
                    db_c = self.db_up / 2
                elif self.config_form == 'V字':
                    db_l = self.db_up / 2
                    db_r = self.db_up / 2
                    db_c = self.db_low / 2
                elif self.config_form == '/型':
                    db_l = self.db_low / 2
                    db_r = self.db_up / 2
                    db_c = 0
                else:
                    db_l = self.db_up / 2
                    db_r = self.db_low / 2
                    db_c = 0

                # 节点板尺寸计算
                lj_l = (self.la - self.l_brb)/2
                lj_r = (self.la - self.l_brb)/2
                if self.config_form == '人字' or self.config_form == 'V字':
                    lj_c = (self.la - self.l_brb)/2
                else:
                    lj_c = 0

                # 左角部节点板
                lg_h_l = lj_l*math.cos(self.θ*math.pi/180) - 1/2*self.wc_l + (wj/2 + self.size_c)*math.sin(self.θ*math.pi/180)
                lsf_h_l = lj_l*math.cos(self.θ*math.pi/180) - 1/2*self.wc_l - (wj/2 + self.size_c)*math.sin(self.θ*math.pi/180)
                lg_v_l = lj_l*math.sin(self.θ*math.pi/180) - db_l + (wj/2 + self.size_c)*math.cos(self.θ*math.pi/180)
                lsf_v_l = lj_l*math.sin(self.θ*math.pi/180) - db_l - (wj/2 + self.size_c)*math.cos(self.θ*math.pi/180)
                # 右角部节点板
                lg_h_r = lj_r*math.cos(self.θ*math.pi/180) - 1/2*self.wc_r + (wj/2 + self.size_c)*math.sin(self.θ*math.pi/180)
                lsf_h_r = lj_r*math.cos(self.θ*math.pi/180) - 1/2*self.wc_r - (wj/2 + self.size_c)*math.sin(self.θ*math.pi/180)
                lg_v_r = lj_r*math.sin(self.θ*math.pi/180) - db_r + (wj/2 + self.size_c)*math.cos(self.θ*math.pi/180)
                lsf_v_r = lj_r*math.sin(self.θ*math.pi/180) - db_r - (wj/2 + self.size_c)*math.cos(self.θ*math.pi/180)
                # 中间节点板
                if self.config_form == '人字' or self.config_form == 'V字':
                    lg_h_c = (lj_c*math.cos(self.θ*math.pi/180) + (wj/2 + self.size_c)*math.sin(self.θ*math.pi/180))*2
                    lsf_h_c = (lj_c*math.cos(self.θ*math.pi/180) - (wj/2 + self.size_c)*math.sin(self.θ*math.pi/180))*2
                    lg_v_c = lj_c*math.sin(self.θ*math.pi/180) - db_c + (wj/2 + self.size_c)*math.cos(self.θ*math.pi/180)
                    lsf_v_c = lj_c*math.sin(self.θ*math.pi/180) - db_c - (wj/2 + self.size_c)*math.cos(self.θ*math.pi/180)
                else:
                    lg_h_c = 0
                    lsf_h_c = 0
                    lg_v_c = 0
                    lsf_v_c = 0
                # 焊缝强度验算（角部节点板力的分配方法：泛均力法）
                # 1、左角部节点板
                huc_l = 1.2*nd*1/2*self.wc_l*math.sin(self.θ*math.pi/180)/(db_l + 0.5*lg_v_l)
                vub_l = 1.2*nd*(db_l*((db_l + 0.5*lg_v_l)*math.cos(self.θ*math.pi/180) - 0.5*self.wc_l*
                                      math.sin(self.θ*math.pi/180))/(0.5*lg_h_l*(db_l + 0.5*lg_v_l)))
                hub_l = 1.2*nd*math.cos(self.θ*math.pi/180) - huc_l
                vuc_l = 1.2*nd*math.sin(self.θ*math.pi/180) - vub_l
                # 2、右角部节点板
                huc_r = 1.2*nd*1/2*self.wc_r*math.sin(self.θ*math.pi/180)/(db_r + 0.5*lg_v_r)
                vub_r = 1.2*nd*(db_l*((db_r + 0.5*lg_v_r)*math.cos(self.θ*math.pi/180) - 0.5*self.wc_r*
                                      math.sin(self.θ*math.pi/180))/(0.5*lg_h_r*(db_r + 0.5*lg_v_r)))
                hub_r = 1.2*nd*math.cos(self.θ*math.pi/180) - huc_r
                vuc_r = 1.2*nd*math.sin(self.θ*math.pi/180) - vub_r
                # 中部节点板
                hub_c = 2.4*nd*math.cos(self.θ*math.pi/180)

        #         # 几个常数
        #         ls = 100
        #         ln = 100
        #         th = 8
        #         ρs = 7.85
        #         ρc = 2.5
        #
        #         # 核心段长度
        #         lc = self.l_brb - 2 * (ls + ln + lt + lx)
        #         if lc < 0.5 * self.l_brb:
        #             continue
        #         # 套筒长度
        #         lst = self.l_brb - 2 * th - 2 * ls
        #
        #         # 用钢量（吨）
        #         wei_c = round(2 * ρs * lc * ac / 10 ** 9, 3)
        #         wei_j = round(2 * ρs * (ls + ln + lt + lx) * aj / 10 ** 9, 3)
        #         wei_st = round(ρs * ((w * d - (w - 2 * tst) * (d - 2 * tst)) * lst + 2 * w * d * th) / 10 ** 9, 3)
        #         wei_steel = round(wei_c + wei_j + wei_st, 3)
        #
        #         # 灌浆料
        #         v_con = round(((w - 2 * tst) * (d - 2 * tst) * lst - 2 * (ln + lx - th) * aj - 2 * lt * (
        #                     aj + ac) / 2 - lc * ac) / 10 ** 9, 3)
        #         wei_con = round(ρc * v_con, 3)
        #         wei_total = round(wei_steel + wei_con, 3)
        #         brb_out = [self.brb_num, tc, tst, th, wj, dj, wc, dc, w, d,
        #                    ls, ln, lt, lx, lc, lst, wei_c, wei_j, wei_st, wei_steel, wei_con, wei_total]
        #
        #         if brb_out:
        #             self.brb_out_list.append(brb_out)
        # if not self.brb_out_list:
        #     print("%s没有满足条件的解" % self.brb_num)


    def calculation_brb_only_all(self):
        """计算全部BRB（不带节点），均返回最优结果"""
        # 从数据库获取BRB设计数据
        conn = sqlite3.connect(self.pro_dir)
        # conn = sqlite3.connect("data.db")
        cur = conn.cursor()
        sql = "select * from input_story"

        sql_create = "create table if not exists output(id INTEGER primary key autoincrement, " \
                     "brb_num varchar(10),tc int, tst int, th int,wj int,dj int,wc int, dc int, w int, d int, " \
                     "ls int, ln int, lt int, lx int, lc int, lst int, wei_c float, wei_j float, wei_st float," \
                     " wei_steel float,wei_con float, wei_total float)"
        try:
            cur.execute(sql_create)
        except Exception as ex:
            print(ex)
        cur.execute(sql)
        story_list = cur.fetchall()
        cur.close()
        conn.close()
        brb_out_best_list = []
        for story_in in story_list:
            self.story_num = story_in[0]
            self.story_hei = story_in[1]
            self.nby = story_in[2]
            self.force = story_in[5]
            self.la = story_in[6]
            self.l_brb = story_in[7]
            self.θ = story_in[8]
            self.ae = story_in[9]
            self.beta = story_in[10]
            self.w_lim = story_in[11]
            self.d_lim = story_in[12]
            self.outlook = story_in[13]
            self.stiffness_match = story_in[14]
            self.brb_type = story_in[15]
            self.config_form = story_in[16]
            self.joint_material = story_in[17]
            self.core_material = story_in[18]
            self.joint_form = story_in[19]
            self.core_form = story_in[20]
            self.connect_form = story_in[21]
            self.embed_form = story_in[22]
            self.wc_l = story_in[23]
            self.ec_l = story_in[24]
            self.wc_r = story_in[25]
            self.ec_r = story_in[26]
            self.db_low = story_in[27]
            self.t_low = story_in[28]
            self.db_up = story_in[29]
            self.t_up = story_in[30]
            self.tst_list = story_in[31].split(',')
            self.tst_list.pop()
            self.tc_list = story_in[32].split(',')
            self.tc_list.pop()
            self.axis = story_in[33]

            self.calculation_brb()

            # 按用钢量排序，并取第一条结果（用钢量最少）
            if self.brb_out_list:
                brb_out_best = sorted(self.brb_out_list, key=(lambda item: item[19]))[0]
                print(brb_out_best)
                brb_out_best_list.append(brb_out_best)

        sql_insert = "insert into output (brb_num, tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, lc, lst, " \
                     "wei_c, wei_j, wei_st, wei_steel, wei_con, wei_total) " \
                     "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        sql_truncate = "delete from output"     # 清空output_temp表
        conn = sqlite3.connect(self.pro_dir)
        # conn = sqlite3.connect("data.db")
        cur =conn.cursor()
        cur.execute(sql_truncate)
        if brb_out_best_list:
            for item in brb_out_best_list:
                cur.execute(sql_insert, (item[0],item[1],item[2],item[3],item[4],
                                         item[5],item[6],item[7],item[8],item[9],item[10],item[11],item[12],item[13],
                                         item[14],item[15],item[16],item[17],item[18],item[19],item[20],item[21]))
                conn.commit()

            cur.close()
            conn.close()

            conn = sqlite3.connect(self.pro_dir)
            cur = conn.cursor()
            sql = "select * from input_summary where 所在轴线=(?)"
            cur.execute(sql, self.axis)
            self.ele_bottom = cur.fetchone()[4]
            self.gusset_material = cur.fetchone()[5]
            self.size_c = cur.fetchone()[6]
            self.tsf = cur.fetchone()[7]
            self.wsf = cur.fetchone()[8]

    def calculation_brb_only_sel(self, brb_num):
        """计算选择项的结果"""

        # 从数据库获取BRB设计数据
        conn = sqlite3.connect(self.pro_dir)
        cur = conn.cursor()
        sql = "select * from input where BRB编号 = (?) "

        sql_create = "create table if not exists output(id INTEGER primary key autoincrement, " \
                     "brb_num varchar(10),tc int, tst int, th int,wj int,dj int,wc int, dc int, w int, d int, " \
                     "ls int, ln int, lt int, lx int, lc int, lst int, wei_c float, wei_j float, wei_st float," \
                     " wei_steel float,wei_con float, wei_total float)"
        try:
            cur.execute(sql_create)
        except Exception as ex:
            print(ex)

        cur.execute(sql, [brb_num])
        brb_in = cur.fetchone()
        cur.close()
        conn.close()

        self.brb_num = brb_in[1]
        self.brb_type = brb_in[2]
        self.nby = brb_in[3]
        self.l_brb = brb_in[4]
        self.outlook = brb_in[5]
        self.connect_form = brb_in[6]
        self.joint_form = brb_in[7]
        self.joint_material = brb_in[8]
        self.core_form = brb_in[9]
        self.core_material = brb_in[10]
        self.w_lim = brb_in[11]
        self.d_lim = brb_in[12]
        self.tst_list = brb_in[13].split(',')
        self.tst_list.pop()
        self.tc_list = brb_in[14].split(',')
        self.tc_list.pop()
        self.beta = brb_in[15]
        self.calculation_brb()

        sql_create = "create table if not exists output_temp (id INTEGER primary key autoincrement, " \
                     "brb_num varchar(10),tc int, tst int, th int,wj int,dj int,wc int, dc int, w int, d int, " \
                     "ls int, ln int, lt int, lx int, lc int, lst int, wei_c float, wei_j float, wei_st float," \
                     " wei_steel float,wei_con float, wei_total float)"

        sql_insert = "insert into output_temp (brb_num, tc, tst, th, wj, dj, wc, dc, w, d, ls, ln, lt, lx, lc, lst, " \
                     "wei_c, wei_j, wei_st, wei_steel, wei_con, wei_total) " \
                     "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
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
                                         item[14],item[15],item[16],item[17],item[18],item[19],item[20],item[21]))
                conn.commit()
        cur.close()
        conn.close()

    def calculation_brb_with_gusset_all(self):
        """计算全部BRB（带节点），均返回最优结果"""
        pass



if __name__ == "__main__":
    cal = Calculation()
    cal.calculation_brb_only_all()

