from datetime import datetime
import re
import uuid
from hallManagement import HallManager, create_default_hall_manager
from maintenance import check_maintenance_conflict


VALID_PAYMENT_METHODS = ("UPI", "Card", "Cash", "Net Banking")
UPI_REGEX = re.compile(r"^[a-zA-Z0-9._-]{2,256}@[a-zA-Z]{2,64}$")


def validate_upi_id(upi_id: str) -> str:
    cleaned = upi_id.strip()
    if not cleaned:
        raise ValueError("UPI ID cannot be empty.")
    if not UPI_REGEX.match(cleaned):
        raise ValueError("Invalid UPI ID format. Use something like 'name@upi' or 'user@bank'.")
    return cleaned


def validate_card_number(card_number: str) -> str:
    digits = re.sub(r"[\s-]", "", card_number.strip())
    if not digits.isdigit() or not (13 <= len(digits) <= 19):
        raise ValueError("Invalid card number. Enter 13 to 19 digits.")
    return digits


def validate_card_expiry(expiry: str) -> str:
    cleaned = expiry.strip()
    match = re.fullmatch(r"(0[1-9]|1[0-2])/(\d{2})", cleaned)
    if not match:
        raise ValueError("Invalid expiry format. Use MM/YY (e.g., 08/28).")

    month = int(match.group(1))
    year = 2000 + int(match.group(2))
    now = datetime.now()

    if year < now.year or (year == now.year and month < now.month):
        raise ValueError("Card has expired. Enter a valid future MM/YY date.")
    return cleaned


def validate_card_cvv(cvv: str) -> str:
    cleaned = cvv.strip()
    if not cleaned.isdigit() or len(cleaned) not in (3, 4):
        raise ValueError("Invalid CVV. Enter 3 or 4 digits.")
    return cleaned


class Payment:
    """Represents payment details and validation for a hall booking."""

    def __init__(
        self,
        amount: float,
        method: str,
        status: str = "Paid",
        upi_id: str | None = None,
        card_last4: str | None = None,
        card_expiry: str | None = None,
    ):
        if not isinstance(amount, (int, float)) or isinstance(amount, bool) or amount < 0:
            raise ValueError("Amount must be a non-negative number.")

        clean_method = method.strip().title()
        if clean_method == "Upi":
            clean_method = "UPI"
        if clean_method not in VALID_PAYMENT_METHODS:
            raise ValueError(f"Invalid payment method: {method}")

        self.amount = float(amount)
        self.method = clean_method
        self.status = status
        self.transaction_id = f"TXN-{uuid.uuid4().hex[:8].upper()}"
        self.upi_id = validate_upi_id(upi_id) if upi_id is not None else None
        self.card_last4 = card_last4
        self.card_expiry = card_expiry

    def refund(self) -> None:
        if self.status == "Paid":
            self.status = "Refunded"

    def __str__(self) -> str:
        base = f"₹{self.amount:.2f} | {self.method} | {self.status} ({self.transaction_id})"
        if self.method == "UPI" and self.upi_id:
            return f"{base} | UPI: {self.upi_id}"
        if self.method == "Card" and self.card_last4:
            return f"{base} | Card: ****{self.card_last4}"
        return base


class Booking:
    def __init__(
        self,
        booking_id: int,
        organizer: str,
        event_name: str,
        attendees: int,
        hall_id: int,
        hall_name: str,
        equipment: list[str],
        booking_date,
        start_time,
        end_time,
        payment: Payment | None = None,
    ):
        if start_time >= end_time:
            raise ValueError("End time must be after start time.")
        if attendees <= 0:
            raise ValueError("Attendees must be greater than zero.")

        self.booking_id = booking_id
        self.organizer = organizer
        self.event_name = event_name
        self.attendees = attendees
        self.hall_id = hall_id
        self.hall_name = hall_name
        self.equipment = list(equipment)
        self.date_obj = booking_date
        self.start_obj = start_time
        self.end_obj = end_time
        self.payment = payment

    @property
    def formatted_date(self) -> str:
        return self.date_obj.strftime("%d-%m-%Y")

    @property
    def formatted_start(self) -> str:
        return self.start_obj.strftime("%H:%M")

    @property
    def formatted_end(self) -> str:
        return self.end_obj.strftime("%H:%M")

    def conflicts_with(self, hall_id: int, booking_date, start_time, end_time) -> bool:
        if self.hall_id != hall_id or self.date_obj != booking_date:
            return False
        return start_time < self.end_obj and self.start_obj < end_time

    def display(self) -> None:
        payment_info = str(self.payment) if self.payment else "Pay Later / Not Recorded"
        print("\n-----------------------------------")
        print("Booking ID:", self.booking_id)
        print("Organizer:", self.organizer)
        print("Event:", self.event_name)
        print("Attendees:", self.attendees)
        print("Hall:", self.hall_name)
        print("Date:", self.formatted_date)
        print("Time:", self.formatted_start, "to", self.formatted_end)
        print("Equipment:", ", ".join(self.equipment) if self.equipment else "None")
        print("Payment:", payment_info)
        print("-----------------------------------")


