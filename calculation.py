import sqlite3
import sys

import pymysql
from PyQt5.QtWidgets import QApplication

from new_proj import NewProject


class Calculation:
    """数值计算"""

    def project_directory(self, proj_name, proj_path):
        self.proj_name = proj_name
        self.proj_dir = proj_path + "/data.db"

    def calculation_brb_all(self):
        """计算全部，均返回最优结果"""
        # 从数据库获取BRB设计数据
        conn = sqlite3.connect(self.proj_dir)
        cur = conn.cursor()
        sql = "select * from input"
        try:
            cur.execute(sql)
            brb_list = cur.fetchall()
            for brb_in in brb_list:
                print(brb_in)
                brb_num = brb_in[1]
                brb_type = brb_in[2]
                nby = brb_in[3]
                l_brb = brb_in[4]
                outlook = brb_in[5]
                connect_form = brb_in[6]
                joint_form = brb_in[7]
                joint_material = brb_in[8]
                core_form = brb_in[9]
                core_material = brb_in[10]
                w_lim = brb_in[11]
                d_lim = brb_in[12]
                tst_list = brb_in[13]
                tc_list = brb_in[14]
                for tc in tc_list:
                    # 从数据库获取对应板厚的强度和系数参数
                    conn = pymysql.connect(
                        host='localhost',
                        user='root',
                        port=3306,
                        password='0026',
                        database='damping_project'
                    )
                    # 建立游标
                    cur = conn.cursor()
                    sql = "select 屈服强度,超强系数,强化系数 from material_yield_strength where 牌号 = (%s)"
                    try:
                        cur.execute(sql, core_material)
                    except Exception as e:
                        print(e)
                    finally:
                        cur.close()
                        conn.close()

                    result = cur.fetchone()
                    fy = result[0]
                    η = result[1]
                    ω = result[2]
                    print(fy, η, ω)

                    for tst in tst_list:
                        # 设置接头与套筒内壁距离，以保证接头尺寸为10的模数
                        if tst in [6, 16]:
                            c = 8
                        elif tst in [8, 18]:
                            c = 9
                        elif tst in [10, 20, 25]:
                            c = 10
                        elif tst in [12, 22]:
                            c = 11
                        elif tst == 14:
                            c = 12

                        # 芯板缩进尺寸，整板不限制，拼板取1.5倍板厚且不小于40
                        if core_material == joint_material:
                            x_min = 0
                        else:
                            x_min = max(1.5 * tc, 40)

                        # 十字接头，一字芯板
                        if joint_form == "十字" and core_form == "一字":
                            pass
        except Exception as e:
            print(e)
        finally:
            cur.close()
            conn.close()




# if __name__ == "__main__":
#     app = QApplication(sys.argv)
#     cal = Calculation()
#     np = NewProject()
#     np.show()
#     np.signal.connect(cal.project_directory)
#     cal.calculation_brb_all()
#     sys.exit(app.exec_())



