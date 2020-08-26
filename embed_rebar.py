import sys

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

    def apply(self):
        plate_material = self.plate_material_cb.currentText()
        rebar_material = self.rebar_material_cb.currentText()
        rebar_dim = self.rebar_dim_cb.currentText()
        bm_material = self.bm_material_cb.currentText()
        col_material = self.col_material_cb.currentText()
        m = self.m_le.text()
        t = self.t_le.text()
        alpha = self.alpha_le.text()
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

        info_embed_list = [plate_material, rebar_material, rebar_dim, bm_material, col_material, m, t, alpha, ar, b,
                           b1, c, c1, b_, bm_l_st, bm_r_st, bm_c_st, col_l_st, col_r_st]

        self.embed_rebar_signal.emit(info_embed_list)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = EmbedRebar()
    win.show()
    win.embed_rebar_signal.connect(lambda li: print(li))
    sys.exit(app.exec_())

