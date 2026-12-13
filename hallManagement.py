class Hall:
    """Base class representing a seminar hall."""

    def __init__(self, hall_id: int, name: str, capacity: int, equipment: list[str] | None = None):
        self.hall_id = hall_id
        self.name = name
        self.capacity = capacity
        self._equipment: list[str] = []
        if equipment:
            self.set_equipment(equipment)

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Hall name cannot be empty.")
        self._name = value.strip()

    @property
    def capacity(self) -> int:
        return self._capacity

    @capacity.setter
    def capacity(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError("Capacity must be a positive integer.")
        self._capacity = value

    @property
    def equipment(self) -> list[str]:
        """Return a copy so external code cannot mutate internal state directly."""
        return list(self._equipment)

    def set_equipment(self, items: list[str]) -> None:
        cleaned = self._normalize_equipment(items)
        if not cleaned:
            raise ValueError("At least one valid equipment item is required.")
        self._equipment = cleaned

    def add_equipment(self, item: str) -> bool:
        cleaned = self._normalize_equipment([item])
        if not cleaned:
            return False
        eq_name = cleaned[0]
        if eq_name.lower() not in {existing.lower() for existing in self._equipment}:
            self._equipment.append(eq_name)
            return True
        return False

    def has_equipment(self, required_equipment: str | list[str]) -> bool:
        available = {item.lower() for item in self._equipment}
        if isinstance(required_equipment, str):
            required_list = [required_equipment]
        else:
            required_list = list(required_equipment)

        cleaned_required = [
            item.strip().lower()
            for item in required_list
            if isinstance(item, str) and item.strip()
        ]
        return all(req in available for req in cleaned_required)

    def can_accommodate(self, attendees: int) -> bool:
        return isinstance(attendees, int) and not isinstance(attendees, bool) and 0 < attendees <= self.capacity

    @staticmethod
    def _normalize_equipment(items: list[str]) -> list[str]:
        normalized: list[str] = []
        seen: set[str] = set()
        for item in items:
            if not isinstance(item, str):
                continue
            clean_item = item.strip().title()
            if clean_item and clean_item.lower() not in seen:
                seen.add(clean_item.lower())
                normalized.append(clean_item)
        return normalized

    def hall_type(self) -> str:
        """Default hall category; subclasses override this for their specific type."""
        return "General Hall"

    def to_dict(self) -> dict:
        return {
            "hall_id": self.hall_id,
            "hall_type": self.hall_type(),
            "name": self.name,
            "capacity": self.capacity,
            "equipment": self.equipment,
        }

    def __str__(self) -> str:
        eq_display = ", ".join(self._equipment) if self._equipment else "None"
        return (
            f"[{self.hall_id}] {self.name} ({self.hall_type()}) | "
            f"Capacity: {self.capacity} | Equipment: {eq_display}"
        )

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(hall_id={self.hall_id!r}, name={self.name!r}, "
            f"capacity={self.capacity!r}, equipment={self._equipment!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Hall):
            return NotImplemented
        return self.hall_id == other.hall_id


class SeminarHall(Hall):
    """Standard hall suited for seminars, workshops, and guest talks."""

    def __init__(self, hall_id: int, name: str, capacity: int, equipment: list[str] | None = None):
        default_equipment = equipment if equipment is not None else ["Projector", "Whiteboard", "Microphone"]
        super().__init__(hall_id, name, capacity, default_equipment)

    def hall_type(self) -> str:
        return "Seminar Hall"


class ConferenceHall(Hall):
    """Hall equipped for formal meetings, panels, and presentations."""

    def __init__(self, hall_id: int, name: str, capacity: int, equipment: list[str] | None = None):
        default_equipment = equipment if equipment is not None else ["Projector", "Microphone", "Speakers", "Whiteboard"]
        super().__init__(hall_id, name, capacity, default_equipment)

    def hall_type(self) -> str:
        return "Conference Hall"


class Auditorium(Hall):
    """Large-capacity hall for major events and full-scale presentations."""

    def __init__(self, hall_id: int, name: str, capacity: int, equipment: list[str] | None = None):
        default_equipment = equipment if equipment is not None else ["Projector", "Microphone", "Speakers", "Stage Lighting"]
        super().__init__(hall_id, name, capacity, default_equipment)

    def hall_type(self) -> str:
        return "Auditorium"


class HallManager:
    """Manages a collection of Hall objects and hall-level operations."""

    def __init__(self, halls: list[Hall] | None = None):
        self._halls: list[Hall] = list(halls) if halls else []

    def _next_id(self) -> int:
        return max((hall.hall_id for hall in self._halls), default=0) + 1

    def _name_exists(self, name: str, exclude_hall_id: int | None = None) -> bool:
        target = name.strip().lower()
        return any(
            hall.name.lower() == target and hall.hall_id != exclude_hall_id
            for hall in self._halls
        )

    def add_hall(
        self,
        name: str,
        capacity: int,
        equipment: list[str] | None = None,
        category: str = "seminar",
    ) -> Hall:
        if self._name_exists(name):
            raise ValueError(f"A hall named '{name.strip()}' already exists.")

        hall_id = self._next_id()
        normalized_category = category.strip().lower()

        if normalized_category == "conference":
            hall: Hall = ConferenceHall(hall_id, name, capacity, equipment)
        elif normalized_category == "auditorium":
            hall = Auditorium(hall_id, name, capacity, equipment)
        else:
            hall = SeminarHall(hall_id, name, capacity, equipment)

        self._halls.append(hall)
        return hall

    def get_hall_by_id(self, hall_id: int) -> Hall | None:
        for hall in self._halls:
            if hall.hall_id == hall_id:
                return hall
        return None

    def search_by_name(self, name: str) -> list[Hall]:
        query = name.strip().lower()
        if not query:
            return []
        return [hall for hall in self._halls if query in hall.name.lower()]

    def filter_by_capacity(self, min_capacity: int) -> list[Hall]:
        if not isinstance(min_capacity, int) or isinstance(min_capacity, bool) or min_capacity < 0:
            raise ValueError("Minimum capacity must be a non-negative integer.")
        return [hall for hall in self._halls if hall.capacity >= min_capacity]

    def filter_by_equipment(self, required_equipment: str | list[str]) -> list[Hall]:
        return [hall for hall in self._halls if hall.has_equipment(required_equipment)]

    def filter_by_criteria(
        self,
        min_capacity: int = 0,
        required_equipment: list[str] | None = None,
    ) -> list[Hall]:
        results = self.filter_by_capacity(min_capacity)
        if required_equipment:
            results = [hall for hall in results if hall.has_equipment(required_equipment)]
        return results

    def update_hall(
        self,
        hall_id: int,
        name: str | None = None,
        capacity: int | None = None,
        equipment: list[str] | None = None,
    ) -> Hall:
        hall = self.get_hall_by_id(hall_id)
        if hall is None:
            raise LookupError(f"Hall with ID {hall_id} not found.")

        if name is not None:
            if self._name_exists(name, exclude_hall_id=hall_id):
                raise ValueError(f"Another hall named '{name.strip()}' already exists.")
            hall.name = name

        if capacity is not None:
            hall.capacity = capacity

        if equipment is not None:
            hall.set_equipment(equipment)

        return hall

    def delete_hall(self, hall_id: int) -> Hall:
        hall = self.get_hall_by_id(hall_id)
        if hall is None:
            raise LookupError(f"Hall with ID {hall_id} not found.")
        self._halls.remove(hall)
        return hall

    def get_all_halls(self) -> list[Hall]:
        return list(self._halls)

    def sort_by_capacity(self, descending: bool = False) -> list[Hall]:
        return sorted(self._halls, key=lambda hall: hall.capacity, reverse=descending)

    def __len__(self) -> int:
        return len(self._halls)

    def __iter__(self):
        return iter(self._halls)

    def __str__(self) -> str:
        if not self._halls:
            return "No seminar halls registered."
        return "\n".join(str(hall) for hall in self._halls)


def create_default_hall_manager() -> HallManager:
    """Create a HallManager pre-populated with standard halls."""
    manager = HallManager()
    manager.add_hall("Seminar Hall A", 100, ["Projector", "Whiteboard", "Microphone"], "seminar")
    manager.add_hall("Seminar Hall B", 50, ["Projector", "Whiteboard"], "seminar")
    manager.add_hall("Conference Hall", 200, ["Projector", "Microphone", "Speakers", "Whiteboard"], "conference")
    manager.add_hall("Lecture Hall", 75, ["Projector", "Speakers"], "auditorium")
    return manager