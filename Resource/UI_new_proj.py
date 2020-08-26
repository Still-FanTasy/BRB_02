# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'UI_new_proj.ui'
#
# Created by: PyQt5 UI code generator 5.11.3
#
# WARNING! All changes made in this file will be lost!

from PyQt5 import QtCore, QtGui, QtWidgets

class Ui_Form(object):
    def setupUi(self, Form):
        Form.setObjectName("Form")
        Form.resize(400, 130)
        self.horizontalLayout = QtWidgets.QHBoxLayout(Form)
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.gridLayout_3 = QtWidgets.QGridLayout()
        self.gridLayout_3.setObjectName("gridLayout_3")
        self.pushButton_3 = QtWidgets.QPushButton(Form)
        sizePolicy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.pushButton_3.sizePolicy().hasHeightForWidth())
        self.pushButton_3.setSizePolicy(sizePolicy)
        self.pushButton_3.setMinimumSize(QtCore.QSize(50, 23))
        self.pushButton_3.setMaximumSize(QtCore.QSize(50, 16777215))
        self.pushButton_3.setObjectName("pushButton_3")
        self.gridLayout_3.addWidget(self.pushButton_3, 3, 2, 1, 1)
        self.ok_btn = QtWidgets.QPushButton(Form)
        sizePolicy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.ok_btn.sizePolicy().hasHeightForWidth())
        self.ok_btn.setSizePolicy(sizePolicy)
        self.ok_btn.setMinimumSize(QtCore.QSize(50, 23))
        self.ok_btn.setMaximumSize(QtCore.QSize(50, 16777215))
        self.ok_btn.setObjectName("ok_btn")
        self.gridLayout_3.addWidget(self.ok_btn, 3, 1, 1, 1, QtCore.Qt.AlignRight)
        self.open_dialog_pb = QtWidgets.QPushButton(Form)
        sizePolicy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.open_dialog_pb.sizePolicy().hasHeightForWidth())
        self.open_dialog_pb.setSizePolicy(sizePolicy)
        self.open_dialog_pb.setMinimumSize(QtCore.QSize(50, 0))
        self.open_dialog_pb.setMaximumSize(QtCore.QSize(50, 16777215))
        self.open_dialog_pb.setObjectName("open_dialog_pb")
        self.gridLayout_3.addWidget(self.open_dialog_pb, 2, 2, 1, 1)
        self.proj_name_le = QtWidgets.QLineEdit(Form)
        self.proj_name_le.setObjectName("proj_name_le")
        self.gridLayout_3.addWidget(self.proj_name_le, 0, 1, 1, 1)
        self.label = QtWidgets.QLabel(Form)
        self.label.setObjectName("label")
        self.gridLayout_3.addWidget(self.label, 0, 0, 1, 1)
        self.label_2 = QtWidgets.QLabel(Form)
        self.label_2.setObjectName("label_2")
        self.gridLayout_3.addWidget(self.label_2, 2, 0, 1, 1)
        self.save_to_le = QtWidgets.QLineEdit(Form)
        self.save_to_le.setObjectName("save_to_le")
        self.gridLayout_3.addWidget(self.save_to_le, 2, 1, 1, 1)
        self.label_3 = QtWidgets.QLabel(Form)
        self.label_3.setObjectName("label_3")
        self.gridLayout_3.addWidget(self.label_3, 1, 0, 1, 1)
        self.proj_type_cb = QtWidgets.QComboBox(Form)
        self.proj_type_cb.setObjectName("proj_type_cb")
        self.proj_type_cb.addItem("")
        self.proj_type_cb.addItem("")
        self.gridLayout_3.addWidget(self.proj_type_cb, 1, 1, 1, 1)
        self.horizontalLayout.addLayout(self.gridLayout_3)

        self.retranslateUi(Form)
        self.open_dialog_pb.clicked.connect(Form.open_dialog)
        self.pushButton_3.clicked.connect(Form.close)
        QtCore.QMetaObject.connectSlotsByName(Form)

    def retranslateUi(self, Form):
        _translate = QtCore.QCoreApplication.translate
        Form.setWindowTitle(_translate("Form", "新建项目"))
        self.pushButton_3.setText(_translate("Form", "取消"))
        self.ok_btn.setText(_translate("Form", "确定"))
        self.open_dialog_pb.setText(_translate("Form", "…"))
        self.label.setText(_translate("Form", "项目名称："))
        self.label_2.setText(_translate("Form", "保 存 到："))
        self.label_3.setText(_translate("Form", "项目类型："))
        self.proj_type_cb.setItemText(0, _translate("Form", "BRB设计（仅产品）"))
        self.proj_type_cb.setItemText(1, _translate("Form", "BRB设计（带节点）"))

