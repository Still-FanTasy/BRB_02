import sys

from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QWidget, QApplication, QMessageBox
from PyQt5.QtCore import pyqtSignal

from Resource.UI_embed_steel import Ui_Form


class EmbedSteel(QWidget, Ui_Form):

    embed_steel_signal = pyqtSignal(list)

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        pix = QPixmap('G:\PYTHON\BRB_02\Resource\Images\Embed steel.png')
        self.sketch_lb.setPixmap(pix)
        self.sketch_lb.setScaledContents(True)

    def apply(self):
        steel_mat = self.material_cb.currentText()
        web_type = self.web_type_cb.currentText()
        stud_dim = self.stud_le.text()
        bm_material = self.bm_material_cb.currentText()
        col_material = self.col_material_cb.currentText()
        b1 = self.b1_le.text()
        b2 = self.b2_le.text()
        b3 = self.b3_le.text()
        t1 = self.t1_le.text()
        t2 = self.t2_le.text()
        t3 = self.t3_le.text()
        c = self.c_le.text()
        d = self.d_le.text()
        h1_l = self.h1_l_le.text()
        h1_r = self.h1_r_le.text()
        h2_l = self.h2_l_le.text()
        h2_r = self.h2_r_le.text()
        h_c = self.h_c_le.text()
        state_bm_l = self.bm_left_chkb.checkState()
        state_bm_r = self.bm_right_chkb.checkState()
        state_bm_c = self.bm_cen_chkb.checkState()
        state_col_l = self.col_left_chkb.checkState()
        state_col_r = self.col_right_chkb.checkState()

        info_embed_steel = [steel_mat, web_type, stud_dim, bm_material, col_material, b1, b2, b3, t1, t2, t3, c, d,
                            h1_l, h1_r, h2_l, h2_r, h_c, state_bm_l, state_bm_r, state_bm_c, state_col_l, state_col_r]
        if "" in info_embed_steel:
            QMessageBox.information(self, "数据错误", "有参数未输入，\n请核对后重试！",
                                    QMessageBox.Ok)
        else:
            self.embed_steel_signal.emit(info_embed_steel)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = EmbedSteel()
    win.show()
    win.embed_steel_signal.connect(lambda li: print(li))
    sys.exit(app.exec_())

