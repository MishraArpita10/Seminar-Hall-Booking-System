from abc import ABC, abstractmethod
from datetime import datetime


# ==================================================
# ABSTRACTION & BASE CLASS (ENCAPSULATION + POLYMORPHISM)
# ==================================================

class BaseSearcher(ABC):
    """Abstract base class providing shared search and display structure."""

    def __init__(self, entity_label: str):
        self._entity_label = entity_label

    @property
    def entity_label(self) -> str:
        return self._entity_label

    @abstractmethod
    def get_items(self) -> list:
        """Return underlying items to search over."""

    @abstractmethod
    def format_item(self, item) -> str:
        """Format a single matching item for display."""

    def display_results(self, results: list) -> None:
        if not results:
            print(f"\nNo matching {self._entity_label} found.")
            return

        print(f"\n========== {self._entity_label.upper()} SEARCH RESULTS ==========")
        for item in results:
            print(self.format_item(item))
            print("-" * 44)


# ==================================================
# HALL SEARCHER (INHERITANCE & POLYMORPHISM)
# ==================================================

class HallSearcher(BaseSearcher):
    def __init__(self, hall_manager=None):
        super().__init__("halls")
        if hall_manager is None:
            from hallManagement import create_default_hall_manager
            hall_manager = create_default_hall_manager()
        self._hall_manager = hall_manager

    def get_items(self) -> list:
        if hasattr(self._hall_manager, "get_all_halls"):
            return list(self._hall_manager.get_all_halls())
        return list(getattr(self._hall_manager, "halls", []))

    @staticmethod
    def _hall_id(hall):
        return getattr(hall, "hall_id", None) if not isinstance(hall, dict) else hall.get("hall_id")

    @staticmethod
    def _hall_name(hall) -> str:
        val = getattr(hall, "name", "") if not isinstance(hall, dict) else hall.get("name", "")
        return str(val or "")

    @staticmethod
    def _hall_capacity(hall) -> int:
        val = getattr(hall, "capacity", 0) if not isinstance(hall, dict) else hall.get("capacity", 0)
        return int(val or 0)

    @staticmethod
    def _hall_equipment(hall) -> list[str]:
        eq = getattr(hall, "equipment", []) if not isinstance(hall, dict) else hall.get("equipment", [])
        return [str(x) for x in (eq or [])]

    def search_by_id(self, hall_id: int) -> list:
        return [h for h in self.get_items() if self._hall_id(h) == hall_id]

    def search_by_name(self, name: str) -> list:
        q = name.strip().lower()
        return [h for h in self.get_items() if q in self._hall_name(h).lower()]

    def search_by_capacity(self, min_capacity: int) -> list:
        return [h for h in self.get_items() if self._hall_capacity(h) >= min_capacity]

    def search_by_equipment(self, equipment_name: str) -> list:
        q = equipment_name.strip().lower()
        return [
            h for h in self.get_items()
            if any(q in item.lower() for item in self._hall_equipment(h))
        ]

    def search_by_criteria(self, min_capacity: int, equipment_name: str) -> list:
        q = equipment_name.strip().lower()
        return [
            h for h in self.get_items()
            if self._hall_capacity(h) >= min_capacity
            and any(q in item.lower() for item in self._hall_equipment(h))
        ]

    def format_item(self, hall) -> str:
        eq_list = self._hall_equipment(hall)
        eq_str = ", ".join(eq_list) if eq_list else "None"
        return (
            f"Hall ID    : {self._hall_id(hall)}\n"
            f"Name       : {self._hall_name(hall)}\n"
            f"Capacity   : {self._hall_capacity(hall)}\n"
            f"Equipment  : {eq_str}"
        )


# ==================================================
# BOOKING SEARCHER (INHERITANCE & POLYMORPHISM)
# ==================================================

