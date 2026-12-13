# Hotel Booking Manager

A Python class project for pricing stays, printing receipts and tracking a day's revenue. The program includes optional group bookings and early checkout refunds.

## Try it

Run `python hotel.py` in this folder with Python 3. Enter a manager and hotel name, record one standard booking, then choose the group booking option.

For a five-person group, two people per room means two full rooms and one additional room. The program uses `math.ceil(people / 2)` and reports **3 rooms**. The same room pricing function handles both ordinary and group stays.

Use whole numbers for counts and nights. The totals are classroom examples and reset on exit.
