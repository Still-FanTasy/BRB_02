import re
import sqlite3
import sys

from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtWidgets import QWidget, QApplication, QMessageBox
from Resource.UI_edit_brb_story import Ui_Form
from embed_steel import EmbedSteel
from embed_rebar import EmbedRebar
from thickness_sel import ThicknessSel


class EditBrbStory(QWidget, Ui_Form):
    nby_cal_signal = pyqtSignal(list)
    edit_story_signal = pyqtSignal(str, str, str)

    def __init__(self):
        super(EditBrbStory, self).__init__()
        self.setupUi(self)
        self.embed_steel = EmbedSteel()
        self.embed_rebar = EmbedRebar()
        self.embed_steel.embed_steel_signal.connect(self.embed_info)
        self.embed_rebar.embed_rebar_signal.connect(self.embed_info)
        # 实例化板厚选择窗口
        self.thickness = ThicknessSel()
        # 设置选择窗口对话框模态
        self.thickness.setWindowModality(Qt.ApplicationModal)
        # 绑定选择板厚对话框窗口发射带板厚参数信号与接收计算参数的槽
        self.thickness.t_sel_signal.connect(self.thickness_sel)

        self.joint_form_cb.currentIndexChanged.connect(self.core_form_setting)
        self.stiffness_match_cb.currentIndexChanged.connect(self.stiffness_setting)

    def pro_info(self, table, axis, path, stru, name):
        self.table_input = table
        self.axis = axis
        self.path = path
        self.dir = path + "/data.db"
        self.structure_type = stru
        self.name = name

    def nby_limit_display(self):
        stiff_match = self.stiffness_match_cb.currentText()
        if stiff_match == "考虑":
            if self.h_stroy_le.text() != '' and self.db_up_le.text() != '' and \
                self.db_low_le.text() != '' and self.wc_l_le.text() != '' and self.wc_r_le.text() != '' and \
                self.tf_up_le.text() != '' and self.tf_low_le.text() != '' and self.ec_l_le != '' and \
                    self.ec_r_le.text() != '' and self.ae_le.text() != '':
                h = int(self.h_stroy_le.text())
                db_up = int(self.db_up_le.text())
                db_low = int(self.db_low_le.text())
                wc_l = int(self.wc_l_le.text())
                wc_r = int(self.wc_r_le.text())
                ec_l = int(self.ec_l_le.text())
                ec_r = int(self.ec_r_le.text())
                tf_up = int(self.tf_up_le.text())
                tf_low = int(self.tf_low_le.text())
                ae = int(self.ae_le.text())
                config_form = self.config_form_cb.currentText()
                core_material = self.core_material_cb.currentText()
                self.nby_low_le.clear()
                self.nby_up_le.clear()
                lis = [h, db_up, db_low, wc_l, wc_r, ec_l, ec_r, tf_up, tf_low, stiff_match, config_form,
                       core_material, ae, self.axis]
                self.nby_cal_signal.emit(lis)
            else:
                self.nby_up_le.clear()
                self.nby_low_le.clear()
                self.l_brb_le.clear()
        else:
            if self.h_stroy_le.text() != '' and self.db_up_le.text() != '' and \
                self.db_low_le.text() != '' and self.wc_l_le.text() != '' and self.wc_r_le.text() != '' and \
                self.tf_up_le.text() != '' and self.tf_low_le.text() != '' and self.ec_l_le != '' and \
                    self.ec_r_le.text() != '':
                h = int(self.h_stroy_le.text())
                db_up = int(self.db_up_le.text())
                db_low = int(self.db_low_le.text())
                wc_l = int(self.wc_l_le.text())
                wc_r = int(self.wc_r_le.text())
                ec_l = int(self.ec_l_le.text())
                ec_r = int(self.ec_r_le.text())
                tf_up = int(self.tf_up_le.text())
                tf_low = int(self.tf_low_le.text())
                config_form = self.config_form_cb.currentText()
                core_material = self.core_material_cb.currentText()
                ae = self.ae_le.text()
                lis = [h, db_up, db_low, wc_l, wc_r, ec_l, ec_r, tf_up, tf_low, stiff_match, config_form,
                       core_material, ae, self.axis]
                self.nby_cal_signal.emit(lis)
            else:
                self.nby_up_le.clear()
                self.nby_low_le.clear()
                self.l_brb_le.clear()

    def parameter_design(self):
        story_num = self.story_num_le.text()
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        if self.embed_form_cb.currentText() == "开缝H钢":
            self.embed_steel.show()
            try:
                cur.execute("SELECT * FROM embed_steel_info WHERE 所在轴线=(?) AND 层号=(?)", [self.axis, story_num])
                embed_info = cur.fetchone()
                self.embed_steel.material_cb.setCurrentText(embed_info[2])
                self.embed_steel.web_type_cb.setCurrentText(embed_info[3])
                self.embed_steel.stud_le.setText(str(embed_info[4]))
                self.embed_steel.bm_material_cb.setCurrentText(embed_info[5])
                self.embed_steel.col_material_cb.setCurrentText(embed_info[6])
                self.embed_steel.b1_le.setText(str(embed_info[7]))
                self.embed_steel.b2_le.setText(str(embed_info[8]))
                self.embed_steel.b3_le.setText(str(embed_info[9]))
                self.embed_steel.t1_le.setText(str(embed_info[10]))
                self.embed_steel.t2_le.setText(str(embed_info[11]))
                self.embed_steel.t3_le.setText(str(embed_info[12]))
                self.embed_steel.c_le.setText(str(embed_info[13]))
                self.embed_steel.d_le.setText(str(embed_info[14]))
                self.embed_steel.h1_l_le.setText(str(embed_info[15]))
                self.embed_steel.h2_l_le.setText(str(embed_info[16]))
                self.embed_steel.h_c_le.setText(str(embed_info[17]))
                self.embed_steel.h1_r_le.setText(str(embed_info[18]))
                self.embed_steel.h2_r_le.setText(str(embed_info[19]))
                self.embed_steel.bm_left_chkb.setCheckState(embed_info[20])
                self.embed_steel.bm_right_chkb.setCheckState(embed_info[21])
                self.embed_steel.bm_cen_chkb.setCheckState(embed_info[22])
                self.embed_steel.col_left_chkb.setCheckState(embed_info[23])
                self.embed_steel.col_right_chkb.setCheckState(embed_info[24])
            except Exception:
                if self.config_form_cb.currentText() == "人字":
                    self.embed_steel.h1_l_le.setText(self.db_low_le.text())
                    self.embed_steel.h1_r_le.setText(self.db_low_le.text())
                    self.embed_steel.h_c_le.setText(self.db_up_le.text())
                    self.embed_steel.h2_l_le.setText(self.wc_l_le.text())
                    self.embed_steel.h2_r_le.setText(self.wc_r_le.text())
                elif self.config_form_cb.currentText() == "V字":
                    self.embed_steel.h1_l_le.setText(self.db_up_le.text())
                    self.embed_steel.h1_r_le.setText(self.db_up_le.text())
                    self.embed_steel.h_c_le.setText(self.db_low_le.text())
                    self.embed_steel.h2_l_le.setText(self.wc_l_le.text())
                    self.embed_steel.h2_r_le.setText(self.wc_r_le.text())
                elif self.config_form_cb.currentIndex() == "/型":
                    self.embed_steel.h1_l_le.setText(self.db_low_le.text())
                    self.embed_steel.h1_r_le.setText(self.db_up_le.text())
                    self.embed_steel.h_c_le.setText('0')
                    self.embed_steel.h2_l_le.setText(self.wc_l_le.text())
                    self.embed_steel.h2_r_le.setText(self.wc_r_le.text())
                else:
                    self.embed_steel.h1_l_le.setText(self.db_up_le.text())
                    self.embed_steel.h1_r_le.setText(self.db_low_le.text())
                    self.embed_steel.h_c_le.setText('0')
                    self.embed_steel.h2_l_le.setText(self.wc_r_le.text())
                    self.embed_steel.h2_r_le.setText(self.wc_l_le.text())
        else:
            self.embed_rebar.show()
            try:
                cur.execute("select * from embed_rebar_info where 所在轴线=(?) AND 层号=(?)", [self.axis, story_num])
                embed_info = cur.fetchone()
                self.embed_rebar.plate_material_cb.setCurrentText(embed_info[2])
                self.embed_rebar.rebar_material_cb.setCurrentText(embed_info[3])
                self.embed_rebar.rebar_dim_cb.setCurrentText(str(embed_info[4]))
                self.embed_rebar.bm_material_cb.setCurrentText(embed_info[5])
                self.embed_rebar.col_material_cb.setCurrentText(embed_info[6])
                self.embed_rebar.m_le.setText(str(embed_info[7]))
                self.embed_rebar.t_le.setText(str(embed_info[8]))
                self.embed_rebar.alpha_le.setText(str(embed_info[9]))
                self.embed_rebar.ab.setText(str(embed_info[10]))
                self.embed_rebar.ar_le.setText(str(embed_info[11]))
                self.embed_rebar.b_le.setText(str(embed_info[12]))
                self.embed_rebar.b1_le.setText(str(embed_info[13]))
                self.embed_rebar.c_le.setText(str(embed_info[14]))
                self.embed_rebar.c1_le.setText(str(embed_info[15]))
                self.embed_rebar.B_le.setText(str(embed_info[16]))
                self.embed_rebar.la_le.setText(str(embed_info[17]))
                self.embed_rebar.bm_left_chkb.setCheckState(embed_info[18])
                self.embed_rebar.bm_right_chkb.setCheckState(embed_info[19])
                self.embed_rebar.bm_cen_chkb.setCheckState(embed_info[20])
                self.embed_rebar.col_left_chkb.setCheckState(embed_info[21])
                self.embed_rebar.col_right_chkb.setCheckState(embed_info[22])
            except Exception:
                d = int(self.embed_rebar.rebar_dim_cb.currentText())
                b = max(d * 3, 45)
                c = b
                b1 = max(d * 6, 70)
                c1 = max(d * 2, 20)
                m = int(self.embed_rebar.m_le.text())
                b_ = 2 * c + (m - 1) * b
                self.embed_rebar.b_le.setText(str(b))
                self.embed_rebar.b1_le.setText(str(b1))
                self.embed_rebar.c_le.setText(str(c))
                self.embed_rebar.c1_le.setText(str(c1))
                self.embed_rebar.B_le.setText(str(b_))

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

    def stiffness_setting(self):
        # 不考虑刚度匹配时，等效截面不可编辑
        stiffness_match = self.stiffness_match_cb.currentText()
        if stiffness_match == "不考虑":
            self.ae_le.setEnabled(False)
            self.ae_le.setText('0')
            self.nby_up_le.setText('null')
            self.nby_low_le.setText('null')
        else:
            self.ae_le.setEnabled(True)
            self.ae_le.clear()
            self.nby_up_le.clear()
            self.nby_low_le.clear()

    def core_form_setting(self):
        # 设定接头形式和芯板形式关系
        if self.joint_form_cb.currentText() == "十字":
            # self.core_form_cb.model().setData(2, 0, Qt.UserRole - 1)
            self.core_form_cb.setCurrentIndex(0)
        else:
            self.core_form_cb.setCurrentIndex(2)

    def embed_info(self, li):
        """接受预埋件参数"""
        self.embed_par = li
        if li:
            self.apply_btn.setEnabled(True)

    def edit(self):
        # 层号
        story_num = int(self.story_num_le.text())
        # 层高
        h_story = self.h_stroy_le.text()
        # 梁高
        db_low = self.db_low_le.text()
        db_up = self.db_up_le.text()
        # 楼板厚度
        tf_low = self.tf_low_le.text()
        tf_up = self.tf_up_le.text()
        # 柱宽
        wc_l = self.wc_l_le.text()
        wc_r = self.wc_r_le.text()
        # 偏心距
        ec_l = self.ec_l_le.text()
        ec_r = self.ec_r_le.text()

        # 等效截面
        ae = self.ae_le.text()
        # brb内力
        force = self.force_le.text()
        # brb设计长度
        l_brb = self.l_brb_le.text()
        # brb屈服承载力
        nby = self.nby_le.text()
        nby_low = self.nby_low_le.text()
        nby_up = self.nby_up_le.text()
        # 接头强度系数
        beta = self.strength_factor_le.text()
        # 外观限宽
        w_lim = self.wlim_le.text()
        # 外观限高
        d_lim = self.dlim_le.text()
        # 预埋件形式
        embed_form = self.embed_form_cb.currentText()
        # 外观形状
        outlook = self.outlook_cb.currentText()
        # 刚度匹配
        stiff_match = self.stiffness_match_cb.currentText()
        # brb类型
        brb_type = self.brb_type_cb.currentText()
        # brb布置类型
        config_form = self.config_form_cb.currentText()
        # 材料类型
        core_material = self.core_material_cb.currentText()
        joint_material = self.joint_material_cb.currentText()
        # 接头形式
        joint_form = self.joint_form_cb.currentText()
        # 芯板形式
        core_form = self.core_form_cb.currentText()
        # 连接形式
        connect_form = self.connect_form_cb.currentText()
        # 芯板设计板厚
        tc_list = self.tc_le.text()
        # 套筒设计板厚
        tst_list = self.tst_le.text()
        input_data_list = [story_num, h_story, db_low, db_up, tf_low, tf_up, wc_l, wc_r, ec_l, ec_r, ae, nby,
                           beta, tst_list, tc_list]
        if '' in input_data_list:
            QMessageBox.information(self, '输入有误', '输入信息不完整，\n请核对后再试！', QMessageBox.Ok)
        else:
            input_story = [story_num, h_story, db_low, db_up, tf_low, tf_up, wc_l, wc_r, ec_l, ec_r, ae, force,
                           l_brb, nby, beta, w_lim, d_lim, embed_form, outlook, stiff_match, brb_type, config_form,
                           joint_material, core_material, joint_form, core_form, connect_form, tc_list, tst_list,
                           nby_low, nby_up]

            sql_update_brb_story = "update " + self.table_input + " set 层高（mm）=(?),下梁高（mm）=(?),上梁高（mm）=(?)," \
                                   "下层板厚（mm）=(?),上层板厚（mm）=(?),左柱宽（mm）=(?),右柱宽（mm）=(?),左柱偏心（mm）=(?)," \
                                   "右柱偏心（mm）=(?),等效截面积（mm²）=(?),支撑内力（kN）=(?),支撑设计长度（mm）=(?)," \
                                   "屈服承载力（kN）=(?),接头强度系数=(?),外观限宽（mm）=(?),外观限高（mm）=(?)," \
                                   "预埋件形式=(?),外观形状=(?),刚度匹配=(?),BRB类型=(?),布置形式=(?),接头材料=(?)," \
                                   "芯板材料=(?),接头形式=(?),芯板形式=(?),连接形式=(?),芯板厚度（mm）=(?)," \
                                   "套筒厚度（mm）=(?) ,所在轴线=(?),屈服力下限（kN）=(?),屈服力上限（kN）=(?) " \
                                   "where 层号 = (?)"
            sql_query_embed_steel = "select * from embed_steel_info where 层号 = (?) and 所在轴线 = (?)"
            sql_insert_embed_steel = "insert into embed_steel_info(层号, 钢板材料, 腹板形式, 栓钉直径, 梁砼, 柱砼, b1, b2, b3, t1, " \
                                     "t2, t3, c, d, h1_l, h2_l, h_c, h1_r, h2_r, 梁左共用, 梁右共用, 梁中共用, 柱左共用, " \
                                     "柱右共用, 所在轴线) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
            sql_update_embed_steel = "update embed_steel_info set 钢板材料=(?), 腹板形式=(?), 栓钉直径=(?), 梁砼=(?), 柱砼=(?), " \
                                     "b1=(?), b2=(?), b3=(?), t1=(?), t2=(?), t3=(?), c=(?), d=(?), h1_l=(?), h2_l=(?), h_c=(?), " \
                                     "h1_r=(?), h2_r=(?), 梁左共用=(?), 梁右共用=(?), 梁中共用=(?), 柱左共用=(?), 柱右共用=(?) " \
                                     "where 层号=(?) and 所在轴线=(?)"
            sql_query_embed_rebar = "select * from embed_rebar_info where 层号 = (?) and 所在轴线 = (?)"
            sql_insert_embed_rebar = "insert into embed_rebar_info(层号, 锚板材料,锚筋材料,锚筋直径, 梁砼, 柱砼, 锚筋排数, 锚板厚度," \
                                     "锚筋形状系数, 锚板弯曲变形系数,锚筋层数影响系数, b, b1, c, c1, b_, la,梁左共用, 梁右共用, 梁中共用, " \
                                     "柱左共用, 柱右共用, 所在轴线) " \
                                     "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
            sql_update_embed_rebar = "update embed_rebar_info set 锚板材料=(?), 锚筋材料=(?),锚筋直径=(?), 梁砼=(?), " \
                                     "柱砼=(?), 锚筋排数=(?), 锚板厚度=(?),锚筋形状系数=(?), 锚板弯曲变形系数=(?)," \
                                     "锚筋层数影响系数=(?), b=(?), b1=(?), c=(?), c1=(?), b_=(?), la=(?)," \
                                     "梁左共用=(?), 梁右共用=(?), 梁中共用=(?), 柱左共用=(?), 柱右共用=(?) where " \
                                     "层号=(?) and 所在轴线 = (?)"

            conn = sqlite3.connect(self.dir)
            cur = conn.cursor()
            try:
                cur.execute(sql_update_brb_story, (input_story[1], input_story[2], input_story[3], input_story[4],
                                                   input_story[5], input_story[6], input_story[7], input_story[8],
                                                   input_story[9], input_story[10], input_story[11], input_story[12],
                                                   input_story[13], input_story[14], input_story[15], input_story[16],
                                                   input_story[17], input_story[18], input_story[19], input_story[20],
                                                   input_story[21], input_story[22], input_story[23], input_story[24],
                                                   input_story[25], input_story[26], input_story[27], input_story[28],
                                                   self.axis, input_story[29], input_story[30], input_story[0]))
                conn.commit()
            except Exception as e:
                print(e)
                print("更新层数据失败")
            cur.close()
            conn.close()

            # 更新预埋件信息
            if self.structure_type == "钢筋混凝土结构":
                conn = sqlite3.connect(self.dir)
                cur = conn.cursor()
                try:
                    if embed_form == "开缝H钢":
                        cur.execute(sql_query_embed_steel, [input_story[0], self.axis])
                        if cur.fetchone():
                            cur.execute(sql_update_embed_steel,
                                        (self.embed_par[0], self.embed_par[1], self.embed_par[2],
                                         self.embed_par[3], self.embed_par[4], self.embed_par[5],
                                         self.embed_par[6], self.embed_par[7], self.embed_par[8],
                                         self.embed_par[9], self.embed_par[10], self.embed_par[11],
                                         self.embed_par[12], self.embed_par[13], self.embed_par[14],
                                         self.embed_par[15], self.embed_par[16], self.embed_par[17],
                                         self.embed_par[18], self.embed_par[19], self.embed_par[20],
                                         self.embed_par[21], self.embed_par[22], input_story[0], self.axis))
                        else:
                            cur.execute(sql_insert_embed_steel,
                                        (input_story[0], self.embed_par[0], self.embed_par[1], self.embed_par[2],
                                         self.embed_par[3], self.embed_par[4], self.embed_par[5],
                                         self.embed_par[6], self.embed_par[7], self.embed_par[8],
                                         self.embed_par[9], self.embed_par[10], self.embed_par[11],
                                         self.embed_par[12], self.embed_par[13], self.embed_par[14],
                                         self.embed_par[15], self.embed_par[16], self.embed_par[17],
                                         self.embed_par[18], self.embed_par[19], self.embed_par[20],
                                         self.embed_par[21], self.embed_par[22], self.axis))
                            cur.execute("delete from embed_rebar_info where 所在轴线=(?) and 层号=(?)",
                                        (self.axis, input_story[0]))
                    else:
                        cur.execute(sql_query_embed_rebar, [input_story[0], self.axis])
                        if cur.fetchone():
                            cur.execute(sql_update_embed_rebar,
                                        (self.embed_par[0], self.embed_par[1], self.embed_par[2],
                                         self.embed_par[3], self.embed_par[4], self.embed_par[5],
                                         self.embed_par[6], self.embed_par[7], self.embed_par[8],
                                         self.embed_par[9], self.embed_par[10], self.embed_par[11],
                                         self.embed_par[12], self.embed_par[13], self.embed_par[14],
                                         self.embed_par[15], self.embed_par[16], self.embed_par[17],
                                         self.embed_par[18],self.embed_par[19],self.embed_par[20],
                                         input_story[0], self.axis))
                        else:
                            cur.execute(sql_insert_embed_rebar,
                                        (input_story[0], self.embed_par[0], self.embed_par[1], self.embed_par[2],
                                         self.embed_par[3], self.embed_par[4], self.embed_par[5],
                                         self.embed_par[6], self.embed_par[7], self.embed_par[8],
                                         self.embed_par[9], self.embed_par[10], self.embed_par[11],
                                         self.embed_par[12], self.embed_par[13], self.embed_par[14],
                                         self.embed_par[15], self.embed_par[16], self.embed_par[17],
                                         self.embed_par[18],self.embed_par[19],self.embed_par[20], self.axis))
                            cur.execute("delete from embed_steel_info where 所在轴线=(?) and 层号=(?)",
                                        (self.axis, input_story[0]))
                    conn.commit()
                except Exception as e:
                    print(e)
                finally:
                    cur.close()
                    conn.close()

            self.edit_story_signal.emit(self.name, self.structure_type, self.path)
            self.close()
            # self.apply_btn.setEnabled(False)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = EditBrbStory()
    ui.show()
    sys.exit(app.exec_())

