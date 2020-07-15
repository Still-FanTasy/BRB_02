from PyQt5.QtSql import QSqlDatabase, QSqlQuery

db = QSqlDatabase.addDatabase("QSQLITE")
db.setDatabaseName("data.db")

q = QSqlQuery()
sql_code = 'select BRB编号 from input'
if q.exec(sql_code):
    id_index = q.record().indexOf('BRB编号')
    while q.next():
        id = q.value(id_index)
        print(id)