class BookingSearcher(BaseSearcher):
    def __init__(self, booking_manager=None):
        super().__init__("bookings")
        self._booking_manager = booking_manager

    def get_items(self) -> list:
        if self._booking_manager is not None and hasattr(self._booking_manager, "bookings"):
            return list(self._booking_manager.bookings)
        return []

    @staticmethod
    def _booking_id(booking):
        return getattr(booking, "booking_id", None) if not isinstance(booking, dict) else booking.get("booking_id")

    @staticmethod
    def _hall_id(booking):
        return getattr(booking, "hall_id", None) if not isinstance(booking, dict) else booking.get("hall_id")

    @staticmethod
    def _organizer(booking) -> str:
        val = getattr(booking, "organizer", "") if not isinstance(booking, dict) else booking.get("organizer", "")
        return str(val or "")

    @staticmethod
    def _event_name(booking) -> str:
        val = getattr(booking, "event_name", "") if not isinstance(booking, dict) else booking.get("event_name", "")
        return str(val or "")

    @staticmethod
    def _date_obj(booking):
        if isinstance(booking, dict):
            return booking.get("date_obj")
        return getattr(booking, "date_obj", None)

    @staticmethod
    def _formatted_date(booking) -> str:
        if isinstance(booking, dict):
            return str(booking.get("date", booking.get("date_obj", "")))
        if hasattr(booking, "formatted_date"):
            return booking.formatted_date
        d = getattr(booking, "date_obj", None)
        return d.strftime("%d-%m-%Y") if d else ""

    @staticmethod
    def _time_window(booking) -> str:
        if isinstance(booking, dict):
            return f"{booking.get('start', '')} to {booking.get('end', '')}"
        start = booking.formatted_start if hasattr(booking, "formatted_start") else str(getattr(booking, "start_obj", ""))
        end = booking.formatted_end if hasattr(booking, "formatted_end") else str(getattr(booking, "end_obj", ""))
        return f"{start} to {end}"

    def search_by_id(self, booking_id: int) -> list:
        return [b for b in self.get_items() if self._booking_id(b) == booking_id]

    def search_by_organizer(self, name: str) -> list:
        q = name.strip().lower()
        return [b for b in self.get_items() if q in self._organizer(b).lower()]

    def search_by_hall_id(self, hall_id: int) -> list:
        return [b for b in self.get_items() if self._hall_id(b) == hall_id]

    def search_by_date(self, booking_date) -> list:
        return [b for b in self.get_items() if self._date_obj(b) == booking_date]

    def format_item(self, booking) -> str:
        return (
            f"Booking ID : {self._booking_id(booking)}\n"
            f"Hall ID    : {self._hall_id(booking)}\n"
            f"Event      : {self._event_name(booking)}\n"
            f"Organizer  : {self._organizer(booking)}\n"
            f"Date       : {self._formatted_date(booking)}\n"
            f"Time       : {self._time_window(booking)}"
        )


# ==================================================
# MAINTENANCE SEARCHER (INHERITANCE & POLYMORPHISM)
# ==================================================

class MaintenanceSearcher(BaseSearcher):
    def __init__(self, maintenance_manager=None):
        super().__init__("maintenance records")
        if maintenance_manager is None:
            from maintenance import default_maintenance_manager
            maintenance_manager = default_maintenance_manager
        self._maintenance_manager = maintenance_manager

    def get_items(self) -> list:
        if self._maintenance_manager is not None and hasattr(self._maintenance_manager, "records"):
            return list(self._maintenance_manager.records)
        return []

    @staticmethod
    def _maint_id(record):
        if isinstance(record, dict):
            return record.get("maintenance_id")
        if hasattr(record, "get_maintenance_id"):
            return record.get_maintenance_id()
        return getattr(record, "maintenance_id", None)

    @staticmethod
    def _hall_id(record):
        if isinstance(record, dict):
            return record.get("hall_id")
        if hasattr(record, "get_hall_id"):
            return record.get_hall_id()
        return getattr(record, "hall_id", None)

    @staticmethod
    def _hall_name(record) -> str:
        val = record.get("hall_name", "") if isinstance(record, dict) else getattr(record, "hall_name", "")
        return str(val or "")

    @staticmethod
    def _task_type(record) -> str:
        val = record.get("task_type", "") if isinstance(record, dict) else getattr(record, "task_type", "")
        return str(val or "")

    @staticmethod
    def _status(record) -> str:
        if isinstance(record, dict):
            return str(record.get("status", ""))
        if hasattr(record, "get_status"):
            return str(record.get_status())
        return str(getattr(record, "status", ""))

    @staticmethod
    def _date_obj(record):
        if isinstance(record, dict):
            return record.get("date_obj")
        if hasattr(record, "get_date_obj"):
            return record.get_date_obj()
        return getattr(record, "date_obj", None)

    @staticmethod
    def _date_str(record) -> str:
        if isinstance(record, dict):
            return str(record.get("date", record.get("date_obj", "")))
        if hasattr(record, "get_date_str"):
            return record.get_date_str()
        d = MaintenanceSearcher._date_obj(record)
        return d.strftime("%d-%m-%Y") if d else ""

    @staticmethod
    def _time_window(record) -> str:
        if isinstance(record, dict):
            return f"{record.get('start', '')} to {record.get('end', '')}"
        start = record.get_start_str() if hasattr(record, "get_start_str") else str(getattr(record, "start_obj", ""))
        end = record.get_end_str() if hasattr(record, "get_end_str") else str(getattr(record, "end_obj", ""))
        return f"{start} to {end}"

    def search_by_id(self, maintenance_id: int) -> list:
        return [r for r in self.get_items() if self._maint_id(r) == maintenance_id]

    def search_by_hall_id(self, hall_id: int) -> list:
        return [r for r in self.get_items() if self._hall_id(r) == hall_id]

    def search_by_hall_name(self, name: str) -> list:
        q = name.strip().lower()
        return [r for r in self.get_items() if q in self._hall_name(r).lower()]

    def search_by_task(self, task: str) -> list:
        q = task.strip().lower()
        return [r for r in self.get_items() if q in self._task_type(r).lower()]

    def search_by_status(self, status: str) -> list:
        q = status.strip().lower()
        return [r for r in self.get_items() if self._status(r).lower() == q]

    def search_by_date(self, maintenance_date) -> list:
        return [r for r in self.get_items() if self._date_obj(r) == maintenance_date]

    def format_item(self, record) -> str:
        priority_line = ""
        if not isinstance(record, dict) and hasattr(record, "get_priority"):
            priority_line = f"Priority       : {record.get_priority()}\n"

        return (
            f"Maintenance ID : {self._maint_id(record)}\n"
            f"Hall ID        : {self._hall_id(record)}\n"
            f"Hall Name      : {self._hall_name(record)}\n"
            f"Task           : {self._task_type(record)}\n"
            f"{priority_line}"
            f"Date           : {self._date_str(record)}\n"
            f"Time           : {self._time_window(record)}\n"
            f"Status         : {self._status(record)}"
        )


