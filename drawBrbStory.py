import math
import re
from pyautocad import APoint, Autocad, aDouble
import sqlite3
from PyQt5.QtWidgets import QFileDialog, QApplication, QWidget
import xlrd
import sys


class DrawBrbStory(QWidget):
    """根据生成的计算参数画BRB框架"""

    def __init__(self):
        super(DrawBrbStory, self).__init__()

    def get_dir(self, name, type, path):
        """获取项目目录"""
        self.pro_type = type
        self.path = path
        self.dir = path + "/data.db"

    def workingDrawing(self):
        self.fileName, flt = QFileDialog.getOpenFileName(self, "打开文件", self.path, "Excel file(*.xls)")
        if self.fileName == "":
            return
        self.cad = Autocad(create_if_not_exists=True)
        self.cad.prompt("Hello!Autocad from pyautocad!")
        # 新建CAD文件
        drawing_obj = self.cad.ActiveDocument.Application.Documents.Add("")
        self.create_layer()
        self.create_dim_style()
        self.draw_brb()
        self.draw_gusset()
        self.draw_embed()
        self.draw_frame()

    def create_layer(self):
        """创建图层"""
        self.axis = self.cad.ActiveDocument.Layers.Add("py_axis")
        self.center = self.cad.ActiveDocument.Layers.Add("py_center")
        self.beam = self.cad.ActiveDocument.Layers.Add("py_beam")
        self.column = self.cad.ActiveDocument.Layers.Add("py_column")
        self.brace = self.cad.ActiveDocument.Layers.Add("py_brace")
        self.gusset = self.cad.ActiveDocument.Layers.Add("py_gusset")
        self.embed = self.cad.ActiveDocument.Layers.Add("py_embed")
        self.floor = self.cad.ActiveDocument.Layers.Add("py_floor")
        self.dim = self.cad.ActiveDocument.Layers.Add("py_dim")
        self.text = self.cad.ActiveDocument.Layers.Add("py_text")
        self.thin = self.cad.ActiveDocument.Layers.Add("py_thin")
        # 定义图层线型
        self.cad.ActiveDocument.Linetypes.Load("ACAD_ISO02W100", "acadiso.lin")     # 虚线dash
        self.cad.ActiveDocument.Linetypes.Load("ACAD_ISO04W100", "acadiso.lin")     # 长点画线long dash dot
        self.cad.ActiveDocument.Linetypes.Load("ACAD_ISO10W100", "acadiso.lin")     # 点画线dash dot
        self.axis.Linetype = "ACAD_ISO04W100"
        self.center.Linetype = "ACAD_ISO10W100"
        self.floor.Linetype = "ACAD_ISO02W100"
        # 定义图层颜色，标准颜色的颜色索引号指定如下：：1 红、2 黄、3 绿、4 青、5 蓝、6 洋红、7 白/黑；
        self.axis.color = 7
        self.center.color = 1
        self.beam.color = 4
        self.column.color = 3
        self.brace.color = 6
        self.gusset.color = 2
        self.embed.color = 3
        self.floor.color = 4
        self.dim.color = 1
        self.thin.color = 7

    def create_dim_style(self):
        """新建标注样式"""
        py_dimTxt = self.cad.ActiveDocument.TextStyles.Add("py_dimTxt")    # 新建文字样式
        # 将指定文字样式置为当前
        self.cad.ActiveDocument.ActiveTextStyle = self.cad.ActiveDocument.TextStyles.Item("py_dimTxt")
        self.cad.ActiveDocument.ActiveTextStyle.SetFont("txt", False, False, 1, 1 or 0)
        # acad.ActiveDocument.ActiveTextStyle.SetFont(Typeface, Bold, Italic, charSet, PitchandFamily)
        # Typeface 字体名称；
        # Bold 加粗，布尔值，False为不加粗字体；
        # Italic 倾斜，布尔值，False为倾斜字体；
        # CharSet 字体字符集，1为默认字符集；
        # PitchAndFamily 字节及笔画形式。
        self.cad.ActiveDocument.ActiveTextStyle.Width = 0.7

        pydim_100_100 = self.cad.ActiveDocument.DimStyles.Add("pydim_100_100")
        # self.cad.ActiveDocument.SetVariable("DIMCLRD", 3)  # 设置尺寸线的颜色为绿色
        self.cad.ActiveDocument.SetVariable("DIMBLK", "_ARCHTICK")  # "_ARCHTICK"表示建筑标记
        self.cad.ActiveDocument.SetVariable("DIMASZ", 100)  # 尺寸线箭头大小
        self.cad.ActiveDocument.SetVariable("DIMDLE", 100)    # 超出标记
        self.cad.ActiveDocument.SetVariable("DIMEXE", 100)  # 指定尺寸界线超出尺寸线的距离
        self.cad.ActiveDocument.SetVariable("DIMEXO", 250)  # 标注点起点偏移量
        self.cad.ActiveDocument.SetVariable("DIMTXSTY", "py_dimTxt")
        self.cad.ActiveDocument.SetVariable("DIMTXT", 300)
        self.cad.ActiveDocument.SetVariable("DIMGAP", 100)  # 标注文字从尺寸线偏移量
        self.cad.ActiveDocument.SetVariable("DIMTIH", 0)    # 标注文字与尺寸线对齐
        pydim_100_100.CopyFrom(self.cad.ActiveDocument)

        pydim_20_20 = self.cad.ActiveDocument.DimStyles.Add("pydim_20_20")
        # self.cad.ActiveDocument.SetVariable("DIMCLRD", 3)  # 设置尺寸线的颜色为绿色
        self.cad.ActiveDocument.SetVariable("DIMBLK", "_ARCHTICK")  # "_ARCHTICK"表示建筑标记
        self.cad.ActiveDocument.SetVariable("DIMASZ", 20)  # 尺寸线箭头大小
        self.cad.ActiveDocument.SetVariable("DIMDLE", 20)    # 超出标记
        self.cad.ActiveDocument.SetVariable("DIMEXE", 20)  # 指定尺寸界线超出尺寸线的距离
        self.cad.ActiveDocument.SetVariable("DIMEXO", 5)  # 标注点起点偏移量
        self.cad.ActiveDocument.SetVariable("DIMTXSTY", "py_dimTxt")
        self.cad.ActiveDocument.SetVariable("DIMTXT", 60)
        self.cad.ActiveDocument.SetVariable("DIMGAP", 2)  # 标注文字从尺寸线偏移量
        self.cad.ActiveDocument.SetVariable("DIMTIH", 0)    # 标注文字与尺寸线对齐
        pydim_20_20.CopyFrom(self.cad.ActiveDocument)

    def draw_frame(self):
        """绘制框架"""
        conn = sqlite3.connect(self.dir)
        cur = conn.cursor()
        cur.execute("select * from structure_summary")
        frame_lis = cur.fetchall()
        space = 0   # 画图时，当前框架跟第一个框架的间隔
        # 设置标注样式
        self.cad.ActiveDocument.ActiveDimStyle = self.cad.ActiveDocument.DimStyles.Item("pydim_100_100")
        m, n = 1, 1
        for frame in frame_lis:
            axis = frame[1]
            self.structure_type = frame[2]
            damping_type = frame[3]
            span = frame[4]
            ele_bottom = frame[5]
            ele_bottom = ele_bottom*1000
            ele_low = ele_bottom
            table_input = "input_" + '_'.join(re.split('[-*]', axis))
            # 画轴线号
            tag_1 = str(re.split('[-*]', axis)[0])
            tag_2 = str(re.split('[-*]', axis)[1])
            tag_3 = str(re.split('[-*]', axis)[2])
            axisName_1 = "axis-" + tag_1
            axisName_2 = "axis-" + tag_2
            # axisName_3 = "axis-" + tag_3
            self.axisNum(axisName_1, tag_1)
            self.axisNum(axisName_2, tag_2)
            # self.axisNum(axisName_3, tag_3)

            ele_mark_bottom = 'ele-bo' + str(m)
            self.draw_eleMark(ele_mark_bottom, '%.03f' % (ele_bottom / 1000))

            if self.structure_type == "钢筋混凝土结构":
                table_output = "con_output_" + '_'.join(re.split('[-*]', axis))
                # 查询带节点板的楼层信息
                cur.execute("select i.层号,层高（mm）,下梁高（mm）,上梁高（mm）,下层板厚（mm）,上层板厚（mm）,"
                            "左柱宽（mm）,右柱宽（mm）,左柱偏心（mm）,右柱偏心（mm）,布置形式,BRB编号,o.Dj（mm）,o.size_c,"
                            "o.gap_c,g1.tc,g1.tsf,g1.Wsf,"
                            "g1.编号 左JDB,g1.lgh lgh_l,g1.lgv lgv_l,g1.lsfh lsfh_l,g1.lsfv lsfv_l,g1.l_rib l_rib_l,"
                            "g2.编号 中JDB,g2.lgh lgh_c,g2.lgv lgv_c,g2.lsfh lsfh_c,g2.lsfv lsfv_c,g2.l_rib l_rib_c,"
                            "g3.编号 右JDB,g3.lgh lgh_r,g3.lgv lgv_r,g3.lsfh lsfh_r,g3.lsfv lsfv_r,g3.l_rib l_rib_r,"
                            "预埋件形式 from " + table_input + " i left join " + table_output +
                            " o on i.所在轴线=o.所在轴线 and i.层号=o.层号 "
                            "left join brb_con_summary s on o.Nby（kN）=s.Nby（kN） and o.BRB长度（mm）=s.BRB长度（mm） "
                            "and o.tc（mm）=s.tc（mm） and o.tst（mm）=s.tst（mm） "
                            "left join gusset_con_summary g1 on o.lgh_l（mm）=g1.lgh and o.lgv_l（mm）=g1.lgv and "
                            "o.lsfh_l（mm）=g1.lsfh and o.lsfv_l（mm）=g1.lsfv and o.tc（mm）=g1.tc and o.l_rib_l=g1.l_rib "
                            "left join gusset_con_summary g2 on o.lgh_c（mm）=g2.lgh and o.lgv_c（mm）=g2.lgv and "
                            "o.lsfh_c（mm）=g2.lsfh and o.lsfv_c（mm）=g2.lsfv and o.tc（mm）=g2.tc and o.l_rib_c=g2.l_rib "
                            "left join gusset_con_summary g3 on o.lgh_r（mm）=g3.lgh and o.lgv_r（mm）=g3.lgv and "
                            "o.lsfh_r（mm）=g3.lsfh and o.lsfv_r（mm）=g3.lsfv and o.tc（mm）=g3.tc and o.l_rib_r=g3.l_rib")
                story_lis = cur.fetchall()
            else:
                table_output = "steel_output_" + '_'.join(re.split('[-*]', axis))
                # 查询带节点板的楼层信息
                try:
                    cur.execute("select i.层号,层高（mm）,下梁高（mm）,上梁高（mm）,下层板厚（mm）,上层板厚（mm）,"
                                "左柱宽（mm）,右柱宽（mm）,左柱偏心（mm）,右柱偏心（mm）,布置形式,BRB编号,o.Dj（mm）,o.size_c,"
                                "o.gap_c,g1.tc,g1.tsf,g1.Wsf,"
                                "g1.编号 左JDB,g1.lgh lgh_l,g1.lgv lgv_l,g1.lsfh lsfh_l,g1.lsfv lsfv_l,g1.l_rib l_rib_l,"
                                "g2.编号 中JDB,g2.lgh lgh_c,g2.lgv lgv_c,g2.lsfh lsfh_c,g2.lsfv lsfv_c,g2.l_rib l_rib_c,"
                                "g3.编号 右JDB,g3.lgh lgh_r,g3.lgv lgv_r,g3.lsfh lsfh_r,g3.lsfv lsfv_r,g3.l_rib l_rib_r "
                                "from " + table_input + " i left join " + table_output +
                                " o on i.所在轴线=o.所在轴线 and i.层号=o.层号 "
                                "left join brb_stl_summary s on o.Nby（kN）=s.Nby（kN） and o.BRB长度（mm）=s.BRB长度（mm） "
                                "and o.tc（mm）=s.tc（mm） and o.tst（mm）=s.tst（mm） "
                                "left join gusset_stl_summary g1 on o.lgh_l（mm）=g1.lgh and o.lgv_l（mm）=g1.lgv and "
                                "o.lsfh_l（mm）=g1.lsfh and o.lsfv_l（mm）=g1.lsfv and o.tc（mm）=g1.tc and o.l_rib_l=g1.l_rib "
                                "left join gusset_stl_summary g2 on o.lgh_c（mm）=g2.lgh and o.lgv_c（mm）=g2.lgv and "
                                "o.lsfh_c（mm）=g2.lsfh and o.lsfv_c（mm）=g2.lsfv and o.tc（mm）=g2.tc and o.l_rib_c=g2.l_rib "
                                "left join gusset_stl_summary g3 on o.lgh_r（mm）=g3.lgh and o.lgv_r（mm）=g3.lgv and "
                                "o.lsfh_r（mm）=g3.lsfh and o.lsfv_r（mm）=g3.lsfv and o.tc（mm）=g3.tc and o.l_rib_r=g3.l_rib")
                except Exception as e:
                    print(e)
                story_lis = cur.fetchall()
            m += 1
            for story in story_lis:
                self.story_num = story[0]
                story_h = story[1]
                db_low = story[2]
                db_up = story[3]
                tf_low = story[4]
                tf_up = story[5]
                wc_l = story[6]
                wc_r = story[7]
                ec_l = story[8]
                ec_r = story[9]
                ele_up = ele_low + story_h
                self.config_type = story[10]
                brb_num = story[11]
                dj = story[12]
                size_c = story[13]
                gap_c = story[14]
                # 节点板参数
                tc = story[15]
                tsf = story[16]
                wsf = story[17]
                jdNum_l = story[18]
                lgh_l = story[19]
                lgv_l = story[20]
                lsfh_l = story[21]
                lsfv_l = story[22]
                l_rib_l = story[23]
                jdNum_c = story[24]
                lgh_c = story[25]
                lgv_c = story[26]
                lsfh_c = story[27]
                lsfv_c = story[28]
                l_rib_c = story[29]
                jdNum_r = story[30]
                lgh_r = story[31]
                lgv_r = story[32]
                lsfh_r = story[33]
                lsfv_r = story[34]
                l_rib_r = story[35]

                # 创建标高符号
                ele_mark = "ele-" + str(n)
                # self.draw_eleMark("ele-0", '%.03f'%(ele_bottom/1000))
                self.draw_eleMark(ele_mark, '%.03f'%(ele_up/1000))
                n += 1

                p100 = APoint(100 + space, ele_low)
                p101 = APoint(100 + space, ele_up)
                p102 = APoint(100 + space + ec_l + wc_l/2, ele_low - tf_low - db_low)
                p103 = APoint(100 + space + ec_l + wc_l/2, ele_up)
                p104 = APoint(100 + space + ec_l + wc_l/2, ele_low - tf_low)
                p105 = APoint(100 + space + ec_l + wc_l/2, ele_up - tf_up - db_up)
                p106 = APoint(100 + space + ec_l + wc_l/2, ele_up - tf_up)
                p107 = APoint(100 + space + ec_l, ele_low - tf_low - db_low/2)
                p108 = APoint(100 + space + ec_l, ele_up - tf_up - db_up/2)
                p109 = APoint(100 + space + ec_l, ele_low)
                p110 = APoint(100 + space + ec_l, ele_up)
                p111 = APoint(100 + space + ec_l - wc_l/2, ele_low)
                p112 = APoint(100 + space + ec_l - wc_l/2, ele_up)
                p113 = APoint(100 + space + ec_l + wc_l/2, ele_low)

                p200 = APoint(100 + space + span, ele_low)
                p201 = APoint(100 + space + span, ele_up)
                p202 = APoint(100 + space + span + ec_r - wc_r/2, ele_low - tf_low - db_low)
                p203 = APoint(100 + space + span + ec_r - wc_r/2, ele_up)
                p204 = APoint(100 + space + span + ec_r - wc_r/2, ele_low - tf_low)
                p205 = APoint(100 + space + span + ec_r - wc_r/2, ele_up - tf_up - db_up)
                p206 = APoint(100 + space + span + ec_r - wc_r/2, ele_up - tf_up)
                p207 = APoint(100 + space + span + ec_r, ele_low - tf_low - db_low/2)
                p208 = APoint(100 + space + span + ec_r, ele_up - tf_up - db_up/2)
                p209 = APoint(100 + space + span + ec_r, ele_low)
                p210 = APoint(100 + space + span + ec_r, ele_up)
                p211 = APoint(100 + space + span + ec_r + wc_r/2, ele_low)
                p212 = APoint(100 + space + span + ec_r + wc_r/2, ele_up)
                p213 = APoint(100 + space + span + ec_r - wc_r/2, ele_low)

                p000 = APoint(100 + space + ec_l + (span - ec_l + ec_r)/2, ele_up - db_up - tf_up)
                p001 = APoint(100 + space + ec_l + (span - ec_l + ec_r)/2, ele_up - db_up/2 - tf_up)
                p002 = APoint(100 + space + ec_l + (span - ec_l + ec_r)/2, ele_low - db_low/2 - tf_low)
                p003 = APoint(100 + space + ec_l + (span - ec_l + ec_r)/2, ele_low - tf_low)

                # 插入标高符号（上标高）
                self.cad.ActiveDocument.Activelayer = self.thin
                self.cad.model.InsertBlock(APoint(1000 + space + span + ec_r + wc_r / 2, ele_up), ele_mark, 1, 1, 1, 0)

                # 连接点成线
                if self.story_num == 1:
                    # 插入标高符号（底标高）
                    self.cad.model.InsertBlock(APoint(1000 + space + span + ec_r + wc_r / 2, ele_bottom),
                                               ele_mark_bottom, 1, 1, 1, 0)
                    p100_ = APoint(100 + space, ele_low - tf_low - db_low - 1500)
                    p102_ = APoint(100 + space + ec_l + wc_l / 2, ele_low - tf_low - db_low - 500)
                    p109_ = APoint(100 + space + ec_l, ele_low - tf_low - db_low - 500)
                    p111_ = APoint(100 + space + ec_l - wc_l / 2, ele_low - tf_low - db_low - 500)
                    p200_ = APoint(100 + space + span, ele_low - tf_low - db_low - 1500)
                    p202_ = APoint(100 + space + ec_r - wc_r / 2 + span, ele_low - tf_low - db_low - 500)
                    p209_ = APoint(100 + space + ec_r + span, ele_low - tf_low - db_low - 500)
                    p211_ = APoint(100 + space + span + ec_r + wc_r / 2, ele_low - tf_low - db_low - 500)

                    self.cad.ActiveDocument.Activelayer = self.beam
                    l01 = self.cad.model.AddLine(p102, p202)
                    l03 = self.cad.model.AddLine(p104, p204)
                    self.cad.ActiveDocument.Activelayer = self.center
                    l02 = self.cad.model.AddLine(p107, p207)
                    l13_ = self.cad.model.AddLine(p109, p109_)
                    l23_ = self.cad.model.AddLine(p209, p209_)
                    self.cad.ActiveDocument.Activelayer = self.column
                    l11_ = self.cad.model.AddLine(p111, p111_)
                    l12_ = self.cad.model.AddLine(p102, p102_)
                    l21_ = self.cad.model.AddLine(p211, p211_)
                    l22_ = self.cad.model.AddLine(p202, p202_)
                    self.cad.ActiveDocument.Activelayer = self.axis
                    l10_ = self.cad.model.AddLine(p100, p100_)
                    l20_ = self.cad.model.AddLine(p200, p200_)

                    if self.structure_type == "钢结构":
                        self.cad.ActiveDocument.Activelayer = self.floor
                        l04 = self.cad.model.AddLine(p113, p213)

                    # 绘制剖断线
                    p1_ = APoint(-100 + space + ec_l - wc_l/2, ele_low - db_low - 500)
                    p2_ = APoint(100 + space + 0.5*span + 0.5*ec_l + 0.5*ec_r - 0.25*wc_l + 0.25*wc_r - 130, ele_low - db_low - 500)
                    p3_ = APoint(100 + space + 0.5*span + 0.5*ec_l + 0.5*ec_r - 0.25*wc_l + 0.25*wc_r - 60, ele_low - db_low  - 280)
                    p4_ = APoint(100 + space + 0.5*span + 0.5*ec_l + 0.5*ec_r - 0.25*wc_l + 0.25*wc_r + 60, ele_low - db_low - 720)
                    p5_ = APoint(100 + space + 0.5*span + 0.5*ec_l + 0.5*ec_r - 0.25*wc_l + 0.25*wc_r + 130, ele_low - db_low - 500)
                    p6_ = APoint(300 + space + span + ec_r + wc_r/2, ele_low - db_low - 500)
                    pnts = [p1_, p2_, p3_, p4_, p5_, p6_]
                    pnts = [j for i in pnts for j in i]  # 将各点坐标顺序变换为行数据
                    pnts = aDouble(pnts)  # 转化为双精度浮点数
                    self.cad.ActiveDocument.Activelayer = self.thin
                    self.cad.model.AddPolyLine(pnts)

                    # 插入轴线号和图形标题
                    self.cad.model.InsertBlock(p100_, axisName_1, 1, 1, 1, 0)
                    self.cad.model.InsertBlock(p200_, axisName_2, 1, 1, 1, 0)
                    self.cad.ActiveDocument.Activelayer = self.text
                    title = "%s轴屈曲约束支撑立面布置图"%tag_3
                    insertPoint = APoint(100 + space + 0.5*span + 0.5*ec_l + 0.5*ec_r - 0.25*wc_l + 0.25*wc_r - 3550, ele_low - db_low - 4800)
                    starPoint = APoint(100 + space + 0.5*span + 0.5*ec_l + 0.5*ec_r - 0.25*wc_l + 0.25*wc_r - 3900, ele_low - db_low - 5000)
                    endPoint = APoint(100 + space + 0.5*span + 0.5*ec_l + 0.5*ec_r - 0.25*wc_l + 0.25*wc_r + 3900, ele_low - db_low - 5000)

                    titleObj = self.cad.model.AddText(title, insertPoint, 500)
                    self.cad.model.AddLine(starPoint, endPoint)

                    # 标注跨度
                    self.cad.ActiveDocument.Activelayer = self.dim
                    insertPoint = APoint(100 + space, ele_low - db_low - 1500)
                    self.cad.model.AddDimRotated(p100, p200, insertPoint, 0)


                self.cad.ActiveDocument.Activelayer = self.axis
                l10 = self.cad.model.AddLine(p100, p101)
                l20 = self.cad.model.AddLine(p200, p201)
                self.cad.ActiveDocument.Activelayer = self.column
                l11 = self.cad.model.AddLine(p111, p112)
                l12 = self.cad.model.AddLine(p103, p113)
                l21 = self.cad.model.AddLine(p211, p212)
                l22 = self.cad.model.AddLine(p203, p213)
                self.cad.ActiveDocument.Activelayer = self.center
                l13 = self.cad.model.AddLine(p109, p110)
                l23 = self.cad.model.AddLine(p209, p210)

                self.cad.ActiveDocument.Activelayer = self.beam
                l05 = self.cad.model.AddLine(p105, p205)
                l07 = self.cad.model.AddLine(p106, p206)
                self.cad.ActiveDocument.Activelayer = self.center
                l06 = self.cad.model.AddLine(p108, p208)

                if self.structure_type == "钢结构":
                    self.cad.ActiveDocument.Activelayer = self.floor
                    l08 = self.cad.model.AddLine(p103, p203)

                # 插入brb和节点板
                self.cad.ActiveDocument.Activelayer = self.center
                if self.config_type == "人字":
                    l14 = self.cad.model.AddLine(p107, p001)
                    l24 = self.cad.model.AddLine(p207, p001)
                    # 求BRB的角度
                    θ = math.atan(2*(story_h - db_up/2 + db_low/2 + tf_low - tf_up)/(span - ec_l + ec_r))
                    # 插入BRB和节点板
                    p114 = APoint(100 + space + ec_l + wc_l/2 + lgh_l - (dj/2 + size_c)*math.sin(θ) +
                                  gap_c*math.cos(θ), ele_low + lgv_l - (dj/2 + size_c)*math.cos(θ) + gap_c*math.sin(θ)
                                  - tf_low)
                    p214 = APoint(100 + space + ec_l + (span - ec_l + ec_r)/2 + lgh_c/2 -
                                         (dj/2 + size_c)*math.sin(θ) + gap_c*math.cos(θ),
                                  ele_up - db_up - lgv_c + (dj/2 + size_c)*math.cos(θ) - gap_c*math.sin(θ) - tf_up)
                    self.cad.ActiveDocument.Activelayer = self.brace
                    brb_l = self.cad.model.InsertBlock(p114, brb_num, 1, 1, 1, θ)
                    brb_r = self.cad.model.InsertBlock(p214, brb_num, 1, 1, 1, -θ)
                    self.cad.ActiveDocument.Activelayer = self.gusset
                    gusset_l = self.cad.model.InsertBlock(p104, jdNum_l, 1, 1, 1, 0)
                    gusset_r = self.cad.model.InsertBlock(p204, jdNum_r, 1, 1, 1, 0)
                    gusset_r_mir = gusset_r.Mirror(p202, p203)
                    gusset_r.Delete()
                    gusset_c = self.cad.model.InsertBlock(p000, jdNum_c, 1, 1, 1, 0)
                elif self.config_type == "V字":
                    l14 = self.cad.model.AddLine(p108, p002)
                    l24 = self.cad.model.AddLine(p208, p002)
                    # 求BRB的角度
                    θ = math.atan(2*(story_h - db_up/2 + db_low/2 + tf_low - tf_up)/(span - ec_l + ec_r))
                    # 插入BRB和节点板
                    p114 = APoint(100 + space + ec_l + wc_l/2 + lgh_l - (dj/2 + size_c)*math.sin(θ) +
                                  gap_c*math.cos(θ), ele_up - db_up - lgv_l + (dj/2 + size_c)*math.cos(θ) -
                                  gap_c*math.sin(θ) - tf_up)
                    p214 = APoint(100 + space + ec_l + (span - ec_l + ec_r)/2 + lgh_c/2 -
                                         (dj/2 + size_c)*math.sin(θ) + gap_c*math.cos(θ),
                                  ele_low + lgv_c - (dj/2 + size_c)*math.cos(θ) + gap_c*math.sin(θ) - tf_low)
                    self.cad.ActiveDocument.Activelayer = self.brace
                    brb_l = self.cad.model.InsertBlock(p114, brb_num, 1, 1, 1, -θ)
                    brb_r = self.cad.model.InsertBlock(p214, brb_num, 1, 1, 1, θ)
                    self.cad.ActiveDocument.Activelayer = self.gusset
                    gusset_l = self.cad.model.InsertBlock(p105, jdNum_l, 1, 1, 1, 0)
                    gusset_l_mir = gusset_l.Mirror(p105, p205)
                    gusset_l.Delete()
                    gusset_r = self.cad.model.InsertBlock(p205, jdNum_r, 1, 1, 1, -math.pi)
                    gusset_c = self.cad.model.InsertBlock(p003, jdNum_c, 1, 1, 1, math.pi)
                elif self.config_type == "/型":
                    l14 = self.cad.model.AddLine(p107, p208)
                    # 求BRB的角度
                    θ = math.atan((story_h - db_up/2 + db_low/2 + tf_low - tf_up)/(span - ec_l + ec_r))
                    # 插入BRB和节点板
                    p114 = APoint(100 + space + ec_l + wc_l / 2 + lgh_l - (dj / 2 + size_c) * math.sin(θ) +
                                  gap_c * math.cos(θ),
                                  ele_low + lgv_l - (dj / 2 + size_c) * math.cos(θ) + gap_c * math.sin(θ) - tf_low)
                    self.cad.ActiveDocument.Activelayer = self.brace
                    brb = self.cad.model.InsertBlock(p114, brb_num, 1, 1, 1, θ)
                    self.cad.ActiveDocument.Activelayer = self.gusset
                    gusset_l = self.cad.model.InsertBlock(p104, jdNum_l, 1, 1, 1, 0)
                    gusset_r = self.cad.model.InsertBlock(p205, jdNum_r, 1, 1, 1, -math.pi)
                else:
                    l24 = self.cad.model.AddLine(p108, p207)
                    # 求BRB的角度
                    θ = math.atan((story_h - db_up/2 + db_low/2 + tf_low - tf_up)/(span - ec_l + ec_r))
                    # 插入BRB和节点板
                    p114 = APoint(100 + space + ec_l + wc_l/2 + lgh_l - (dj/2 + size_c)*math.sin(θ) +
                                  gap_c*math.cos(θ), ele_up - db_up - lgv_l + (dj/2 + size_c)*math.cos(θ) -
                                  gap_c*math.sin(θ) - tf_up)
                    self.cad.ActiveDocument.Activelayer = self.brace
                    brb = self.cad.model.InsertBlock(p114, brb_num, 1, 1, 1, -θ)
                    self.cad.ActiveDocument.Activelayer = self.gusset
                    gusset_l = self.cad.model.InsertBlock(p105, jdNum_l, 1, 1, 1, 0)
                    gusset_l_mir = gusset_l.Mirror(p105, p205)
                    gusset_l.Delete()
                    gusset_r = self.cad.model.InsertBlock(p204, jdNum_r, 1, 1, 1, 0)
                    gusset_r_mir = gusset_r.Mirror(p202, p203)
                    gusset_r.Delete()
                # 插入预埋件
                if self.structure_type == "钢筋混凝土结构":
                    # 设置当前图层为预埋件
                    self.cad.ActiveDocument.Activelayer = self.embed
                    # self.draw_embed()
                    embed_type = story[36]
                    if embed_type == "开缝H钢":
                        cur.execute("select e1.编号 左梁MJ,e1.lem lem1_l,e2.编号 左柱MJ,e2.lem lem2_l,"
                                    "e3.编号 右梁MJ,e3.lem lem1_r,e4.编号 右柱MJ,e4.lem lem2_r,"
                                    "e5.编号 中梁MJ,e5.lem lem_c,e1.共用 梁左共用,e3.共用 梁右共用,e5.共用 梁中共用 "
                                    "from " + table_input + " i left join " + table_output + " o on "
                                    "i.所在轴线=o.所在轴线 and i.层号=o.层号 left join embed_steel_info e on "
                                    "i.所在轴线=e.所在轴线 and i.层号=e.层号 "
                                    "left join embed_stl_sum e1 on e.b1=e1.b1 and e.b2=e1.b2 and e.b3=e1.b3 and "
                                    "e.t1=e1.t1 and e.t2=e1.t2 and e.t3=e1.t3 and e.c=e1.c and e.d=e1.d and "
                                    "e.h1_l=e1.h and o.lem1_l（mm）=e1.lem and e.梁左共用=e1.共用 "
                                    "left join embed_stl_sum e2 on e.b1=e2.b1 and e.b2=e2.b2 and e.b3=e2.b3 and "
                                    "e.t1=e2.t1 and e.t2=e2.t2 and e.t3=e2.t3 and e.c=e2.c and e.d=e2.d and "
                                    "e.h2_l=e2.h and o.lem2_l（mm）=e2.lem and e.柱左共用=e2.共用 "
                                    "left join embed_stl_sum e3 on e.b1=e3.b1 and e.b2=e3.b2 and e.b3=e3.b3 and "
                                    "e.t1=e3.t1 and e.t2=e3.t2 and e.t3=e3.t3 and e.c=e3.c and e.d=e3.d and "
                                    "e.h1_r=e3.h and o.lem1_r（mm）=e3.lem and e.梁右共用=e3.共用 "
                                    "left join embed_stl_sum e4 on e.b1=e4.b1 and e.b2=e4.b2 and e.b3=e4.b3 and "
                                    "e.t1=e4.t1 and e.t2=e4.t2 and e.t3=e4.t3 and e.c=e4.c and e.d=e4.d and "
                                    "e.h2_r=e4.h and o.lem2_r（mm）=e4.lem and e.柱右共用=e4.共用 "
                                    "left join embed_stl_sum e5 on e.b1=e5.b1 and e.b2=e5.b2 and e.b3=e5.b3 and "
                                    "e.t1=e5.t1 and e.t2=e5.t2 and e.t3=e5.t3 and e.c=e5.c and e.d=e5.d and "
                                    "e.h_c=e5.h and o.lem_c（mm）=e5.lem and e.梁中共用=e5.共用 "
                                    "where i.层号=(?)", [self.story_num])
                    else:
                        cur.execute("select e1.编号 左梁MJ,e1.lem lem1_l,e2.编号 左柱MJ,e2.lem lem2_l,"
                                    "e3.编号 右梁MJ,e3.lem lem1_r,e4.编号 右柱MJ,e4.lem lem2_r,"
                                    "e5.编号 中梁MJ,e5.lem lem_c,e1.共用 梁左共用,e3.共用 梁右共用,e5.共用 梁中共用 "
                                    "from " + table_input + " i left join " + table_output + " o on "
                                    "i.所在轴线=o.所在轴线 and i.层号=o.层号 left join embed_rebar_info e on "
                                    "i.所在轴线=e.所在轴线 and i.层号=e.层号 "
                                    "left join embed_rba_sum e1 on e.b=e1.b and e.b1=e1.b1 and e.c=e1.c and "
                                    "e.c1=e1.c1 and e.b_=e1.b_ and e.la=e1.la and e.锚板厚度=e1.锚板厚度 and "
                                    "e.锚筋直径=e1.锚筋直径 and e.梁左共用=e1.共用 and o.lem1_l（mm）=e1.lem "
                                    "left join embed_rba_sum e2 on e.b=e2.b and e.b1=e2.b1 and e.c=e2.c and "
                                    "e.c1=e2.c1 and e.b_=e2.b_ and e.la=e2.la and e.锚板厚度=e2.锚板厚度 and "
                                    "e.锚筋直径=e2.锚筋直径 and e.柱左共用=e2.共用 and o.lem2_l（mm）=e2.lem "
                                    "left join embed_rba_sum e3 on e.b=e3.b and e.b1=e3.b1 and e.c=e3.c and "
                                    "e.c1=e3.c1 and e.b_=e3.b_ and e.la=e3.la and e.锚板厚度=e3.锚板厚度 and "
                                    "e.锚筋直径=e3.锚筋直径 and e.梁右共用=e3.共用 and o.lem1_r（mm）=e3.lem "
                                    "left join embed_rba_sum e4 on e.b=e4.b and e.b1=e4.b1 and e.c=e4.c and "
                                    "e.c1=e4.c1 and e.b_=e4.b_ and e.la=e4.la and e.锚板厚度=e4.锚板厚度 and "
                                    "e.锚筋直径=e4.锚筋直径 and e.柱右共用=e4.共用 and o.lem2_r（mm）=e4.lem "
                                    "left join embed_rba_sum e5 on e.b=e5.b and e.b1=e5.b1 and e.c=e5.c and "
                                    "e.c1=e5.c1 and e.b_=e5.b_ and e.la=e5.la and e.锚板厚度=e5.锚板厚度 and "
                                    "e.锚筋直径=e5.锚筋直径 and e.梁中共用=e5.共用 and o.lem_c（mm）=e5.lem "
                                    "where i.层号=(?)", [self.story_num])

                    embed_lis = cur.fetchone()
                    ymjNum1_l = embed_lis[0]
                    lem1_l = embed_lis[1]
                    ymjNum2_l = embed_lis[2]
                    lem2_l = embed_lis[3]
                    ymjNum1_r = embed_lis[4]
                    lem1_r = embed_lis[5]
                    ymjNum2_r = embed_lis[6]
                    lem2_r = embed_lis[7]
                    bmShare_l = embed_lis[8]
                    bmShare_r = embed_lis[9]
                    if self.config_type == "人字":
                        ymjNum_c = embed_lis[8]
                        lem_c = embed_lis[9]
                        bmShare_c = embed_lis[10]
                        embed1_l = self.cad.model.InsertBlock(p104, ymjNum1_l, 1, 1, 1, 0)
                        embed2_l = self.cad.model.InsertBlock(p104, ymjNum2_l, 1, 1, 1, -math.pi/2)
                        embed2_l.Move(APoint(0, 0), APoint(0, lem2_l))
                        embed1_r = self.cad.model.InsertBlock(p204, ymjNum1_r, 1, 1, 1, 0)
                        embed1_r_mir = embed1_r.Mirror(p204, p205)
                        embed1_r.Delete()
                        embed2_r = self.cad.model.InsertBlock(p204, ymjNum2_r, 1, 1, 1, math.pi / 2)
                        embed_c = self.cad.model.InsertBlock(p000, ymjNum_c, 1, 1, 1, math.pi)
                        embed_c.Move(APoint(0, 0), APoint(lem_c / 2, 0))
                        # # 埋件共用时，删除偶数行共用埋件
                        # if self.story_num % 2 == 0 and bmShare_l == 2:
                        #     embed1_l.Delete()
                        # if self.story_num % 2 == 0 and bmShare_r == 2:
                        #     embed1_r.Delete()
                        # if self.story_num % 2 == 0 and bmShare_c == 2:
                        #     embed_c.Delete()
                    elif self.config_type == "V字":
                        ymjNum_c = embed_lis[8]
                        lem_c = embed_lis[9]
                        bmShare_c = embed_lis[10]
                        embed1_l = self.cad.model.InsertBlock(p105, ymjNum1_l, 1, 1, 1, -math.pi)
                        embed1_l.Move(APoint(0, 0), APoint(lem1_l, 0))
                        embed2_l = self.cad.model.InsertBlock(p105, ymjNum2_l, 1, 1, 1, -math.pi/2)
                        embed1_r = self.cad.model.InsertBlock(p205, ymjNum1_r, 1, 1, 1, math.pi)
                        # embed1_r.Move(APoint(0, 0), APoint(-lem1_r, 0))
                        embed2_r = self.cad.model.InsertBlock(p205, ymjNum2_r, 1, 1, 1, math.pi/2)
                        embed2_r.Move(APoint(0, 0), APoint(0, -lem2_r))
                        embed_c = self.cad.model.InsertBlock(p003, ymjNum_c, 1, 1, 1, 0)
                        embed_c.Move(APoint(0, 0), APoint(-lem_c / 2, 0))
                        # # 埋件共用时，删除偶数行共用埋件
                        # if self.story_num % 2 == 0 and bmShare_l == 2:
                        #     embed1_l.Delete()
                        # if self.story_num % 2 == 0 and bmShare_r == 2:
                        #     embed1_r.Delete()
                        # if self.story_num % 2 == 0 and bmShare_c == 2:
                        #     embed_c.Delete()
                    elif self.config_type == "/型":
                        embed1_l = self.cad.model.InsertBlock(p104, ymjNum1_l, 1, 1, 1, 0)
                        embed2_l = self.cad.model.InsertBlock(p104, ymjNum2_l, 1, 1, 1, -math.pi/2)
                        embed2_l.Move(APoint(0, 0), APoint(0, lem2_l))
                        embed1_r = self.cad.model.InsertBlock(p205, ymjNum1_r, 1, 1, 1, -math.pi)
                        embed2_r = self.cad.model.InsertBlock(p205, ymjNum2_r, 1, 1, 1, math.pi/2)
                        embed2_r.Move(APoint(0, 0), APoint(0, -lem2_r))
                        # # 埋件共用时，删除偶数行共用埋件
                        # if self.story_num % 2 == 0 and bmShare_l == 2:
                        #     embed1_l.Delete()
                        # if self.story_num % 2 == 0 and bmShare_r == 2:
                        #     embed1_r.Delete()
                    else:
                        embed1_l = self.cad.model.InsertBlock(p105, ymjNum1_l, 1, 1, 1, math.pi)
                        embed1_l.Move(APoint(0, 0), APoint(lem1_l, 0))
                        embed2_l = self.cad.model.InsertBlock(p105, ymjNum2_l, 1, 1, 1, -math.pi/2)
                        embed1_r = self.cad.model.InsertBlock(p204, ymjNum1_r, 1, 1, 1, 0)
                        embed1_r.Move(APoint(0, 0), APoint(-lem1_r, 0))
                        embed2_r = self.cad.model.InsertBlock(p204, ymjNum2_r, 1, 1, 1, math.pi / 2)
                        # # 埋件共用时，删除偶数行共用埋件
                        # if self.story_num % 2 == 0 and bmShare_l == 2:
                        #     embed1_l.Delete()
                        # if self.story_num % 2 == 0 and bmShare_r == 2:
                        #     embed1_r.Delete()

                # 标注
                self.cad.ActiveDocument.Activelayer = self.dim

                p7_ = APoint(1000 + space + span + ec_r + wc_r/2, ele_low)
                self.cad.model.AddDimRotated(p211, p212, p7_, math.pi/2)
                ele_low += story_h

            # 写框架标题

            space += span + 10000

            # 全局视图
            self.cad.ActiveDocument.Application.ZoomAll()
        cur.close()
        conn.close()

    def draw_brb(self):
        """创建BRB块"""
        workbook = xlrd.open_workbook(self.fileName)
        worksheets = workbook.sheet_names()
        if "BRB信息表（C）" in worksheets:
            sheet_name = "BRB信息表（C）"
        else:
            sheet_name = "BRB信息表（S）"
        sheet_content = workbook.sheet_by_name(sheet_name)
        row_count = sheet_content.nrows
        i = 0
        for r in range(row_count-1):
            brb_num = sheet_content.cell(r+1, 0).value
            nby = int(sheet_content.cell(r+1, 1).value)
            l_brb = int(sheet_content.cell(r+1, 2).value)
            outlook = sheet_content.cell(r+1, 3).value
            joint_form = sheet_content.cell(r+1, 4).value
            core_form = sheet_content.cell(r+1, 6).value
            core_mat = sheet_content.cell(r + 1, 7).value
            tc = int(sheet_content.cell(r+1, 8).value)
            tst = int(sheet_content.cell(r+1, 9).value)
            w = int(sheet_content.cell(r+1, 11).value)
            d = int(sheet_content.cell(r+1, 12).value)
            wj = int(sheet_content.cell(r+1, 13).value)
            dj = int(sheet_content.cell(r+1, 14).value)
            ls = int(sheet_content.cell(r+1, 17).value)
            ln = int(sheet_content.cell(r+1, 18).value)
            lx = int(sheet_content.cell(r+1, 19).value)
            lt = int(sheet_content.cell(r+1, 20).value)
            lc = int(sheet_content.cell(r+1, 21).value)
            brb_count = sheet_content.cell(r+1, 26).value

            # 写入CAD表的内容
            self.cad.ActiveDocument.Activelayer = self.text
            data = [brb_num, joint_form, core_mat, str(nby), str(l_brb), outlook, str(w), str(d),
                    str(wj), str(dj), str(tc), brb_count]
            self.draw_brbTable(row_count, i, data)
            i += 1

            grip = APoint(0, 0)  # 定义夹点
            block = self.cad.ActiveDocument.Blocks.Add(grip, brb_num)

            p10 = APoint(0, -dj/2)
            p13 = APoint(0, dj/2)
            p14 = APoint(ls, -d/2)
            p15 = APoint(ls, -dj/2)
            p18 = APoint(ls, dj/2)
            p19 = APoint(ls, d/2)
            p20 = APoint(l_brb, -dj/2)
            p23 = APoint(l_brb, dj/2)
            p24 = APoint(l_brb - ls, -d/2)
            p25 = APoint(l_brb - ls, -dj/2)
            p28 = APoint(l_brb - ls, dj/2)
            p29 = APoint(l_brb - ls, d/2)

            if joint_form == "十字":
                p11 = APoint(0, -tc/2)
                p12 = APoint(0, tc/2)
                p16 = APoint(ls, -tc/2)
                p17 = APoint(ls, tc/2)
                p21 = APoint(l_brb, -tc/2)
                p22 = APoint(l_brb, tc/2)
                p26 = APoint(l_brb-ls, -tc/2)
                p27 = APoint(l_brb-ls, tc/2)
            else:
                p11 = APoint(0, -dj/2 + tc)
                p12 = APoint(0, dj/2 - tc)
                p16 = APoint(ls, -dj/2 + tc)
                p17 = APoint(ls, dj/2 - tc)
                p21 = APoint(l_brb, -dj/2 + tc)
                p22 = APoint(l_brb, dj/2 - tc)
                p26 = APoint(l_brb-ls, -dj/2 + tc)
                p27 = APoint(l_brb-ls, dj/2 - tc)
            self.cad.ActiveDocument.Activelayer = self.brace
            block.AddLine(p10, p15)
            block.AddLine(p11, p16)
            block.AddLine(p12, p17)
            block.AddLine(p13, p18)
            block.AddLine(p14, p24)
            block.AddLine(p19, p29)
            block.AddLine(p20, p25)
            block.AddLine(p21, p26)
            block.AddLine(p22, p27)
            block.AddLine(p23, p28)
            block.AddLine(p24, p29)
            block.AddLine(p10, p13)
            block.AddLine(p14, p19)
            block.AddLine(p24, p29)
            block.AddLine(p20, p23)

            p00 = APoint(l_brb/2 - 320, d/2 + 100)
            self.cad.ActiveDocument.Activelayer = self.text
            block.AddText(brb_num, p00, 250)
            self.cad.ActiveDocument.Activelayer = self.dim
            self.cad.ActiveDocument.ActiveDimStyle = self.cad.ActiveDocument.DimStyles.Item("pydim_100_100")
            block.AddDimRotated(p13, p23, APoint(0, d/2 + 400), 0)

    def draw_gusset(self):
        """画节点板块"""
        workbook = xlrd.open_workbook(self.fileName)
        worksheets = workbook.sheet_names()
        if "节点板信息表（C）" in worksheets:
            sheet_name = "节点板信息表（C）"
        else:
            sheet_name = "节点板信息表（S）"
        sheet_content = workbook.sheet_by_name(sheet_name)
        row_count = sheet_content.nrows

        i = 0
        for r in range(row_count - 1):
            jdbNum = sheet_content.cell(r+1, 0).value
            tg = int(sheet_content.cell(r+1, 1).value)
            tsf = int(sheet_content.cell(r+1, 2).value)
            wsf = int(sheet_content.cell(r+1, 3).value)
            lgh = int(sheet_content.cell(r+1, 4).value)
            lgv = int(sheet_content.cell(r+1, 5).value)
            lsfh = int(sheet_content.cell(r+1, 6).value)
            lsfv = int(sheet_content.cell(r+1, 7).value)
            l_rib = int(sheet_content.cell(r+1, 8).value)
            joint = sheet_content.cell(r+1, 9).value
            wj = int(sheet_content.cell(r+1, 10).value)
            dj = int(sheet_content.cell(r+1, 11).value)
            loc = sheet_content.cell(r+1, 12).value
            gusset_count = int(sheet_content.cell(r+1, 13).value)

            self.cad.ActiveDocument.Activelayer = self.text
            # 写入CAD表的内容
            data = [jdbNum, str(tg), str(tsf), str(wsf), str(lgh), str(lgv), str(lsfh), str(lsfv),
                    str(l_rib), joint, gusset_count]

            self.draw_gussetTable(row_count, i, data)
            i += 1
            grip = APoint(0, 0)
            block = self.cad.ActiveDocument.Blocks.Add(grip, jdbNum)
            self.cad.ActiveDocument.Activelayer = self.gusset
            if loc == "角部":
                θ = math.atan((lgh - lsfh) / (lgv - lsfv))
                p0 = APoint(0, 0)
                p1 = APoint(lgh, 0)
                p2 = APoint(lgh + tsf, 0)
                p3 = APoint(lgh, lsfv)
                p4 = APoint(lgh + tsf, lsfv)
                p5 = APoint(0, lgv)
                p6 = APoint(0, lgv + tsf)
                p7 = APoint(lsfh, lgv)
                p8 = APoint(lsfh, lgv + tsf)
                p9 = APoint(lsfh + (lgh - lsfh)/2 - l_rib*math.cos(θ) - tg/2*math.sin(θ),
                            lsfv + (lgv - lsfv)/2 - l_rib*math.sin(θ) + tg/2*math.cos(θ))
                p10 = APoint(lsfh + (lgh - lsfh) / 2 - l_rib * math.cos(θ) + tg / 2 * math.sin(θ),
                             lsfv + (lgv - lsfv) / 2 - l_rib * math.sin(θ) - tg / 2 * math.cos(θ))
                p11 = APoint(lsfh + (lgh - lsfh)/2 - tg/2*math.sin(θ), lsfv + (lgv - lsfv)/2 + tg/2*math.cos(θ))
                p12 = APoint(lsfh + (lgh - lsfh)/2 + tg/2*math.sin(θ), lsfv + (lgv - lsfv)/2 - tg/2*math.cos(θ))
                p13 = APoint(lsfh + (lgh - lsfh)/2 - l_rib*math.cos(θ) + (dj - 2*tg)/2*math.sin(θ),
                             lsfv + (lgv - lsfv)/2 - l_rib*math.sin(θ) - (dj - 2*tg)/2*math.cos(θ))
                p14 = APoint(lsfh + (lgh - lsfh)/2 - l_rib*math.cos(θ) + dj/2*math.sin(θ),
                             lsfv + (lgv - lsfv)/2 - l_rib*math.sin(θ) - dj/2*math.cos(θ))
                p15 = APoint(lsfh + (lgh - lsfh)/2 + (dj - 2*tg)/2*math.sin(θ),
                             lsfv + (lgv - lsfv)/2 - (dj - 2*tg)/2*math.cos(θ))
                p16 = APoint(lsfh + (lgh - lsfh)/2 + dj/2*math.sin(θ),
                             lsfv + (lgv - lsfv)/2 - dj/2*math.cos(θ))
                p17 = APoint(lsfh + (lgh - lsfh)/2 - l_rib*math.cos(θ) - dj/2*math.sin(θ),
                             lsfv + (lgv - lsfv)/2 - l_rib*math.sin(θ) + dj/2*math.cos(θ))
                p18 = APoint(lsfh + (lgh - lsfh)/2 - l_rib*math.cos(θ) - (dj - 2*tg)/2*math.sin(θ),
                             lsfv + (lgv - lsfv)/2 - l_rib*math.sin(θ) + (dj - 2*tg)/2*math.cos(θ))
                p19 = APoint(lsfh + (lgh - lsfh)/2 - dj/2*math.sin(θ),
                             lsfv + (lgv - lsfv)/2 + dj/2*math.cos(θ))
                p20 = APoint(lsfh + (lgh - lsfh)/2 - (dj - 2*tg)/2*math.sin(θ),
                             lsfv + (lgv - lsfv)/2 + (dj - 2*tg)/2*math.cos(θ))

                block.AddLine(p0, p1)
                block.AddLine(p1, p2)
                block.AddLine(p1, p3)
                block.AddLine(p2, p4)
                block.AddLine(p3, p4)
                block.AddLine(p0, p5)
                block.AddLine(p5, p6)
                block.AddLine(p5, p7)
                block.AddLine(p6, p8)
                block.AddLine(p7, p8)
                block.AddLine(p3, p7)
                if joint == "十字":
                    block.AddLine(p9, p10)
                    block.AddLine(p9, p11)
                    block.AddLine(p10, p12)
                else:
                    block.AddLine(p13, p14)
                    block.AddLine(p13, p15)
                    block.AddLine(p14, p16)
                    block.AddLine(p17, p18)
                    block.AddLine(p17, p19)
                    block.AddLine(p18, p20)

                p00 = APoint(10, 10)
                self.cad.ActiveDocument.Activelayer = self.text
                block.AddText(jdbNum, p00, 25)
            else:
                θ = math.atan(0.5*(lgh - lsfh) / (lgv - lsfv))
                p11 = APoint(-tsf/2, 0)
                p12 = APoint(-tsf/2, -lgv)
                p13 = APoint(-lsfh/2, -lgv - tsf)
                p14 = APoint(-lsfh/2, -lgv)
                p15 = APoint(-lgh/2 - tsf, 0)
                p16 = APoint(-lgh/2, 0)
                p17 = APoint(-lgh/2 - tsf, -lsfv)
                p18 = APoint(-lgh/2, -lsfv)
                p19 = APoint(-(lgh + lsfh)/4 - tg/2*math.sin(θ), -(lgv + lsfv)/2 + tg/2*math.cos(θ))
                p110 = APoint(-(lgh + lsfh)/4 + tg/2*math.sin(θ), -(lgv + lsfv)/2 - tg/2*math.cos(θ))
                p111 = APoint(-(lgh + lsfh)/4 - tg/2*math.sin(θ) + l_rib*math.cos(θ),
                              -(lgv + lsfv)/2 + tg/2*math.cos(θ) + l_rib*math.sin(θ))
                p112 = APoint(-(lgh + lsfh)/4 + tg/2*math.sin(θ) + l_rib*math.cos(θ),
                              -(lgv + lsfv)/2 - tg/2*math.cos(θ) + l_rib*math.sin(θ))
                p113 = APoint(-(lgh + lsfh)/4 + (dj - 2*tg)/2*math.sin(θ), -(lgv + lsfv)/2 - (dj - 2*tg)/2*math.cos(θ))
                p114 = APoint(-(lgh + lsfh)/4 + dj/2*math.sin(θ), -(lgv + lsfv)/2 - dj/2*math.cos(θ))
                p115 = APoint(-(lgh + lsfh)/4 + (dj - 2*tg)/2*math.sin(θ) + l_rib*math.cos(θ),
                              -(lgv + lsfv)/2 - (dj - 2*tg)/2*math.cos(θ) + l_rib*math.sin(θ))
                p116 = APoint(-(lgh + lsfh)/4 + dj/2*math.sin(θ) + l_rib*math.cos(θ),
                              -(lgv + lsfv)/2 - dj/2*math.cos(θ) + l_rib*math.sin(θ))
                p117 = APoint(-(lgh + lsfh)/4 - dj/2*math.sin(θ), -(lgv + lsfv)/2 + dj/2*math.cos(θ))
                p118 = APoint(-(lgh + lsfh)/4 - (dj - 2*tg)/2*math.sin(θ), -(lgv + lsfv)/2 + (dj - 2*tg)/2*math.cos(θ))
                p119 = APoint(-(lgh + lsfh)/4 - dj/2*math.sin(θ) + l_rib*math.cos(θ),
                              -(lgv + lsfv)/2 + dj/2*math.cos(θ) + l_rib*math.sin(θ))
                p120 = APoint(-(lgh + lsfh)/4 - (dj - 2*tg)/2*math.sin(θ) + l_rib*math.cos(θ),
                              -(lgv + lsfv)/2 + (dj - 2*tg)/2*math.cos(θ) + l_rib*math.sin(θ))
                p21 = APoint(tsf/2, 0)
                p22 = APoint(tsf/2, -lgv)
                p23 = APoint(lsfh/2, -lgv - tsf)
                p24 = APoint(lsfh/2, -lgv)
                p25 = APoint(lgh/2 + tsf, 0)
                p26 = APoint(lgh/2, 0)
                p27 = APoint(lgh/2 + tsf, -lsfv)
                p28 = APoint(lgh/2, -lsfv)
                p29 = APoint((lgh + lsfh)/4 + tg/2*math.sin(θ), -(lgv + lsfv)/2 + tg/2*math.cos(θ))
                p210 = APoint((lgh + lsfh)/4 - tg/2*math.sin(θ), -(lgv + lsfv)/2 - tg/2*math.cos(θ))
                p211 = APoint((lgh + lsfh)/4 + tg/2*math.sin(θ) - l_rib*math.cos(θ),
                              -(lgv + lsfv)/2 + tg/2*math.cos(θ) + l_rib*math.sin(θ))
                p212 = APoint((lgh + lsfh)/4 - tg/2*math.sin(θ) - l_rib*math.cos(θ),
                              -(lgv + lsfv)/2 - tg/2*math.cos(θ) + l_rib*math.sin(θ))
                p213 = APoint((lgh + lsfh) / 4 - (dj - 2 * tg) / 2 * math.sin(θ),
                              -(lgv + lsfv) / 2 - (dj - 2 * tg) / 2 * math.cos(θ))
                p214 = APoint((lgh + lsfh) / 4 - dj / 2 * math.sin(θ), -(lgv + lsfv) / 2 - dj / 2 * math.cos(θ))
                p215 = APoint((lgh + lsfh) / 4 - (dj - 2 * tg) / 2 * math.sin(θ) - l_rib * math.cos(θ),
                              -(lgv + lsfv) / 2 - (dj - 2 * tg) / 2 * math.cos(θ) + l_rib * math.sin(θ))
                p216 = APoint((lgh + lsfh) / 4 - dj / 2 * math.sin(θ) - l_rib * math.cos(θ),
                              -(lgv + lsfv) / 2 - dj / 2 * math.cos(θ) + l_rib * math.sin(θ))
                p217 = APoint((lgh + lsfh) / 4 + dj / 2 * math.sin(θ), -(lgv + lsfv) / 2 + dj / 2 * math.cos(θ))
                p218 = APoint((lgh + lsfh) / 4 + (dj - 2 * tg) / 2 * math.sin(θ),
                              -(lgv + lsfv) / 2 + (dj - 2 * tg) / 2 * math.cos(θ))
                p219 = APoint((lgh + lsfh) / 4 + dj / 2 * math.sin(θ) - l_rib * math.cos(θ),
                              -(lgv + lsfv) / 2 + dj / 2 * math.cos(θ) + l_rib * math.sin(θ))
                p220 = APoint((lgh + lsfh) / 4 + (dj - 2 * tg) / 2 * math.sin(θ) - l_rib * math.cos(θ),
                              -(lgv + lsfv) / 2 + (dj - 2 * tg) / 2 * math.cos(θ) + l_rib * math.sin(θ))

                block.AddLine(p11, p12)
                block.AddLine(p21, p22)
                block.AddLine(p13, p14)
                block.AddLine(p23, p24)
                block.AddLine(p15, p16)
                block.AddLine(p15, p17)
                block.AddLine(p16, p18)
                block.AddLine(p17, p18)
                block.AddLine(p14, p18)
                block.AddLine(p25, p26)
                block.AddLine(p25, p27)
                block.AddLine(p26, p28)
                block.AddLine(p27, p28)
                block.AddLine(p24, p28)
                block.AddLine(p16, p26)
                block.AddLine(p13, p23)
                block.AddLine(p14, p24)
                if joint == "十字":
                    block.AddLine(p19, p111)
                    block.AddLine(p110, p112)
                    block.AddLine(p111, p112)
                    block.AddLine(p29, p211)
                    block.AddLine(p210, p212)
                    block.AddLine(p211, p212)
                else:
                    block.AddLine(p113, p115)
                    block.AddLine(p114, p116)
                    block.AddLine(p115, p116)
                    block.AddLine(p117, p119)
                    block.AddLine(p118, p120)
                    block.AddLine(p119, p120)
                    block.AddLine(p213, p215)
                    block.AddLine(p214, p216)
                    block.AddLine(p215, p216)
                    block.AddLine(p217, p219)
                    block.AddLine(p218, p220)
                    block.AddLine(p219, p220)

                p00 = APoint(20, 20)
                self.cad.ActiveDocument.Activelayer = self.text
                block.AddText(jdbNum, p00, 25)

    def draw_embed(self):
        """画预埋件块"""
        workbook = xlrd.open_workbook(self.fileName)
        worksheets = workbook.sheet_names()
        # if self.structure_type == "钢筋混凝土结构":
        if "预埋件（H钢）信息表" in worksheets:
            sheet_content = workbook.sheet_by_name("预埋件（H钢）信息表")
            row_count = sheet_content.nrows
            j = 0
            for r in range(row_count -1):
                ymjNum = sheet_content.cell(r + 1, 0).value
                lem = int(sheet_content.cell(r + 1, 2).value)
                b1 = int(sheet_content.cell(r + 1, 3).value)
                b2 = int(sheet_content.cell(r + 1, 4).value)
                b3 = int(sheet_content.cell(r + 1, 5).value)
                t1 = int(sheet_content.cell(r + 1, 6).value)
                t2 = int(sheet_content.cell(r + 1, 7).value)
                t3 = int(sheet_content.cell(r + 1, 8).value)
                c = int(sheet_content.cell(r + 1, 9).value)
                d = int(sheet_content.cell(r + 1, 10).value)
                h = int(sheet_content.cell(r + 1, 11).value)
                sh = sheet_content.cell(r + 1, 12).value
                count = sheet_content.cell(r + 1, 13).value
                n = int(lem/(b2 + c))
                p0 = APoint(0, 0)
                p1 = APoint(0, -t1)
                p2 = APoint(lem, 0)
                p3 = APoint(lem, -t1)
                p4 = APoint(0, -h + t3)
                p5 = APoint(0, -h)
                p6 = APoint(lem, -h + t3)
                p7 = APoint(lem, -h)
                block = self.cad.ActiveDocument.Blocks.Add(p0, ymjNum)
                block.AddLine(p0, p1)
                block.AddLine(p0, p2)
                block.AddLine(p1, p3)
                block.AddLine(p2, p3)
                block.AddLine(p4, p5)
                block.AddLine(p4, p6)
                block.AddLine(p5, p7)
                block.AddLine(p6, p7)

                self.cad.ActiveDocument.Activelayer = self.text
                # 写入CAD表的内容
                data = [ymjNum, str(lem), str(b1), str(b2), str(b3), str(t1), str(t2), str(t3), str(c), str(h), count]
                self.draw_embedTable(row_count, j, data)
                p00 = APoint(lem + 10, 0)
                block.AddText(ymjNum, p00, 25)
                j += 1
                self.cad.ActiveDocument.Activelayer = self.embed
                for i in range(n):
                    p8 = APoint(15 + i*(b2 + c), -t1)
                    p9 = APoint(15 + i*(b2 + c), -h + t3)
                    p10 = APoint(15 + i*(b2 + c) + b2, -t1)
                    p11 = APoint(15 + i*(b2 + c) + b2, -h + t3)
                    p12 = APoint(15 + i*(b2 + c) + 0.5*b2, -t1)
                    p13 = APoint(15 + i*(b2 + c) + 0.5*b2, -t1 - 60)
                    p14 = APoint(i*(b2 + c) + 0.5*b2 - 10, -t1 - 60)
                    p15 = APoint(i*(b2 + c) + 0.5*b2 + 40, -t1 - 60)
                    pnts1 = aDouble([j for i in [p12, p13] for j in i])
                    pnts2 = aDouble([j for i in [p14, p15] for j in i])

                    block.AddLine(p8, p9)
                    block.AddLine(p8, p10)
                    block.AddLine(p9, p11)
                    block.AddLine(p10, p11)
                    pl1 = block.AddPolyLine(pnts1)
                    pl2 = block.AddPolyLine(pnts2)
                    pl1.SetWidth(0, 20, 20)
                    pl2.SetWidth(0, 20, 20)
                    if sh == "是":
                        start = APoint(0, -t1 - (h - t1 - t3)/2)
                        end = APoint(100, -t1 - (h - t1 - t3)/2)
                        pl1.Mirror(start, end)
                        pl2.Mirror(start, end)

        if "预埋件（锚筋）信息表" in worksheets:
            sheet_content = workbook.sheet_by_name("预埋件（锚筋）信息表")
            row_count = sheet_content.nrows
            self.cad.ActiveDocument.Activelayer = self.embed
            for r in range(row_count - 1):
                ymjNum = sheet_content.cell(r + 1, 0).value
                d = int(sheet_content.cell(r + 1, 2).value)
                t = int(sheet_content.cell(r + 1, 3).value)
                lem = int(sheet_content.cell(r + 1, 4).value)
                b = int(sheet_content.cell(r + 1, 5).value)
                b1 = int(sheet_content.cell(r + 1, 6).value)
                c = int(sheet_content.cell(r + 1, 7).value)
                c1 = int(sheet_content.cell(r + 1, 8).value)
                b_ = int(sheet_content.cell(r + 1, 9).value)
                la = int(sheet_content.cell(r + 1, 10).value)*0.6   # 实际锚固深度为直锚的0.6倍
                sh = sheet_content.cell(r + 1, 11).value
                count = sheet_content.cell(r + 1, 12).value
                n = int((lem - 2*c1)/b1) + 1
                p0 = APoint(0, 0)
                p1 = APoint(0, -t)
                p2 = APoint(lem, 0)
                p3 = APoint(lem, -t)
                p4 = APoint(c1, 0)
                p5 = APoint(c1, -la)
                p6 = APoint(c1 + d, -la + 5*d)
                p7 = APoint(c1 + d, -la)
                block = self.cad.ActiveDocument.Blocks.Add(p0, ymjNum)
                block.AddLine(p0, p1)
                block.AddLine(p0, p2)
                block.AddLine(p1, p3)
                block.AddLine(p2, p3)
                pnts1 = aDouble([j for i in [p4, p5] for j in i])
                pnts2 = aDouble([j for i in [p6, p7] for j in i])
                pl1 = block.AddPolyLine(pnts1)
                pl2 = block.AddPolyLine(pnts2)
                pl1.SetWidth(0, d, d)
                pl2.SetWidth(0, d, d)
                try:
                    pl1.ArrayRectangular(1, n, 1, 0, b1, 1)
                except Exception:
                    pass
                try:
                    pl2.ArrayRectangular(1, n, 1, 0, b1, 1)
                except Exception:
                    pass

    def draw_eleMark(self, name, value):
        """画标高符号"""

        self.cad.ActiveDocument.Activelayer = self.thin
        p1 = APoint(0, 0)
        p2 = APoint(800, 0)
        p3 = APoint(1300, 0)
        p4 = APoint(500, 300)
        p5 = APoint(1100, 300)
        p6 = APoint(2000, 300)
        block = self.cad.ActiveDocument.Blocks.Add(p1, name)
        block.AddLine(p1, p3)
        block.AddLine(p2, p4)
        block.AddLine(p2, p5)
        block.AddLine(p4, p6)

        height = 250  # 字高
        mode = 2  # 模式
        prompt = "Attribute_Prompt"  # 提示
        insertionPoint = APoint(1100, 350)        # 插入点
        tag = "Attribute_Tag"  # 标记
        block.AddAttribute(height, mode, prompt, insertionPoint, tag, value)

    def axisNum(self, name, value):
        """画轴线号"""
        self.cad.ActiveDocument.Activelayer = self.thin
        p1 = APoint(0, 0)
        p2 = APoint(0, -800)
        p3 = APoint(0, -1200)

        height = 400  # 字高
        mode = 2  # 模式
        prompt = "Attribute_Prompt"  # 提示
        insertionPoint = APoint(-200, -1400)        # 插入点
        tag = "Attribute_Tag"  # 标记

        block = self.cad.ActiveDocument.Blocks.Add(p1, name)
        block.AddLine(p1, p2)
        block.AddCircle(p3, 400)
        block.AddAttribute(height, mode, prompt, insertionPoint, tag, value)

    def draw_brbTable(self, n, i, data):
        """
        画BRB参数表
        :param n: BRB类别数
        :param i: 写表的行号，0表示标题栏
        :param data: 表内容数据
        :return: null
        """
        s = 1600        # 表格列宽
        h = 600        # 表格行高
        y = 0

        titleList = ['支撑编号', '接头形式', '芯材牌号', '屈服承载力', '支撑长度', '外观形状',
                     '外观宽度', '外观高度', '接头宽度', '接头高度', '接头板厚', '数量']
        unitList = ['', '', '', '（kN）', '（mm）', '', 'W（mm）', 'D（mm）', 'Wj（mm）', 'Dj（mm）', 't（mm）', '']
        if i == 0:
            insertPoint = APoint(-100000, y + h * (n - 1) + h * 2 + 300)
            self.cad.model.AddText("屈曲约束支撑规格表：", insertPoint, 300)

            p00 = APoint(-100000, y)  # 表格左下角顶点坐标
            p10 = APoint(-100000 + 12 * s, y)
            p01 = APoint(-100000, y + h * (n - 1) + h * 2)
            p11 = APoint(-100000 + 12 * s, y + h * (n - 1) + h * 2)
            p02 = APoint(-100000, y + h * (n - 1) + h * 2)
            lx1 = self.cad.model.AddLine(p00, p10)
            lx2 = self.cad.model.AddLine(p01, p11)
            ly1 = self.cad.model.AddLine(p00, p02)

            # 阵列
            # ArrayRectangular(numberOfRows, numberOfColumns, numberOfLevels,distanceBwtnRows,
            # distanceBwtnColumns, distanceBwtnLevels)
            try:
                lx1.ArrayRectangular(n, 1, 1, h, 0, 1)
            except Exception:
                pass
            try:
                ly1.ArrayRectangular(1, 13, 1, 0, s, 1)
            except Exception:
                pass
            m = 0
            for t, u in zip(titleList, unitList):
                pt = APoint(-100000 + 300 + m*s, y + h*(n - 1) + h/2 + 300)
                pu = APoint(-100000 + 300 + m*s, y + h*(n - 1) + h/2 - 100)
                textObj = self.cad.model.AddText(t, pt, 300)
                unitObj = self.cad.model.AddText(u, pu, 300)
                # textObj.Alignment = 10
                m += 1
        j = 0
        for d in data:
            pt = APoint(-100000 + 300 + j * s, y + h * (n - 1) + h / 2 - 100 - (i + 1)*h)
            textObj = self.cad.model.AddText(d, pt, 300)
            j += 1
        i += 1

    def draw_gussetTable(self, n, i, data):
        """
        画BRB参数表
        :param n: 节点类别数
        :param i: 写表的行号，0表示标题栏
        :param data: 表内容数据列表
        :return: null
        """
        s = 1600        # 表格列宽
        h = 600        # 表格行高
        y = 0

        titleList = ['节点编号', 'tg', 'tsf', 'wsf', 'lgh', 'lgv', 'lsfh', 'lsfv', 'l_rib', '接头形式', '数量']
        unitList = ['', '（mm）', '（mm）', '（mm）', '（mm）', '（mm）', '（mm）', '（mm）', '（mm）', '', '']
        if i == 0:
            insertPoint = APoint(-70000, y + h * (n - 1) + h * 2 + 300)
            self.cad.model.AddText("节点板参数表：", insertPoint, 300)
            p00 = APoint(-70000, y)  # 表格左下角顶点坐标
            p10 = APoint(-70000 + 11 * s, y)
            p01 = APoint(-70000, y + h * (n - 1) + h * 2)
            p11 = APoint(-70000 + 11 * s, y + h * (n - 1) + h * 2)
            p02 = APoint(-70000, y + h * (n - 1) + h * 2)
            lx1 = self.cad.model.AddLine(p00, p10)
            lx2 = self.cad.model.AddLine(p01, p11)
            ly1 = self.cad.model.AddLine(p00, p02)

            # 阵列
            # ArrayRectangular(numberOfRows, numberOfColumns, numberOfLevels,distanceBwtnRows,
            # distanceBwtnColumns, distanceBwtnLevels)
            try:
                lx1.ArrayRectangular(n, 1, 1, h, 0, 1)
            except Exception:
                pass
            try:
                ly1.ArrayRectangular(1, 12, 1, 0, s, 1)
            except Exception:
                pass
            m = 0
            for t, u in zip(titleList, unitList):

                pt = APoint(-70000 + 300 + m*s, y + h*(n - 1) + h/2 + 300)
                pu = APoint(-70000 + 300 + m*s, y + h*(n - 1) + h/2 - 100)
                textObj = self.cad.model.AddText(t, pt, 300)
                unitObj = self.cad.model.AddText(u, pu, 300)
                # textObj.Alignment = 10
                m += 1
        j = 0
        for d in data:
            pd = APoint(-70000 + 300 + j*s, y + h*(n - 1) + h/2 - 100 - (i + 1)*h)
            textObj = self.cad.model.AddText(d, pd, 300)
            # textObj.Alignment = 10
            j += 1
        i += 1

    def draw_embedTable(self, n, i, data):
        """
        画BRB参数表
        :param n: 节点类别数
        :param i: 写表的行号，0表示标题栏
        :param data: 表内容数据列表
        :return: null
        """
        s = 1600        # 表格列宽
        h = 600        # 表格行高
        y = 0

        titleList = ['预埋件编号', 'L', 'b1', 'b2', 'b3', 't1', 't2', 't3', 'c', 'H', '数量']
        unitList = ['', '（mm）', '（mm）', '（mm）', '（mm）', '（mm）', '（mm）', '（mm）', '（mm）', '（mm）', '']
        if i == 0:
            insertPoint = APoint(-40000, y + h * (n - 1) + h * 2 + 300)
            self.cad.model.AddText("预埋件信息表：", insertPoint, 300)
            p00 = APoint(-40000, y)  # 表格左下角顶点坐标
            p10 = APoint(-40000 + 11 * s, y)
            p01 = APoint(-40000, y + h * (n - 1) + h * 2)
            p11 = APoint(-40000 + 11 * s, y + h * (n - 1) + h * 2)
            p02 = APoint(-40000, y + h * (n - 1) + h * 2)
            lx1 = self.cad.model.AddLine(p00, p10)
            lx2 = self.cad.model.AddLine(p01, p11)
            ly1 = self.cad.model.AddLine(p00, p02)

            # 阵列
            # ArrayRectangular(numberOfRows, numberOfColumns, numberOfLevels,distanceBwtnRows,
            # distanceBwtnColumns, distanceBwtnLevels)
            try:
                lx1.ArrayRectangular(n, 1, 1, h, 0, 1)
            except Exception:
                pass
            try:
                ly1.ArrayRectangular(1, 12, 1, 0, s, 1)
            except Exception:
                pass
            m = 0
            for t, u in zip(titleList, unitList):

                pt = APoint(-40000 + 300 + m*s, y + h*(n - 1) + h/2 + 300)
                pu = APoint(-40000 + 300 + m*s, y + h*(n - 1) + h/2 - 100)
                textObj = self.cad.model.AddText(t, pt, 300)
                unitObj = self.cad.model.AddText(u, pu, 300)
                # textObj.Alignment = 10
                m += 1
        j = 0
        for d in data:
            pd = APoint(-40000 + 300 + j*s, y + h*(n - 1) + h/2 - 100 - (i + 1)*h)
            textObj = self.cad.model.AddText(d, pd, 300)
            # textObj.Alignment = 10
            j += 1
        i += 1

if __name__ == "__main__":
    app = QApplication(sys.argv)
    drawing = DrawBrbStory()
    # sys.exit(app.exec_())
    # drawing.draw_embed()
