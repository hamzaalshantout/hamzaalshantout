#-----------------------------------------------------------------------------
# Name:        Hotel manager (main.py)
# Purpose:     Record and manage hotel bookings with costs and revenue
#
# Author:      Hamza Alshantout
# Created:     17-Oct-2025
# Updated:     24-Oct-2025
#-----------------------------------------------------------------------------
import math

def calculate_room_cost(room_type, nights, quantity):
#This function calculates the total cost for a hotel booking based on the type of room, the number of nights the guest is staying, and the number of rooms booked. It will return the total price the guest has to pay for their stay.
  if room_type == "Standard":
    price = 150
  elif room_type == "Deluxe":
    price = 180
  elif room_type == "Suite":
    price = 250
  total = price * nights * quantity
  return total
  
#Welcoming the user
print ("Welcome to the Hotel Manager!")
name = input("Please enter your name: ")
hotel = input("Enter your hotel name: ")
print (f"Welcome {name}, you're now managing {hotel}")

#Variables
vaild_room = {"Standard", "Deluxe", "Suite"}
tax_rate = 0.13
daily_revenue = 0
bookings = 0

#Ask for how many bookings
num_booking = int(input("How many bookings will you record today? "))
while num_booking <=0:
  print ("Please enter a valid number")
  num_booking = int(input("How many bookings will you record today? "))
  
#Loop for each booking
for i in range(num_booking):
  print (f"Booking #{i + 1}")
  guest_name = input("Guest name: ")
  
#get a valid room type
  room_type = input("Enter room type Standard/Deluxe/Suite: ").title()
  while room_type not in vaild_room:
    print ("Invalid room type")
    room_type = input("Enter room type Standard/Deluxe/Suite: ").title()
# get valid nights
  nights = int(input("How many nights? "))
  while nights <= 0:
    print ("Invalid number of nights, please enter again")
    nights = int(input("How many nights? "))
#get valid quantity
  quantity = int(input("How many rooms? "))
  while quantity <= 0:
    print ("Invalid number of quantity, please enter again")
    quantity = int(input("How many rooms? "))
#extras
  extras = 0
  breakfast = input("Add breakfast for $25 per room? yes/no: ").lower()
  if breakfast == "yes": 
    extras += 25 * quantity
    
  laundry = input("Add laundry service for $40 per room? yes/no: ").lower()
  if laundry == "yes":
    extras += 40 * nights
#calculate totals
  room_total = calculate_room_cost(room_type, nights, quantity)  
  total_cost = room_total + extras
#discounts
  if nights >= 7:
    print ("10% long stay discount applied!")
    total_cost *= 0.9
  if quantity >= 3:
    print ("Group discount 5% applied!")
    total_cost *= 0.95
  if nights >= 7 and quantity >= 3:
    print ("Special combo discount 15% applied!")
    total_cost *= 0.85
#add tax
  total_with_tax = total_cost * (1 + tax_rate)
  total_with_tax = math.ceil(total_with_tax)
#display receipt
  print ("Booking Receipt")
  print (f"Guest Name: {guest_name}")
  print (f"Room Type: {room_type}")
  print(f"Number of Nights: {nights}")
  print (f"Number of Rooms: {quantity}")
  print (f"Extras Services: ${extras}")
  print (f"Total with tax: ${round(total_with_tax, 2)}")
#update totals
  daily_revenue += total_with_tax
  bookings += 1
#optional group booking
group_booking = input("Do you want to calculate a group booking total? (yes/no): ").lower()
if group_booking == "yes":
  group_name = input("Enter group name: ")
#get number of people
  people = int(input("How many people are in the group? "))
  while people <=0:
    print ("Invalid number of people, please enter again")
    people = int(input("How many people are in the group? "))

#ask for room type
  group_room_type = input("Enter room type (Standard/Deluxe/Suite): ").title()
  while group_room_type not in vaild_room:
    print ("Invalid room type, please enter again")
    group_room_type = input("Enter room type (Standard/Deluxe/Suite): ").title()
#ask how many nights
  group_nights = int(input("How many nights will the group stay? "))
  while group_nights <0:
    print ("Invalid number of nights, please enter again")
    group_nights = int(input("How many nights will the group stay? "))
#assume 2 people per room
  group_quantity = math.ceil(people/2) 
  print (f"{group_quantity} rooms will be booked for this group.")
#group extras
  group_extras = 0
  breakfast = input("Add breakfast for $25 per room? (yes/no): ")
  if breakfast == "yes":
    group_extras += 25 * group_nights
  laundry = input("Add laundry service for $40 per room? (yes/no): ")
  if laundry == "yes":
    group_extras += 40 * group_nights
  
#calculate total cost for group
  group_total = calculate_room_cost(group_room_type, group_nights, group_quantity) + group_extras
  group_total_with_tax = math.ceil(group_total * (1 + tax_rate))
  print (f"Total cost for {group_name}'s group bookings: ${group_total_with_tax}")

#print summary for group
  print (f"{group_name} Group Booking Summary")
  print (f"Group Size: {people} people")
  print (f"Room Type: {group_room_type}")
  print (f"Rooms booked: {group_quantity}")
  print (f"Extras: ${group_extras}")
  print (f"Total with tax: ${group_total_with_tax}")
#update daily totals
  daily_revenue += group_total_with_tax
  bookings += 1

  

#end of day summary
print ("End of day Summary")
print (f"Total bookings: {bookings}")
print (f"Total revenue: ${daily_revenue}")
#refund check
refund_check = input("Did any guest check out early? (yes/no): ").lower()
if refund_check == "yes":
  refund_room_type = input ("Enter the room type they had (Standard/Deluxe/Suite):").title()
  while refund_room_type not in vaild_room:
    print ("Invalid type, please enter again")
    refund_room_type = input ("Enter the room type they had (Standard/Deluxe/Suite):").title()
    
  original_nights = int(input("Original nights booked: "))
  used_nights = int(input("Nights actually stayed: "))
  quantity = int(input("How many rooms were refunded? "))
#calculate refund
  refund_amount = calculate_room_cost(refund_room_type, original_nights - used_nights, quantity)
  refund_amount = round(refund_amount, 2)
  print (f"Refund to guest: ${refund_amount}")
#subtract refund from revenue 
  daily_revenue -=refund_amount
#Final summary
print (f"Final revenue after refunds: {daily_revenue}")
print ("Thanks for using the hotel manager system!")

  
  
