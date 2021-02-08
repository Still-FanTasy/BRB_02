# encoding:utf-8
import math
import sys
from PyQt5.QtWidgets import QWidget, QApplication, QMessageBox
from PyQt5.QtCore import Qt,pyqtSignal
from Resource.UI_brb_design_with_gusset import Ui_Form
from thickness_sel import ThicknessSel
from embed_steel import EmbedSteel
from embed_rebar import EmbedRebar
from new_proj import NewProject
import pymysql
import sqlite3


class BRBDesignWithGusset(QWidget, Ui_Form):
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

        self.embed_steel = EmbedSteel()
        self.embed_rebar = EmbedRebar()
        self.embed_steel.embed_steel_signal.connect(self.embed_info)
        self.embed_rebar.embed_rebar_signal.connect(self.embed_info)
        self.joint_form_cb.currentIndexChanged.connect(self.core_form_setting)
        self.joint_form_cb.currentIndexChanged.connect(self.core_form_setting)
        self.stiffness_match_cb.currentIndexChanged.connect(self.stiffness_setting)
        self.structure_type_cb.currentIndexChanged.connect(self.embed_setting)

    def core_form_setting(self):
        # 设定接头形式和芯板形式关系
        if self.joint_form_cb.currentText() == "十字":
            # self.core_form_cb.model().setData(2, 0, Qt.UserRole - 1)
            self.core_form_cb.setCurrentIndex(0)
        else:
            self.core_form_cb.setCurrentIndex(2)

    def stiffness_setting(self):
        # 不考虑刚度匹配时，等效截面、支撑内力和节点域刚度系数不可编辑
        stiffness_match = self.stiffness_match_cb.currentText()
        if stiffness_match == "不考虑":
            self.ae_le.setEnabled(False)
            self.ae_le.clear()
            self.force_le.setEnabled(False)
            self.force_le.clear()
            self.nby_up_le.setText('null')
            self.nby_low_le.setText('null')
        else:
            self.ae_le.setEnabled(True)
            self.force_le.setEnabled(True)
            self.nby_up_le.clear()
            self.nby_low_le.clear()

    def embed_setting(self):
        # 设定预埋件参数设计可编辑状态
        if self.structure_type_cb.currentText() == "钢筋混凝土结构":
            self.parameter_design_pb.setEnabled(True)
            self.embed_form_cb.setEnabled(True)
            self.tf_up_le.setEnabled(False)
            self.tf_low_le.setEnabled(False)
            self.apply_btn.setEnabled(False)
        else:
            self.parameter_design_pb.setEnabled(False)
            self.embed_form_cb.setEnabled(False)
            self.tf_up_le.setEnabled(True)
            self.tf_low_le.setEnabled(True)
            self.apply_btn.setEnabled(True)

    def thickness_sel_show(self):
        """点击选择板厚按钮显示板厚选择对话框槽函数"""
        self.thickness.show()

    def thickness_sel(self, tc_list, tst_list):
        """选择板厚对话框确定按钮点击槽函数"""
        self.tc_list = tc_list
        self.tst_list = tst_list
        for tc in tc_list:
            self.tc_le.insert(tc + ',')
        for tst in tst_list:
            self.tst_le.insert(tst + ',')

    def embed_info(self, li):
        """接受预埋件参数"""
        self.embed_par = li
        if li:
            self.apply_btn.setEnabled(True)
        print(self.embed_par)

    def nby_limit_display(self):

        if self.span_le.text() != '' and self.h_stroy_le.text() != '' and self.db_up_le.text() != '' and \
            self.db_low_le.text() != '' and self.wc_l_le.text() != '' and self.wc_r_le != '' and \
            self.tf_up_le.text() != '' and self.tf_low_le.text() != '' and self.ec_l_le != '' and \
                self.ec_r_le.text() != '' and self.ae_le.text() != '':
            s = int(self.span_le.text())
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

            s_ = s - ec_l + ec_r
            h_ = h - tf_up - db_up/2 + tf_low + db_low/2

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
                db_l = db_low/2
                db_r = db_low/2
                db_c = db_up / 2
                self.la = math.sqrt(s_**2/4 + h_**2)
                self.θ = math.atan(2*h_/s_)*180/math.pi
            elif config_form == 'V字':
                db_l = db_up/2
                db_r = db_up/2
                db_c = db_low / 2
                self.la = math.sqrt(s_ ** 2 / 4 + h_ ** 2)
                self.θ = math.atan(2 * h_ /s_) * 180 / math.pi
            elif config_form == '/型':
                db_l = db_low/2
                db_r = db_up/2
                db_c = 0
                self.la = math.sqrt(s_**2 + h_**2)
                self.θ = math.atan(h_ /s_) * 180 / math.pi
            else:
                db_l = db_up/2
                db_r = db_low/2
                db_c = 0
                self.la = math.sqrt(s_ ** 2 + h_ ** 2)
                self.θ = math.atan(h_ / s_) * 180 / math.pi

            # 控制角度计算
            θ_l = math.atan(2*db_l/wc_l)*180/math.pi
            θ_r = math.atan(2*db_r/wc_r)*180/math.pi

            # 计算支撑最小长度
            if config_form == '人字' or config_form == 'V字':
                if θ_l <= self.θ:
                    l_brb_l = self.la - (db_l + 50)/math.sin(self.θ*math.pi/180) - (db_c + 50)/math.sin(self.θ*math.pi/180) - 600
                else:
                    l_brb_l = self.la - (0.5*wc_l + 50)/math.cos(self.θ*math.pi/180) - (db_c + 50)/math.sin(self.θ*math.pi/180) - 600

                if θ_r <= self.θ:
                    l_brb_r = self.la - (db_r + 50)/math.sin(self.θ*math.pi/180) - (db_c + 50)/math.sin(self.θ*math.pi/180) - 600
                else:
                    l_brb_r = self.la - (0.5*wc_r + 50)/math.cos(self.θ*math.pi/180) - (db_c + 50)/math.sin(self.θ*math.pi/180) - 600

                l_brb = min(l_brb_l, l_brb_r)
            else:
                if θ_l <= self.θ and θ_r <= self.θ:
                    l_brb = self.la - (db_l + 50)/math.sin(self.θ*math.pi/180) - (db_r + 50)/math.sin(self.θ*math.pi/180) - 600
                elif θ_l <= self.θ < θ_r:
                    l_brb = self.la - (db_l + 50)/math.sin(self.θ*math.pi/180) - (0.5*wc_r + 50)/math.cos(self.θ*math.pi/180) - 600
                elif θ_r <= self.θ < θ_l:
                    l_brb = self.la - (0.5*wc_l + 50)/math.cos(self.θ*math.pi/180) - (db_r + 50)/math.sin(self.θ*math.pi/180) - 600
                else:
                    l_brb = self.la - (0.5*wc_l + 50)/math.cos(self.θ*math.pi/180) - (0.5*wc_r + 50)/math.cos(self.θ*math.pi/180) - 600

            if self.l_brb_le.text() == '':
                self.l_brb = l_brb
            else:
                self.l_brb = min(l_brb, int(self.l_brb_le.text()))

            if self.force_le.text() == '':
                nb = 0
            else:
                nb = int(self.force_le.text())*η/0.9

            # 计算承载力折减系数
            if self.l_brb <= 3000:
                ζ = 0.85
            elif 3000 < self.l_brb <= 6000:
                ζ = 0.90
            elif 6000 < self.l_brb <= 9000:
                ζ = 0.95
            else:
                ζ = 0.99

            # 计算屈服承载力上限和下限
            nby_up = int(0.9*ae*η*fy*ζ/1000)
            nby_low = int(max(1.1*self.l_brb/self.la*ae*η*fy*ζ/1000, nb))
            self.nby_up_le.setText(str(nby_up))
            self.nby_low_le.setText(str(nby_low))

    def new_database(self, name, tp, path):
        """接受新建对话框信息"""
        self.dir = path + "/data.db"
        sql_create_1 = 'create table if not exists input_summary' \
                       '(序号 integer primary key autoincrement,' \
                       '所在轴线 varchar not null unique,' \
                       '结构类型 varchar,' \
                       '跨距（mm） int,' \
                       '底层标高（m） float,' \
                       '节点板材料 varchar,' \
                       'C（mm） int,' \
                       'tsf（mm） int,' \
                       'Wsf（mm） int,' \
                       '开合效应 varchar)'

        sql_create_2 = 'create table if not exists input_story ' \
                       '(层号 integer primary key ,' \
                       '层高（mm） int,' \
                       '屈服承载力（kN） float,' \
                       '屈服力上限（kN） float,' \
                       '屈服力下限（kN） float,' \
                       '支撑内力（kN） float,' \
                       '支撑轴线长度（mm） int,' \
                       '支撑长度（mm） int,' \
                       '支撑角度 int,' \
                       '等效截面积（mm²） int,' \
                       '接头强度系数 float,' \
                       '外观限宽（mm） varchar(10),' \
                       '外观限高（mm） varchar(10),' \
                       '外观形状 varchar(10),' \
                       '刚度匹配 varchar(10),' \
                       'BRB类型 varchar(10),' \
                       '布置形式 varchar(10),' \
                       '接头材料 varchar(10),' \
                       '芯板材料 varchar(10),' \
                       '接头形式 varchar(10),' \
                       '芯板形式 varchar(10),' \
                       '连接形式 varchar(10),' \
                       '预埋件形式 varchar(10),' \
                       'Wc_l int,' \
                       'Ec_l int,' \
                       'Wc_r int,' \
                       'Ec_r int,' \
                       'Db_low int,' \
                       't_low int,' \
                       'Db_up int,' \
                       't_up int,' \
                       'tc int,' \
                       'tst int,' \
                       '所在轴线 varchar not null)'

        sql_renum_1 = "UPDATE sqlite_sequence SET seq = 0 WHERE name = 'input_summary'"
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        # 创建信息输入表
        try:
            cur.execute(sql_create_1)
            # cur.execute(sql_renum_1)
            cur.execute(sql_create_2)
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

    def parameter_design(self):
        # 预埋件参数设计
        sql_create_3 = 'create table if not exists input_embed_steel' \
                       '(层号 integer primary key,' \
                       '钢板材料 varchar,' \
                       '腹板形式 varchar,' \
                       '栓钉直径 int,' \
                       '梁砼 varchar,' \
                       '柱砼 varchar,' \
                       'b1 int,' \
                       'b2 int,' \
                       'b3 int,' \
                       't1 int,' \
                       't2 int,' \
                       't3 int,' \
                       'c int,' \
                       'd int,' \
                       'h1_l int,' \
                       'h2_l int,' \
                       'h_c int,' \
                       'h1_r int,' \
                       'h2_r int,' \
                       '梁左共用 int,' \
                       '梁右共用 int,' \
                       '梁中共用 int,' \
                       '柱左共用 int,' \
                       '柱右共用 int)'

        sql_create_4 = 'create table if not exists input_embed_rebar' \
                       '(层号 integer primary key,' \
                       '锚板材料 varchar,' \
                       '锚筋材料 varchar,' \
                       '锚筋直径 int,' \
                       '梁砼 varchar,' \
                       '柱砼 varchar,' \
                       '锚筋排数 int,' \
                       '锚板厚度 int,' \
                       '锚筋形状系数 float,' \
                       '锚筋层数影响系数 float,' \
                       'b int,' \
                       'b1 int,' \
                       'c int,' \
                       'c1 int,' \
                       'b_ int,' \
                       '梁左共用 int,' \
                       '梁右共用 int,' \
                       '梁中共用 int,' \
                       '柱左共用 int,' \
                       '柱右共用 int)'

        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        embed_form = self.embed_form_cb.currentText()
        try:
            if embed_form == "开缝H钢":
                cur.execute(sql_create_3)
            else:
                cur.execute(sql_create_4)
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

        if embed_form == "开缝H钢":
            self.embed_steel.show()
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
            d = int(self.embed_rebar.rebar_dim_cb.currentText())
            b = max(d*3, 45)
            c = b
            b1 = max(d*6, 70)
            c1 = max(d*2, 20)
            m = int(self.embed_rebar.m_le.text())
            b_ = 2*c + (m - 1)*b
            self.embed_rebar.b_le.setText(str(b))
            self.embed_rebar.b1_le.setText(str(b1))
            self.embed_rebar.c_le.setText(str(c))
            self.embed_rebar.c1_le.setText(str(c1))
            self.embed_rebar.B_le.setText(str(b_))

    def apply(self):
        """应用按钮点击槽函数"""
        # 结构类型
        structure_type = self.structure_type_cb.currentText()
        # 所在轴线
        axis = self.axis_le.text()
        # 跨距
        span = self.span_le.text()
        # 底层标高
        ele_bottom = self.ele_bottom_le.text()
        # 节点板材料
        gusset_material = self.gusset_marterial_cb.currentText()
        # 接合部超出接头尺寸
        size_c = self.size_c_le.text()
        # 节点板翼缘板尺寸
        tf = self.tf_le.text()
        wf = self.wf_le.text()
        # 套筒设计板厚
        tst_list = self.tst_le.text()
        # 芯板设计板厚
        tc_list = self.tc_le.text()
        # 是否考虑开合效应
        frame_action = self.frame_action_cb.currentText()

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

        # brb屈服承载力
        nby = self.nby_le.text()
        nby_up = self.nby_up_le.text()
        nby_low = self.nby_low_le.text()
        # brb内力
        force = self.force_le.text()
        # 等效截面
        ae = self.ae_le.text()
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

        input_data_list = [axis, span, ele_bottom, size_c, tf, wf, tst_list, tc_list, story_num, h_story, db_low,
                           db_up, tf_low, tf_up, wc_l, wc_r, ec_l, ec_r, nby, force, ae, beta]
        if '' in input_data_list:
            QMessageBox.information(self, '输入有误', '输入信息不完整，\n请核对后再试！', QMessageBox.Ok)

        # 将数据存储到sqlite数据库

        sql_query_1 = "select * from input_summary where 所在轴线 = (?)"
        sql_insert_1 = "insert into input_summary" \
                       "(所在轴线,结构类型,跨距（mm）,底层标高（m）,节点板材料,C（mm）,tsf（mm）,Wsf（mm）,开合效应) " \
                       "values (?,?,?,?,?,?,?,?,?)"
        sql_update_1 = "update input_summary set 结构类型 = (?),跨距（mm）= (?),底层标高（m）= (?),节点板材料,C（mm）= (?)," \
                       "tsf（mm）= (?),Wsf（mm）= (?) ,开合效应 = (?),where 所在轴线 = (?)"
        sql_query_2 = "select * from input_story where 层号 = (?)"
        sql_insert_2 = "insert into input_story " \
                       "(层号,层高（mm）,屈服承载力（kN）,屈服力上限（kN）,屈服力下限（kN）,支撑内力（kN）," \
                       "支撑轴线长度（mm）,支撑长度（mm）,支撑角度,等效截面积（mm²）,接头强度系数,外观限宽（mm）," \
                       "外观限高（mm）,外观形状,刚度匹配,BRB类型,布置形式,接头材料,芯板材料,接头形式,芯板形式,连接形式," \
                       "预埋件形式,Wc_l,Ec_l,Wc_r,Ec_r,Db_low,t_low,Db_up,t_up,tc,tst,所在轴线) " \
                       "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        sql_update_2 = "update input_story set 层高（mm）=(?),屈服承载力（kN）=(?),支撑内力（kN）=(?)," \
                       "支撑轴线长度（mm）=(?),支撑长度（mm）=(?),支撑角度=(?)," \
                       "等效截面积（mm²）=(?),接头强度系数=(?),外观限宽（mm）=(?),外观限高（mm）=(?)," \
                       "外观形状=(?),刚度匹配=(?),BRB类型=(?),布置形式=(?),接头材料=(?),芯板材料=(?),接头形式=(?)," \
                       "芯板形式=(?),连接形式=(?),预埋件形式=(?),Wc_l=(?),Ec_l=(?),Wc_r=(?),Ec_r=(?),Db_low=(?)," \
                       "t_low=(?),Db_up=(?),t_up=(?),tc=(?),tst=(?) ,所在轴线=(?) where 层号 = (?)"
        sql_query_3 = "select * from input_embed_steel where 层号 = (?)"
        sql_insert_3 = "insert into input_embed_steel(层号, 钢板材料, 腹板形式, 栓钉直径, 梁砼, 柱砼, b1, b2, b3, t1, " \
                       "t2, t3, c, d, h1_l, h2_l, h_c, h1_r, h2_r, 梁左共用, 梁右共用, 梁中共用, 柱左共用, 柱右共用) " \
                       "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        sql_update_3 = "update input_embed_steel set 钢板材料=(?), 腹板形式=(?), 栓钉直径=(?), 梁砼=(?), 柱砼=(?), " \
                       "b1=(?), b2=(?), b3=(?), t1=(?), t2=(?), t3=(?), c=(?), d=(?), h1_l=(?), h2_l=(?), h_c=(?), " \
                       "h1_r=(?), h2_r=(?), 梁左共用=(?), 梁右共用=(?), 梁中共用=(?), 柱左共用=(?), 柱右共用=(?) " \
                       "where 层号 = (?)"
        sql_query_4 = "select * from input_embed_rebar where 层号 = (?)"
        sql_insert_4 = "insert into input_embed_rebar" \
                       "(层号, 锚板材料,锚筋材料,锚筋直径, 梁砼, 柱砼, 锚筋排数, 锚板厚度," \
                       "锚筋形状系数, 锚筋层数影响系数, b, b1, c, c1, b_, 梁左共用, 梁右共用, 梁中共用, 柱左共用, 柱右共用) " \
                       "values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        sql_update_4 = "update input_embed_rebar set 锚板材料=(?), 锚筋材料=(?),锚筋直径=(?), 梁砼=(?), 柱砼=(?), 锚筋排数=(?), " \
                       "锚板厚度=(?),锚筋形状系数=(?), 锚筋层数影响系数=(?), b=(?), b1=(?), c=(?), c1=(?), b_=(?), " \
                       "梁左共用=(?), 梁右共用=(?), 梁中共用=(?), 柱左共用=(?), 柱右共用=(?) where 层号=(?) "
        # 录入用户输入设计总信息数据
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute(sql_query_1, [axis])
        try:
            if story_num == 1:
                if cur.fetchall():
                    cur.execute(sql_update_1, (structure_type, span, ele_bottom, gusset_material, size_c, tf, wf,
                                               frame_action, axis))
                else:
                    cur.execute(sql_insert_1, (axis, structure_type, span, ele_bottom, gusset_material, size_c, tf,
                                               wf, frame_action))
                conn.commit()
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

        # 录入用户输入层信息数据
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute(sql_query_2, [story_num])
        try:
            if cur.fetchall():
                cur.execute(sql_update_2, (h_story, nby, nby_up, nby_low, force, self.la,self.l_brb, ae, beta,
                                           w_lim, d_lim,outlook, stiff_match, brb_type, config_form, joint_material,
                                           core_material,joint_form, core_form, connect_form, embed_form, wc_l, ec_l,
                                           wc_r, ec_r,db_low, tf_low, db_up, tf_up,tc_list, tst_list, story_num))
            else:
                cur.execute(sql_insert_2, (story_num, h_story, nby, nby_up, nby_low, force, self.la, self.l_brb,
                                           ae, beta, w_lim,d_lim, outlook, stiff_match, brb_type, config_form,
                                           joint_material,core_material,joint_form, core_form, connect_form,
                                           embed_form, wc_l, ec_l,wc_r, ec_r, db_low, tf_low, db_up, tf_up,
                                           tc_list, tst_list))
            conn.commit()
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

        if structure_type == "钢筋混凝土结构":
            # 录入预埋件信息
            conn = sqlite3.connect(self.dir)
            cur = conn.cursor()
            try:
                if embed_form == "开缝H钢":
                    cur.execute(sql_query_3, [story_num])
                    if cur.fetchall():
                        cur.execute(sql_update_3, (self.embed_par[0],self.embed_par[1],self.embed_par[2],
                                                   self.embed_par[3],self.embed_par[4],self.embed_par[5],self.embed_par[6],
                                                   self.embed_par[7],self.embed_par[8],self.embed_par[9],self.embed_par[10],
                                                   self.embed_par[11],self.embed_par[12],self.embed_par[13],self.embed_par[14],
                                                   self.embed_par[15],self.embed_par[16],self.embed_par[17],self.embed_par[18],
                                                   self.embed_par[19],self.embed_par[20],self.embed_par[21],self.embed_par[22],
                                                   story_num))
                    else:
                        cur.execute(sql_insert_3, (story_num, self.embed_par[0],self.embed_par[1],self.embed_par[2],
                                                   self.embed_par[3],self.embed_par[4],self.embed_par[5],self.embed_par[6],
                                                   self.embed_par[7],self.embed_par[8],self.embed_par[9],self.embed_par[10],
                                                   self.embed_par[11],self.embed_par[12],self.embed_par[13],self.embed_par[14],
                                                   self.embed_par[15],self.embed_par[16],self.embed_par[17],self.embed_par[18],
                                                   self.embed_par[19],self.embed_par[20],self.embed_par[21],self.embed_par[22]))
                else:
                    cur.execute(sql_query_4, [story_num])
                    if cur.fetchall():
                        cur.execute(sql_update_4, (self.embed_par[0], self.embed_par[1], self.embed_par[2],
                                                   self.embed_par[3], self.embed_par[4], self.embed_par[5],
                                                   self.embed_par[6],self.embed_par[7], self.embed_par[8],
                                                   self.embed_par[9],self.embed_par[10],self.embed_par[11],
                                                   self.embed_par[12], self.embed_par[13],self.embed_par[14],
                                                   self.embed_par[15], self.embed_par[16], self.embed_par[17],
                                                   self.embed_par[18],story_num))
                    else:
                        cur.execute(sql_insert_4, (story_num, self.embed_par[0], self.embed_par[1], self.embed_par[2],
                                                   self.embed_par[3],self.embed_par[4], self.embed_par[5],
                                                   self.embed_par[6], self.embed_par[7],self.embed_par[8],
                                                   self.embed_par[9], self.embed_par[10], self.embed_par[11],
                                                   self.embed_par[12], self.embed_par[13], self.embed_par[14],
                                                   self.embed_par[15],self.embed_par[16], self.embed_par[17],
                                                   self.embed_par[18]))
                conn.commit()
            except Exception as e:
                print(e)
            finally:
                cur.close()
                conn.close()

        # 层号自增
        story_num += 1
        self.story_num_le.setText(str(story_num))
        # 自动填写下层梁高、板厚
        self.db_low_le.setText(db_up)
        # self.db_up_le.clear()
        self.tf_low_le.setText(tf_up)
        # self.tf_up_le.clear()

        # 发送新建BRB信号
        self.new_brb_signal.emit(self.dir)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = BRBDesignWithGusset()
    win.show()
    sys.exit(app.exec_())
