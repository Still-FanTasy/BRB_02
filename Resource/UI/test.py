# users = ['root', 'test']
# passwords = ['123', '456']
# i, j = 1, 1
# while True:
#     user_input = input("请输入用户名：")
#     if user_input in users:
#         password_input = input("请输入密码：")
#         for i, u in enumerate(users):
#             if user_input == u:
#                 password = passwords[i]
#                 if password_input == password:
#                     print("登录成功！")
#                     j = 5
#                 else:
#                     if j < 3:
#                         print("密码错误，请重新登录（机会只有三次）")
#                     j += 1
#                     break
#         if j == 4:
#             print("密码错误，三次机会已用完")
#             break
#         if j == 5:
#             break
#     else:
#         i += 1
#         if i <= 3:
#             print("该用户不存在，（机会只有三次）")
#         else:
#             print("该用户不存在，三次机会已用完")
#             break

# data_orignal = "figure 1 shows the relationship between the classes in PDFMiner"
# data = data_orignal.capitalize()
# print(data)
# data_ = data.split()
# dataset = set(data_)
# dic = {}
# for w in dataset:
#     c = data_.count(w)
#     dic[w] = c
# print(dic)

# import random
# score = random.randint(0, 100)
# if score >= 90:
#     rank = 'A'
# elif score >= 60:
#     rank = 'B'
# else:
#     rank = 'C'
# print("分数为%s,等级为%s" % (score, rank))

#
# def test(*tuple):
#     avg = sum(tuple)/len(tuple)
#     return avg, max(tuple)


# a = test(2, 4, 5, 1)
# print(a)

# names = [['Tom', 'Billy', 'Jefferson', 'Andrew', 'Wesley', 'Steven', 'Joe'],
# ['Alice', 'Jill', 'Ana', 'Wendy', 'Jennifer', 'Sherry', 'Eva']]
#
# nameOfDouble_e = [inner for outer in names for inner in outer if inner.count('e') == 2]
# print(nameOfDouble_e)