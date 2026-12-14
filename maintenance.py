# maintenance.py
from datetime import datetime
from hallManagement import HallManager, create_default_hall_manager


# 1. Encapsulation: Base class protecting maintenance data and status rules
class MaintenanceRecord:
    VALID_STATUSES = ("Scheduled", "In Progress", "Completed")

    def __init__(self, maintenance_id, hall_id, hall_name, task_type, date_obj, start_obj, end_obj, status="Scheduled"):
        self.__maintenance_id = maintenance_id
        self.__hall_id = hall_id
        self.__date_obj = date_obj
        self.__start_obj = start_obj
        self.__end_obj = end_obj
        self.__status = status if status in MaintenanceRecord.VALID_STATUSES else "Scheduled"

        self.hall_name = hall_name
        self.task_type = task_type.title()

    def get_maintenance_id(self):
        return self.__maintenance_id

    def get_hall_id(self):
        return self.__hall_id

    def get_date_obj(self):
        return self.__date_obj

    def get_start_obj(self):
        return self.__start_obj

    def get_end_obj(self):
        return self.__end_obj

    def get_status(self):
        return self.__status

    def get_date_str(self):
        return self.__date_obj.strftime("%d-%m-%Y")

    def get_start_str(self):
        return self.__start_obj.strftime("%H:%M")

    def get_end_str(self):
        return self.__end_obj.strftime("%H:%M")

    def set_status(self, new_status):
        if new_status in MaintenanceRecord.VALID_STATUSES:
            self.__status = new_status
            return True
        return False

    # Polymorphic methods overridden by subclasses
    def get_priority(self):
        return "Normal"

    def can_override_maintenance(self):
        return False


# 2. Inheritance & Polymorphism: Specialized maintenance types
class RoutineMaintenance(MaintenanceRecord):
    def __init__(self, maintenance_id, hall_id, hall_name, task_type, date_obj, start_obj, end_obj, status="Scheduled"):
        super().__init__(maintenance_id, hall_id, hall_name, task_type, date_obj, start_obj, end_obj, status)

    def get_priority(self):
        return "Normal"

    def can_override_maintenance(self):
        return False


class EmergencyMaintenance(MaintenanceRecord):
    def __init__(self, maintenance_id, hall_id, hall_name, task_type, date_obj, start_obj, end_obj, status="Scheduled"):
        super().__init__(maintenance_id, hall_id, hall_name, task_type, date_obj, start_obj, end_obj, status)

    def get_priority(self):
        return "High"

    def can_override_maintenance(self):
        return True


