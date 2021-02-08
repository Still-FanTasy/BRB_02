# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'UI_caculation_sheet.ui'
#
# Created by: PyQt5 UI code generator 5.11.3
#
# WARNING! All changes made in this file will be lost!

from PyQt5 import QtCore, QtGui, QtWidgets

class Ui_Form(object):
    def setupUi(self, Form):
        Form.setObjectName("Form")
        Form.resize(280, 230)
        self.verticalLayout_2 = QtWidgets.QVBoxLayout(Form)
        self.verticalLayout_2.setObjectName("verticalLayout_2")
        self.groupBox = QtWidgets.QGroupBox(Form)
        self.groupBox.setObjectName("groupBox")
        self.verticalLayout = QtWidgets.QVBoxLayout(self.groupBox)
        self.verticalLayout.setObjectName("verticalLayout")
        self.cb1 = QtWidgets.QCheckBox(self.groupBox)
        self.cb1.setObjectName("cb1")
        self.verticalLayout.addWidget(self.cb1)
        self.cb2 = QtWidgets.QCheckBox(self.groupBox)
        self.cb2.setObjectName("cb2")
        self.verticalLayout.addWidget(self.cb2)
        self.cb3 = QtWidgets.QCheckBox(self.groupBox)
        self.cb3.setObjectName("cb3")
        self.verticalLayout.addWidget(self.cb3)
        self.cb4 = QtWidgets.QCheckBox(self.groupBox)
        self.cb4.setObjectName("cb4")
        self.verticalLayout.addWidget(self.cb4)
        self.cb5 = QtWidgets.QCheckBox(self.groupBox)
        self.cb5.setObjectName("cb5")
        self.verticalLayout.addWidget(self.cb5)
        self.cb6 = QtWidgets.QCheckBox(self.groupBox)
        self.cb6.setObjectName("cb6")
        self.verticalLayout.addWidget(self.cb6)
        self.cb7 = QtWidgets.QCheckBox(self.groupBox)
        self.cb7.setObjectName("cb7")
        self.verticalLayout.addWidget(self.cb7)
        self.verticalLayout_2.addWidget(self.groupBox)
        self.horizontalLayout = QtWidgets.QHBoxLayout()
        self.horizontalLayout.setObjectName("horizontalLayout")
        spacerItem = QtWidgets.QSpacerItem(40, 20, QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Minimum)
        self.horizontalLayout.addItem(spacerItem)
        self.pushButton = QtWidgets.QPushButton(Form)
        self.pushButton.setObjectName("pushButton")
        self.horizontalLayout.addWidget(self.pushButton)
        self.pushButton_2 = QtWidgets.QPushButton(Form)
        self.pushButton_2.setObjectName("pushButton_2")
        self.horizontalLayout.addWidget(self.pushButton_2)
        self.verticalLayout_2.addLayout(self.horizontalLayout)

        self.retranslateUi(Form)
        self.pushButton.clicked.connect(Form.close)
        self.pushButton.clicked.connect(Form.ok_onClick)
        QtCore.QMetaObject.connectSlotsByName(Form)

    def retranslateUi(self, Form):
        _translate = QtCore.QCoreApplication.translate
        Form.setWindowTitle(_translate("Form", "计算书"))
        self.groupBox.setTitle(_translate("Form", "请选择要输出的计算书类别"))
        self.cb1.setText(_translate("Form", "BRB设计承载力验算"))
        self.cb2.setText(_translate("Form", "BRB弹性头强度验算"))
        self.cb3.setText(_translate("Form", "BRB防屈曲验算"))
        self.cb4.setText(_translate("Form", "模型等效刚度匹配验算"))
        self.cb5.setText(_translate("Form", "节点板焊缝强度验算"))
        self.cb6.setText(_translate("Form", "节点板稳定性验算"))
        self.cb7.setText(_translate("Form", "预埋件强度验算"))
        self.pushButton.setText(_translate("Form", "确定"))
        self.pushButton_2.setText(_translate("Form", "取消"))

