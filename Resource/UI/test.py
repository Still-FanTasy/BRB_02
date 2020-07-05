from PyQt5 import QtSql
from PyQt5.QtSql import QSqlQuery

database = QtSql.QSqlDatabase.addDatabase('QSQLITE')
database.setDatabaseName('test.db')
database.open()
q = QSqlQuery()
sql_code = 'create table tbname (id int primary key, name varchar(30), age int)'
if q.exec_(sql_code):
    print('create a table')
q = QSqlQuery()
sql_code = 'insert into tbname values(1, "name", 15)'
if q.exec_(sql_code):
    print('succeed insert data')
q = QSqlQuery()
sql_code = 'select id,name,age from tbname'
if q.exec(sql_code):
    id_index = q.record().indexOf('id')
    name_index = q.record().indexOf('name')
    age_index = q.record().indexOf('age')
    while q.next():
        id = q.value(id_index)
        name = q.value(name_index)
        age = q.value(age_index)
        print(id, name, age)
