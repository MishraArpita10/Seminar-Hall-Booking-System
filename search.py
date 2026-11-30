
from hallManagement import halls
from booking_management import bookings
from maintenance import maintenance_records
from datetime import datetime


# ==================================================
# HALL SEARCH FUNCTIONS
# ==================================================

def search_hall_by_id(hall_id):
    for hall in halls:
        if hall["hall_id"] == hall_id:
            return [hall]
    return []


def search_hall_by_name(name):
    return [
        hall for hall in halls
        if name.lower() in hall["name"].lower()
    ]


def search_hall_by_capacity(min_capacity):
    return [
        hall for hall in halls
        if hall["capacity"] >= min_capacity
    ]


def search_hall_by_equipment(equipment_name):
    return [
        hall for hall in halls
        if any(
            equipment_name.lower() in item.lower()
            for item in hall["equipment"]
        )
    ]


def search_hall_by_criteria(min_capacity, equipment_name):
    return [
        hall for hall in halls
        if hall["capacity"] >= min_capacity
        and any(
            equipment_name.lower() in item.lower()
            for item in hall["equipment"]
        )
    ]


# ==================================================
# BOOKING SEARCH FUNCTIONS
# ==================================================

def search_booking_by_id(booking_id):
    return [
        booking for booking in bookings
        if booking["booking_id"] == booking_id
    ]


def search_booking_by_organizer(name):
    return [
        booking for booking in bookings
        if name.lower() in booking["organizer"].lower()
    ]


def search_bookings_by_hall_id(hall_id):
    return [
        booking for booking in bookings
        if booking["hall_id"] == hall_id
    ]


def search_bookings_by_date(booking_date):
    return [
        booking for booking in bookings
        if booking["date_obj"] == booking_date
    ]


# ==================================================
# MAINTENANCE SEARCH FUNCTIONS
# ==================================================

def search_maintenance_by_id(maintenance_id):
    return [
        record for record in maintenance_records
        if record["maintenance_id"] == maintenance_id
    ]


def search_maintenance_by_hall_id(hall_id):
    return [
        record for record in maintenance_records
        if record["hall_id"] == hall_id
    ]


def search_maintenance_by_hall_name(name):
    return [
        record for record in maintenance_records
        if name.lower() in record["hall_name"].lower()
    ]


def search_maintenance_by_task(task):
    return [
        record for record in maintenance_records
        if task.lower() in record["task_type"].lower()
    ]


def search_maintenance_by_status(status):
    return [
        record for record in maintenance_records
        if record["status"].lower() == status.lower()
    ]


def search_maintenance_by_date(maintenance_date):
    return [
        record for record in maintenance_records
        if record["date_obj"] == maintenance_date
    ]


# ==================================================
# DISPLAY FUNCTIONS
# ==================================================

def display_hall_results(results):
    if not results:
        print("\nNo matching halls found.")
        return

    print("\n========== HALL SEARCH RESULTS ==========")

    for hall in results:
        print("Hall ID    :", hall["hall_id"])
        print("Name       :", hall["name"])
        print("Capacity   :", hall["capacity"])
        print("Equipment  :", hall["equipment"])
        print("----------------------------------------")


def display_booking_results(results):
    if not results:
        print("\nNo matching bookings found.")
        return

    print("\n========== BOOKING SEARCH RESULTS ==========")

    for booking in results:
        print("Booking ID :", booking["booking_id"])
        print("Hall ID    :", booking["hall_id"])
        print("Event      :", booking["event_name"])
        print("Organizer  :", booking["organizer"])
        print("Date       :", booking["date"])
        print("Time       :", booking["start"], "to", booking["end"])
        print("-------------------------------------------")


def display_maintenance_results(results):
    if not results:
        print("\nNo matching maintenance records found.")
        return

    print("\n========== MAINTENANCE SEARCH RESULTS ==========")

    for record in results:
        print("Maintenance ID :", record["maintenance_id"])
        print("Hall ID        :", record["hall_id"])
        print("Hall Name      :", record["hall_name"])
        print("Task           :", record["task_type"])
        print("Date           :", record["date"])
        print("Time           :", record["start"], "to", record["end"])
        print("Status         :", record["status"])
        print("-----------------------------------------------")


