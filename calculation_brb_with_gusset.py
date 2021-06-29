import math
import re
import sqlite3
import pymysql
# from design_summary import DesignSummary


class Calculation:
    """数值计算"""
    def __init__(self):
        super().__init__()
        # self.ds = DesignSummary()

    def project_directory(self, pro_name, pro_type, pro_path):
        """获取项目名称和目录"""
        self.pro_name = pro_name
        self.pro_dir = pro_path + "/data.db"

    def unit_price(self, mat):
        """材料单价"""
        # self.ds.readToForm()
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

    def get_design_summary_data(self):
        """获得设计总信息数据"""
        conn = sqlite3.connect("./Resource/UI/design_summary.db")
        cur = conn.cursor()
        cur.execute("select * from design_summary")
        ds = cur.fetchone()
        cur.close()
        conn.close()
        self.e = ds[0]
        self.ρs = ds[1]
        self.ls = ds[2]
        self.ln = ds[3]
        self.th = ds[4]
        self.α = ds[5]
        self.tp = ds[6]
        self.uw = ds[7]
        self.st_mat = ds[8]
        self.mod_len = ds[9]
        self.mod_outlook = ds[10]
        self.iterations_brb = ds[11]
        self.interval_brb = ds[12]
        self.tsf = ds[13]
        self.wsf = ds[14]
        self.size_c = ds[15]
        self.gap_c = ds[16]
        self.d_min = ds[17]
        self.lc_min = ds[18]
        self.gusset_mat = ds[19]
        self.frame_action = ds[20]
        self.iterations_gusset = ds[21]
        self.interval_gusset = ds[22]

    def calculation_brb(self, tc, tst):
        """brb截面尺寸计算"""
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

        # 设置接头与套筒内壁距离，以保证接头尺寸为5的模数
        # c = 10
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
            x_min = max(1.5*tc, 40)

        # 十字接头，一字芯板
        if self.joint_form == "十字" and self.core_form == "一字":
            wc = 0
            dc = round(ac / tc)
            # 宽厚比不小于2
            if dc / tc < 2:
                return False
            x_h = 0
            x_v = max(round((aj - 2 * ac + tc ** 2)/4/tc), x_min)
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
                        return False
                    d = int(self.d_lim)
                    dj = d - 2 * tst - c
                    wj = math.ceil(max(round((aj - tc ** 2) / tc - dj), wc + 2 * x_min)/5)*5
                    w = math.ceil((wj + 2 * tst + c) / self.mod_outlook) * self.mod_outlook
                    # wj = w - 2 * tst - c
                    x_h = (wj - wc) / 2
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
                    d = math.ceil((dj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
                    if d > int(self.d_lim):
                        return False
                    # dj = d - 2 * tst - c
                    x_v = (dj - dc) / 2
                # 宽度不超，高度超限
                elif w <= int(self.w_lim) and d > int(self.d_lim):
                    dc = 0
                    wc = round(ac / tc)
                    # 宽厚比不小于2
                    if wc / tc < 2:
                        return False
                    d = int(self.d_lim)
                    dj = d - 2 * tst - c
                    wj = math.ceil(max(round(aj - tc ** 2) / tc - dj, wc + 2 * x_min)/5)*5
                    w = math.ceil((wj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
                    if w > int(self.w_lim):
                        return False
                    # wj = w - 2 * tst - c
                    x_h = (wj - wc) / 2
                # 均超限
                else:
                    return False
            aj = (wj + dj)*tc - tc**2
            ac = (wc + dc)*tc - tc**2

        # 十字接头，十字芯板
        elif self.joint_form == "十字" and self.core_form == "十字":
            wc = round(ac / 2 / tc + tc / 2)
            x_h = max(round((aj - ac) / 4 / tc), x_min)
            x_v = x_h
            wj = math.ceil((wc + 2 * x_h)/5)*5
            w = math.ceil((wj + 2 * tst + c) /self.mod_outlook)*self.mod_outlook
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
                        dc = round(ac / tc + tc - wc)
                        dj = math.ceil(max(aj / tc + tc - wj, dc + 2 * x_min)/5)*5
                        d = math.ceil((dj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
                        # dj = d - 2 * tst - c

                # 宽度不限制，高度限制
                elif self.w_lim == '' and self.d_lim != '':
                    if d <= int(self.d_lim):
                        pass
                    else:
                        d = int(self.d_lim)
                        dj = d - 2 * tst - c
                        dc = dj - 2 * x_min
                        wc = round(ac / tc + tc - dc)
                        wj = math.ceil(max(aj / tc + tc - dj, wc + 2 * x_min)/5)*5
                        w = math.ceil((wj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
                        # wj = w - 2 * tst - c

                # 宽度和高度均限制
                else:
                    # 宽度超限,高度不超限
                    if w > int(self.w_lim) and d <= int(self.d_lim):
                        w = int(self.w_lim)
                        wj = w - 2 * tst - c
                        wc = wj - 2 * x_min
                        dc = round(ac / tc + tc - wc)
                        dj = math.ceil(max(aj / tc + tc - wj, dc + 2 * x_min)/5)*5
                        d = math.ceil((dj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
                        if d > int(self.d_lim):
                            return False
                        # dj = d - 2 * tst - c
                    # 宽度不超限,高度超限
                    elif w <= int(self.w_lim) and d > int(self.d_lim):
                        d = int(self.d_lim)
                        dj = d - 2 * tst - c
                        dc = dj - 2 * x_min
                        wc = round(ac / tc + tc - dc)
                        wj = math.ceil(max(aj / tc + tc - dj, wc + 2 * x_min)/5)*5
                        w = math.ceil((wj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
                        if w > int(self.w_lim):
                            return False
                        # wj = w - 2 * tst - c
                    # 宽高均不超限
                    elif w <= int(self.w_lim) and d <= int(self.d_lim):
                        pass
                    else:
                        return False
                x_h = (wj - wc) / 2
                x_v = (dj - dc) / 2
            aj = (wj + dj) * tc - tc ** 2
            ac = (wc + dc) * tc - tc ** 2
        else:
            dc = math.ceil(round(aj / 3 / tc + 2 / 3 * tc)/5)*5
            wc = round(ac / 2 / tc - aj / 6 / tc + 2 / 3 * tc)
            x_h = max(round((aj - ac) / 4 / tc), x_min)
            x_v = 0
            wj = math.ceil((wc + 2 * x_h)/5)*5
            dj = dc
            w = math.ceil((wj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
            d = math.ceil((dj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
            # wj = w - 2 * tst - c
            # dj = d - 2 * tst - c
            # dc = dj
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
                    d = math.ceil((dj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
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
                    w = math.ceil((wj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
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
                    d = math.ceil((dj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
                    if d > int(self.d_lim):
                        return False
                    # dj = d - 2 * tst - c
                    x_h = (wj - wc) / 2
                # 宽度未超限，高度超限
                elif w <= int(self.w_lim) and d > int(self.d_lim):
                    d = int(self.d_lim)
                    dj = d - 2 * tst - c
                    dc = dj
                    wc = round((ac + 2 * tc ** 2) / 2 / tc - dc / 2)
                    wj = math.ceil(max((aj + 2 * tc ** 2) / 2 / tc - dj / 2, wc + 2 * x_min)/5)*5
                    w = math.ceil((wj + 2 * tst + c)/self.mod_outlook)*self.mod_outlook
                    if w > int(self.w_lim):
                        return False
                    # wj = w - 2 * tst - c
                    x_h = (wj - wc) / 2
                # 宽度高度均未超限
                elif w <= int(self.w_lim) and d <= int(self.d_lim):
                    pass
                # 宽度高度均超限
                else:
                    return False
            aj = (wj*2 + dj) * tc - 2*tc ** 2
            ac = (wc*2 + dc) * tc - 2*tc ** 2

        # 芯板单边缩进尺寸
        x = max(x_h, x_v)

        # 芯板宽厚比不小于2
        if self.core_form != '一字':
            if wc / tc < 2 or dc / tc < 2:
                return False
        # 支撑芯板尺寸非负
        if wc < 0 or dc < 0:
            return False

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

        θ = self.θ * math.pi / 180
        lr = dj + 2 * self.size_c

        # 中心加劲肋长度
        # η1 = 1 / math.sqrt(1 + 2 * math.cos(0.5 * math.pi - θ))
        # η2 = 1 / math.sqrt(1 + 2 * math.cos(θ))
        # lc_ = (1.2 * nd * 1000 / ft / tc - η1 * lr * math.cos(θ) / 2 - η2 * lr * math.sin(θ) / 2) / (
        #         η1 * math.sin(θ) + η2 * math.sin(θ))
        # lc = math.ceil(lc_/self.interval_gusset)*self.interval_gusset
        lc = 0

        # 控制角度计算
        θ_l = math.atan(2 * db_l / self.wc_l)
        θ_r = math.atan(2 * db_r / self.wc_r)

        # 计算支撑最大长度
        if self.config_form == '人字' or self.config_form == 'V字':

            if self.joint_form == "十字":
                lj_c = (db_c + self.d_min) / math.sin(θ) + max(self.lc_min, int(lc)) + tc/2/math.tan(θ)
                if θ_l >= θ:
                    # 节点板端部到梁柱中心的距离
                    lj_l = (db_l + self.d_min)/math.sin(θ) + max(self.lc_min, int(lc)) + tc/2/math.tan(θ)
                else:
                    lj_l = (0.5*self.wc_l + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + tc/2*math.tan(θ)
                l_brb_l = self.la - lj_l - lj_c - self.gap_c*2

                if θ_r >= θ:
                    lj_r = (db_r + self.d_min) / math.sin(θ) + max(self.lc_min, int(lc)) + tc/2/math.tan(θ)
                else:
                    lj_r = (0.5*self.wc_r + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + tc/2*math.tan(θ)
                l_brb_r = self.la - lj_r - lj_c - self.gap_c*2
            else:   # 工字型接头，为保证节点板平面外肋板和梁柱表面保持最小距离，算法需调整
                lj_c = (db_c + self.d_min) / math.sin(θ) + max(self.lc_min, int(lc)) + dj/2/math.tan(θ)
                if θ_l >= θ:
                    lj_l = (db_l + self.d_min) / math.sin(θ) + max(self.lc_min, int(lc)) + dj/2/math.tan(θ)
                else:
                    lj_l = (0.5 * self.wc_l + self.d_min) / math.cos(θ) + max(self.lc_min, int(lc)) + dj/2*math.tan(θ)
                l_brb_l = self.la - lj_l - lj_c - self.gap_c * 2

                if θ_r >= θ:
                    lj_r = (db_r + self.d_min) / math.sin(θ) + max(self.lc_min, int(lc)) + dj/2/math.tan(θ)
                else:
                    lj_r = (0.5 * self.wc_r + self.d_min) / math.cos(θ) + max(self.lc_min, int(lc)) + dj/2*math.tan(θ)
                l_brb_r = self.la - lj_r - lj_c - self.gap_c * 2

            l_brb = min(l_brb_l, l_brb_r)
            lj_l = lj_r = self.la - lj_c - l_brb - self.gap_c*2
        else:
            lj_c = 0
            if self.joint_form == "十字":
                if θ_l > θ and θ_r > θ:
                    lj_l = (db_l + self.d_min)/math.sin(θ) + max(self.lc_min, int(lc)) + tc/2/math.tan(θ)
                    lj_r = (db_r + self.d_min)/math.sin(θ) + max(self.lc_min, int(lc)) + tc/2/math.tan(θ)
                elif θ_r <= θ < θ_l:
                    lj_l = (db_l + self.d_min)/math.sin(θ) + max(self.lc_min, int(lc)) + tc/2/math.tan(θ)
                    lj_r = (0.5*self.wc_r + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + tc/2*math.tan(θ)
                elif θ_l <= θ < θ_r:
                    lj_l = (0.5*self.wc_l + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + tc/2*math.tan(θ)
                    lj_r = (db_r + self.d_min)/math.sin(θ) + max(self.lc_min, int(lc)) + tc/2/math.tan(θ)
                else:
                    lj_l = (0.5*self.wc_l + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + tc/2*math.tan(θ)
                    lj_r = (0.5*self.wc_r + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + tc/2*math.tan(θ)
            else:
                if θ_l > θ and θ_r > θ:
                    lj_l = (db_l + self.d_min)/math.sin(θ) + max(self.lc_min, int(lc)) + dj/2/math.tan(θ)
                    lj_r = (db_r + self.d_min)/math.sin(θ) + max(self.lc_min, int(lc)) + dj/2/math.tan(θ)
                elif θ_r <= θ < θ_l:
                    lj_l = (db_l + self.d_min)/math.sin(θ) + max(self.lc_min, int(lc)) + dj/2/math.tan(θ)
                    lj_r = (0.5*self.wc_r + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + dj/2*math.tan(θ)
                elif θ_l <= θ < θ_r:
                    lj_l = (0.5*self.wc_l + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + dj/2*math.tan(θ)
                    lj_r = (db_r + self.d_min)/math.sin(θ) + max(self.lc_min, int(lc)) + dj/2/math.tan(θ)
                else:
                    lj_l = (0.5*self.wc_l + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + dj/2*math.tan(θ)
                    lj_r = (0.5*self.wc_r + self.d_min)/math.cos(θ) + max(self.lc_min, int(lc)) + dj/2*math.tan(θ)

            l_brb = self.la - lj_l - lj_r - self.gap_c*2

        # # 套筒惯性矩验算
        # i_cal_h = 1 / 12 * (w * d ** 3 - (w - 2 * tst) * (d - 2 * tst) ** 3)
        # i_cal_v = 1 / 12 * (d * w ** 3 - (d - 2 * tst) * (w - 2 * tst) ** 3)
        # i_req = 1.2 * nd * 1000 * l_brb ** 2 / (3.14 ** 2 * self.e)
        # if i_cal_h <= i_req or i_cal_v <= i_req:
        #     return False

        # 过渡段长度lt和拼接段长度lx
        if self.joint_material == self.core_material:
            lt = round(x / math.tan(self.α * math.pi / 180))
            lx = 0
        else:
            lt = round((x - 30) / math.tan(self.α * math.pi / 180))
            lx = math.ceil((1000 * self.nby - 0.9 * ac * fy) / (4 * 0.9 * 0.58 * fy * tc))
        
        return wj, dj, wc, dc, w, d, aj, ac, x, nd, ft, fv, fy, η, ω, l_brb, lc, lt, lx, lj_l, lj_r, lj_c

    def gusset_size(self, tc, tst):
        """
        增加节点板沿轴线长度，使焊缝满足强度要求
        :param tc:
        :param tst:
        :return:
        """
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

        gusset_par = [db_l, db_r, db_c]

        ret = self.calculation_brb(tc, tst)
        if ret:
            dj = ret[1]
            nd = ret[9]
            ft = ret[10]
            fv = ret[11]
            l_brb = ret[15]
            lj_l = ret[19]
            lj_r = ret[20]
            lj_c = ret[21]

            lr = dj + 2 * self.size_c
            θ = self.θ * math.pi / 180
            gusset_par.append(lr)

            # 左角部节点板
            for i in range(1, self.iterations_brb + 1):
                # 左角部节点板尺寸
                lg_h_l = lj_l*math.cos(θ) - 1/2*self.wc_l + lr/2*math.sin(θ)
                lsf_h_l = lj_l*math.cos(θ) - 1/2*self.wc_l - lr/2*math.sin(θ)
                lg_v_l = lj_l*math.sin(θ) - db_l + lr/2*math.cos(θ)
                lsf_v_l = lj_l*math.sin(θ) - db_l - lr/2*math.cos(θ)

                huc_l = 1.2 * nd * 1 / 2 * self.wc_l * math.sin(θ) / (db_l + 0.5 * lg_v_l)
                vub_l = 1.2 * nd * (db_l * ((db_l + 0.5 * lg_v_l) * math.cos(θ)- 0.5 * self.wc_l * math.sin(θ)) /
                                    (0.5 * lg_h_l * (db_l + 0.5 * lg_v_l)))
                hub_l = 1.2 * nd * math.cos(θ) - huc_l
                vuc_l = 1.2 * nd * math.sin(θ) - vub_l

                # 焊缝强度验算
                if self.frame_action == "考虑":
                    # 考虑梁柱开合效应
                    pass
                else:
                    σ_h_l = vub_l * 1000 / lg_h_l / tc
                    σ_v_l = huc_l * 1000 / lg_v_l / tc
                    τ_h_l = hub_l * 1000 / lg_h_l / tc
                    τ_v_l = vuc_l * 1000 / lg_v_l / tc
                    cs_h_l = math.sqrt(σ_h_l ** 2 + 3 * τ_h_l ** 2)
                    cs_v_l = math.sqrt(σ_v_l ** 2 + 3 * τ_v_l ** 2)

                    if σ_h_l > ft or τ_h_l > fv or cs_h_l > 1.1*ft or σ_v_l > ft or τ_v_l > fv or cs_v_l > 1.1*ft:
                        if i <= self.iterations_brb:
                            lj_l += self.interval_brb*i
                        else:
                            print("左角部节点强度不满足要求，计算条件:%s,%s" % (tc, tst))
                            return False
                    else:
                        gusset_par.append(lj_l)
                        gusset_par.append(i)
                        break

            # 右角部节点板
            for j in range(1, self.iterations_brb + 1):
                # 右角部节点板尺寸
                lg_h_r = lj_r*math.cos(θ) - 1/2*self.wc_r + lr/2*math.sin(θ)
                lsf_h_r = lj_r*math.cos(θ) - 1/2*self.wc_r - lr/2*math.sin(θ)
                lg_v_r = lj_r*math.sin(θ) - db_r + lr/2*math.cos(θ)
                lsf_v_r = lj_r*math.sin(θ) - db_r - lr/2*math.cos(θ)

                huc_r = 1.2 * nd * 1 / 2 * self.wc_r * math.sin(θ) / (db_r + 0.5 * lg_v_r)
                vub_r = 1.2 * nd * (db_l * ((db_r + 0.5 * lg_v_r) * math.cos(θ) - 0.5 * self.wc_r * math.sin(θ))
                                    /(0.5 * lg_h_r * (db_r + 0.5 * lg_v_r)))
                hub_r = 1.2 * nd * math.cos(θ) - huc_r
                vuc_r = 1.2 * nd * math.sin(θ) - vub_r

                # 焊缝强度验算
                if self.frame_action == "考虑":
                    # 考虑梁柱开合效应
                    pass
                else:
                    σ_h_r = vub_r * 1000 / lg_h_r / tc
                    σ_v_r = huc_r * 1000 / lg_v_r / tc
                    τ_h_r = hub_r * 1000 / lg_h_r / tc
                    τ_v_r = vuc_r * 1000 / lg_v_r / tc
                    cs_h_r = math.sqrt(σ_h_r ** 2 + 3 * τ_h_r ** 2)
                    cs_v_r = math.sqrt(σ_v_r ** 2 + 3 * τ_v_r ** 2)

                    if σ_h_r > ft or τ_h_r > fv or cs_h_r > 1.1*ft or σ_v_r > ft or τ_v_r > fv or cs_v_r > 1.1*ft:
                        if j <= self.iterations_brb:
                            lj_r += self.interval_brb*j
                        else:
                            print("右角部节点强度不满足要求，计算条件:%s,%s" % (tc, tst))
                            return False
                    else:
                        gusset_par.append(lj_r)
                        gusset_par.append(j)
                        break

            # 中间节点板
            if self.config_form == '人字' or self.config_form == 'V字':
                for k in range(1, self.iterations_brb + 1):
                    # 中间节点板尺寸
                    lg_h_c = (lj_c*math.cos(θ) + lr/2*math.sin(θ))*2
                    lsf_h_c = (lj_c*math.cos(θ) - lr/2*math.sin(θ))*2
                    lg_v_c = lj_c*math.sin(θ) - db_c + lr/2*math.cos(θ)
                    lsf_v_c = lj_c*math.sin(θ) - db_c - lr/2*math.cos(θ)
                    hub_c = 2.4 * nd * math.cos(θ)

                    # 焊缝强度验算
                    τ_h_c = hub_c * 1000 / lg_h_c / tc
                    if τ_h_c > fv:
                        if k <= self.iterations_brb:
                            lj_c += self.interval_brb*k
                        else:
                            print("中部节点强度不满足要求，计算条件:%s,%s" % (tc, tst))
                            return False
                    else:
                        gusset_par.append(lj_c)
                        gusset_par.append(k)
                        break
            # else:
            #     lg_h_c = 0
            #     lsf_h_c = 0
            #     lg_v_c = 0
            #     lsf_v_c = 0
            #     lj_c = 0
            #     gusset_par.append(lj_c)
            return gusset_par

    def gusset_size_rev(self, tc, tst):
        """支撑长度及节点板修正，同时修正i,j,k的值"""
        gusset_par = self.gusset_size(tc, tst)
        gusset_size = []
        θ = self.θ * math.pi / 180
        db_l = gusset_par[0]
        db_r = gusset_par[1]
        db_c = gusset_par[2]
        lr = gusset_par[3]
        lj_l_ = gusset_par[4]   # 原值
        i = gusset_par[5]   # 原值
        lj_r_ = gusset_par[6]   # 原值
        j = gusset_par[7]   # 原值

        brb = self.calculation_brb(tc, tst)
        w = brb[4]
        d = brb[5]
        nd = brb[9]

        if gusset_par:
            if self.config_form == "人字" or self.config_form == "V字":
                lj_c_ = gusset_par[8]   # 原值
                k = gusset_par[9]   # 原值
                l_brb_l = self.la - lj_l_ - lj_c_ - 2*self.gap_c
                l_brb_r = self.la - lj_r_ - lj_c_ - 2*self.gap_c
                l_brb_ = min(l_brb_l, l_brb_r)  # 原值
                l_brb = int(min(l_brb_l, l_brb_r)/self.mod_len)*self.mod_len
                δ = (l_brb_ - l_brb)/2  # 减小的brb长度平均分摊到节点上
                lj_c = lj_c_ + δ
                lj_l = lj_r = self.la - l_brb - lj_c - 2*self.gap_c
                i = i + int((lj_l - lj_l_)/self.interval_gusset)
                j = j + int((lj_r - lj_r_)/self.interval_gusset)
                k = k + int((lj_c - lj_c_)/self.interval_gusset)

                # 左角部节点板尺寸和受力
                lg_h_l = lj_l * math.cos(θ) - 1 / 2 * self.wc_l + lr / 2 * math.sin(θ)
                lg_h_l = round(lg_h_l)
                lsf_h_l = lj_l * math.cos(θ) - 1 / 2 * self.wc_l - lr / 2 * math.sin(θ)
                lsf_h_l = round(lsf_h_l)
                lg_v_l = lj_l * math.sin(θ) - db_l + lr / 2 * math.cos(θ)
                lg_v_l = round(lg_v_l)
                lsf_v_l = lj_l * math.sin(θ) - db_l - lr / 2 * math.cos(θ)
                lsf_v_l = round(lsf_v_l)

                huc_l = 1.2 * nd * 1 / 2 * self.wc_l * math.sin(θ) / (db_l + 0.5 * lg_v_l)
                vub_l = 1.2 * nd * (db_l * ((db_l + 0.5 * lg_v_l) * math.cos(θ)- 0.5 * self.wc_l * math.sin(θ)) /
                                    (0.5 * lg_h_l * (db_l + 0.5 * lg_v_l)))
                hub_l = 1.2 * nd * math.cos(θ) - huc_l
                vuc_l = 1.2 * nd * math.sin(θ) - vub_l
                # 右角部节点板尺寸和受力
                lg_h_r = lj_r * math.cos(θ) - 1 / 2 * self.wc_r + lr / 2 * math.sin(θ)
                lg_h_r = round(lg_h_r)
                lsf_h_r = lj_r * math.cos(θ) - 1 / 2 * self.wc_r - lr / 2 * math.sin(θ)
                lsf_h_r = round(lsf_h_r)
                lg_v_r = lj_r * math.sin(θ) - db_r + lr / 2 * math.cos(θ)
                lg_v_r = round(lg_v_r)
                lsf_v_r = lj_r * math.sin(θ) - db_r - lr / 2 * math.cos(θ)
                lsf_v_r = round(lsf_v_r)

                huc_r = 1.2 * nd * 1 / 2 * self.wc_r * math.sin(θ) / (db_r + 0.5 * lg_v_r)
                vub_r = 1.2 * nd * (db_r * ((db_r + 0.5 * lg_v_r) * math.cos(θ) - 0.5 * self.wc_r * math.sin(θ))
                                    /(0.5 * lg_h_r * (db_r + 0.5 * lg_v_r)))
                hub_r = 1.2 * nd * math.cos(θ) - huc_r
                vuc_r = 1.2 * nd * math.sin(θ) - vub_r

                # 中部节点板尺寸和受力
                lg_h_c = (lj_c * math.cos(θ) + lr / 2 * math.sin(θ)) * 2
                lg_h_c = round(lg_h_c)
                lsf_h_c = (lj_c * math.cos(θ) - lr / 2 * math.sin(θ)) * 2
                lsf_h_c = round(lsf_h_c)
                lg_v_c = lj_c * math.sin(θ) - db_c + lr / 2 * math.cos(θ)
                lg_v_c = round(lg_v_c)
                lsf_v_c = lj_c * math.sin(θ) - db_c - lr / 2 * math.cos(θ)
                lsf_v_c = round(lsf_v_c)

                hub_c = 2.4 * nd * math.cos(θ)
                gusset_size.extend([lg_h_l, lg_v_l, lsf_h_l, lsf_v_l, lg_h_r, lg_v_r, lsf_h_r, lsf_v_r,l_brb, i, j,
                                    hub_l, huc_l, vub_l, vuc_l, hub_r, huc_r, vub_r, vuc_r, lg_h_c, lg_v_c, lsf_h_c,
                                    lsf_v_c, hub_c, k])
            else:
                l_brb = int((self.la - lj_l_ - lj_r_ - 2*self.gap_c)/self.mod_len)*self.mod_len
                δ = (self.la - l_brb - lj_l_ - lj_r_ - 2*self.gap_c)/2    # 减小的brb长度平均分摊到节点上
                lj_l = lj_l_ + δ
                lj_r = lj_r_ + δ
                i = i + int((lj_l - lj_l_)/self.interval_gusset)
                j = j + int((lj_r - lj_r_)/self.interval_gusset)
                # 左角部节点板尺寸和受力
                lg_h_l = lj_l * math.cos(θ) - 1 / 2 * self.wc_l + lr / 2 * math.sin(θ)
                lg_h_l = round(lg_h_l)
                lsf_h_l = lj_l * math.cos(θ) - 1 / 2 * self.wc_l - lr / 2 * math.sin(θ)
                lsf_h_l = round(lsf_h_l)
                lg_v_l = lj_l * math.sin(θ) - db_l + lr / 2 * math.cos(θ)
                lg_v_l = round(lg_v_l)
                lsf_v_l = lj_l * math.sin(θ) - db_l - lr / 2 * math.cos(θ)
                lsf_v_l = round(lsf_v_l)

                huc_l = 1.2 * nd * 1 / 2 * self.wc_l * math.sin(θ) / (db_l + 0.5 * lg_v_l)
                vub_l = 1.2 * nd * (db_l * ((db_l + 0.5 * lg_v_l) * math.cos(θ)- 0.5 * self.wc_l * math.sin(θ)) /
                                    (0.5 * lg_h_l * (db_l + 0.5 * lg_v_l)))
                hub_l = 1.2 * nd * math.cos(θ) - huc_l
                vuc_l = 1.2 * nd * math.sin(θ) - vub_l

                # 右角部节点板尺寸和受力
                lg_h_r = lj_r * math.cos(θ) - 1 / 2 * self.wc_r + lr / 2 * math.sin(θ)
                lg_h_r = round(lg_h_r)
                lsf_h_r = lj_r * math.cos(θ) - 1 / 2 * self.wc_r - lr / 2 * math.sin(θ)
                lsf_h_r = round(lsf_h_r)
                lg_v_r = lj_r * math.sin(θ) - db_r + lr / 2 * math.cos(θ)
                lg_v_r = round(lg_v_r)
                lsf_v_r = lj_r * math.sin(θ) - db_r - lr / 2 * math.cos(θ)
                lsf_v_r = round(lsf_v_r)

                huc_r = 1.2 * nd * 1 / 2 * self.wc_r * math.sin(θ) / (db_r + 0.5 * lg_v_r)
                vub_r = 1.2 * nd * (db_r * ((db_r + 0.5 * lg_v_r) * math.cos(θ) - 0.5 * self.wc_r * math.sin(θ))
                                    /(0.5 * lg_h_r * (db_r + 0.5 * lg_v_r)))
                hub_r = 1.2 * nd * math.cos(θ) - huc_r
                vuc_r = 1.2 * nd * math.sin(θ) - vub_r

                gusset_size.extend([lg_h_l, lg_v_l, lsf_h_l, lsf_v_l, lg_h_r, lg_v_r, lsf_h_r, lsf_v_r, l_brb, i, j,
                                    hub_l, huc_l, vub_l, vuc_l, hub_r, huc_r, vub_r,vuc_r])
            # 套筒惯性矩验算
            i_cal_h = 1 / 12 * (w * d ** 3 - (w - 2 * tst) * (d - 2 * tst) ** 3)
            i_cal_v = 1 / 12 * (d * w ** 3 - (d - 2 * tst) * (w - 2 * tst) ** 3)
            i_req = 1.2 * nd * 1000 * l_brb ** 2 / (3.14 ** 2 * self.e)
            if i_cal_h <= i_req or i_cal_v <= i_req:
                return False
            return gusset_size

    def gusset_stability(self, tc, tst):
        """
        节点板稳定性验算:
        增加节点板中心加劲肋长度，增加限值为焊缝计算时，节点板迭代增加及支撑取整修正时的长度的和
        :param tc:
        :param tst:
        :return:
        """
        k = 1.2
        r = 0.289*tc # 单位宽度节点板截面的回转半径（惯性半径）
        gusset_size = self.gusset_size_rev(tc, tst)
        l_rib_list = []     # 中心加劲肋长度

        if gusset_size:
            θ = self.θ * math.pi / 180
            gusset_par = self.gusset_size(tc, tst)
            lr = gusset_par[3]
            brb_size = self.calculation_brb(tc, tst)
            wj = brb_size[0]
            dj = brb_size[1]
            nd = brb_size[9]
            ft = brb_size[10]
            fv = brb_size[11]
            lc = brb_size[16]
            l_rib_l = max(lc, self.lc_min)
            l_rib_r = max(lc, self.lc_min)

            lg_h_l = gusset_size[0]
            lg_v_l = gusset_size[1]
            lsf_h_l = gusset_size[2]
            lsf_v_l = gusset_size[3]
            lg_h_r = gusset_size[4]
            lg_v_r = gusset_size[5]
            lsf_h_r = gusset_size[6]
            lsf_v_r = gusset_size[7]
            i_max = gusset_size[9]
            j_max = gusset_size[10]

            if self.config_form == "人字" or self.config_form == "V字":
                l_rib_c = max(lc, self.lc_min)
                lg_h_c = gusset_size[19]
                lg_v_c = gusset_size[20]
                lsf_h_c = gusset_size[21]
                lsf_v_c = gusset_size[22]
                ds = max(lg_v_c, lr / 2 * math.sin(θ) + l_rib_c * math.cos(θ) + self.d_min)
                ds_mid = lg_h_c - 2 * lg_v_c
                # 中间节点板加劲肋布置数量
                if ds_mid < 0.5 * ds:
                    ns_mid = 1
                elif 0.5 * ds <= ds_mid < ds:
                    ns_mid = 2
                else:
                    ns_mid = 3
            else:
                l_rib_c = 0
                ds = 0
                ds_mid = 0
                ns_mid = 0

            l_rib_list.extend([ds, ds_mid, ns_mid])

            for i in range(1, i_max + 1):
                # 节点板有效宽度
                be_l = dj + 2 * l_rib_l * math.tan(30*math.pi/180)
                # 左侧节点板
                x2_l = lsf_h_l + lr/2*math.sin(θ) - l_rib_l*math.cos(θ)
                y2_l = lsf_v_l + lr/2*math.cos(θ) - l_rib_l*math.sin(θ)
                x1_l = x2_l - be_l/2*math.sin(θ)
                y1_l = y2_l + be_l/2*math.cos(θ)
                x3_l = x2_l + be_l/2*math.sin(θ)
                y3_l = y2_l - be_l/2*math.cos(θ)
                bea_l = be_l + min(0, x1_l/math.sin(θ)) + min(0, y3_l/math.cos(θ))      # 节点板实际有效宽度
                l1_l = min(x1_l/math.cos(θ), y1_l/math.sin(θ))
                l2_l = min(x2_l/math.cos(θ), y2_l/math.sin(θ))
                l3_l = min(x3_l/math.cos(θ), y3_l/math.sin(θ))
                lc_l = max(l1_l, l2_l, l3_l)

                σs_l = math.pi**2*self.e*bea_l*tc/(k*lc_l/r)**2
                if σs_l <= 1.2*nd:
                    if i <= i_max:
                        l_rib_l += self.interval_gusset*i
                    else:
                        return
                else:
                    if self.joint_form == "十字":
                        wei_gusset_l = self.ρs*(lg_h_l*lg_v_l*tc + (lsf_h_l + lsf_v_l)*self.wsf*self.tsf +
                                                (wj - tc)*tc*l_rib_l)/10**9
                    else:
                        wei_gusset_l = self.ρs*(lg_h_l*lg_v_l*tc + (lsf_h_l + lsf_v_l)*self.wsf*self.tsf +
                                                (wj - tc)*tc*l_rib_l*2)/10**9
                    l_rib_list.extend([l_rib_l, σs_l, wei_gusset_l])
                    break

            for j in range(1, j_max + 1):
                # 右侧节点板
                be_r = dj + 2 * l_rib_r * math.tan(30*math.pi/180)
                x2_r = lsf_h_r + lr/2*math.sin(θ) - l_rib_r*math.cos(θ)
                y2_r = lsf_v_r + lr/2*math.cos(θ) - l_rib_r*math.sin(θ)
                x1_r = x2_r - be_r/2*math.sin(θ)
                y1_r = y2_r + be_r/2*math.cos(θ)
                x3_r = x2_r + be_r/2*math.sin(θ)
                y3_r = y2_r - be_r/2*math.cos(θ)
                bea_r = be_r + min(0, x1_r/math.sin(θ)) + min(0, y3_r/math.cos(θ))
                l1_r = min(x1_r/math.cos(θ), y1_r/math.sin(θ))
                l2_r = min(x2_r/math.cos(θ), y2_r/math.sin(θ))
                l3_r = min(x3_r/math.cos(θ), y3_r/math.sin(θ))
                lc_r = max(l1_r, l2_r, l3_r)

                σs_r = math.pi**2*self.e*bea_r*tc/(k*lc_r/r)**2
                if σs_r <= 1.2*nd:
                    if j <= j_max:
                        l_rib_r += self.interval_gusset*j
                    else:
                        return
                else:
                    if self.joint_form == "十字":
                        wei_gusset_r = self.ρs*(lg_h_r*lg_v_r*tc + (lsf_h_r + lsf_v_r)*self.wsf*self.tsf +
                                                (wj - tc)*tc*l_rib_r)/10**9
                    else:
                        wei_gusset_r = self.ρs*(lg_h_r*lg_v_r*tc + (lsf_h_r + lsf_v_r)*self.wsf*self.tsf +
                                                (wj - tc)*tc*l_rib_r*2)/10**9
                    l_rib_list.extend([l_rib_r, σs_r, wei_gusset_r])
                    break

            if self.config_form == "人字" or self.config_form == "V字":

                lg_h_c = gusset_size[19]
                lg_v_c = gusset_size[20]
                lsf_h_c = gusset_size[21]
                lsf_v_c = gusset_size[22]
                m_max = gusset_size[24]
                for m in range(1, m_max + 1):
                    # 中间节点板
                    be_c = dj + 2 * l_rib_c * math.tan(30*math.pi/180)
                    x2_c = ds - lr / 2 * math.sin(θ) - l_rib_c * math.cos(θ)
                    y2_c = lsf_v_c + lr / 2 * math.cos(θ) - l_rib_c * math.sin(θ)
                    x1_c = x2_c - be_c / 2 * math.sin(θ)
                    y1_c = y2_c + be_c / 2 * math.cos(θ)
                    x3_c = x2_c + be_c / 2 * math.sin(θ)
                    y3_c = y2_c - be_c / 2 * math.cos(θ)
                    bea_c = be_c + min(0, x1_c / math.sin(θ)) + min(0, y3_c / math.cos(θ))
                    l1_c = min(x1_c / math.cos(θ), y1_c / math.sin(θ))
                    l2_c = min(x2_c / math.cos(θ), y2_c / math.sin(θ))
                    l3_c = min(x3_c / math.cos(θ), y3_c / math.sin(θ))
                    lc_c = max(l1_c, l2_c, l3_c)

                    σs_c = math.pi ** 2 * self.e * bea_c * tc / (k * lc_c / r) ** 2
                    if σs_c <= 1.2 * nd:
                        if m <= m_max:
                            l_rib_c += self.interval_gusset * m
                        else:
                            return
                    else:
                        if self.joint_form == "十字":
                            wei_gusset_c = self.ρs * (lg_h_c*lg_v_c*tc + (lsf_h_c + lsf_v_c)*self.wsf*self.tsf +
                                                      (wj - tc)*tc*l_rib_c)/10**9
                        else:
                            wei_gusset_c = self.ρs*(lg_h_c*lg_v_c*tc + (lsf_h_c + lsf_v_c)*self.wsf*self.tsf +
                                                      (wj - tc)*tc*l_rib_c*2 + self.wsf*self.tsf*ns_mid)/10**9
                        l_rib_list.extend([l_rib_c, σs_c, wei_gusset_c])
                        break
            # else:
            #     σs_c = 0
            #     wei_gusset_c = 0
            #     l_rib_list.extend([l_rib_c, σs_c, wei_gusset_c])
                # break
            return l_rib_list

    def gusset_stiffness(self, tc, tst):
        """节点板刚度计算"""
        if self.tsf == 0:
            β = 1
        else:
            β = 1.1
            
    def brb_detail_size(self, tc, tst):
        """brb详细尺寸"""
        brb = self.calculation_brb(tc, tst)
        gusset = self.gusset_size_rev(tc, tst)
        wj = brb[0]
        dj = brb[1]
        wc = brb[2]
        dc = brb[3]
        w = brb[4]
        d = brb[5]
        aj = brb[6]
        ac = brb[7]
        lt = brb[17]
        lx = brb[18]
        ln = self.ln
        ls = self.ls
        l_brb = gusset[8]
        lst = l_brb - 2*self.th - 2*ls
        
        if self.stiff_match == "考虑":
            lc = 0.5*l_brb
        else:
            lc = l_brb - (ln + ls + lt + lx)*2

        if lc < 0.5 * l_brb:
            return

        # brb用钢量（kg）
        wei_c = round(self.ρs * lc * ac / 10**9)
        wei_j = round(2 * self.ρs * (ln + ls + lt + lx) * aj / 10**9)
        wei_st = round(self.ρs * ((w * d - (w - 2 * tst) * (d - 2 * tst)) * lst + 2 * w * d * self.th) / 10**9)
        wei_steel = round(wei_c + wei_j + wei_st)
        # 灌浆料
        v_con = ((w - 2 * tst) * (d - 2 * tst) * lst - 2 * (ls + lx - self.th) * aj - 2 * lt * (
                    aj + ac) / 2 - lc * ac) / 10 ** 9
        wei_con = round(self.uw*v_con*100)
        wei_total = wei_steel + wei_con

        # brb造价
        price_brb = round(v_con*self.unit_price("灌浆料")) + wei_j*self.unit_price(self.joint_material)/1000 + \
                    wei_st*self.unit_price(self.st_mat)/1000 + wei_c*self.unit_price(self.core_material)/1000

        return wj, dj, wc, dc, w, d, lt, lx, ln, ls, l_brb, lst, lc, wei_steel, wei_con, wei_total, price_brb

    def embed_size(self, tc, tst):
        """预埋件尺寸计算"""
        if self.config_form == '人字':
            db_l = self.db_low/2
            db_r = self.db_low/2
            db_c = self.db_up/2
        elif self.config_form == 'V字':
            db_l = self.db_up/2
            db_r = self.db_up/2
            db_c = self.db_low/2
        elif self.config_form == '/型':
            db_l = self.db_low/2
            db_r = self.db_up/2
            db_c = 0
        else:
            db_l = self.db_up/2
            db_r = self.db_low/2
            db_c = 0

        if self.structure_type == "钢结构":
            return
        else:
            gusset_size = self.gusset_size_rev(tc, tst)
            lg_h_l = gusset_size[0]
            lg_v_l = gusset_size[1]
            lg_h_r = gusset_size[4]
            lg_v_r = gusset_size[5]
            # lg_h_c = gusset_size[17]
            # lg_v_c = gusset_size[18]
            hub_l = gusset_size[11]
            huc_l = gusset_size[12]
            vub_l = gusset_size[13]
            vuc_l = gusset_size[14]
            hub_r = gusset_size[15]
            huc_r = gusset_size[16]
            vub_r = gusset_size[17]
            vuc_r = gusset_size[18]
            # hub_c = gusset_size[21]

            if self.embed_form == "开缝H钢":
                conn = pymysql.connect(
                    host='localhost',
                    user='root',
                    port=3306,
                    password='0026',
                    database='damping_project'
                )

                cur = conn.cursor()
                cur.execute("select 抗拉设计强度 from concrete_design where 砼强度等级=(%s)", self.bm_material)
                fc_b = cur.fetchone()[0]
                cur.execute("select 抗拉设计强度 from concrete_design where 砼强度等级=(%s)", self.col_material)
                fc_c = cur.fetchone()[0]
                cur.execute("select 弹性模量 from concrete_design where 砼强度等级=(%s)",self.bm_material)
                ec_b = cur.fetchone()[0]
                cur.execute("select 弹性模量 from concrete_design where 砼强度等级=(%s)",self.col_material)
                ec_c = cur.fetchone()[0]
                cur.execute("select * from material_design_strength where 牌号=(%s) and 厚度下<= (%s)<厚度上",
                            (self.steel_mat, self.t2))
                ft = cur.fetchone()[4]
                fv = cur.fetchone()[5]
                cur.close()
                conn.close()

                # 栓钉抗剪承载力
                asd = math.pi*self.stud_dim**2/4
                v_sd_bm = min(0.43*asd*math.sqrt(ec_b*fc_b)/1000, 0.7*1.67*215*asd/1000)
                v_sd_col = min(0.43*asd*math.sqrt(ec_c*fc_c)/1000, 0.7*1.67*215*asd/1000)
                # 梁埋件腹板抗剪承载力
                acb_l = (self.h1_l - self.t1 - self.t3)*self.t2
                acb_r = (self.h1_r - self.t1 - self.t3)*self.t2

                aw = self.b2*self.t2
                nt =aw*ft/1000
                vb_l = min(0.26*acb_l*math.sqrt(ec_b*fc_b)/1000, aw*fv/1000)
                vb_r = min(0.26*acb_r*math.sqrt(ec_b*fc_b)/1000, aw*fv/1000)

                # 柱埋件腹板抗剪承载力
                acc_l = (self.h2_l - self.t1 - self.t3)*self.t2
                acc_r = (self.h2_r - self.t1 - self.t3)*self.t2
                vc_l = min(0.26*acc_l*math.sqrt(ec_c*fc_c)/1000, aw*fv/1000)
                vc_r = min(0.26*acc_r*math.sqrt(ec_c*fc_c)/1000, aw*fv/1000)
                λb_l = vb_l/v_sd_bm
                λb_r = vb_r/v_sd_bm
                λc_l = vc_l/v_sd_col
                λc_r = vc_r/v_sd_col
                p_b = 1/v_sd_bm
                p_c = 1/v_sd_col
                q = 1/nt

                if self.web_type == "单腹板":
                    # 角部梁上预埋件
                    n1_l = (2*p_b*hub_l - math.sqrt(4*p_b**2*hub_l**2 - (4 - λb_l**2)*(p_b**2*hub_l**2 + q**2*λb_l**2*vub_l**2)))/(4 - λb_l**2)
                    n1_r = (2*p_b*hub_r - math.sqrt(4*p_b**2*hub_r**2 - (4 - λb_r**2)*(p_b**2*hub_r**2 + q**2*λb_r**2*vub_r**2)))/(4 - λb_r**2)
                    l1_l = math.ceil(max(lg_h_l + 100, 100*n1_l)/100)*100
                    l1_r = math.ceil(max(lg_h_r + 100, 100*n1_r)/100)*100
                    n1_l = l1_l/100         # 腹板条数
                    n1_r = l1_r/100
                    nsd1_l = l1_l / 50      # 栓钉个数
                    nsd1_r = l1_r / 50

                    # 角部柱上预埋件
                    n2_l = (2*p_c*vuc_l - math.sqrt(4*p_c**2*vuc_l**2 - (4 - λc_l**2)*(p_c**2*vuc_l**2 + q**2*λc_l**2*huc_l**2)))/(4 - λc_l**2)
                    n2_r = (2*p_c*vuc_r - math.sqrt(4*p_c**2*vuc_r**2 - (4 - λc_r**2)*(p_c**2*vuc_r**2 + q**2*λc_r**2*huc_r**2)))/(4 - λc_r**2)
                    l2_l = math.ceil(max(lg_v_l + 100, 100*n2_l)/100)*100
                    l2_r = math.ceil(max(lg_v_r + 100, 100*n2_r)/100)*100
                    n2_l = l2_l/100         # 腹板条数
                    n2_r = l2_r/100
                    nsd2_l = l2_l/50        # 栓钉个数
                    nsd2_r = l2_r/50

                    # 开缝H钢预埋件各部分重量
                    if self.bm_l_st == 0:  # 非共用预埋件
                        wei_em1_l = round(self.ρs * (l1_l * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h1_l - self.t1 - self.t3) * self.b2 * self.t2 * n1_l) / 10 ** 9)
                    else:  # 共用预埋件
                        wei_em1_l = round(self.ρs * (l1_l * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h1_l - self.t1 - self.t3) * self.b2 * self.t2 * n1_l) / 2 / 10 ** 9)
                    if self.bm_r_st == 0:
                        wei_em1_r = round(self.ρs * (l1_r * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h1_r - self.t1 - self.t3) * self.b2 * self.t2 * n1_r) / 10 ** 9)
                    else:
                        wei_em1_r = round(self.ρs * (l1_r * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h1_r - self.t1 - self.t3) * self.b2 * self.t2 * n1_r) / 2 / 10 ** 9)
                    if self.col_l_st == 0:  # 非共用预埋件
                        wei_em2_l = round(self.ρs * (l2_l * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h2_l - self.t1 - self.t3) * self.b2 * self.t2 * n2_l) / 10 ** 9)
                    else:  # 共用预埋件
                        wei_em2_l = round(self.ρs * (l2_l * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h2_l - self.t1 - self.t3) * self.b2 * self.t2 * n2_l) / 2 / 10 ** 9)
                    if self.col_r_st == 0:
                        wei_em2_r = round(self.ρs * (l2_r * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h2_r - self.t1 - self.t3) * self.b2 * self.t2 * n2_r) / 10 ** 9)
                    else:
                        wei_em2_r = round(self.ρs * (l2_r * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h2_r - self.t1 - self.t3) * self.b2 * self.t2 * n2_r) / 2 / 10 ** 9)

                    if self.config_form == "人字" or self.config_form == "V字":
                        lg_h_c = gusset_size[19]
                        lg_v_c = gusset_size[20]
                        hub_c = gusset_size[23]
                        acb_c = (self.h_c - self.t1 - self.t3) * self.t2
                        vb_c = min(0.26 * acb_c * math.sqrt(ec_b * fc_b) / 1000, aw * fv / 1000)
                        nc = hub_c/vb_c
                        l_c = math.ceil(max(lg_h_c + 200, nc*100)/100)*100
                        n_c = l_c/100       # 腹板条数
                        nsd_c = l_c/50      # 栓钉个数

                        # 栓钉总数
                        nsd = nsd1_l + nsd1_r + nsd2_l + nsd2_r + nsd_c
                        if self.bm_c_st == 0:  # 非共用预埋件
                            wei_em_c = round(self.ρs * (l_c * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                    self.h_c - self.t1 - self.t3) * self.b2 * self.t2 * n_c) / 10 ** 9)
                        else:  # 共用预埋件
                            wei_em_c = round(self.ρs * (l_c * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                    self.h_c - self.t1 - self.t3) * self.b2 * self.t2 * n_c) / 2 / 10 ** 9)

                        # 开缝H钢预埋件总造价
                        wei_total = wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r + wei_em_c
                        price_embed_total = wei_total * self.unit_price(
                            self.steel_mat) / 1000 + nsd * self.unit_price("栓钉")

                        wei_em = (wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r + wei_em_c) / 2
                        price_embed = price_embed_total / 2

                        return l1_l, l1_r, l2_l, l2_r, wei_em, price_embed, l_c

                    else:
                        # 栓钉总数
                        nsd = nsd1_l + nsd1_r + nsd2_l + nsd2_r
                        # 开缝H钢预埋件总造价
                        wei_total = wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r
                        price_embed_total = wei_total * self.unit_price(
                            self.steel_mat) / 1000 + nsd * self.unit_price("栓钉")
                        wei_em = wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r
                        price_embed = price_embed_total
                        return l1_l, l1_r, l2_l, l2_r, wei_em, price_embed

                else:
                    # 角部梁上预埋件
                    n1_l = (p_b*hub_l - math.sqrt(p_b**2*hub_l**2 - (1 - λb_l**2)*(p_b**2*hub_l**2 + q**2*λb_l**2*vub_l**2)))/(1 - λb_l**2)
                    n1_r = (p_b*hub_r - math.sqrt(p_b**2*hub_r**2 - (1 - λb_r**2)*(p_b**2*hub_r**2 + q**2*λb_r**2*vub_r**2)))/(1 - λb_r**2)
                    l1_l = math.ceil(max(lg_h_l + 100, 50*n1_l)/100)*100
                    l1_r = math.ceil(max(lg_h_r + 100, 50*n1_r)/100)*100
                    n1_l = l1_l/50
                    n1_r = l1_r/50
                    nsd1_l = l1_l / 50      # 栓钉个数
                    nsd1_r = l1_r / 50

                    # 角部柱上预埋件
                    n2_l = (p_c*vuc_l - math.sqrt(p_c**2*vuc_l**2 - (1 - λc_l**2)*(p_c**2*vuc_l**2 + q**2*λc_l**2*huc_l**2)))/(1 - λc_l**2)
                    n2_r = (p_c*vuc_r - math.sqrt(p_c**2*vuc_r**2 - (1 - λc_r**2)*(p_c**2*vuc_r**2 + q**2*λc_r**2*huc_r**2)))/(1 - λc_r**2)
                    l2_l = math.ceil(max(lg_v_l + 100, 50*n2_l)/100)*100
                    l2_r = math.ceil(max(lg_v_r + 100, 50*n2_r)/100)*100
                    n2_l = l2_l/50
                    n2_r = l2_r/50
                    nsd2_l = l2_l/50        # 栓钉个数
                    nsd2_r = l2_r/50

                    # 开缝H钢预埋件各部分重量
                    if self.bm_l_st == 0:  # 非共用预埋件
                        wei_em1_l = round(self.ρs * (l1_l * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h1_l - self.t1 - self.t3) * self.b2 * self.t2 * n1_l) / 10 ** 9)
                    else:  # 共用预埋件
                        wei_em1_l = round(self.ρs * (l1_l * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h1_l - self.t1 - self.t3) * self.b2 * self.t2 * n1_l) / 2 / 10 ** 9)
                    if self.bm_r_st == 0:
                        wei_em1_r = round(self.ρs * (l1_r * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h1_r - self.t1 - self.t3) * self.b2 * self.t2 * n1_r) / 10 ** 9)
                    else:
                        wei_em1_r = round(self.ρs * (l1_r * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h1_r - self.t1 - self.t3) * self.b2 * self.t2 * n1_r) / 2 / 10 ** 9)
                    if self.col_l_st == 0:  # 非共用预埋件
                        wei_em2_l = round(self.ρs * (l2_l * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h2_l - self.t1 - self.t3) * self.b2 * self.t2 * n2_l) / 10 ** 9)
                    else:  # 共用预埋件
                        wei_em2_l = round(self.ρs * (l2_l * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h2_l - self.t1 - self.t3) * self.b2 * self.t2 * n2_l) / 2 / 10 ** 9)
                    if self.col_r_st == 0:
                        wei_em2_r = round(self.ρs * (l2_r * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h2_r - self.t1 - self.t3) * self.b2 * self.t2 * n2_r) / 10 ** 9)
                    else:
                        wei_em2_r = round(self.ρs * (l2_r * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                self.h2_r - self.t1 - self.t3) * self.b2 * self.t2 * n2_r) / 2 / 10 ** 9)

                    if self.config_form == "人字" or self.config_form == "V字":
                        lg_h_c = gusset_size[19]
                        lg_v_c = gusset_size[20]
                        hub_c = gusset_size[23]
                        acb_c = (self.h_c - self.t1 - self.t3) * self.t2
                        vb_c = min(0.26 * acb_c * math.sqrt(ec_b * fc_b) / 1000, aw * fv / 1000)
                        n_c = hub_c/vb_c
                        l_c = math.ceil(max(lg_h_c + 200, n_c*50)/100)*100
                        n_c = l_c/50
                        nsd_c = l_c/50      # 栓钉个数

                        # 栓钉总数
                        nsd = nsd1_l + nsd1_r + nsd2_l + nsd2_r + nsd_c
                        if self.bm_c_st == 0:  # 非共用预埋件
                            wei_em_c = round(self.ρs * (l_c * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                    self.h_c - self.t1 - self.t3) * self.b2 * self.t2 * n_c) / 10 ** 9)
                        else:  # 共用预埋件
                            wei_em_c = round(self.ρs * (l_c * (self.b1 * self.t1 + self.b3 * self.t3) + (
                                    self.h_c - self.t1 - self.t3) * self.b2 * self.t2 * n_c) / 2 / 10 ** 9)

                        # 开缝H钢预埋件总造价
                        wei_total = wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r + wei_em_c
                        price_embed_total = wei_total * self.unit_price(
                            self.steel_mat) / 1000 + nsd * self.unit_price("栓钉")
                        wei_em = (wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r + wei_em_c) / 2
                        price_embed = price_embed_total / 2

                        return l1_l, l1_r, l2_l, l2_r, wei_em, price_embed, l_c

                    else:
                        # 栓钉总数
                        nsd = nsd1_l + nsd1_r + nsd2_l + nsd2_r
                        # 开缝H钢预埋件总造价
                        wei_total = wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r
                        price_embed_total = wei_total * self.unit_price(
                            self.steel_mat) / 1000 + nsd * self.unit_price("栓钉")
                        wei_em = wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r
                        price_embed = price_embed_total
                        return l1_l, l1_r, l2_l, l2_r, wei_em, price_embed

            else:
                conn = pymysql.connect(
                    host='localhost',
                    user='root',
                    port=3306,
                    password='0026',
                    database='damping_project'
                )

                cur = conn.cursor()
                cur.execute("select 抗压设计强度 from concrete_design where 砼强度等级=(%s)", self.bm_material)
                fc_b = cur.fetchone()[0]
                cur.execute("select 抗压设计强度 from concrete_design where 砼强度等级=(%s)", self.col_material)
                fc_c = cur.fetchone()[0]
                cur.close()
                conn.close()
                # 钢筋面积
                arb = math.pi*self.rebar_dim**2/4
                # 钢筋屈服强度
                if self.rebar_material == "HPB300":
                    fy = 270
                else:
                    fy = 300
                # 锚板弯曲变形折减系数
                αb = 0.6 + 0.25*self.t/self.rebar_dim
                # 锚筋的受剪承载力系数, αv = (4 - 0.08d) √(f_c / f_y)
                αv_b = (4 - 0.08*self.rebar_dim)*math.sqrt(fc_b/fy)
                αv_c = (4 - 0.08*self.rebar_dim)*math.sqrt(fc_c/fy)
                uw_rebar = math.pi * self.rebar_dim ** 2 / 4 / 10 ** 9 * self.ρs  # 钢筋单位重量（kg/mm）
                # 左侧角部预埋件
                as1_l = 1000*hub_l/self.ar/αv_b/fy + 1000*vub_l/0.8/αb/fy     # 梁埋件
                as2_l = 1000*vuc_l/self.ar/αv_c/fy + 1000*huc_l/0.8/αb/fy     # 柱埋件
                n1_l = math.ceil(max((lg_h_l + self.b1 - 2*self.c1 + 100)/self.b1, as1_l/self.m/arb))
                n2_l = math.ceil(max((lg_v_l + self.b1 - 2*self.c1 + 100)/self.b1, as2_l/self.m/arb))
                l1_l = 2*self.c1 + (n1_l - 1)*self.b1
                l2_l = 2*self.c1 + (n2_l - 1)*self.b1
                wei_em1_stl_l = round(self.b_ * l1_l*self.t*self.ρs/10**9)
                wei_em2_stl_l = round(self.b_ * l2_l*self.t*self.ρs/10**9)
                if self.bm_l_st == 0:
                    wei_em1_rba_l = round(self.lae * uw_rebar * n1_l)
                    wei_em1_l = wei_em1_stl_l + wei_em1_rba_l
                else:
                    wei_em1_rba_l = round(db_l*uw_rebar*n1_l)
                    wei_em1_l = wei_em1_stl_l + wei_em1_rba_l
                if self.col_l_st == 0:
                    wei_em2_rba_l = round(self.lae * uw_rebar * n2_l)
                    wei_em2_l = wei_em2_stl_l + wei_em2_rba_l
                else:
                    wei_em2_rba_l = round(db_l*uw_rebar*n2_l)
                    wei_em2_l = wei_em2_stl_l + wei_em2_rba_l
                # 右侧角部预埋件
                as1_r = 1000*hub_r/self.ar/αv_b/fy + 1000*vub_r/0.8/αb/fy     # 梁埋件
                as2_r = 1000*vuc_r/self.ar/αv_c/fy + 1000*huc_r/0.8/αb/fy     # 柱埋件
                n1_r = math.ceil(max((lg_h_r + self.b1 - 2*self.c1 + 100)/self.b1, as1_r/self.m/arb))
                n2_r = math.ceil(max((lg_v_r + self.b1 - 2*self.c1 + 100)/self.b1, as2_r/self.m/arb))
                l1_r = 2*self.c1 + (n1_r - 1)*self.b1
                l2_r = 2*self.c1 + (n2_r - 1)*self.b1
                wei_em1_stl_r = round(self.b_ * l1_r*self.t*self.ρs/10**9)
                wei_em2_stl_r = round(self.b_ * l2_r*self.t*self.ρs/10**9)
                if self.bm_r_st == 0:
                    wei_em1_rba_r = round(self.lae * uw_rebar * n1_r)
                    wei_em1_r = wei_em1_stl_r + wei_em1_rba_r
                else:
                    wei_em1_rba_r = round(db_r*uw_rebar*n1_r)
                    wei_em1_r = wei_em1_stl_r + wei_em1_rba_r
                if self.col_r_st == 0:
                    wei_em2_rba_r = round(self.lae * uw_rebar * n2_r)
                    wei_em2_r = wei_em2_stl_r + wei_em2_rba_r
                else:
                    wei_em2_rba_r = round(db_r*uw_rebar*n2_r)
                    wei_em2_r = wei_em2_stl_r + wei_em2_rba_r
                # 中部预埋件
                if self.config_form == "人字" or self.config_form == "V字":

                    lg_h_c = gusset_size[19]
                    lg_v_c = gusset_size[20]
                    hub_c = gusset_size[23]

                    as_c = 1000*hub_c/self.ar/αv_b/fy
                    n_c = math.ceil(max((lg_h_c + self.b1 - 2*self.c1 + 200)/self.b1, as_c/self.m/arb))
                    l_c = 2 * self.c1 + (n_c - 1) * self.b1
                    wei_em_stl_c = round(self.b_ * l_c*self.t*self.ρs/10**9)
                    if self.bm_c_st == 0:
                        wei_em_rba_c = round(self.lae * uw_rebar * n_c)
                        wei_em_c = wei_em_stl_c + wei_em_rba_c
                    else:
                        wei_em_rba_c = round(db_c*uw_rebar*n_c)
                        wei_em_c = wei_em_stl_c + wei_em_rba_c
                    # 锚筋预埋件总造价
                    wei_plate = wei_em1_stl_l + wei_em1_stl_r + wei_em2_stl_l + wei_em2_stl_r + wei_em_stl_c
                    wei_rebar = wei_em1_rba_l + wei_em1_rba_r + wei_em2_rba_l + wei_em2_rba_r + wei_em_rba_c
                    price_embed_total = wei_plate * self.unit_price(self.plate_material) / 1000 + \
                                        wei_rebar * self.unit_price(self.rebar_material) / 1000

                    wei_em = (wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r + wei_em_c) / 2
                    price_embed = price_embed_total / 2
                    return l1_l, l1_r, l2_l, l2_r, wei_em, price_embed, l_c
                else:
                    # 锚筋预埋件总造价
                    wei_plate = wei_em1_stl_l + wei_em1_stl_r + wei_em2_stl_l + wei_em2_stl_r
                    wei_rebar = wei_em1_rba_l + wei_em1_rba_r + wei_em2_rba_l + wei_em2_rba_r
                    price_embed_total = wei_plate*self.unit_price(self.plate_material)/1000 + \
                                  wei_rebar*self.unit_price(self.rebar_material)/1000
                    wei_em = wei_em1_l + wei_em2_l + wei_em1_r + wei_em2_r
                    price_embed = price_embed_total
                    return l1_l, l1_r, l2_l, l2_r, wei_em, price_embed

    def calculation(self, table, axis, num):
        # 从数据库获取设计总信息
        conn = sqlite3.connect(self.pro_dir)
        cur = conn.cursor()
        try:
            cur.execute("select * from structure_summary where 所在轴线=(?)", [axis])
            rej = cur.fetchone()
            self.structure_type = rej[2]
            self.damping_type = rej[3]
            self.span = rej[4]
            self.ele_bottom = rej[5]
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

        conn = sqlite3.connect(self.pro_dir)
        cur = conn.cursor()
        cur.execute("select * from " + table + " where 层号=(?)", [num])
        rej = cur.fetchone()
        self.story_num = rej[0]
        self.h_story = rej[1]
        self.db_low = rej[2]
        self.db_up = rej[3]
        self.tf_low = rej[4]
        self.tf_up = rej[5]
        self.wc_l = rej[6]
        self.wc_r = rej[7]
        self.ec_l = rej[8]
        self.ec_r = rej[9]
        self.ae = rej[10]
        self.force = rej[11]
        # self.l_brb = rej[12]
        self.nby = rej[13]
        self.beta = rej[14]
        self.w_lim = rej[15]
        self.d_lim = rej[16]
        self.embed_form = rej[17]
        self.outlook = rej[18]
        self.stiff_match = rej[19]
        self.brb_type = rej[20]
        self.config_form = rej[21]
        self.joint_material = rej[22]
        self.core_material = rej[23]
        self.joint_form = rej[24]
        self.core_form = rej[25]
        self.connect_form = rej[26]
        self.tc_list = rej[27].split(',')
        self.tc_list.pop()
        self.tst_list = rej[28].split(',')
        self.tst_list.pop()

        self.get_design_summary_data()

        if self.config_form == "人字" or self.config_form == "V字":
            brb_count = 2
        else:
            brb_count = 1
        conn = sqlite3.connect(self.pro_dir)
        cur = conn.cursor()
        if self.structure_type == "钢筋混凝土结构":
            if self.embed_form == "开缝H钢":
                cur.execute("select * from embed_steel_info where 所在轴线=(?) and 层号=(?)", (axis, num))
                embed_info = cur.fetchone()
                self.steel_mat = embed_info[2]
                self.web_type = embed_info[3]
                self.stud_dim = embed_info[4]
                self.bm_material = embed_info[5]
                self.col_material = embed_info[6]
                self.b1 = embed_info[7]
                self.b2 = embed_info[8]
                self.b3 = embed_info[9]
                self.t1 = embed_info[10]
                self.t2 = embed_info[11]
                self.t3 = embed_info[12]
                self.c = embed_info[13]
                self.d = embed_info[14]
                self.h1_l = embed_info[15]
                self.h1_r = embed_info[16]
                self.h_c = embed_info[17]
                self.h2_l = embed_info[18]
                self.h2_r = embed_info[19]

                self.bm_l_st = embed_info[20]
                self.bm_r_st = embed_info[21]
                self.bm_c_st = embed_info[22]
                self.col_l_st = embed_info[23]
                self.col_r_st = embed_info[24]
            else:
                cur.execute("select * from embed_rebar_info where 所在轴线=(?) and 层号=(?)", (axis, num))
                embed_info = cur.fetchone()
                self.plate_material = embed_info[2]
                self.rebar_material = embed_info[3]
                self.rebar_dim = embed_info[4]
                self.bm_material = embed_info[5]
                self.col_material = embed_info[6]
                self.m = embed_info[7]
                self.t = embed_info[8]
                self.alpha = embed_info[9]
                self.ab = embed_info[10]
                self.ar = embed_info[11]
                self.b = embed_info[12]
                self.b1 = embed_info[13]
                self.c = embed_info[14]
                self.c1 = embed_info[15]
                self.b_ = embed_info[16]
                self.lae = embed_info[17]
                self.bm_l_st = embed_info[18]
                self.bm_r_st = embed_info[19]
                self.bm_c_st = embed_info[20]
                self.col_l_st = embed_info[21]
                self.col_r_st = embed_info[22]

        s_ = self.span - self.ec_l + self.ec_r
        h_ = self.h_story - self.tf_up - self.db_up / 2 + self.tf_low + self.db_low / 2

        if self.config_form == '人字':
            self.la = math.sqrt(s_ ** 2 / 4 + h_ ** 2)
            self.θ = math.atan(2 * h_ / s_) * 180 / math.pi
        elif self.config_form == 'V字':
            self.la = math.sqrt(s_ ** 2 / 4 + h_ ** 2)
            self.θ = math.atan(2 * h_ / s_) * 180 / math.pi
        elif self.config_form == '/型':
            self.la = math.sqrt(s_ ** 2 + h_ ** 2)
            self.θ = math.atan(h_ / s_) * 180 / math.pi
        else:
            self.la = math.sqrt(s_ ** 2 + h_ ** 2)
            self.θ = math.atan(h_ / s_) * 180 / math.pi

        result_list = []

        for tst in self.tst_list:
            for tc in self.tc_list:
                tst = int(tst)
                tc = int(tc)

                brb_result = self.calculation_brb(tc, tst)
                if not brb_result:
                    continue
                gusset_result = self.gusset_size(tc, tst)
                if not gusset_result:
                    continue
                gusset_rev_result = self.gusset_size_rev(tc, tst)
                if not gusset_rev_result:
                    continue
                lg_h_l = gusset_rev_result[0]
                lg_v_l = gusset_rev_result[1]
                lsf_h_l = gusset_rev_result[2]
                lsf_v_l = gusset_rev_result[3]
                lg_h_r = gusset_rev_result[4]
                lg_v_r = gusset_rev_result[5]
                lsf_h_r = gusset_rev_result[6]
                lsf_v_r = gusset_rev_result[7]

                # l_brb = gusset_rev_result[12]
                gusset_stability_result = self.gusset_stability(tc, tst)
                if not gusset_stability_result:
                    continue
                ds = gusset_stability_result[0]
                ds_mid = gusset_stability_result[1]
                ns_mid = gusset_stability_result[2]
                l_rib_l = gusset_stability_result[3]
                wei_gusset_l = gusset_stability_result[5]
                l_rib_r = gusset_stability_result[6]
                wei_gusset_r = gusset_stability_result[8]

                if self.config_form == "人字" or self.config_form == "V字":
                    wei_gusset_c = gusset_stability_result[11]
                    wei_gusset = round((wei_gusset_l + wei_gusset_r + wei_gusset_c) / 2)
                else:
                    wei_gusset = round(wei_gusset_l + wei_gusset_r)
                # 节点板造价
                price_gusset = self.unit_price(self.gusset_mat) * wei_gusset / 1000
                brb_detail_size = self.brb_detail_size(tc, tst)
                if not brb_detail_size:
                    continue
                wj = brb_detail_size[0]
                dj = brb_detail_size[1]
                wc = brb_detail_size[2]
                dc = brb_detail_size[3]
                w = brb_detail_size[4]
                d = brb_detail_size[5]
                lt = brb_detail_size[6]
                lx = brb_detail_size[7]
                ln = brb_detail_size[8]
                ls = brb_detail_size[9]
                l_brb = brb_detail_size[10]
                lst = brb_detail_size[11]
                lc = brb_detail_size[12]
                wei_stl = brb_detail_size[13]
                wei_con = brb_detail_size[14]
                wei_total = brb_detail_size[15]
                price_brb = brb_detail_size[16]

                conn = sqlite3.connect(self.pro_dir)
                cur = conn.cursor()
                if self.structure_type == "钢筋混凝土结构":
                    eb = self.embed_size(tc, tst)
                    lem1_l = eb[0]
                    lem1_r = eb[1]
                    lem2_l = eb[2]
                    lem2_r = eb[3]
                    wei_em = eb[4]
                    price_embed = eb[5]
                    if self.config_form == "人字" or self.config_form == "V字":
                        lem_c = eb[6]
                        lg_h_c = gusset_rev_result[19]
                        lg_v_c = gusset_rev_result[20]
                        lsf_h_c = gusset_rev_result[21]
                        lsf_v_c = gusset_rev_result[22]
                        l_rib_c = gusset_stability_result[9]

                        result_list.append((num, axis, self.nby, l_brb, tc, tst, self.th, w, d, wj, dj, wc, dc, ls, ln,
                                            lx, lt, lc, lst, wei_stl, wei_con, wei_total, brb_count, lg_h_l, lg_v_l,
                                            lsf_h_l, lsf_v_l, lg_h_r, lg_v_r, lsf_h_r, lsf_v_r, lg_h_c, lg_v_c, lsf_h_c,
                                            lsf_v_c, self.tsf, self.wsf,wei_gusset, lem1_l, lem1_r, lem2_l, lem2_r,
                                            lem_c, wei_em, price_brb, price_gusset,price_embed, self.size_c, self.gap_c,
                                            l_rib_l, l_rib_r,l_rib_c))
                    else:
                        result_list.append((num, axis, self.nby, l_brb, tc, tst, self.th, w, d, wj, dj, wc, dc, ls, ln,
                                            lx, lt, lc, lst, wei_stl, wei_con, wei_total, brb_count, lg_h_l, lg_v_l,
                                            lsf_h_l, lsf_v_l, lg_h_r, lg_v_r, lsf_h_r, lsf_v_r, self.tsf, self.wsf,
                                            wei_gusset, lem1_l, lem1_r, lem2_l, lem2_r, wei_em, price_brb, price_gusset,
                                            price_embed, self.size_c, self.gap_c, l_rib_l, l_rib_r))
                else:
                    if self.config_form == "人字" or self.config_form == "V字":
                        lg_h_c = gusset_rev_result[19]
                        lg_v_c = gusset_rev_result[20]
                        lsf_h_c = gusset_rev_result[21]
                        lsf_v_c = gusset_rev_result[22]
                        l_rib_c = gusset_stability_result[9]

                        result_list.append((num, axis, self.nby, l_brb, tc, tst, self.th, w, d, wj, dj, wc, dc, ls, ln,
                                            lx, lt, lc, lst,wei_stl, wei_con, wei_total, brb_count, lg_h_l, lg_v_l,
                                            lsf_h_l, lsf_v_l, lg_h_r, lg_v_r, lsf_h_r, lsf_v_r, lg_h_c, lg_v_c, lsf_h_c,
                                            lsf_v_c, self.tsf, self.wsf, wei_gusset, price_brb, price_gusset,
                                            self.size_c, self.gap_c,l_rib_l, l_rib_r,l_rib_c))
                    else:
                        result_list.append((num, axis, self.nby, l_brb, tc, tst, self.th, w, d, wj, dj, wc, dc, ls, ln,
                                            lx, lt, lc, lst, wei_stl, wei_con, wei_total, brb_count, lg_h_l, lg_v_l,
                                            lsf_h_l, lsf_v_l, lg_h_r, lg_v_r, lsf_h_r, lsf_v_r,self.tsf, self.wsf,
                                            wei_gusset, price_brb, price_gusset, self.size_c,self.gap_c, l_rib_l,
                                            l_rib_r))
        # 按BRB造价和外观排序
        if result_list:
            if self.structure_type == "钢筋混凝土结构":
                if self.config_form == "人字" or self.config_form == "V字":
                    result_list = sorted(result_list, key=lambda item: item[-8])
                else:
                    result_list = sorted(result_list, key=lambda item: item[-7])
            else:
                if self.config_form == "人字" or self.config_form == "V字":
                    result_list = sorted(result_list, key=lambda item: item[-7])
                else:
                    result_list = sorted(result_list, key=lambda item: item[-6])
            sorted(result_list, key=lambda item: item[7])
        else:
            print("框架%s第%s的层没有满足条件的解" % (axis, num))
        return result_list

    def cal_sel(self, table, axis, num):
        """计算选定项"""
        # 创建计算结果临时表
        sql_create_steel_output_temp = "create table if not exists output_steel_temp (id INTEGER primary key autoincrement,层号 int," \
                                       "所在轴线 varchar,Nby（kN） int,BRB长度（mm） int,tc（mm） int,tst（mm） int,th（mm） int,W（mm） int," \
                                       "D（mm） int,Wj（mm） int,Dj（mm） int,Wc（mm） int,Dc（mm） int,Ls（mm） int,Ln（mm） int,Lx（mm） int," \
                                       "Lt（mm） int,Lc（mm） int,Lst（mm） int,BRB用钢量（kg） int,BRB填充料（kg） int,BRB总重（kg） int,数量 int,lgh_l（mm） " \
                                       "int,lgv_l（mm） int,lsfh_l（mm） int,lsfv_l（mm） int,lgh_r（mm） int,lgv_r（mm） int,lsfh_r（mm） int," \
                                       "lsfv_r（mm） int,lgh_c（mm） int,lgv_c（mm） int,lsfh_c（mm） int,lsfv_c（mm） int,tsf（mm） int,Wsf（mm） " \
                                       "int,节点板重量（kg） int, BRB造价（元） int, 节点板造价（元） int,size_c int,gap_c int, l_rib_l int, l_rib_r int, l_rib_c int)"
        sql_create_con_output_temp = "create table if not exists output_con_temp (id INTEGER primary key autoincrement,层号 int," \
                                     "所在轴线 varchar,Nby（kN） int,BRB长度（mm） int,tc（mm） int,tst（mm） int,th（mm） int,W（mm） int," \
                                     "D（mm） int,Wj（mm） int,Dj（mm） int,Wc（mm） int,Dc（mm） int,Ls（mm） int,Ln（mm） int,Lx（mm） int," \
                                     "Lt（mm） int,Lc（mm） int,Lst（mm） int,BRB用钢量（kg） int,BRB填充料（kg） int,BRB总重（kg） int,数量 int,lgh_l（mm） " \
                                     "int,lgv_l（mm） int,lsfh_l（mm） int,lsfv_l（mm） int,lgh_r（mm） int,lgv_r（mm） int,lsfh_r（mm） int," \
                                     "lsfv_r（mm） int,lgh_c（mm） int,lgv_c（mm） int,lsfh_c（mm） int,lsfv_c（mm） int,tsf（mm） int,Wsf（mm） " \
                                     "int,节点板重量（kg） int,lem1_l（mm） int,lem1_r（mm） int,lem2_l（mm） int,lem2_r（mm） int,lem_c（mm） int," \
                                     "预埋件重量（kg） int, BRB造价（元） int, 节点板造价（元） int, 预埋件造价（元） int,size_c int,gap_c int, l_rib_l int, l_rib_r int, l_rib_c int)"

        result_list = self.calculation(table, axis, num)
        for calculation_result in result_list:
            conn = sqlite3.connect(self.pro_dir)
            cur = conn.cursor()
            if self.structure_type == "钢筋混凝土结构":
                cur.execute(sql_create_con_output_temp)
                table_output = "output_con_temp"
            else:
                cur.execute(sql_create_steel_output_temp)
                table_output = "output_steel_temp"
            self.to_output_database(table_output, calculation_result)

    def calculation_all(self, table=None, axis=None):
        """计算全部BRB（不带节点），均返回最优结果"""
        conn = sqlite3.connect(self.pro_dir)
        cur = conn.cursor()
        if table:
            cur.execute("select 层号 from " + table)
            storeys = cur.fetchall()
            for storey in storeys:
                num = int(storey[0])
                result_list = self.calculation(table, axis, num)
                if self.structure_type == "钢筋混凝土结构":
                    table_output = "con_output_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                else:
                    table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                if result_list:     # 判断是否有解
                    self.to_output_database(table_output, result_list[0])
        else:
            cur.execute("select 所在轴线 from structure_summary")
            axis_list = cur.fetchall()
            for axis_ in axis_list:
                axis = axis_[0]
                table_input = "input_" + '_'.join(re.split('[-*]', axis))
                cur.execute("select 层号 from " + table_input)
                storeys = cur.fetchall()
                for storey in storeys:
                    num = int(storey[0])
                    result_list = self.calculation(table_input, axis, num)
                    if self.structure_type == "钢筋混凝土结构":
                        table_output = "con_output_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                    else:
                        table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
                    if result_list:  # 判断是否有解
                        self.to_output_database(table_output, result_list[0])

    def to_output_database(self, table, data):
        conn = sqlite3.connect(self.pro_dir)
        cur = conn.cursor()
        if self.structure_type == "钢筋混凝土结构":
            if self.config_form == "人字" or self.config_form == "V字":
                sql_insert_con_output = "replace into " + table + \
                                        " (层号,所在轴线,Nby（kN）,BRB长度（mm）,tc（mm）,tst（mm）,th（mm）," \
                                        "W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）,Ls（mm）,Ln（mm）," \
                                        "Lx（mm）,Lt（mm）,Lc（mm）,Lst（mm）,BRB用钢量（kg）,BRB填充料（kg）," \
                                        "BRB总重（kg）,数量,lgh_l（mm）,lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）," \
                                        "lgh_r（mm）,lgv_r（mm）,lsfh_r（mm）,lsfv_r（mm）,lgh_c（mm）," \
                                        "lgv_c（mm）,lsfh_c（mm）,lsfv_c（mm）,tsf（mm）,Wsf（mm）," \
                                        "节点板重量（kg）,lem1_l（mm）,lem1_r（mm）,lem2_l（mm）,lem2_r（mm）," \
                                        "lem_c（mm）,预埋件重量（kg）,BRB造价（元）,节点板造价（元）,预埋件造价（元）," \
                                        "size_c,gap_c, l_rib_l, l_rib_r, l_rib_c) " \
                                        "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?," \
                                        "?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
                cur.execute(sql_insert_con_output, data)
            else:
                sql_insert_con_output = "replace into " + table + \
                                        " (层号,所在轴线,Nby（kN）, BRB长度（mm）,tc（mm）,tst（mm）,th（mm）," \
                                        "W（mm）, D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）,Ls（mm）,Ln（mm）," \
                                        "Lx（mm）,Lt（mm）,Lc（mm）,Lst（mm）,BRB用钢量（kg）,BRB填充料（kg）," \
                                        "BRB总重（kg）,数量,lgh_l（mm）,lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）," \
                                        "lgh_r（mm）,lgv_r（mm）,lsfh_r（mm）,lsfv_r（mm）,tsf（mm）,Wsf（mm）," \
                                        "节点板重量（kg）,lem1_l（mm）,lem1_r（mm）,lem2_l（mm）,lem2_r（mm）," \
                                        "预埋件重量（kg）,BRB造价（元）,节点板造价（元）,预埋件造价（元）," \
                                        "size_c,gap_c, l_rib_l,l_rib_r) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?," \
                                        "?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
                cur.execute(sql_insert_con_output, data)
        else:
            if self.config_form == "人字" or self.config_form == "V字":
                sql_insert_steel_output_temp = "replace into " + table + \
                                               " (层号,所在轴线,Nby（kN）,BRB长度（mm）,tc（mm）,tst（mm）," \
                                               "th（mm）,W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）," \
                                               "Ls（mm）,Ln（mm）,Lx（mm）,Lt（mm）,Lc（mm）,Lst（mm）," \
                                               "BRB用钢量（kg）,BRB填充料（kg）,BRB总重（kg）,数量,lgh_l（mm）," \
                                               "lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）,lgh_r（mm）,lgv_r（mm）," \
                                               "lsfh_r（mm）,lsfv_r（mm）,lgh_c（mm）,lgv_c（mm）,lsfh_c（mm）," \
                                               "lsfv_c（mm）,tsf（mm）,Wsf（mm）,节点板重量（kg）,BRB造价（元）, " \
                                               "节点板造价（元）,size_c,gap_c, l_rib_l,l_rib_r, l_rib_c) values " \
                                               "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?," \
                                               "?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
                cur.execute(sql_insert_steel_output_temp, data)
            else:
                sql_insert_steel_output_temp = "replace into " + table + \
                                               " (层号,所在轴线,Nby（kN）,BRB长度（mm）,tc（mm）,tst（mm）," \
                                               "th（mm）,W（mm）,D（mm）,Wj（mm）,Dj（mm）,Wc（mm）,Dc（mm）," \
                                               "Ls（mm）,Ln（mm）,Lx（mm）,Lt（mm）,Lc（mm）,Lst（mm）," \
                                               "BRB用钢量（kg）,BRB填充料（kg）,BRB总重（kg）,数量,lgh_l（mm）," \
                                               "lgv_l（mm）,lsfh_l（mm）,lsfv_l（mm）,lgh_r（mm）,lgv_r（mm）," \
                                               "lsfh_r（mm）,lsfv_r（mm）,tsf（mm）,Wsf（mm）,节点板重量（kg）," \
                                               "BRB造价（元）, 节点板造价（元）,size_c,gap_c, l_rib_l,l_rib_r) " \
                                               "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?," \
                                               "?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
                cur.execute(sql_insert_steel_output_temp, data)
        conn.commit()