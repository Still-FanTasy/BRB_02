# encoding=utf-8
import math
import re
import pymysql
from PyQt5.QtWidgets import QWidget, QApplication
from Resource.UI_caculation_sheet import Ui_Form
import sqlite3
import sys
from design_summary import DesignSummary


class CalculationSheet(QWidget, Ui_Form):
    """输出计算书
       选框1：brb设计承载力验算
       选框2：brb接头强度验算
       选框3：brb稳定性验算
       选框4：brb与模型中等效支撑刚度匹配验算
       选框5：节点板焊缝验算
       选框6：节点板平面内稳定性验算
       选框7：预埋件强度验算
    """

    def __init__(self):
        super(CalculationSheet, self).__init__()
        self.setupUi(self)
        self.ds = DesignSummary()
        self.e = int(self.ds.e_le.text())
        self.gusset_mat = self.ds.gusset_marterial_cb.currentText()

    def get_dir(self, name, type, path):
        """获取项目目录"""
        self.pro_type = type
        self.path = path
        self.dir = path + "/data.db"

    def ok_onClick(self):
        if self.cb1.isChecked():
            self.designStrengthOfBrb()
        if self.cb2.isChecked():
            self.designStengthOfBrbJoint()
        if self.cb3.isChecked():
            self.bucklingResistenceOfBrace()
        if self.cb4.isChecked():
            self.stiffnessMatch()
        if self.cb5.isChecked():
            self.strengthOfGussetWeld()
        if self.cb6.isChecked():
            self.stabilityOfGusset()
        if self.cb7.isChecked():
            self.strenghtOfEmbed()

    def matPar(self, core='Q235', joint='Q345', tc=10):
        """从数据库获取材料参数"""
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
            cur.execute(sql_core, core)
            result_core = cur.fetchone()
            fy = result_core[0]
            η = result_core[1]
            ω = result_core[2]
            cur.execute(sql_joint, [joint, tc])
            result_joint = cur.fetchone()
            ft = result_joint[0]
            fv = result_joint[1]
            return fy, η, ω, ft, fv
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

    def designStrengthOfBrb(self):
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute("select * from structure_summary")
        frame_lis = cur.fetchall()
        with open(self.path + '05brb承载力验算.txt', 'w') as f:
            f.write("屈曲约束支撑设计承载力验算\n")
        for frame in frame_lis:
            axis = frame[1]
            with open(self.path + '/05brb承载力验算.txt', 'a') as f:
                f.write("\n框架" + axis)
                f.write("\n层号\tDemand（kN）\tCapacity（kN）\t校核")
            structure_type = frame[2]
            damping_type = frame[3]
            span = frame[4]
            ele_bottom = frame[5]
            ele_low = ele_bottom * 1000
            table_input = "input_" + '_'.join(re.split('[-*]', axis))
            cur.execute("select 层号,芯板材料,屈服承载力（kN）,支撑内力（kN） from " + table_input)
            story_lis = cur.fetchall()
            for story in story_lis:
                story_num = story[0]
                core_material = story[1]
                nby = story[2]
                force = story[3]
                η = self.matPar(core_material)[1]
                ω = self.matPar(core_material)[2]
                ft = self.matPar(core_material)[3]
                demand = force
                capacity = round(0.9*nby/η/0.75)
                if force != '':
                    if demand <= 1.02*capacity:
                        check = "Yes"
                    else:
                        check = "No"
                    with open(self.path + '/05brb承载力验算.txt', 'a') as f:
                        f.write("\n" + str(story_num) + "层\t" + str(demand) + "\t" + str(capacity) + "\t" + check)
        cur.close()
        conn.close()

    def designStengthOfBrbJoint(self):
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute("select * from structure_summary")
        frame_lis = cur.fetchall()
        with open(self.path + '/01brb接头承载力验算.txt', 'w') as f:
            f.write("屈曲约束支撑接头承载力验算\n\n")
            f.write("Demand：ζ.Nd\n")
            f.write("Capacity：aj.ft\n")
            f.write("其中：\n\tζ为设计调整系数\n")
            f.write("\0\0\0\tnd为设计荷载，当支撑为耗能型时取1.5倍屈服承载力，\n\0\0\0\t当支撑为承载型时取1倍屈服承载力\n")
            f.write("\0\0\0\taj为接头截面积，ft为钢材抗拉设计强度\n")
        for frame in frame_lis:
            axis = frame[1]
            structure_type = frame[2]
            with open(self.path + '/01brb接头承载力验算.txt', 'a') as f:
                f.write("\n框架" + axis)
                f.write("\n\t层号\tζ\tNby（kN）\taj（mm^2）\tft（Mpa）\tDemand（kN）\tCapacity（kN）\t校核")
            table_input = "input_" + '_'.join(re.split('[-*]', axis))
            if structure_type == "钢筋混凝土结构":
                table_output = "con_output_" + '_'.join(re.split('[-*]', axis))
            else:
                table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))
            cur.execute("select i.层号,芯板材料,接头材料,接头强度系数,接头形式,屈服承载力（kN）,o.tc（mm）,Wj（mm）,"
                        "Dj（mm）,BRB类型 from " + table_input + " i left join " + table_output + " o on "
                        "i.所在轴线=o.所在轴线 and i.层号=o.层号")
            story_lis = cur.fetchall()
            for story in story_lis:
                story_num = story[0]
                core_material = story[1]
                joint_material = story[2]
                fac = story[3]
                joint_form = story[4]
                nby = story[5]
                tc = story[6]
                wj = story[7]
                dj = story[8]
                brb_type = story[9]
                ω = self.matPar(core_material, joint_material, tc)[2]
                ft = self.matPar(core_material, joint_material, tc)[3]
                if brb_type == '耗能型':
                    nd = ω * nby
                else:
                    nd = nby
                demand = round(fac * nd)
                if joint_form == "十字":
                    aj = (wj + dj) * tc - tc ** 2
                else:
                    aj = (wj * 2 + dj) * tc - 2 * tc ** 2
                capacity = round(aj*ft/1000)
                if demand <= 1.02*capacity:
                    check = "Yes"
                else:
                    check = "No"
                with open(self.path + '/01brb接头承载力验算.txt', 'a') as f:
                    f.write("\n\t" + str(story_num) + "层\t" + str(fac) + "\t" + str(nby) + "\t\t" + str(aj) + "\t\t"
                            + str(ft) + "\t\t" + str(demand) + "\t\t\0\0" + str(capacity) + "\t\t" + check)
        cur.close()
        conn.close()

    def bucklingResistenceOfBrace(self):
        """
        BRB防屈曲验算
        :return:
        """
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute("select * from structure_summary")
        frame_lis = cur.fetchall()
        with open(self.path + '/02brb防屈曲验算.txt', 'w') as f:
            f.write("屈曲约束支撑防屈曲验算\n\n")
            f.write("Demand（mm^4）：1.2Nd·L^2/(π^2E)\n")
            f.write("Capacity（mm^4）：I\n")
            f.write("其中：\n\tDemand为设计惯性矩\n")
            f.write("\0\0\0\tNd为设计荷载，当支撑为耗能型时取1.5倍屈服承载力，\n\0\0\0\t当支撑为承载型时取1倍屈服承载力\n")
            f.write("\0\0\0\tE为钢材弹性模量，l为BRB长度\n")
            f.write("\0\0\0\tI为套筒惯性矩（需计算宽度和高度两个方向）\n")
            f.write("\0\0\0\tW为套筒宽度，D为套筒高度，t为套筒壁厚\n")
        for frame in frame_lis:
            axis = frame[1]
            structure_type = frame[2]
            with open(self.path + '/02brb防屈曲验算.txt', 'a') as f:
                f.write("\n框架" + axis)
                f.write("\n\t层号\tNby（kN）\tL（mm）\tW（mm）\tD（mm）\tt（mm）\tDemand\t"
                        "Capacity-水平\tCapacity-竖向\t校核")
            table_input = "input_" + '_'.join(re.split('[-*]', axis))
            if structure_type == "钢筋混凝土结构":
                table_output = "con_output_" + '_'.join(re.split('[-*]', axis))
            else:
                table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))
            cur.execute("select i.层号,芯板材料,屈服承载力（kN）,BRB类型,BRB长度（mm）,o.tst（mm）,W（mm）,"
                        "D（mm） from " + table_input + " i left join " + table_output + " o on "
                        "i.所在轴线=o.所在轴线 and i.层号=o.层号")
            story_lis = cur.fetchall()
            for story in story_lis:
                story_num = story[0]
                core_material = story[1]
                nby = story[2]
                brb_type = story[3]
                l_brb = story[4]
                tst = story[5]
                w = story[6]
                d = story[7]
                ω = self.matPar(core_material)[2]
                if brb_type == "耗能型":
                    nd = nby*ω
                else:
                    nd = nby
                demand = round(1.2*nd*l_brb**2/math.pi**2/self.e)

                capacity_h = round((w*d**3 - (w - 2*tst)*(d - 2*tst)**3)/12/1000)
                capacity_v = round((d*w**3 - (d - 2*tst)*(w - 2*tst)**3)/12/1000)
                # dcr_h = round(demand/capacity_h, 2)
                # dcr_v = round(demand/capacity_v, 2)
                if demand <= 1.02*capacity_h and demand <= 1.02*capacity_v:
                    check = "Yes"
                else:
                    check = "No"
                with open(self.path + '/02brb防屈曲验算.txt', 'a') as f:
                    f.write("\n\t" + str(story_num) + "层\t" + str(nby) + "\t\t" + str(l_brb) +"\t" + str(w) +
                            "\t" + str(d) + "\t" + str(tst) + "\t" + str(demand) + "\t" + str(capacity_h) +
                            "\t\t" + str(capacity_v) + "\t\t" + check)
        cur.close()
        conn.close()

    def stiffnessMatch(self):
        pass

    def strengthOfGussetWeld(self):
        """
        节点板焊缝强度计算
        :return: null
        """
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute("select * from structure_summary")
        frame_lis = cur.fetchall()
        with open(self.path + '/03节点板焊缝强度验算.txt', 'w') as f:
            f.write("节点板焊缝强度验算\n\n")
            f.write("*节点板材料采用%s"%(self.gusset_mat))
            f.write("\n*采用均力法计算每条焊缝受力\n")
            f.write("角部竖向焊缝拉力：Huc=1.2Nd·ec·sinθ/(eb+0.5·Lv)\n")
            f.write("角部水平焊缝拉力：Vub=1.2Nd{eb[(eb+0.5·Lv)cosθ-ec·sinθ]/[0.5Lh(eb+0.5Lv)]}\n")
            f.write("角部水平焊缝剪力：Hub=1.2Nd·cosθ-Huc\n")
            f.write("角部竖向焊缝剪力：Vuc=1.2Nd·sinθ-Vub\n")
            f.write("中部水平焊缝剪力：Hub'=2.4Nd·cosθ\n")
            f.write("其中：\n")
            f.write("\0\0\0\tNd为设计荷载，当支撑为耗能型时取1.5倍屈服承载力，\n\0\0\0\t当支撑为承载型时取1倍屈服承载力\n")
            f.write("\0\0\0\teb为0.5倍梁高，ec为0.5倍柱宽，θ为支撑角度\n")
            f.write("\0\0\0\tLw为焊缝长度，其中Lh为水平焊缝长度，Lv为竖向焊缝长度\n")
        for frame in frame_lis:
            axis = frame[1]
            structure_type = frame[2]
            span = frame[4]
            with open(self.path + '/03节点板焊缝强度验算.txt', 'a') as f:
                f.write("\n框架" + axis)
                f.write("\n\t层号\0\0节点位置\0\0θ(°)\0\0tj(mm)\teb(mm)\tec(mm)\t焊缝方向\0\0Lw(mm)\0\0拉力(kN)\0\0剪力(kN)"
                        "\0\0拉应力(Mpa)\0\0剪应力(Mpa)\0\0折算应力(Mpa)\0\0校核")
            table_input = "input_" + '_'.join(re.split('[-*]', axis))
            if structure_type == "钢筋混凝土结构":
                table_output = "con_output_" + '_'.join(re.split('[-*]', axis))
            else:
                table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))
            cur.execute("select i.层号,芯板材料,屈服承载力（kN）,BRB类型,BRB长度（mm）,lgh_l（mm）,lgv_l（mm）,"
                        "lgh_r（mm）,lgv_r（mm）,lgh_c（mm）,o.tc（mm）,层高（mm）,下梁高（mm）,上梁高（mm）,"
                        "下层板厚（mm）,上层板厚（mm）,左柱宽（mm）,右柱宽（mm）,左柱偏心（mm）,右柱偏心（mm）,"
                        "布置形式 from " + table_input + " i left join " + table_output + " o on "
                        "i.所在轴线=o.所在轴线 and i.层号=o.层号")
            story_lis = cur.fetchall()
            for story in story_lis:
                story_num = story[0]
                core_material = story[1]
                nby = story[2]
                brb_type = story[3]
                l_brb = story[4]
                lgh_l = story[5]
                lgv_l = story[6]
                lgh_r = story[7]
                lgv_r = story[8]
                lgh_c = story[9]
                tc = story[10]
                h = story[11]
                db_low = story[12]
                db_up = story[13]
                tf_low = story[14]
                tf_up = story[15]
                wc_l = story[16]
                wc_r = story[17]
                ec_l = story[18]
                ec_r = story[19]
                config_form = story[20]
                ω = self.matPar(core_material)[2]
                ft = self.matPar(joint=self.gusset_mat, tc=tc)[3]
                fv = self.matPar(joint=self.gusset_mat, tc=tc)[4]
                if brb_type == "耗能型":
                    nd = nby*ω
                else:
                    nd = nby

                s_ = span - ec_l + ec_r
                h_ = h - tf_up - db_up / 2 + tf_low + db_low / 2

                if config_form == '人字':
                    θ = math.atan(2 * h_ / s_)
                elif config_form == 'V字':
                    θ = math.atan(2 * h_ / s_)
                elif config_form == '/型':
                    θ = math.atan(h_ / s_)
                else:
                    θ = math.atan(h_ / s_)

                θ_ = round(θ*180/math.pi)

                if config_form == '人字':
                    db_l = db_low / 2
                    db_r = db_low / 2
                    db_c = db_up / 2
                elif config_form == 'V字':
                    db_l = db_up / 2
                    db_r = db_up / 2
                    db_c = db_low / 2
                elif config_form == '/型':
                    db_l = db_low / 2
                    db_r = db_up / 2
                    db_c = 0
                else:
                    db_l = db_up / 2
                    db_r = db_low / 2
                    db_c = 0

                # 左角部节点板按均力法计算焊缝受力
                huc_l = 1.2 * nd * 1 / 2 * wc_l * math.sin(θ) / (db_l + 0.5 * lgv_l)
                huc_l = round(huc_l)
                vub_l = 1.2 * nd * (db_l * ((db_l + 0.5 * lgv_l) * math.cos(θ) - 0.5 * wc_l * math.sin(θ)) /
                                    (0.5 * lgh_l * (db_l + 0.5 * lgv_l)))
                vub_l = round(vub_l)
                hub_l = 1.2 * nd * math.cos(θ) - huc_l
                hub_l = round(hub_l)
                vuc_l = 1.2 * nd * math.sin(θ) - vub_l
                vuc_l = round(vuc_l)
                σ_h_l = vub_l * 1000 / lgh_l / tc
                σ_h_l = round(σ_h_l)
                σ_v_l = huc_l * 1000 / lgv_l / tc
                σ_v_l = round(σ_v_l)
                τ_h_l = hub_l * 1000 / lgh_l / tc
                τ_h_l = round(τ_h_l)
                τ_v_l = vuc_l * 1000 / lgv_l / tc
                τ_v_l = round(τ_v_l)
                cs_h_l = math.sqrt(σ_h_l ** 2 + 3 * τ_h_l ** 2)
                cs_h_l = round(cs_h_l)
                cs_v_l = math.sqrt(σ_v_l ** 2 + 3 * τ_v_l ** 2)
                cs_v_l = round(cs_v_l)
                # 左角部水平焊缝校核
                if σ_h_l <= 1.02*ft and τ_h_l <= 1.02*fv and cs_h_l <= 1.02*ft:
                    check_h_l = "Yes"
                else:
                    check_h_l = "No"
                # 左角部竖向焊缝校核
                if σ_v_l <= 1.02*ft and τ_v_l <= 1.02*fv and cs_v_l <= 1.02*ft:
                    check_v_l = "Yes"
                else:
                    check_v_l = "No"

                with open(self.path + '/03节点板焊缝强度验算.txt', 'a') as f:
                    f.write("\n\t" + str(story_num) + "层\t左角部\0\0\0" + str(θ_) + "\t" + str(tc) + "\t" +
                            str(db_l) + "\t" + str(wc_l/2) + "\t水平\t\0\0" + str(lgh_l) + "\t\0\0" + str(vub_l) +
                            "\t\0\0\0\0" + str(hub_l) + "\0\t" + str(σ_h_l) + "\t\0\0\0" + str(τ_h_l) + "\t\t" +
                            str(cs_h_l) + "\t\t" + check_h_l)
                    f.write("\n\0\0\0\0\0\0\0\0\0\t\t\t\t\t" + "\t竖向\t\0\0" + str(lgv_l) + "\t\0\0" + str(huc_l) +
                            "\t\0\0\0\0" + str(vuc_l) + "\0\t" + str(σ_v_l) + "\t\0\0\0" + str(τ_v_l) + "\t\t" +
                            str(cs_v_l) + "\t\t" + check_v_l)

                # 右角部节点板按均力法计算焊缝受力
                huc_r = 1.2 * nd * 1 / 2 * wc_r * math.sin(θ) / (db_r + 0.5 * lgv_r)
                huc_r = round(huc_r)
                vub_r = 1.2 * nd * (db_r * ((db_r + 0.5 * lgv_r) * math.cos(θ) - 0.5 * wc_r * math.sin(θ)) /
                                    (0.5 * lgh_r * (db_r + 0.5 * lgv_r)))
                vub_r = round(vub_r)
                hub_r = 1.2 * nd * math.cos(θ) - huc_r
                hub_r = round(hub_r)
                vuc_r = 1.2 * nd * math.sin(θ) - vub_r
                vuc_r = round(vuc_r)
                σ_h_r = vub_r * 1000 / lgh_r / tc
                σ_h_r = round(σ_h_r,)
                σ_v_r = huc_r * 1000 / lgv_r / tc
                σ_v_r = round(σ_v_r)
                τ_h_r = hub_r * 1000 / lgh_r / tc
                τ_h_r = round(τ_h_r)
                τ_v_r = vuc_r * 1000 / lgv_r / tc
                τ_v_r = round(τ_v_r)
                cs_h_r = math.sqrt(σ_h_r ** 2 + 3 * τ_h_r ** 2)
                cs_h_r = round(cs_h_r)
                cs_v_r = math.sqrt(σ_v_r ** 2 + 3 * τ_v_r ** 2)
                cs_v_r = round(cs_v_r)
                # 右角部水平焊缝校核
                if σ_h_r <= 1.02*ft and τ_h_r <= 1.02*fv and cs_h_r <= 1.02*ft:
                    check_h_r = "Yes"
                else:
                    check_h_r = "No"
                # 右角部竖向焊缝校核
                if σ_v_r <= 1.02*ft and τ_v_r <= 1.02*fv and cs_v_r <= 1.02*ft:
                    check_v_r = "Yes"
                else:
                    check_v_r = "No"

                with open(self.path + '/03节点板焊缝强度验算.txt', 'a') as f:
                    f.write("\n\t\t右角部\0\0\0" + str(θ_) + "\t" + str(tc) + "\t" + str(db_r) + "\t" + str(wc_r/2) +
                            "\t水平\t\0\0" + str(lgh_r) + "\t\0\0" + str(vub_r) + "\t\0\0\0\0" + str(hub_r) +
                            "\0\t" + str(σ_h_r) + "\t\0\0\0" + str(τ_h_r) + "\t\t" + str(cs_h_r) + "\t\t" + check_h_r)
                    f.write("\n\0\0\0\0\0\0\0\0\0\t\t\t\t\t" + "\t竖向\t\0\0" + str(lgv_r) + "\t\0\0" + str(huc_r) +
                            "\t\0\0\0\0" + str(vuc_r) + "\0\t" + str(σ_v_r) + "\t\0\0\0" + str(τ_v_r) + "\t\t" +
                            str(cs_v_r) + "\t\t" + check_v_r)

                # 中部节点板按均力法计算焊缝受力
                if config_form == "人字" or config_form == "V字":
                    hub_c = round(2.4 * nd * math.cos(θ))
                    τ_h_c = round(hub_c * 1000 / lgh_c / tc)
                    # 中部水平焊缝校核
                    if τ_h_c <= 1.02*fv:
                        check_c = "Yes"
                    else:
                        check_c = "No"
                    with open(self.path + '/03节点板焊缝强度验算.txt', 'a') as f:
                        f.write("\n\t\t中部\t" + str(θ_) + "\t" + str(tc) + "\t" + str(db_c) + "\t" +
                                "--" + "\t水平\t\0\0" + str(lgh_c) + "\t\0\0" + "--" + "\t\0\0\0\0" + str(hub_c) +
                                "\0\t" + "--" + "\t\0\0\0" + str(τ_h_c) + "\t\t" + "--" + "\t\t" + check_c)

        cur.close()
        conn.close()

    def stabilityOfGusset(self):
        pass

    def strenghtOfEmbed(self):
        """
        预埋件强度校核
        :return: null
        """
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute("select * from structure_summary")
        frame_lis = cur.fetchall()
        cur.close()
        conn.close()
        with open(self.path + '/04预埋件承载力验算.txt', 'w') as f:
            f.write("预埋件承载力验算\n\n")
            f.write("角部柱埋件拉力：Huc=1.2Nd·ec·sinθ/(eb+0.5·Lv)\n")
            f.write("角部梁埋件拉力：Vub=1.2Nd{eb[(eb+0.5·Lv)cosθ-ec·sinθ]/[0.5Lh(eb+0.5Lv)]}\n")
            f.write("角部梁埋件剪力：Hub=1.2Nd·cosθ-Huc\n")
            f.write("角部柱埋件剪力：Vuc=1.2Nd·sinθ-Vub\n")
            f.write("中部梁埋件剪力：Hub'=2.4Nd·cosθ\n")
            f.write("[N]：预埋件许用受拉承载力\n")
            f.write("[V]：预埋件许用受剪承载力\n")
            f.write("[Vsd]：抗剪栓钉许用受剪承载力\n")
            f.write("利用率（角部梁埋件）：Ratio=[Vub/[N]]^2+[(Hub-[Vsd])/[V]]^2\n")
            f.write("利用率（角部柱埋件）：Ratio=[Huc/[N]]^2+[(Vuc-[Vsd])/[V]]^2\n")
            f.write("利用率（中部梁埋件）：Ratio=(Hub'-[Vsd])/[V]\n")
            f.write("其中：\n")
            f.write("\0\0\0\tNd为设计荷载，当支撑为耗能型时取1.5倍屈服承载力，\n\0\0\0\t当支撑为承载型时取1倍屈服承载力\n")
            f.write("\0\0\0\teb为0.5倍梁高，ec为0.5倍柱宽，θ为支撑角度\n")
            f.write("\0\0\0\tLh为水平焊缝长度，Lv为竖向焊缝长度\n")
        for frame in frame_lis:
            axis = frame[1]
            structure_type = frame[2]
            span = frame[4]
            table_input = "input_" + '_'.join(re.split('[-*]', axis))
            if structure_type == "钢筋混凝土结构":
                table_output = "con_output_" + '_'.join(re.split('[-*]', axis))
            else:
                table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))
            conn = sqlite3.connect(self.dir)
            cur = conn.cursor()
            cur.execute("select i.层号,芯板材料,屈服承载力（kN）,BRB类型,预埋件形式,lgh_l（mm）,lgv_l（mm）,"
                        "lgh_r（mm）,lgv_r（mm）,lgh_c（mm）,o.tc（mm）,层高（mm）,下梁高（mm）,上梁高（mm）,"
                        "下层板厚（mm）,上层板厚（mm）,左柱宽（mm）,右柱宽（mm）,左柱偏心（mm）,右柱偏心（mm）,"
                        "布置形式,lem1_l（mm）,lem1_r（mm）,lem2_l（mm）,lem2_r（mm）,lem_c（mm） from " + table_input +
                        " i left join " + table_output + " o on i.所在轴线=o.所在轴线 and i.层号=o.层号")
            story_lis = cur.fetchall()
            cur.close()
            conn.close()
            for story in story_lis:
                story_num = story[0]
                core_material = story[1]
                nby = story[2]
                brb_type = story[3]
                embed_form = story[4]
                lgh_l = story[5]
                lgv_l = story[6]
                lgh_r = story[7]
                lgv_r = story[8]
                lgh_c = story[9]
                tc = story[10]
                h = story[11]
                db_low = story[12]
                db_up = story[13]
                tf_low = story[14]
                tf_up = story[15]
                wc_l = story[16]
                wc_r = story[17]
                ec_l = story[18]
                ec_r = story[19]
                config_form = story[20]
                lem1_l = story[21]
                lem1_r = story[22]
                lem2_l = story[23]
                lem2_r = story[24]
                lem_c = story[25]
                ω = self.matPar(core_material)[2]

                s_ = span - ec_l + ec_r
                h_ = h - tf_up - db_up / 2 + tf_low + db_low / 2

                if config_form == '人字':
                    θ = math.atan(2 * h_ / s_)
                elif config_form == 'V字':
                    θ = math.atan(2 * h_ / s_)
                elif config_form == '/型':
                    θ = math.atan(h_ / s_)
                else:
                    θ = math.atan(h_ / s_)

                if config_form == '人字':
                    db_l = db_low / 2
                    db_r = db_low / 2
                    db_c = db_up / 2
                elif config_form == 'V字':
                    db_l = db_up / 2
                    db_r = db_up / 2
                    db_c = db_low / 2
                elif config_form == '/型':
                    db_l = db_low / 2
                    db_r = db_up / 2
                    db_c = 0
                else:
                    db_l = db_up / 2
                    db_r = db_low / 2
                    db_c = 0

                if brb_type == "耗能型":
                    nd = nby * ω
                else:
                    nd = nby

                # 左角部预埋件设计力
                huc_l = 1.2 * nd * 1 / 2 * wc_l * math.sin(θ) / (db_l + 0.5 * lgv_l)
                huc_l = round(huc_l, 2)
                vub_l = 1.2 * nd * (db_l * ((db_l + 0.5 * lgv_l) * math.cos(θ) - 0.5 * wc_l * math.sin(θ)) /
                                    (0.5 * lgh_l * (db_l + 0.5 * lgv_l)))
                vub_l = round(vub_l, 2)
                hub_l = 1.2 * nd * math.cos(θ) - huc_l
                hub_l = round(hub_l, 2)
                vuc_l = 1.2 * nd * math.sin(θ) - vub_l
                vuc_l = round(vuc_l, 2)
                # 右角部预埋件设计力
                huc_r = 1.2 * nd * 1 / 2 * wc_r * math.sin(θ) / (db_r + 0.5 * lgv_r)
                huc_r = round(huc_r, 2)
                vub_r = 1.2 * nd * (db_r * ((db_r + 0.5 * lgv_r) * math.cos(θ) - 0.5 * wc_r * math.sin(θ)) /
                                    (0.5 * lgh_r * (db_r + 0.5 * lgv_r)))
                vub_r = round(vub_r, 2)
                hub_r = 1.2 * nd * math.cos(θ) - huc_r
                hub_r = round(hub_r, 2)
                vuc_r = 1.2 * nd * math.sin(θ) - vub_r
                vuc_r = round(vuc_r, 2)

                if structure_type == "钢筋混凝土结构":
                    if embed_form == "开缝H钢":
                        if story_num == 1:
                            with open(self.path + '/04预埋件承载力验算.txt', 'a') as f:
                                f.write("\n框架" + axis)
                                f.write("\n\t层号\t预埋件位置\tN（kN）\t\tV（kN）\t\t[N]（kN）\t[V]（kN）"
                                        "\t[Vsd]（kN）\tRatio\t校核")
                        conn = sqlite3.connect(self.dir)
                        cur = conn.cursor()
                        cur.execute("select * from embed_steel_info where 所在轴线=(?) and 层号=(?)", (axis, story_num))
                        embed_info = cur.fetchone()
                        cur.close()
                        conn.close()
                        steel_mat = embed_info[2]
                        web_type = embed_info[3]
                        stud_dim = embed_info[4]
                        bm_material = embed_info[5]
                        col_material = embed_info[6]
                        b1 = embed_info[7]
                        b2 = embed_info[8]
                        b3 = embed_info[9]
                        t1 = embed_info[10]
                        t2 = embed_info[11]
                        t3 = embed_info[12]
                        c = embed_info[13]
                        d = embed_info[14]
                        h1_l = embed_info[15]
                        h2_l = embed_info[16]
                        h_c = embed_info[17]
                        h1_r = embed_info[18]
                        h2_r = embed_info[19]

                        bm_l_st = embed_info[20]
                        bm_r_st = embed_info[21]
                        bm_c_st = embed_info[22]
                        col_l_st = embed_info[23]
                        col_r_st = embed_info[24]

                        conn = pymysql.connect(
                            host='localhost',
                            user='root',
                            port=3306,
                            password='0026',
                            database='damping_project'
                        )

                        cur = conn.cursor()
                        cur.execute("select 抗拉设计强度 from concrete_design where 砼强度等级=(%s)", bm_material)
                        fc_b = cur.fetchone()[0]
                        cur.execute("select 抗拉设计强度 from concrete_design where 砼强度等级=(%s)", col_material)
                        fc_c = cur.fetchone()[0]
                        cur.execute("select 弹性模量 from concrete_design where 砼强度等级=(%s)", bm_material)
                        ec_b = cur.fetchone()[0]
                        cur.execute("select 弹性模量 from concrete_design where 砼强度等级=(%s)", col_material)
                        ec_c = cur.fetchone()[0]
                        cur.execute("select * from material_design_strength where 牌号=(%s) and 厚度下<= (%s)<厚度上",
                                    (steel_mat, t2))
                        ft = cur.fetchone()[4]
                        fv = cur.fetchone()[5]
                        cur.close()
                        conn.close()

                        # 栓钉抗剪承载力
                        asd = math.pi * stud_dim ** 2 / 4
                        v_sd_bm = min(0.43 * asd * math.sqrt(ec_b * fc_b) / 1000, 0.7 * 1.67 * 215 * asd / 1000)
                        v_sd_col = min(0.43 * asd * math.sqrt(ec_c * fc_c) / 1000, 0.7 * 1.67 * 215 * asd / 1000)
                        # 腹板抗拉承载力
                        aw = b2 * t2
                        nt = aw * ft / 1000
                        # 梁埋件腹板抗剪承载力
                        acb_l = (h1_l - t1 - t3) * t2
                        acb_r = (h1_r - t1 - t3) * t2
                        vb_l = min(0.26 * acb_l * math.sqrt(ec_b * fc_b) / 1000, aw * fv / 1000)
                        vb_r = min(0.26 * acb_r * math.sqrt(ec_b * fc_b) / 1000, aw * fv / 1000)
                        # 柱埋件腹板抗剪承载力
                        acc_l = (h2_l - t1 - t3) * t2
                        acc_r = (h2_r - t1 - t3) * t2
                        vc_l = min(0.26 * acc_l * math.sqrt(ec_c * fc_c) / 1000, aw * fv / 1000)
                        vc_r = min(0.26 * acc_r * math.sqrt(ec_c * fc_c) / 1000, aw * fv / 1000)

                        # 预埋件承载力校核
                        if web_type == "单腹板":
                            n1_l = lem1_l/(b2 + c)
                            n1_r = lem1_r/(b2 + c)
                            n2_l = lem2_l/(b2 + c)
                            n2_r = lem2_r/(b2 + c)
                            nsd1_l = n1_l * 2
                            nsd1_r = n1_r * 2
                            nsd2_l = n2_l * 2
                            nsd2_r = n2_r * 2
                        else:
                            n1_l = lem1_l/(b2 + c)*2
                            n1_r = lem1_r/(b2 + c)*2
                            n2_l = lem2_l/(b2 + c)*2
                            n2_r = lem2_r/(b2 + c)*2
                            nsd1_l = n1_l
                            nsd1_r = n1_r
                            nsd2_l = n2_l
                            nsd2_r = n2_r
                        nb_l_ = nt*n1_l
                        nb_r_ = nt*n1_r
                        nc_l_ = nt*n2_l
                        nc_r_ = nt*n2_r
                        vb_l_ = vb_l*n1_l
                        vb_r_ = vb_r*n1_r
                        vc_l_ = vc_l*n2_l
                        vc_r_ = vc_r*n2_r
                        ε1_l = round(((hub_l - nsd1_l*v_sd_bm)/vb_l_)**2 + (vub_l/nb_l_)**2, 2)
                        ε1_r = round(((hub_r - nsd1_r*v_sd_bm)/vb_r_)**2 + (vub_l/nb_r_)**2, 2)
                        ε2_l = round(((vuc_l - nsd2_l*v_sd_col)/vc_l_)**2 + (huc_l/nc_l_)**2, 2)
                        ε2_r = round(((vuc_r - nsd2_r*v_sd_col)/vc_r_)**2 + (huc_r/nc_r_)**2, 2)
                        if ε1_l <= 1:
                            check_b_l = "Yes"
                        else:
                            check_b_l = "No"
                        if ε1_r <= 1:
                            check_b_r = "Yes"
                        else:
                            check_b_r = "No"
                        if ε2_l <= 1:
                            check_c_l = "Yes"
                        else:
                            check_c_l = "No"
                        if ε2_r <= 1:
                            check_c_r = "Yes"
                        else:
                            check_c_r = "No"

                        with open(self.path + '/04预埋件承载力验算.txt', 'a') as f:
                            f.write("\n\t" + str(story_num) + "层\t左梁\t\t" + str(vub_l) + "\t\t" + str(hub_l) +
                                    "\t\t"+ str(nb_l_) + "\t\t" + str(vb_l_) + "\t\t" + str(round(nsd1_l*v_sd_bm, 2))
                                    + "\t\t" + str(ε1_l) + "\t" + check_b_l)
                            f.write("\n\0\0\0\t\t右梁\t\t" + str(vub_r) + "\t\t" + str(hub_r) +
                                    "\t\t"+ str(nb_r_) + "\t\t" + str(vb_r_) + "\t\t" + str(round(nsd1_r*v_sd_bm, 2))
                                    + "\t\t" + str(ε1_r) + "\t" + check_b_r)
                            f.write("\n\0\0\0\t\t左柱\t\t" + str(huc_l) + "\t\t" + str(vuc_l) +
                                    "\t\t"+ str(nc_l_) + "\t\t" + str(vc_l_) + "\t\t" + str(round(nsd2_l*v_sd_col, 2))
                                    + "\t\t" + str(ε2_l) + "\t" + check_c_l)
                            f.write("\n\0\0\0\t\t右柱\t\t" + str(huc_r) + "\t\t" + str(vuc_r) +
                                    "\t\t"+ str(nc_r_) + "\t\t" + str(vc_r_) + "\t\t" + str(round(nsd2_r*v_sd_col, 2))
                                    + "\t\t" + str(ε2_r) + "\t" + check_c_r)
                        if config_form == '人字' or config_form == 'V字':
                            hub_c = round(2.4 * nd * math.cos(θ), 2)
                            acb_c = (h_c - t1 - t3) * t2
                            vb_c = min(0.26 * acb_c * math.sqrt(ec_b * fc_b) / 1000, aw * fv / 1000)
                            if web_type == '单腹板':
                                n_c = lem_c/(b2 + c)
                                nsd_c = n_c*2
                            else:
                                n_c = lem_c/(b2 + c)*2
                                nsd_c = n_c
                            nb_c_ = nt * n_c
                            vb_c_ = vb_c * n_c
                            ε_c = round((hub_c - nsd_c*v_sd_bm)/vb_c_, 2)
                            if ε_c <= 1:
                                check_b_c = "Yes"
                            else:
                                check_b_c = "No"

                            with open(self.path + '/04预埋件承载力验算.txt', 'a') as f:
                                f.write("\n\0\0\0\t\t中梁\t\t--\t\t" + str(hub_c) + "\t\t--\t\t" + str(vb_c_) +
                                        "\t\t" + str(round(nsd_c * v_sd_bm, 2))
                                        + "\t\t" + str(ε_c) + "\t" + check_b_c)
                    else:
                        cur.execute("select * from embed_rebar_info where 所在轴线=(?) and 层号=(?)", (axis, story_num))
                        embed_info = cur.fetchone()
                        plate_material = embed_info[2]
                        rebar_material = embed_info[3]
                        rebar_dim = embed_info[4]
                        bm_material = embed_info[5]
                        col_material = embed_info[6]
                        m = embed_info[7]
                        t = embed_info[8]
                        alpha = embed_info[9]
                        ar = embed_info[10]
                        b = embed_info[11]
                        b1 = embed_info[12]
                        c = embed_info[13]
                        c1 = embed_info[14]
                        b_ = embed_info[15]
                        lae = embed_info[16]
                        bm_l_st = embed_info[17]
                        bm_r_st = embed_info[18]
                        bm_c_st = embed_info[19]
                        col_l_st = embed_info[20]
                        col_r_st = embed_info[21]


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = CalculationSheet()
    win.show()
    sys.exit(app.exec_())

