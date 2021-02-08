import math
import re
import sqlite3
import sys
import pymysql
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QWidget, QApplication, QMessageBox
from add_brb_story import AddBrbStory
from edit_brb_story import EditBrbStory
from Resource.UI_damping_design import Ui_Form
from design_summary import DesignSummary


class DampingDesign(QWidget, Ui_Form):
    """新建减震结构框架"""
    new_frame_signal = pyqtSignal(list)
    frame_info_signal = pyqtSignal(list)

    def __init__(self):
        super(DampingDesign, self).__init__()
        self.setupUi(self)
        self.brb_story = AddBrbStory()
        # self.edit_story = EditBrbStory()
        self.brb_story.nby_cal_signal.connect(self.nby_cal_add)
        # self.edit_story.nby_cal_signal.connect(self.nby_cal_edit)
        self.frame_info_signal.connect(self.brb_story.pro_info)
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
        self.tsf = int(self.ds.tsf_le.text())
        self.wsf = int(self.ds.wsf_le.text())
        self.size_c = int(self.ds.size_c_le.text())
        self.gap_c = int(self.ds.gap_c_le.text())
        self.d_min = int(self.ds.d_min_le.text())
        self.lc_min = int(self.ds.lc_min_le.text())
        self.gusset_mat = self.ds.gusset_marterial_cb.currentText()
        self.frame_action = self.ds.frame_action_cb.currentText()
        self.iterations_gusset = int(self.ds.iterations_gusset_le.text())
        self.interval_gusset = int(self.ds.interval_gusset_le.text())

    def get_dir(self, name, type, path):
        self.dir = path + "./data.db"

    def confirm(self):
        self.close()
        axis = self.axis_le.text()
        structure_type = self.structure_type_cb.currentText()
        damping_type = self.damping_type_cb.currentText()
        span = self.span_le.text()
        ele_bottom = self.ele_bottom_le.text()

        if structure_type == "钢结构":
            self.brb_story.parameter_design_pb.setEnabled(False)
            self.brb_story.embed_form_cb.setEnabled(False)
            self.brb_story.apply_btn.setEnabled(True)
            self.brb_story.tf_low_le.setEnabled(True)
            self.brb_story.tf_up_le.setEnabled(True)
        self.brb_story.show()
        sql_create_summary = 'create table if not exists structure_summary (序号 integer primary key autoincrement,' \
                             '所在轴线 varchar not null unique,结构类型 varchar,减震类型 varchar,跨距（mm） int,底层标高（m） float)'
        sql_query_summary = "select * from structure_summary where 所在轴线 = (?)"
        sql_insert_summary = "insert into structure_summary (所在轴线,结构类型,减震类型,跨距（mm）,底层标高（m）) values (?,?,?,?,?)"
        sql_update_summary = "update structure_summary set 结构类型 = (?),减震类型= (?),跨距（mm）= (?),底层标高（m）= (?) where 所在轴线 = (?)"

        # 录入用户输入设计总信息数据
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute(sql_create_summary)
        cur.execute(sql_query_summary, [axis])
        try:
            if cur.fetchall():
                cur.execute(sql_update_summary, (structure_type, damping_type, span, ele_bottom, axis))
            else:
                cur.execute(sql_insert_summary, (axis, structure_type, damping_type, span, ele_bottom))
            conn.commit()
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

        table_input = "input_" + '_'.join(re.split('[-*]', axis))  # 正则表达式分隔轴线号
        sql_create_brb_story = "create table if not exists " + table_input + "(层号 integer primary key ," \
                                                              "层高（mm） int," \
                                                              "下梁高（mm） int," \
                                                              "上梁高（mm） int," \
                                                              "下层板厚（mm） int," \
                                                              "上层板厚（mm） int," \
                                                              "左柱宽（mm） int," \
                                                              "右柱宽（mm） int," \
                                                              "左柱偏心（mm） int," \
                                                              "右柱偏心（mm） int," \
                                                              "等效截面积（mm²） int," \
                                                              "支撑内力（kN） float," \
                                                              "支撑设计长度（mm） int," \
                                                              "屈服承载力（kN） float," \
                                                              "接头强度系数 float," \
                                                              "外观限宽（mm） varchar(10)," \
                                                              "外观限高（mm） varchar(10)," \
                                                              "预埋件形式 varchar(10)," \
                                                              "外观形状 varchar(10)," \
                                                              "刚度匹配 varchar(10)," \
                                                              "BRB类型 varchar(10)," \
                                                              "布置形式 varchar(10)," \
                                                              "接头材料 varchar(10)," \
                                                              "芯板材料 varchar(10)," \
                                                              "接头形式 varchar(10)," \
                                                              "芯板形式 varchar(10)," \
                                                              "连接形式 varchar(10)," \
                                                              "芯板厚度（mm） varchar(20)," \
                                                              "套筒厚度（mm） varchar(20)," \
                                                              "所在轴线 varchar not null," \
                                                               "屈服力上限（kN） int," \
                                                               "屈服力下限（kN） int)"
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        try:
            cur.execute(sql_create_brb_story)
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

        frame_info = [axis, structure_type, damping_type, self.dir]

        self.new_frame_signal.emit(frame_info)
        self.frame_info_signal.emit(frame_info)

    def ok_btn_enable(self):
        if self.axis_le.text() != "" and self.span_le.text() != "" and self.ele_bottom_le.text() != "":
            self.ok_btn.setEnabled(True)
        else:
            self.ok_btn.setEnabled(False)

    def nby_cal_add(self, lis):
        s_ = self.span_le.text()
        s = int(self.span_le.text())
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
                    θ * math.pi / 180) - self.lc_min*2
            else:
                l_brb_l = la - (0.5 * wc_l + self.d_min) / math.cos(θ * math.pi / 180) - (db_c + self.d_min) / math.sin(
                    θ * math.pi / 180) - self.lc_min*2

            if θ_r >= θ:
                l_brb_r = la - (db_r + self.d_min) / math.sin(θ * math.pi / 180) - (db_c + self.d_min) / math.sin(
                    θ * math.pi / 180) - self.lc_min*2
            else:
                l_brb_r = la - (0.5 * wc_r + self.d_min) / math.cos(θ * math.pi / 180) - (db_c + self.d_min) / math.sin(
                    θ * math.pi / 180) - self.lc_min*2

            l_brb = min(l_brb_l, l_brb_r)
        else:
            if θ_l > θ and θ_r > θ:
                l_brb = la - (db_l + self.d_min)/math.sin(θ * math.pi/180) - (db_r + self.d_min)/math.sin(
                    θ * math.pi/180) - self.lc_min*2
            elif θ_r <= θ < θ_l:
                l_brb = la - (db_l + self.d_min)/math.sin(θ * math.pi/180) - (0.5 * wc_r + self.d_min)/math.cos(
                    θ * math.pi/180) - self.lc_min*2
            elif θ_l <= θ < θ_r:
                l_brb = la - (0.5 * wc_l + self.d_min)/math.cos(θ * math.pi/180) - (db_r + self.d_min)/math.sin(
                    θ * math.pi/180) - self.lc_min*2
            else:
                l_brb = la - (0.5 * wc_l + self.d_min)/math.cos(θ * math.pi/180) - (0.5*wc_r + self.d_min)/math.cos(
                    θ * math.pi/180) - self.lc_min*2

        self.brb_story.l_brb_le.setText(str(int(l_brb)))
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
            ae = lis[12]
            if self.brb_story.force_le.text() != '':
                nb = int(self.brb_story.force_le.text()) * η / 0.9
                if nb >= int(0.9 * ae * η * fy * ζ / 1000):
                    QMessageBox.information(self, "输入有误", "输入内力超过截面承载力上限", QMessageBox.Ok)
                    self.brb_story.force_le.clear()
                    nb = 0
            else:
                nb = 0
            # 计算屈服承载力上限和下限
            nby_up = int(0.95 * ae * η * fy * ζ / 1000)
            nby_low = int(max(l_brb / la * ae * η * fy * ζ / 1000, nb))
            self.brb_story.nby_up_le.setText(str(nby_up))
            self.brb_story.nby_low_le.setText(str(nby_low))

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

        self.edit_story.l_brb_le.setText(str(int(l_brb)))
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
            ae = lis[12]
            if self.edit_story.force_le.text() != '':
                nb = int(self.edit_story.force_le.text()) * η / 0.9
                if nb >= int(0.9 * ae * η * fy * ζ / 1000):
                    QMessageBox.information(self, "输入有误", "输入内力超过截面承载力上限", QMessageBox.Ok)
                    self.edit_story.force_le.clear()
                    nb = 0
            else:
                nb = 0
            # 计算屈服承载力上限和下限
            nby_up = int(0.95 * ae * η * fy * ζ / 1000)
            nby_low = int(max(l_brb / la * ae * η * fy * ζ / 1000, nb))
            self.edit_story.nby_up_le.setText(str(nby_up))
            self.edit_story.nby_low_le.setText(str(nby_low))

    def input_clear(self):
        """点击确定或关闭按钮，清空输入框"""
        # self.axis_le.clear()
        # self.span_le.clear()
        # self.ele_bottom_le.clear()
        pass


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = DampingDesign()
    ui.show()
    sys.exit(app.exec_())

