from abc import ABC, abstractmethod
from datetime import datetime


class BaseEntity(ABC):

    @abstractmethod
    def validate(self):
        pass

    def to_dict(self):
        return {
            key: value
            for key, value in self.__dict__.items()
        }




class Reporter(BaseEntity):

    def __init__(self, id, name, email, team):
        self.id = id
        self.name = name
        self.email = email
        self.team = team

    # def validate(self):

    #     if not self.name or not self.name.strip():
    #         raise ValueError("Name cannot be empty")

    #     if not self.email or "@" not in self.email:
    #         raise ValueError("Invalid email")

    #     if not self.team or not self.team.strip():
    #         raise ValueError("Team cannot be empty")

    def validate(self):

        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Name cannot be empty")

        if not isinstance(self.email, str) or "@" not in self.email:
            raise ValueError("Invalid email")

        if not isinstance(self.team, str) or not self.team.strip():
            raise ValueError("Team cannot be empty")


reporter = Reporter(
    1,
    "John Smith",
    "john@example.com",
    "backend"
)

reporter.validate()


class Issue(BaseEntity):

    STATUSES = ["open", "in_progress", "resolved", "closed"]

    PRIORITIES = ["low", "medium", "high", "critical"]

    def __init__(
        self,
        id,
        title,
        description,
        status,
        priority,
        reporter_id,
        created_at=None
    ):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.reporter_id = reporter_id
        self.created_at = created_at or datetime.now().isoformat(
            timespec="seconds"
        )

    # def validate(self):

    #     if not self.title or not self.title.strip():
    #         raise ValueError("Title cannot be empty")

    #     if self.status not in self.STATUSES:
    #         raise ValueError("Invalid status")

    #     if self.priority not in self.PRIORITIES:
    #         raise ValueError("Invalid priority")

    #     if not isinstance(self.reporter_id, int) or self.reporter_id <= 0:
    #         raise ValueError("Invalid reporter ID")


    def validate(self):

        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Title cannot be empty")

        if not isinstance(self.status, str) or self.status not in self.STATUSES:
            raise ValueError("Invalid status")

        if not isinstance(self.priority, str) or self.priority not in self.PRIORITIES:
            raise ValueError("Invalid priority")

        if (
            isinstance(self.reporter_id, bool)
            or not isinstance(self.reporter_id, int)
            or self.reporter_id <= 0
        ):
            raise ValueError("Invalid reporter ID")

        if not isinstance(self.description, str):
            raise ValueError("Description must be a string")

    def describe(self):
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):

    def describe(self):
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):

    def describe(self):
        return f"{self.title} — low priority, handle when free"

issue = CriticalIssue(
    1,
    "Login failure",
    "Login fails on iOS",
    "open",
    "critical",
    1
)

print(issue.describe())