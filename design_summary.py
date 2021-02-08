import sqlite3
import sys

from PyQt5.QtWidgets import QWidget, QApplication, QTableWidgetItem

from Resource.UI_design_summary import Ui_Form


class DesignSummary(QWidget, Ui_Form):

    def __init__(self):
        super(DesignSummary, self).__init__()
        self.setupUi(self)
        self.readToForm()
        self.save()

    # def get_dir(self, name, type, path):
    #     """获取项目目录"""
    #     self.pro_type = type
    #     self.path = path
    #     self.dir = path + "/data.db"


    def save(self):
        e = self.e_le.text()
        ρs = self.density_le.text()
        ls = self.ls_le.text()
        ln = self.ln_le.text()
        th = self.th_le.text()
        α = self.alpha_le.text()
        tp = self.tp_le.text()
        uw = self.unit_wei_le.text()
        st_mat = self.st_material_cb.currentText()
        mod_len = self.mod_len_le.text()
        mod_outlook = self.mod_outlook_le.text()
        iterations_brb = self.iterations_brb_le.text()
        interval_brb = self.interval_brb_le.text()
        tsf = self.tsf_le.text()
        wsf = self.wsf_le.text()
        size_c = self.size_c_le.text()
        gap_c = self.gap_c_le.text()
        d_min = self.d_min_le.text()
        lc_min = self.lc_min_le.text()
        gusset_mat = self.gusset_marterial_cb.currentText()
        frame_action = self.frame_action_cb.currentText()
        iterations_gusset = self.iterations_gusset_le.text()
        interval_gusset = self.interval_gusset_le.text()

        price_235 = self.steel_table.item(0,2).text()
        price_345 = self.steel_table.item(1,2).text()
        price_100 = self.steel_table.item(2,2).text()
        price_160 = self.steel_table.item(3,2).text()
        price_225 = self.steel_table.item(4,2).text()
        price_400 = self.steel_table.item(5,2).text()

        price_filler = self.other_table.item(0,2).text()
        price_paint = self.other_table.item(1,2).text()
        price_stud = self.other_table.item(2,2).text()
        price_iso = self.other_table.item(3,2).text()

        sql_create = "create table if not exists design_summary (Es integer primary key, 钢材密度 int, ls int, ln int," \
                     "th int, 过渡段角度 int, tp float, 容重 int, 套筒材料 varchar, 长度模数 int, 外观模数 int, " \
                     "支撑迭代计算次数 int, 支撑迭代计算间隔 int, tsf int, Wsf int, size_c int,gap_c int, d_min int, Lc_min int, " \
                     "节点板材料 varchar, 开合效应 varchar, 节点迭代计算次数 int, 节点迭代计算间隔 int, Q235 int, Q345 " \
                     "int, LY100 int, LY160 int, LY225 int, HRB400 int, 填充料 int, 涂料 int, 栓钉 int, 隔离材料 int)"
        sql_insert = "insert into design_summary " \
                     "values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        sql_update = "update design_summary set Es=(?),钢材密度=(?),ls=(?), ln=(?)," \
                     "th=(?), 过渡段角度=(?), tp=(?), 容重=(?), 套筒材料=(?), 长度模数=(?), 外观模数=(?), " \
                     "支撑迭代计算次数=(?), 支撑迭代计算间隔=(?), tsf=(?), Wsf=(?), size_c=(?), gap_c=(?),d_min=(?), Lc_min=(?), " \
                     "节点板材料=(?), 开合效应=(?), 节点迭代计算次数=(?), 节点迭代计算间隔=(?), Q235=(?), Q345=(?)," \
                     "LY100=(?), LY160=(?), LY225=(?), HRB400=(?), 填充料=(?), 涂料=(?), 栓钉=(?), 隔离材料=(?)"

        # conn = sqlite3.connect(self.dir)
        conn = sqlite3.connect("./Resource/UI/design_summary.db")
        cur = conn.cursor()
        try:
            cur.execute(sql_create)
        except Exception as e:
            print(e)
        cur.execute("select * from design_summary")
        try:
            if cur.fetchall():
                cur.execute(sql_update, (e,ρs,ls,ln,th,α,tp,uw,st_mat,mod_len,mod_outlook,iterations_brb,interval_brb,tsf,
                                         wsf,size_c,gap_c,d_min,lc_min,gusset_mat,frame_action,iterations_gusset,interval_gusset,
                                         price_235,price_345,price_100,price_160,price_225,price_400,price_filler,
                                         price_paint,price_stud,price_iso))
            else:
                cur.execute(sql_insert,(e,ρs,ls,ln,th,α,tp,uw,st_mat,mod_len,mod_outlook,iterations_brb,interval_brb,tsf,
                                        wsf,size_c,gap_c,d_min,lc_min,gusset_mat,frame_action,iterations_gusset,interval_gusset,
                                        price_235,price_345,price_100,price_160,price_225,price_400,price_filler,
                                        price_paint,price_stud,price_iso))
            conn.commit()
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()

    def readToForm(self):
        sql_query_table = "select name from sqlite_master where type = 'table' and name = 'design_summary'"
        sql_query_record = "select * from design_summary"
        # conn = sqlite3.connect(self.dir)
        conn = sqlite3.connect("./Resource/UI/design_summary.db")
        cur = conn.cursor()
        cur.execute(sql_query_table)
        rej = cur.fetchone()

        if not rej:
            return
        else:
            cur.execute(sql_query_record)
            rej = cur.fetchone()
            e = rej[0]
            ρs = rej[1]
            ls = rej[2]
            ln = rej[3]
            th = rej[4]
            α = rej[5]
            tp = rej[6]
            uw = rej[7]
            st_mat = rej[8]
            mod_len = rej[9]
            mod_outlook = rej[10]
            iterations_brb = rej[11]
            interval_brb = rej[12]
            tsf = rej[13]
            wsf = rej[14]
            size_c = rej[15]
            gap_c = rej[16]
            d_min = rej[17]
            lc_min = rej[18]
            gusset_mat = rej[19]
            frame_action = rej[20]
            iterations_gusset = rej[21]
            interval_gusset = rej[22]
            price_235 = rej[23]
            price_345 = rej[24]
            price_100 = rej[25]
            price_160 = rej[26]
            price_225 = rej[27]
            price_400 = rej[28]

            price_filler = rej[29]
            price_paint = rej[30]
            price_stud = rej[31]
            price_iso = rej[32]

            self.e_le.setText(str(e))
            self.density_le.setText(str(ρs))
            self.ls_le.setText(str(ls))
            self.ln_le.setText(str(ln))
            self.th_le.setText(str(th))
            self.alpha_le.setText(str(α))
            self.tp_le.setText(str(tp))
            self.unit_wei_le.setText(str(uw))
            self.st_material_cb.setCurrentText(st_mat)
            self.mod_len_le.setText(str(mod_len))
            self.mod_outlook_le.setText(str(mod_outlook))
            self.iterations_brb_le.setText(str(iterations_brb))
            self.interval_brb_le.setText(str(interval_brb))
            self.tsf_le.setText(str(tsf))
            self.wsf_le.setText(str(wsf))
            self.size_c_le.setText(str(size_c))
            self.gap_c_le.setText(str(gap_c))
            self.d_min_le.setText(str(d_min))
            self.lc_min_le.setText(str(lc_min))
            self.gusset_marterial_cb.setCurrentText(gusset_mat)
            self.frame_action_cb.setCurrentText(frame_action)
            self.iterations_gusset_le.setText(str(iterations_gusset))
            self.interval_gusset_le.setText(str(interval_gusset))

            self.steel_table.setItem(0, 2, QTableWidgetItem(str(price_235)))
            self.steel_table.setItem(1, 2, QTableWidgetItem(str(price_345)))
            self.steel_table.setItem(2, 2, QTableWidgetItem(str(price_100)))
            self.steel_table.setItem(3, 2, QTableWidgetItem(str(price_160)))
            self.steel_table.setItem(4, 2, QTableWidgetItem(str(price_225)))
            self.steel_table.setItem(5, 2, QTableWidgetItem(str(price_400)))
            self.other_table.setItem(0, 2, QTableWidgetItem(str(price_filler)))
            self.other_table.setItem(1, 2, QTableWidgetItem(str(price_paint)))
            self.other_table.setItem(2, 2, QTableWidgetItem(str(price_stud)))
            self.other_table.setItem(3, 2, QTableWidgetItem(str(price_iso)))
        cur.close()
        conn.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = DesignSummary()
    ui.show()
    sys.exit(app.exec_())

