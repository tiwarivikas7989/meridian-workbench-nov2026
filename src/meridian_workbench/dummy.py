
# """
# Inheritance
#     - Parent, child. 
#     - child class will inherit all the details of parent class

#     - IS-A relationship

# Composition
#     - when one class contains the object of anotehr calss (HAS-A)
# """


# class Vehicle:
#     def start(self):
#         print("Vehicle started")


# class Car(Vehicle):
#     def drive(self):
#         print("Car is driving")


# car = Car()

# car.start()
# car.drive()

# ## --- Composition





# class Engine:
#     def start(self):
#         print("Engine started")


# class Car:
#     engine: Engine

#     def __init__(self):
#         self.engine = Engine()

#     def drive(self):
#         self.engine.start()
#         print("Car is driving")


# car = Car()
# car.drive()