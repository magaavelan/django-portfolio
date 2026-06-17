import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def api_fitform(request):
    """POST JSON -> Robo-calorie optimization response.

    Expects JSON payload:
      {
        "weight": number,
        "height": number,
        "age": number,
        "gender": "Male"|"Female",
        "fitness_goal": "Weight Loss"|"Weight Gain"
      }

    Returns JSON consumed by templates/fitform.html:
      {
        "status": "success",
        "target_calories": number,
        "cardio_plan": {"burn_goal": number, "activity": string, "headline": string},
        "weekly_workout": [{"day": string, "focus": string, "muscles": string}, ...]
      }
    """

    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required"}, status=405)

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
        weight = float(payload.get("weight"))
        height = float(payload.get("height"))
        age = int(payload.get("age"))
        gender = payload.get("gender")
        fitness_goal = payload.get("fitness_goal")
    except Exception:
        return JsonResponse({"status": "error", "message": "Invalid JSON payload"}, status=400)

    if gender not in {"Male", "Female"} or fitness_goal not in {"Weight Loss", "Weight Gain"}:
        return JsonResponse(
            {"status": "error", "message": "Invalid gender or fitness_goal"},
            status=400,
        )

    # --- Mifflin-St Jeor BMR ---
    if gender == "Male":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161

    # Moderate activity multiplier
    activity_multiplier = 1.375
    maintenance_calories = bmr * activity_multiplier

    # --- Goal adjustments ---
    if fitness_goal == "Weight Loss":
        target_calories = maintenance_calories - 500
        cardio_plan = {
            "burn_goal": 400,
            "activity": "Walk 7k steps + Cycle 30 mins",
            "headline": "Burn ~400 kcal/day",
        }
    else:
        target_calories = maintenance_calories + 350
        cardio_plan = {
            "burn_goal": 150,
            "activity": "Walk 4k steps for cardiovascular health",
            "headline": "Burn ~150 kcal/day",
        }

    weekly_workout = [
        {"day": "Mon", "focus": "Push Day", "muscles": "Chest, Shoulders, Triceps"},
        {"day": "Tue", "focus": "Pull Day", "muscles": "Back, Biceps"},
        {"day": "Wed", "focus": "Leg Day", "muscles": "Quads, Hamstrings, Calves"},
        {"day": "Thu", "focus": "Active Recovery", "muscles": "Light Walking / Stretching"},
        {"day": "Fri", "focus": "Upper Body Hypertrophy", "muscles": "Chest, Back, Arms (high reps)"},
        {"day": "Sat", "focus": "Lower Body Hypertrophy", "muscles": "Glutes, Quads, Hamstrings (high reps)"},
        {"day": "Sun", "focus": "Rest Day", "muscles": "Full recovery, hydration, mobility"},
    ]

    return JsonResponse(
        {
            "status": "success",
            "target_calories": round(target_calories),
            "cardio_plan": cardio_plan,
            "weekly_workout": weekly_workout,
        }
    )