# ==================================================
# SEARCH MENU
# ==================================================

def search_menu():

    while True:
        print("\n========== SEARCH MENU ==========")
        print("\n--- HALL SEARCH ---")
        print("1. Search Hall by ID")
        print("2. Search Hall by Name")
        print("3. Search Hall by Capacity")
        print("4. Search Hall by Equipment")
        print("5. Search Hall by Capacity and Equipment")

        print("\n--- BOOKING SEARCH ---")
        print("6. Search Booking by ID")
        print("7. Search Booking by Organizer")
        print("8. Search Bookings by Hall ID")
        print("9. Search Bookings by Date")

        print("\n--- MAINTENANCE SEARCH ---")
        print("10. Search Maintenance by ID")
        print("11. Search Maintenance by Hall ID")
        print("12. Search Maintenance by Hall Name")
        print("13. Search Maintenance by Task")
        print("14. Search Maintenance by Status")
        print("15. Search Maintenance by Date")

        print("\n16. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        try:

            if choice == "1":
                hall_id = int(input("Enter Hall ID: "))
                display_hall_results(search_hall_by_id(hall_id))

            elif choice == "2":
                name = input("Enter Hall Name: ").strip()
                display_hall_results(search_hall_by_name(name))

            elif choice == "3":
                capacity = int(input("Enter minimum capacity: "))
                display_hall_results(search_hall_by_capacity(capacity))

            elif choice == "4":
                equipment = input("Enter equipment name: ").strip()
                display_hall_results(search_hall_by_equipment(equipment))

            elif choice == "5":
                capacity = int(input("Enter minimum capacity: "))
                equipment = input("Enter equipment name: ").strip()
                display_hall_results(
                    search_hall_by_criteria(capacity, equipment)
                )

            elif choice == "6":
                booking_id = int(input("Enter Booking ID: "))
                display_booking_results(search_booking_by_id(booking_id))

            elif choice == "7":
                name = input("Enter Organizer Name: ").strip()
                display_booking_results(search_booking_by_organizer(name))

            elif choice == "8":
                hall_id = int(input("Enter Hall ID: "))
                display_booking_results(search_bookings_by_hall_id(hall_id))

            elif choice == "9":
                date_str = input("Enter date (DD-MM-YYYY): ").strip()
                booking_date = datetime.strptime(
                    date_str, "%d-%m-%Y"
                ).date()
                display_booking_results(
                    search_bookings_by_date(booking_date)
                )

            elif choice == "10":
                maint_id = int(input("Enter Maintenance ID: "))
                display_maintenance_results(
                    search_maintenance_by_id(maint_id)
                )

            elif choice == "11":
                hall_id = int(input("Enter Hall ID: "))
                display_maintenance_results(
                    search_maintenance_by_hall_id(hall_id)
                )

            elif choice == "12":
                name = input("Enter Hall Name: ").strip()
                display_maintenance_results(
                    search_maintenance_by_hall_name(name)
                )

            elif choice == "13":
                task = input("Enter Maintenance Task: ").strip()
                display_maintenance_results(
                    search_maintenance_by_task(task)
                )

            elif choice == "14":
                print("Statuses: Scheduled / In Progress / Completed")
                status = input("Enter Maintenance Status: ").strip()
                display_maintenance_results(
                    search_maintenance_by_status(status)
                )

            elif choice == "15":
                date_str = input("Enter date (DD-MM-YYYY): ").strip()
                maintenance_date = datetime.strptime(
                    date_str, "%d-%m-%Y"
                ).date()
                display_maintenance_results(
                    search_maintenance_by_date(maintenance_date)
                )

            elif choice == "16":
                print("Returning to Main Menu...")
                break

            else:
                print("Invalid choice. Please select 1-16.")

        except ValueError:
            print("Invalid input. Please enter a valid number or date.")


if __name__ == "__main__":
    search_menu()






