import math
import sys

import pymysql
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QWidget, QApplication

from Resource.UI_embed_rebar import Ui_Form


class EmbedRebar(QWidget,Ui_Form):

    embed_rebar_signal = pyqtSignal(list)
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        pix = QPixmap('G:\PYTHON\BRB_02\Resource\Images\Embed rebar.png')
        self.sketch_lb.setPixmap(pix)
        self.sketch_lb.setScaledContents(True)
        self.cal_la()
        self.factor()

    def apply(self):
        plate_material = self.plate_material_cb.currentText()
        rebar_material = self.rebar_material_cb.currentText()
        rebar_dim = self.rebar_dim_cb.currentText()
        bm_material = self.bm_material_cb.currentText()
        col_material = self.col_material_cb.currentText()
        m = self.m_le.text()
        t = self.t_le.text()
        alpha = self.alpha_le.text()
        ab = self.ab.text()
        ar = self.ar_le.text()
        b = self.b_le.text()
        b1 = self.b1_le.text()
        c = self.c_le.text()
        c1 = self.c1_le.text()
        b_ = self.B_le.text()
        bm_l_st = self.bm_left_chkb.checkState()
        bm_r_st = self.bm_right_chkb.checkState()
        bm_c_st = self.bm_cen_chkb.checkState()
        col_l_st = self.col_left_chkb.checkState()
        col_r_st = self.col_right_chkb.checkState()
        la = self.la_le.text()

        info_embed_list = [plate_material, rebar_material, rebar_dim, bm_material, col_material, m, t, alpha, ab,ar, b,
                           b1, c, c1, b_, la, bm_l_st, bm_r_st, bm_c_st, col_l_st, col_r_st]

        self.embed_rebar_signal.emit(info_embed_list)

    def cal_la(self):
        # 钢筋屈服强度
        if self.rebar_material_cb.currentText() == "HPB300":
            fy = 270
        else:
            fy = 300

        conn = pymysql.connect(
            host='localhost',
            user='root',
            port=3306,
            password='0026',
            database='damping_project'
        )
        cur = conn.cursor()
        cur.execute("select 抗拉设计强度 from concrete_design where 砼强度等级=(%s)", self.bm_material_cb.currentText())
        ft_b = cur.fetchone()[0]
        cur.execute("select 抗拉设计强度 from concrete_design where 砼强度等级=(%s)", self.col_material_cb.currentText())
        ft_c = cur.fetchone()[0]
        cur.close()
        conn.close()
        ft = min(ft_b, ft_c)
        α = float(self.alpha_le.text())
        d = int(self.rebar_dim_cb.currentText())
        la = math.ceil(1.1*max(α*fy*d/ft, 15*d)/10)*10     # 钢筋锚固深度，1.1为考虑抗震的放大系数
        self.la_le.setText(str(la))

    def factor(self):
        t = int(self.t_le.text())
        d = int(self.rebar_dim_cb.currentText())
        αb = round(0.6 + 0.25*t/d, 2)
        self.ab.setText(str(αb))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = EmbedRebar()
    win.show()
    win.embed_rebar_signal.connect(lambda li: print(li))
    sys.exit(app.exec_())