# 3. Aggregation: Main Maintenance class holding MaintenanceRecord objects
class Maintenance:
    def __init__(self, hall_manager: HallManager | None = None, booking_manager=None):
        self.hall_manager = hall_manager or create_default_hall_manager()
        self.booking_manager = booking_manager
        self.records: list[MaintenanceRecord] = []

    def _get_booking_manager(self):
        if self.booking_manager is None:
            from booking_management import BookingManager
            self.booking_manager = BookingManager(
                hall_manager=self.hall_manager,
                maintenance_checker=self.check_maintenance_conflict,
            )
        return self.booking_manager

    def find_hall(self, hall_input: str):
        hall_input = hall_input.strip()
        if hall_input.isdigit():
            return self.hall_manager.get_hall_by_id(int(hall_input))

        for hall in self.hall_manager.get_all_halls():
            if hall.name.strip().lower() == hall_input.lower():
                return hall
        return None

    def get_overlapping_records(self, hall_id: int, maint_date, start_time, end_time) -> list[MaintenanceRecord]:
        overlaps = []
        for record in self.records:
            if record.get_status() == "Completed":
                continue
            if record.get_hall_id() == hall_id and record.get_date_obj() == maint_date:
                if start_time < record.get_end_obj() and record.get_start_obj() < end_time:
                    overlaps.append(record)
        return overlaps

    def check_maintenance_conflict(self, hall_id: int, maint_date, start_time, end_time) -> bool:
        return len(self.get_overlapping_records(hall_id, maint_date, start_time, end_time)) > 0

    # 1. Schedule / Log Hall Maintenance
    def schedule_maintenance(self):
        print("\n========== SCHEDULE HALL MAINTENANCE ==========")
        print(self.hall_manager)

        hall_input = input("\nEnter Hall ID or Hall Name: ").strip()
        hall = self.find_hall(hall_input)

        if hall is None:
            print("Hall not found.")
            return

        print("\nSelect Maintenance Type:")
        print("1. Routine Maintenance (AC Servicing, Deep Cleaning, etc.)")
        print("2. Emergency Maintenance (Projector Repair, Power Failure, etc.)")
        type_choice = input("Enter choice (1-2, default 1): ").strip()

        task_type = input("Enter task description: ").strip()
        if not task_type:
            print("Maintenance task cannot be empty.")
            return

        date_str = input("Enter maintenance date (DD-MM-YYYY): ").strip()
        start_str = input("Enter start time (HH:MM): ").strip()
        end_str = input("Enter end time (HH:MM): ").strip()

        try:
            maint_date = datetime.strptime(date_str, "%d-%m-%Y").date()
            start_time = datetime.strptime(start_str, "%H:%M").time()
            end_time = datetime.strptime(end_str, "%H:%M").time()
        except ValueError:
            print("Invalid date or time format. Use DD-MM-YYYY and HH:MM (24-hour).")
            return

        if start_time >= end_time:
            print("End time must be after start time.")
            return

        print("\nSelect Initial Status:")
        print("1. Scheduled")
        print("2. In Progress")
        print("3. Completed")
        status_choice = input("Enter choice (1-3, default 1): ").strip()

        if status_choice == "2":
            status = "In Progress"
        elif status_choice == "3":
            status = "Completed"
        else:
            status = "Scheduled"

        new_id = max((r.get_maintenance_id() for r in self.records), default=0) + 1

        # Instantiate subclass first so polymorphic methods control behavior
        if type_choice == "2":
            record = EmergencyMaintenance(
                new_id, hall.hall_id, hall.name, task_type, maint_date, start_time, end_time, status
            )
        else:
            record = RoutineMaintenance(
                new_id, hall.hall_id, hall.name, task_type, maint_date, start_time, end_time, status
            )

        # Polymorphic conflict check: Routine blocks; Emergency overrides non-emergency maintenance
        if status != "Completed":
            overlaps = self.get_overlapping_records(hall.hall_id, maint_date, start_time, end_time)
            if overlaps:
                if not record.can_override_maintenance():
                    print(f"Conflict! {hall.name} already has maintenance scheduled during this time.")
                    return

                # Block only if another Emergency Maintenance already occupies that slot
                if any(r.can_override_maintenance() for r in overlaps):
                    print(f"Conflict! {hall.name} already has an Emergency Maintenance task scheduled during this time.")
                    return

                # Override existing routine maintenance entries
                for old_record in overlaps:
                    self.records.remove(old_record)
                    print(
                        f"Override: Replaced routine maintenance ID {old_record.get_maintenance_id()} "
                        f"('{old_record.task_type}') with Emergency Maintenance."
                    )

        # Check conflict against Booking objects in BookingManager
        bm = self._get_booking_manager()
        for booking in bm.bookings:
            if booking.conflicts_with(hall.hall_id, maint_date, start_time, end_time):
                print(
                    f"Conflict! {hall.name} is booked for '{booking.event_name}' "
                    f"({booking.formatted_start} to {booking.formatted_end}) on {booking.formatted_date}."
                )
                return

        self.records.append(record)

        print("\n========== MAINTENANCE LOGGED ==========")
        print("Maintenance ID :", record.get_maintenance_id())
        print("Hall           :", f"{record.hall_name} (ID: {record.get_hall_id()})")
        print("Task / Issue   :", record.task_type)
        print("Priority       :", record.get_priority())
        print("Date           :", record.get_date_str())
        print("Time Window    :", f"{record.get_start_str()} to {record.get_end_str()}")
        print("Status         :", record.get_status())
        print("========================================")

    # 2. View Maintenance Schedule
    def view_maintenance_logs(self):
        if not self.records:
            print("\nNo maintenance records found.")
            return

        print("\nFilter Maintenance Logs:")
        print("1. View All")
        print("2. Filter by Hall (ID or Name)")
        print("3. Filter by Status")
        filter_choice = input("Enter choice (1-3, default 1): ").strip()

        filtered = self.records

        if filter_choice == "2":
            hall_query = input("Enter Hall ID or Name: ").strip()
            hall = self.find_hall(hall_query)
            if hall is None:
                print("Hall not found.")
                return
            filtered = [r for r in self.records if r.get_hall_id() == hall.hall_id]

        elif filter_choice == "3":
            status_query = input("Enter status (Scheduled / In Progress / Completed): ").strip().lower()
            filtered = [r for r in self.records if r.get_status().lower() == status_query]

        if not filtered:
            print("\nNo matching maintenance records found.")
            return

        print("\n================================================================================================")
        print(f"{'ID':<4} | {'Hall':<18} | {'Issue / Task':<20} | {'Priority':<8} | {'Date':<10} | {'Time Window':<13} | {'Status'}")
        print("------------------------------------------------------------------------------------------------")
        for r in filtered:
            time_window = f"{r.get_start_str()}-{r.get_end_str()}"
            print(
                f"{r.get_maintenance_id():<4} | {r.hall_name:<18} | {r.task_type:<20} | "
                f"{r.get_priority():<8} | {r.get_date_str():<10} | {time_window:<13} | {r.get_status()}"
            )
        print("================================================================================================")

    # 3. Update Maintenance Status
    def update_maintenance_status(self):
        if not self.records:
            print("\nNo maintenance records available to update.")
            return

        self.view_maintenance_logs()

        try:
            maint_id = int(input("\nEnter Maintenance ID to update: "))
        except ValueError:
            print("Invalid Maintenance ID.")
            return

        target_record = None
        for record in self.records:
            if record.get_maintenance_id() == maint_id:
                target_record = record
                break

        if target_record is None:
            print("Maintenance ID not found.")
            return

        print(f"\nCurrent Status for ID {maint_id} ({target_record.hall_name} - {target_record.task_type}): {target_record.get_status()}")
        print("Select New Status:")
        print("1. Scheduled")
        print("2. In Progress")
        print("3. Completed")

        choice = input("Enter choice (1-3): ").strip()
        status_map = {"1": "Scheduled", "2": "In Progress", "3": "Completed"}

        if choice not in status_map:
            print("Invalid status selection.")
            return

        new_status = status_map[choice]

        if target_record.get_status() == "Completed" and new_status != "Completed":
            if self.check_maintenance_conflict(
                target_record.get_hall_id(),
                target_record.get_date_obj(),
                target_record.get_start_obj(),
                target_record.get_end_obj()
            ):
                print("Cannot reopen: another active maintenance task overlaps this time slot.")
                return

        target_record.set_status(new_status)
        print(f"\nMaintenance ID {maint_id} status updated to '{new_status}'.")

    # 4. Cancel / Remove Maintenance Entry
    def cancel_maintenance(self):
        if not self.records:
            print("\nNo maintenance records available to cancel.")
            return

        self.view_maintenance_logs()

        try:
            maint_id = int(input("\nEnter Maintenance ID to cancel/remove: "))
        except ValueError:
            print("Invalid Maintenance ID.")
            return

        for record in self.records:
            if record.get_maintenance_id() == maint_id:
                self.records.remove(record)
                print(
                    f"\nMaintenance ID {maint_id} ({record.hall_name} - {record.task_type}) "
                    "removed. Time window is now free."
                )
                return

        print("Maintenance ID not found.")

    # 5. Check Hall Operational Readiness
    def check_hall_readiness(self):
        all_halls = self.hall_manager.get_all_halls()
        if not all_halls:
            print("\nNo halls available in the system.")
            return

        print("\n========== CHECK HALL OPERATIONAL READINESS ==========")
        date_str = input("Enter date to check (DD-MM-YYYY): ").strip()
        start_str = input("Enter start time (HH:MM): ").strip()
        end_str = input("Enter end time (HH:MM): ").strip()

        try:
            check_date = datetime.strptime(date_str, "%d-%m-%Y").date()
            start_time = datetime.strptime(start_str, "%H:%M").time()
            end_time = datetime.strptime(end_str, "%H:%M").time()
        except ValueError:
            print("Invalid date or time format. Use DD-MM-YYYY and HH:MM (24-hour).")
            return

        if start_time >= end_time:
            print("End time must be after start time.")
            return

        bm = self._get_booking_manager()

        print(f"\nHall Status on {date_str} ({start_str} to {end_str}):")
        print("------------------------------------------------------------------")
        print(f"{'ID':<4} | {'Hall Name':<20} | {'Capacity':<10} | {'Operational Status'}")
        print("------------------------------------------------------------------")

        for hall in all_halls:
            under_maint = self.check_maintenance_conflict(hall.hall_id, check_date, start_time, end_time)
            is_free_from_booking = bm.is_available(hall.hall_id, check_date, start_time, end_time)

            if under_maint:
                status = "Under Maintenance"
            elif not is_free_from_booking:
                status = "Booked"
            else:
                status = "Ready"

            print(f"{hall.hall_id:<4} | {hall.name:<20} | {hall.capacity:<10} | {status}")

        print("------------------------------------------------------------------")


# Shared default instance & conflict checker required by booking_management.py (line 5)
default_maintenance_manager = Maintenance()


def check_maintenance_conflict(hall_id: int, maint_date, start_time, end_time) -> bool:
    return default_maintenance_manager.check_maintenance_conflict(hall_id, maint_date, start_time, end_time)