# ==================================================
# AGGREGATION & MENU CONTROLLER
# ==================================================

class SearchManager:
    """Aggregates domain searchers and runs the interactive search menu."""

    def __init__(
        self,
        hall_manager=None,
        booking_manager=None,
        maintenance_manager=None,
    ):
        self.hall_searcher = HallSearcher(hall_manager)
        self.booking_searcher = BookingSearcher(booking_manager)
        self.maintenance_searcher = MaintenanceSearcher(maintenance_manager)

    def menu(self) -> None:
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
                    self.hall_searcher.display_results(
                        self.hall_searcher.search_by_id(hall_id)
                    )

                elif choice == "2":
                    name = input("Enter Hall Name: ").strip()
                    self.hall_searcher.display_results(
                        self.hall_searcher.search_by_name(name)
                    )

                elif choice == "3":
                    capacity = int(input("Enter minimum capacity: "))
                    self.hall_searcher.display_results(
                        self.hall_searcher.search_by_capacity(capacity)
                    )

                elif choice == "4":
                    equipment = input("Enter equipment name: ").strip()
                    self.hall_searcher.display_results(
                        self.hall_searcher.search_by_equipment(equipment)
                    )

                elif choice == "5":
                    capacity = int(input("Enter minimum capacity: "))
                    equipment = input("Enter equipment name: ").strip()
                    self.hall_searcher.display_results(
                        self.hall_searcher.search_by_criteria(capacity, equipment)
                    )

                elif choice == "6":
                    booking_id = int(input("Enter Booking ID: "))
                    self.booking_searcher.display_results(
                        self.booking_searcher.search_by_id(booking_id)
                    )

                elif choice == "7":
                    name = input("Enter Organizer Name: ").strip()
                    self.booking_searcher.display_results(
                        self.booking_searcher.search_by_organizer(name)
                    )

                elif choice == "8":
                    hall_id = int(input("Enter Hall ID: "))
                    self.booking_searcher.display_results(
                        self.booking_searcher.search_by_hall_id(hall_id)
                    )

                elif choice == "9":
                    date_str = input("Enter date (DD-MM-YYYY): ").strip()
                    booking_date = datetime.strptime(date_str, "%d-%m-%Y").date()
                    self.booking_searcher.display_results(
                        self.booking_searcher.search_by_date(booking_date)
                    )

                elif choice == "10":
                    maint_id = int(input("Enter Maintenance ID: "))
                    self.maintenance_searcher.display_results(
                        self.maintenance_searcher.search_by_id(maint_id)
                    )

                elif choice == "11":
                    hall_id = int(input("Enter Hall ID: "))
                    self.maintenance_searcher.display_results(
                        self.maintenance_searcher.search_by_hall_id(hall_id)
                    )

                elif choice == "12":
                    name = input("Enter Hall Name: ").strip()
                    self.maintenance_searcher.display_results(
                        self.maintenance_searcher.search_by_hall_name(name)
                    )

                elif choice == "13":
                    task = input("Enter Maintenance Task: ").strip()
                    self.maintenance_searcher.display_results(
                        self.maintenance_searcher.search_by_task(task)
                    )

                elif choice == "14":
                    print("Statuses: Scheduled / In Progress / Completed")
                    status = input("Enter Maintenance Status: ").strip()
                    self.maintenance_searcher.display_results(
                        self.maintenance_searcher.search_by_status(status)
                    )

                elif choice == "15":
                    date_str = input("Enter date (DD-MM-YYYY): ").strip()
                    maintenance_date = datetime.strptime(date_str, "%d-%m-%Y").date()
                    self.maintenance_searcher.display_results(
                        self.maintenance_searcher.search_by_date(maintenance_date)
                    )

                elif choice == "16":
                    print("Returning to Main Menu...")
                    break

                else:
                    print("Invalid choice. Please select 1-16.")

            except ValueError:
                print("Invalid input. Please enter a valid number or date.")


def search_menu(
    hall_manager=None,
    booking_manager=None,
    maintenance_manager=None,
) -> None:
    """Entry point compatible with main.py's search.search_menu() call."""
    SearchManager(
        hall_manager=hall_manager,
        booking_manager=booking_manager,
        maintenance_manager=maintenance_manager,
    ).menu()


if __name__ == "__main__":
    search_menu()