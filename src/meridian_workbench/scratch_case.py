# import csv

# class Case:
#     def __init__(self, case_id, order_id, order_status, promised_date):
#         self.case_id = case_id
#         self.order_id = order_id
#         self.order_status = order_status
#         self.promised_date = promised_date

#     def __repr__(self):
#         return f"Case({self.case_id!r}, {self.order_status!r}, {self.promised_date!r})" # !r 


# # c1 = Case("C-1002", "O-5002", "SHIPPED", "2025-03-07")
# # c2 = Case("C-1002", "O-5002", "SHIPPED", "2025-03-07")
# # print(c1==c2)




# # print(c1)
# # print(c1.order_status)

# #str1 = repr(c1)
# #print(type(str1))



# cases = [] ## list of Case Objects....

# with open("data/cases.csv", newline="", encoding="utf-8") as f:
#     for row in csv.DictReader(f):
#         caseObj = Case(row["case_id"], row["order_id"], row["order_status"], row["promised_date"])
#         cases.append(caseObj)
# print(len(cases))
# print(cases[1].case_id)

