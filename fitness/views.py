from django.shortcuts import render
from django.http import JsonResponse


def fitform_optimizer(request):

    context = {}

    if request.method == "POST":
        try:
            weight = float(request.POST.get("weight"))         # kg
            height = float(request.POST.get("height"))         # cm
            age = int(request.POST.get("age"))                 # years
            gender = request.POST.get("gender", "Male")
            fitness_goal = request.POST.get("fitness_goal", "Weight Loss")
        except (TypeError, ValueError):
            context["error"] = "Please provide valid numeric values for weight, height and age."
            return render(request, "fitform.html", context)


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
        else:  # Weight Gain
            target_calories = maintenance_calories + 350
            cardio_plan = {
                "burn_goal": 150,
                "activity": "Walk 4k steps for cardiovascular health",
                "headline": "Burn ~150 kcal/day",
            }

        # --- Weekly workout split ---
        weekly_workout = [
            {"day": "Mon", "focus": "Push Day",                "muscles": "Chest, Shoulders, Triceps"},
            {"day": "Tue", "focus": "Pull Day",                "muscles": "Back, Biceps"},
            {"day": "Wed", "focus": "Leg Day",                 "muscles": "Quads, Hamstrings, Calves"},
            {"day": "Thu", "focus": "Active Recovery",         "muscles": "Light Walking / Stretching"},
            {"day": "Fri", "focus": "Upper Body Hypertrophy",  "muscles": "Chest, Back, Arms (high reps)"},
            {"day": "Sat", "focus": "Lower Body Hypertrophy",  "muscles": "Glutes, Quads, Hamstrings (high reps)"},
            {"day": "Sun", "focus": "Rest Day",                "muscles": "Full recovery, hydration, mobility"},
        ]

        context.update({
            "submitted": True,
            "inputs": {
                "weight": weight, "height": height, "age": age,
                "gender": gender, "fitness_goal": fitness_goal,
            },
            "bmr": round(bmr),
            "maintenance_calories": round(maintenance_calories),
            "target_calories": round(target_calories),
            "cardio_plan": cardio_plan,
            "weekly_workout": weekly_workout,
        })

    return render(request, "fitform.html", context)
