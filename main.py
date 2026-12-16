print("Welcome to Seminar Hall Booking System!")

from hallManagement import create_default_hall_manager
from booking_management import BookingManager
from maintenance import Maintenance

# Shared OOP Manager Instances
hall_manager = create_default_hall_manager()
maintenance_manager = Maintenance(hall_manager=hall_manager)
booking_manager = BookingManager(
    hall_manager=hall_manager,
    maintenance_checker=maintenance_manager.check_maintenance_conflict,
)
maintenance_manager.booking_manager = booking_manager


# ==========================================
# HALL MANAGEMENT MENU
# ==========================================

def hall_management_menu():

    while True:
        print("\n========== HALL MANAGEMENT ==========")
        print("1. View All Halls")
        print("2. Add Hall")
        print("3. Update Hall Details")
        print("4. Delete Hall")
        print("5. Search Hall by Name")
        print("6. View Hall by ID")
        print("7. Sort Halls by Capacity")
        print("8. Count Total Halls")
        print("9. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            print("\n========== ALL HALLS ==========")
            print(hall_manager)

        elif choice == "2":
            name = input("Enter Hall Name: ").strip()

            try:
                capacity = int(input("Enter Hall Capacity: "))
                equipment_input = input(
                    "Enter equipment separated by commas: "
                )
                equipment = equipment_input.split(",")
                category = input(
                    "Enter category (seminar / conference / auditorium, default seminar): "
                ).strip() or "seminar"

                hall = hall_manager.add_hall(name, capacity, equipment, category)
                print(f"\nHall added successfully: {hall}")

            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "3":
            try:
                hall_id = int(input("Enter Hall ID to update: "))
                hall = hall_manager.get_hall_by_id(hall_id)

                if hall is None:
                    print("Hall not found.")
                    continue

                print("\nLeave a field blank to keep its current value.")

                print(f"Current Name: {hall.name}")
                new_name = input("Enter new name: ").strip()

                print(f"Current Capacity: {hall.capacity}")
                capacity_input = input("Enter new capacity: ").strip()

                print(f"Current Equipment: {', '.join(hall.equipment)}")
                equipment_input = input(
                    "Enter new equipment separated by commas: "
                ).strip()

                new_capacity = int(capacity_input) if capacity_input else None
                new_equipment = equipment_input.split(",") if equipment_input else None

                updated_hall = hall_manager.update_hall(
                    hall_id,
                    name=new_name if new_name else None,
                    capacity=new_capacity,
                    equipment=new_equipment
                )
                print(f"\nHall updated successfully: {updated_hall}")

            except (ValueError, LookupError) as e:
                print(f"Error: {e}")

        elif choice == "4":
            try:
                hall_id = int(input("Enter Hall ID to delete: "))
                deleted_hall = hall_manager.delete_hall(hall_id)
                print(f"\nDeleted: {deleted_hall}")

            except (ValueError, LookupError) as e:
                print(f"Error: {e}")

        elif choice == "5":
            name = input("Enter Hall Name to search: ").strip()
            results = hall_manager.search_by_name(name)
            if results:
                for hall in results:
                    print(hall)
            else:
                print("No matching halls found.")

        elif choice == "6":
            try:
                hall_id = int(input("Enter Hall ID: "))
                hall = hall_manager.get_hall_by_id(hall_id)

                if hall:
                    print("\nHall Details:")
                    print(f"ID: {hall.hall_id}")
                    print(f"Type: {hall.hall_type()}")
                    print(f"Name: {hall.name}")
                    print(f"Capacity: {hall.capacity}")
                    print(f"Equipment: {', '.join(hall.equipment)}")
                else:
                    print("Hall not found.")

            except ValueError:
                print("Please enter a valid Hall ID.")

        elif choice == "7":
            sorted_halls = hall_manager.sort_by_capacity()
            if not sorted_halls:
                print("No halls registered.")
            else:
                for hall in sorted_halls:
                    print(hall)

        elif choice == "8":
            print(f"\nTotal Halls: {len(hall_manager)}")

        elif choice == "9":
            break

        else:
            print("Invalid choice! Please try again.")


# ==========================================
# BOOKING MANAGEMENT MENU
# ==========================================

def booking_management_menu():
    booking_manager.menu()


# ==========================================
# SEARCH MENU
# ==========================================

def run_search_menu():
    try:
        import search
        if hasattr(search, "search_menu"):
            search.search_menu(
                hall_manager=hall_manager,
                booking_manager=booking_manager,
                maintenance_manager=maintenance_manager,
            )
        else:
            print("Search module is currently being updated.")
    except ImportError as e:
        print(f"Search module unavailable ({e}).")


# ==========================================
# MAINTENANCE MANAGEMENT MENU
# ==========================================

def maintenance_management_menu():

    while True:
        print("\n========== MAINTENANCE MANAGEMENT ==========")
        print("1. Schedule / Log Hall Maintenance")
        print("2. View Maintenance Schedule")
        print("3. Update Maintenance Status")
        print("4. Cancel / Remove Maintenance Entry")
        print("5. Check Hall Operational Readiness")
        print("6. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            maintenance_manager.schedule_maintenance()

        elif choice == "2":
            maintenance_manager.view_maintenance_logs()

        elif choice == "3":
            maintenance_manager.update_maintenance_status()

        elif choice == "4":
            maintenance_manager.cancel_maintenance()

        elif choice == "5":
            maintenance_manager.check_hall_readiness()

        elif choice == "6":
            break

        else:
            print("Invalid choice!")


# ==========================================
# MAIN MENU
# ==========================================

def main_menu():

    while True:
        print("\n========================================")
        print("       SEMINAR HALL BOOKING SYSTEM")
        print("========================================")
        print("1. Hall Management")
        print("2. Booking Management")
        print("3. Search")
        print("4. Maintenance Management")
        print("5. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            hall_management_menu()

        elif choice == "2":
            booking_management_menu()

        elif choice == "3":
            run_search_menu()

        elif choice == "4":
            maintenance_management_menu()

        elif choice == "5":
            print("\nThank you for using Seminar Hall Booking System!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main_menu()