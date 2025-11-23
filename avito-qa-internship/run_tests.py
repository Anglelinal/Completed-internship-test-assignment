import subprocess
import sys


def run_tests() -> int:
    """
    Запуск автотестов для микросервиса объявлений Avito.

    - Запускает pytest c генерацией HTML-отчёта test_report.html
    - Ничего не трогает в BUGS.md (баги описываются вручную)
    """
    print("Запуск тестов микросервиса объявлений Avito...")

    cmd = [
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "--html=test_report.html",
        "--self-contained-html",
    ]

    result = subprocess.run(cmd, check=False)

    if result.returncode == 0:
        print("Все тесты прошли успешно (pytest exit code 0).")
        print("Если есть известные баги сервиса, они описываются вручную в BUGS.md.")
    else:
        print(f"Есть упавшие тесты. Код возврата pytest: {result.returncode}")

    print("HTML-отчёт сохранён в test_report.html")
    return result.returncode


if __name__ == "__main__":
    sys.exit(run_tests())
