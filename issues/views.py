import json

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

# from .models import Reporter
# from .storage import load_reporters, save_reporters
from .models import (Reporter, Issue, CriticalIssue, LowPriorityIssue)
from .storage import (load_reporters, save_reporters, load_issues, save_issues)

@csrf_exempt
@require_http_methods(["GET", "POST"])
def reporters_api(request):

    # POST: Create a new reporter
    if request.method == "POST":

        # Read JSON request body
        try:
            data = json.loads(request.body)

        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse(
                {"error": "Invalid JSON body"},
                status=400
            )

        # Ensure request body is a JSON object
        if not isinstance(data, dict):
            return JsonResponse(
                {"error": "Request body must be a JSON object"},
                status=400
            )

        # Check required fields
        required_fields = ["id", "name", "email", "team"]

        missing_fields = [
            field for field in required_fields
            if field not in data
        ]

        if missing_fields:
            return JsonResponse(
                {
                    "error": f"Missing required fields: {', '.join(missing_fields)}"
                },
                status=400
            )

        # Validate ID
        reporter_id = data["id"]

        if (
            isinstance(reporter_id, bool)
            or not isinstance(reporter_id, int)
            or reporter_id <= 0
        ):
            return JsonResponse(
                {"error": "Reporter ID must be a positive integer"},
                status=400
            )

        # Load existing reporters
        reporters = load_reporters()

        # Prevent duplicate IDs
        if any(r.get("id") == reporter_id for r in reporters):
            return JsonResponse(
                {"error": "Reporter ID already exists"},
                status=400
            )

        # Create Reporter object
        reporter = Reporter(
            id=reporter_id,
            name=data["name"],
            email=data["email"],
            team=data["team"]
        )

        # Validate reporter
        try:
            reporter.validate()

        except ValueError as error:
            return JsonResponse(
                {"error": str(error)},
                status=400
            )

        # Convert object into dictionary
        reporter_data = reporter.to_dict()

        # Save reporter
        reporters.append(reporter_data)

        save_reporters(reporters)

        return JsonResponse(
            reporter_data,
            status=201
        )

    # GET: Retrieve reporters
    elif request.method == "GET":

        reporters = load_reporters()

        reporter_id = request.GET.get("id")

        # Return all reporters if ID is not provided
        if reporter_id is None:
            return JsonResponse(
                reporters,
                safe=False,
                status=200
            )

        # Validate query parameter
        try:
            reporter_id = int(reporter_id)

        except ValueError:
            return JsonResponse(
                {"error": "Reporter ID must be an integer"},
                status=400
            )

        if reporter_id <= 0:
            return JsonResponse(
                {"error": "Reporter ID must be a positive integer"},
                status=400
            )

        # Find reporter by ID
        for reporter in reporters:

            if reporter.get("id") == reporter_id:
                return JsonResponse(
                    reporter,
                    status=200
                )

        # Reporter not found
        return JsonResponse(
            {"error": "Reporter not found"},
            status=404
        )


@csrf_exempt
@require_http_methods(["GET", "POST"])
def issues_api(request):

    # ==========================================
    # POST: CREATE A NEW ISSUE
    # ==========================================

    if request.method == "POST":

        # Read request body
        try:
            data = json.loads(request.body)

        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse(
                {"error": "Invalid JSON body"},
                status=400
            )

        # Check JSON object
        if not isinstance(data, dict):
            return JsonResponse(
                {"error": "Request body must be a JSON object"},
                status=400
            )

        # Check required fields
        required_fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "reporter_id"
        ]

        missing_fields = [
            field for field in required_fields
            if field not in data
        ]

        if missing_fields:
            return JsonResponse(
                {
                    "error": f"Missing required fields: {', '.join(missing_fields)}"
                },
                status=400
            )

        # Validate issue ID
        issue_id = data["id"]

        if (
            isinstance(issue_id, bool)
            or not isinstance(issue_id, int)
            or issue_id <= 0
        ):
            return JsonResponse(
                {"error": "Issue ID must be a positive integer"},
                status=400
            )

        # Validate reporter ID
        reporter_id = data["reporter_id"]

        if (
            isinstance(reporter_id, bool)
            or not isinstance(reporter_id, int)
            or reporter_id <= 0
        ):
            return JsonResponse(
                {"error": "Invalid reporter ID"},
                status=400
            )

        # Load existing issues
        issues = load_issues()

        # Prevent duplicate issue IDs
        if any(issue.get("id") == issue_id for issue in issues):
            return JsonResponse(
                {"error": "Issue ID already exists"},
                status=400
            )

        # Verify reporter exists
        reporters = load_reporters()

        reporter_exists = any(
            reporter.get("id") == reporter_id
            for reporter in reporters
        )

        if not reporter_exists:
            return JsonResponse(
                {"error": "Reporter not found"},
                status=400
            )

        # Select appropriate class based on priority
        if data["priority"] == "critical":

            issue = CriticalIssue(
                issue_id,
                data["title"],
                data["description"],
                data["status"],
                data["priority"],
                reporter_id
            )

        elif data["priority"] == "low":

            issue = LowPriorityIssue(
                issue_id,
                data["title"],
                data["description"],
                data["status"],
                data["priority"],
                reporter_id
            )

        else:

            issue = Issue(
                issue_id,
                data["title"],
                data["description"],
                data["status"],
                data["priority"],
                reporter_id
            )

        # Validate issue
        try:
            issue.validate()

        except ValueError as error:
            return JsonResponse(
                {"error": str(error)},
                status=400
            )

        # Convert object into dictionary
        response_data = issue.to_dict()

        # Add description message using polymorphism
        response_data["message"] = issue.describe()

        # Save issue without the additional response message
        stored_issue = issue.to_dict()

        issues.append(stored_issue)

        save_issues(issues)

        return JsonResponse(
            response_data,
            status=201
        )

    # ==========================================
    # GET: RETRIEVE ISSUES
    # ==========================================

    elif request.method == "GET":

        issues = load_issues()

        issue_id = request.GET.get("id")
        status = request.GET.get("status")

        # GET ISSUE BY ID
        if issue_id is not None:

            try:
                issue_id = int(issue_id)

            except ValueError:
                return JsonResponse(
                    {"error": "Issue ID must be an integer"},
                    status=400
                )

            if issue_id <= 0:
                return JsonResponse(
                    {"error": "Issue ID must be a positive integer"},
                    status=400
                )

            for issue in issues:

                if issue.get("id") == issue_id:
                    return JsonResponse(
                        issue,
                        status=200
                    )

            return JsonResponse(
                {"error": "Issue not found"},
                status=404
            )

        # FILTER ISSUES BY STATUS
        if status is not None:

            if status not in Issue.STATUSES:
                return JsonResponse(
                    {"error": "Invalid status"},
                    status=400
                )

            filtered_issues = [
                issue for issue in issues
                if issue.get("status") == status
            ]

            return JsonResponse(
                filtered_issues,
                safe=False,
                status=200
            )

        # GET ALL ISSUES
        return JsonResponse(
            issues,
            safe=False,
            status=200
        )