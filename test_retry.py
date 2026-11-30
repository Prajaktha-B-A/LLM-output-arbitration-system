from app.utils.retry import run_with_fallback


def permanently_failing_function():
    raise ValueError("Critic API unavailable")


def fallback_function(error):
    return {
        "status": "degraded",
        "reason": str(error),
    }


result = run_with_fallback(
    permanently_failing_function,
    fallback_function,
    retries=2,
)

print("\n--- FALLBACK TEST ---")
print("Status:", result["status"])
print("Reason:", result["reason"])
print("Fallback mechanism: OK")