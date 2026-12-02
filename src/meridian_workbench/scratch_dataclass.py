# from dataclasses import dataclass,field
# from enum import StrEnum

# """

# __init__
# __repr__
# __eq__

# """
# @dataclass(frozen=True)
# class Case:
#     case_id: str
#     order_id: str
#     order_status: str
#     promised_date: str | None = None


# a = Case("C-1002", "O-5002", "SHIPPED", "2025-03-07")
# b = Case("C-1002", "O-5002", "SHIPPED", "2025-03-07")



# # cases []
# @dataclass
# class Batch:
#     cases: list = field(default_factory=list)
#     dict1: dict = field(default_factory=dict)


# x,y = Batch(), Batch()

# x.cases.append("C-1002")
# print(x.cases)
# print(y.cases)


# ## ENUM
# """
# Order-statuses

# CANCELLED
# DELIVERED
# SHIPPED
# PROCESSED

# """

# # Inheritance in Python
# class OrderStatus(StrEnum):
#     PROCESSING = "PROCESSING"
#     SHIPPED = "SHIPPED"
#     DELIVERED = "DELIVERED"
#     CANCELLED = "CANCELLED"


# print(list(OrderStatus))
# print(OrderStatus.CANCELLED)
# OrderStatus("SHIPED")