class BookingManager:
    def __init__(
        self,
        hall_manager: HallManager | None = None,
        maintenance_checker=check_maintenance_conflict,
        hourly_rate: float = 500.0,
    ):
        self.bookings: list[Booking] = []
        self.hall_manager = hall_manager or create_default_hall_manager()
        self.maintenance_checker = maintenance_checker
        self.hourly_rate = float(hourly_rate)

    def _next_booking_id(self) -> int:
        return max((b.booking_id for b in self.bookings), default=0) + 1

    def _calculate_fee(self, booking_date, start_time, end_time) -> float:
        start_dt = datetime.combine(booking_date, start_time)
        end_dt = datetime.combine(booking_date, end_time)
        hours = max((end_dt - start_dt).total_seconds() / 3600.0, 0.5)
        return round(hours * self.hourly_rate, 2)

    def _prompt_upi_payment(self, amount: float) -> Payment | None:
        while True:
            upi_input = input("Enter UPI ID (or 'cancel' to abort): ").strip()
            if upi_input.lower() == "cancel":
                print("UPI payment cancelled. Booking aborted.")
                return None
            try:
                valid_upi = validate_upi_id(upi_input)
                print(f"UPI ID '{valid_upi}' verified. Payment successful!")
                return Payment(amount=amount, method="UPI", status="Paid", upi_id=valid_upi)
            except ValueError as exc:
                print(f"Error: {exc}")

    def _prompt_card_payment(self, amount: float) -> Payment | None:
        while True:
            card_input = input("Enter Card Number (or 'cancel' to abort): ").strip()
            if card_input.lower() == "cancel":
                print("Card payment cancelled. Booking aborted.")
                return None
            try:
                valid_card = validate_card_number(card_input)
                break
            except ValueError as exc:
                print(f"Error: {exc}")

        while True:
            expiry_input = input("Enter Expiry Date (MM/YY) (or 'cancel' to abort): ").strip()
            if expiry_input.lower() == "cancel":
                print("Card payment cancelled. Booking aborted.")
                return None
            try:
                valid_expiry = validate_card_expiry(expiry_input)
                break
            except ValueError as exc:
                print(f"Error: {exc}")

        while True:
            cvv_input = input("Enter CVV (3 or 4 digits) (or 'cancel' to abort): ").strip()
            if cvv_input.lower() == "cancel":
                print("Card payment cancelled. Booking aborted.")
                return None
            try:
                validate_card_cvv(cvv_input)
                print(f"Card ending in {valid_card[-4:]} verified. Payment successful!")
                return Payment(
                    amount=amount,
                    method="Card",
                    status="Paid",
                    card_last4=valid_card[-4:],
                    card_expiry=valid_expiry,
                )
            except ValueError as exc:
                print(f"Error: {exc}")

    def _collect_payment(self, amount: float) -> Payment | None:
        print(f"\nBooking Amount: ₹{amount:.2f}")
        print("Select Payment Option:")
        print("1. UPI")
        print("2. Card")
        print("3. Cash")
        print("4. Net Banking")
        print("5. Pay Later (Skip)")

        choice = input("Enter payment choice (1-5): ").strip()
        if choice == "1":
            return self._prompt_upi_payment(amount)
        if choice == "2":
            return self._prompt_card_payment(amount)
        if choice == "3":
            return Payment(amount=amount, method="Cash", status="Paid")
        if choice == "4":
            return Payment(amount=amount, method="Net Banking", status="Paid")
        if choice == "5":
            return Payment(amount=amount, method="Cash", status="Pending")

        print("Invalid payment choice. Booking cancelled.")
        return None

    def is_available(self, hall_id: int, booking_date, start_time, end_time, exclude_id=None) -> bool:
        for booking in self.bookings:
            if booking.booking_id == exclude_id:
                continue
            if booking.conflicts_with(hall_id, booking_date, start_time, end_time):
                return False
        return True

    def view_bookings(self) -> None:
        if not self.bookings:
            print("\nNo bookings available.")
            return
        print("\n========== ALL BOOKINGS ==========")
        for booking in self.bookings:
            booking.display()

    def book_hall(self) -> None:
        print("\n========== BOOK A SEMINAR HALL ==========")
        organizer = input("Enter organizer name: ").strip()
        event_name = input("Enter event name: ").strip()

        if not organizer or not event_name:
            print("Organizer and event name cannot be empty.")
            return

        print("\n========== AVAILABLE HALLS ==========")
        print(self.hall_manager)

        try:
            hall_id = int(input("\nEnter Hall ID: "))
        except ValueError:
            print("Invalid Hall ID.")
            return

        hall = self.hall_manager.get_hall_by_id(hall_id)
        if hall is None:
            print("Hall not found.")
            return

        try:
            attendees = int(input(f"Enter expected attendees (Max {hall.capacity}): "))
            if attendees <= 0:
                print("Attendees must be greater than zero.")
                return
            if not hall.can_accommodate(attendees):
                print(f"Hall capacity is only {hall.capacity}.")
                return
        except ValueError:
            print("Invalid attendee count.")
            return

        date_str = input("Enter booking date (DD-MM-YYYY): ").strip()
        start_str = input("Enter start time (HH:MM): ").strip()
        end_str = input("Enter end time (HH:MM): ").strip()

        try:
            booking_date = datetime.strptime(date_str, "%d-%m-%Y").date()
            start_time = datetime.strptime(start_str, "%H:%M").time()
            end_time = datetime.strptime(end_str, "%H:%M").time()
        except ValueError:
            print("Invalid date/time format.")
            return

        now = datetime.now()
        if booking_date < now.date():
            print("Cannot book a past date.")
            return

        if datetime.combine(booking_date, start_time) <= now:
            print("This time has already passed.")
            return

        if start_time >= end_time:
            print("End time must be after start time.")
            return

        if not self.is_available(hall_id, booking_date, start_time, end_time):
            print(f"Sorry! {hall.name} is already booked during this time.")
            return

        if self.maintenance_checker(hall_id, booking_date, start_time, end_time):
            print(f"Sorry! {hall.name} is under maintenance during this time.")
            return

        fee = self._calculate_fee(booking_date, start_time, end_time)
        payment = self._collect_payment(fee)
        if payment is None:
            return

        booking = Booking(
            booking_id=self._next_booking_id(),
            organizer=organizer,
            event_name=event_name,
            attendees=attendees,
            hall_id=hall.hall_id,
            hall_name=hall.name,
            equipment=hall.equipment,
            booking_date=booking_date,
            start_time=start_time,
            end_time=end_time,
            payment=payment,
        )
        self.bookings.append(booking)

        print("\nBooking successful!")
        booking.display()

    def _find_by_id(self, booking_id: int) -> Booking | None:
        return next((b for b in self.bookings if b.booking_id == booking_id), None)

    def search_booking_by_id(self) -> None:
        if not self.bookings:
            print("\nNo bookings available.")
            return
        try:
            booking_id = int(input("Enter Booking ID: "))
        except ValueError:
            print("Invalid Booking ID.")
            return

        booking = self._find_by_id(booking_id)
        if booking:
            booking.display()
        else:
            print("Booking not found.")

    def search_booking_by_organizer(self) -> None:
        if not self.bookings:
            print("\nNo bookings available.")
            return
        name = input("Enter organizer name: ").strip().lower()
        if not name:
            print("Organizer name cannot be empty.")
            return

        matches = [b for b in self.bookings if name in b.organizer.lower()]
        if not matches:
            print("No bookings found for this organizer.")
            return
        for booking in matches:
            booking.display()

    def update_booking(self) -> None:
        if not self.bookings:
            print("\nNo bookings available to update.")
            return

        self.view_bookings()
        try:
            booking_id = int(input("\nEnter Booking ID to update: "))
        except ValueError:
            print("Invalid Booking ID.")
            return

        booking = self._find_by_id(booking_id)
        if booking is None:
            print("Booking not found.")
            return

        print("\nLeave a field blank to keep its current value.")
        new_organizer = input(f"Organizer [{booking.organizer}]: ").strip()
        new_event = input(f"Event [{booking.event_name}]: ").strip()
        new_attendees = input(f"Attendees [{booking.attendees}]: ").strip()

        if new_organizer:
            booking.organizer = new_organizer
        if new_event:
            booking.event_name = new_event
        if new_attendees:
            try:
                parsed_attendees = int(new_attendees)
                hall = self.hall_manager.get_hall_by_id(booking.hall_id)
                if parsed_attendees <= 0 or (hall and not hall.can_accommodate(parsed_attendees)):
                    print("Invalid attendee count. Update cancelled.")
                    return
                booking.attendees = parsed_attendees
            except ValueError:
                print("Invalid attendee count. Update cancelled.")
                return

        print("\nBooking details updated successfully!")
        booking.display()

    def cancel_booking(self) -> None:
        if not self.bookings:
            print("\nNo bookings available to cancel.")
            return

        self.view_bookings()
        try:
            booking_id = int(input("\nEnter Booking ID to cancel: "))
        except ValueError:
            print("Invalid Booking ID.")
            return

        booking = self._find_by_id(booking_id)
        if booking:
            if booking.payment:
                booking.payment.refund()
            self.bookings.remove(booking)
            print("Booking cancelled successfully!")
        else:
            print("Booking not found.")

    def view_bookings_by_hall(self) -> None:
        if not self.bookings:
            print("\nNo bookings available.")
            return

        print("\n========== AVAILABLE HALLS ==========")
        print(self.hall_manager)
        try:
            hall_id = int(input("\nEnter Hall ID: "))
        except ValueError:
            print("Invalid Hall ID.")
            return

        hall = self.hall_manager.get_hall_by_id(hall_id)
        if hall is None:
            print("Hall not found.")
            return

        matches = [b for b in self.bookings if b.hall_id == hall_id]
        if not matches:
            print("No bookings found for this hall.")
            return

        print(f"\n========== BOOKINGS FOR {hall.name} ==========")
        for booking in matches:
            booking.display()

    def view_upcoming_bookings(self) -> None:
        today = datetime.now().date()
        upcoming = sorted(
            (b for b in self.bookings if b.date_obj >= today),
            key=lambda b: (b.date_obj, b.start_obj),
        )
        if not upcoming:
            print("\nNo upcoming bookings.")
            return

        print("\n========== UPCOMING BOOKINGS ==========")
        for booking in upcoming:
            booking.display()

    def sort_bookings_by_date(self) -> None:
        if not self.bookings:
            print("\nNo bookings available.")
            return

        sorted_bookings = sorted(self.bookings, key=lambda b: (b.date_obj, b.start_obj))
        print("\n========== BOOKINGS SORTED BY DATE ==========")
        for booking in sorted_bookings:
            booking.display()

    def count_bookings(self) -> None:
        print("\nTotal bookings:", len(self.bookings))

    def menu(self) -> None:
        while True:
            print("\n========== BOOKING MANAGEMENT ==========")
            print("1. View all bookings")
            print("2. Add booking")
            print("3. Update booking")
            print("4. Delete / Cancel booking")
            print("5. Search booking by ID")
            print("6. Search booking by organizer")
            print("7. View bookings by hall")
            print("8. View upcoming bookings")
            print("9. Sort bookings by date")
            print("10. Count total bookings")
            print("11. Back to main menu")

            try:
                choice = int(input("Enter your choice: "))
            except ValueError:
                print("Please enter a valid number.")
                continue

            if choice == 1:
                self.view_bookings()
            elif choice == 2:
                self.book_hall()
            elif choice == 3:
                self.update_booking()
            elif choice == 4:
                self.cancel_booking()
            elif choice == 5:
                self.search_booking_by_id()
            elif choice == 6:
                self.search_booking_by_organizer()
            elif choice == 7:
                self.view_bookings_by_hall()
            elif choice == 8:
                self.view_upcoming_bookings()
            elif choice == 9:
                self.sort_bookings_by_date()
            elif choice == 10:
                self.count_bookings()
            elif choice == 11:
                print("Returning to main menu...")
                break
            else:
                print("Invalid choice. Please try again.")


if __name__ == "__main__":
    manager = BookingManager()
    manager.menu()