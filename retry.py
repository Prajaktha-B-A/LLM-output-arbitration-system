from typing import Callable, TypeVar


T = TypeVar("T")


def run_with_retry(
    function: Callable[[], T],
    retries: int = 2,
) -> T:
    """
    Execute a function and retry it if it fails.

    retries=2 means:
    first attempt + 2 retries = 3 total attempts.
    """

    last_error = None

    for attempt in range(retries + 1):
        try:
            return function()

        except Exception as error:
            last_error = error

            print(
                f"Attempt {attempt + 1} failed: {error}"
            )

    raise RuntimeError(
        f"Function failed after {retries + 1} attempts."
    ) from last_error


def run_with_fallback(
    function: Callable[[], T],
    fallback: Callable[[Exception], T],
    retries: int = 2,
) -> T:
    """
    Try a function with retries.

    If all attempts fail, execute the fallback function
    instead of stopping the application.
    """

    try:
        return run_with_retry(
            function,
            retries=retries,
        )

    except Exception as error:
        print(
            f"All retry attempts failed. "
            f"Using fallback: {error}"
        )

        return fallback(error)