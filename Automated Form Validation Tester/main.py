
from test_cases import test_cases
from test_runner import execute_tests
from report_generator import generate_report


def main():

    print("=" * 50)
    print("     AUTOMATED FORM VALIDATION TESTER")
    print("=" * 50)

    print("\nTotal Test Cases:", len(test_cases))

    # Execute all test cases
    results = execute_tests(test_cases)

    # Generate reports
    generate_report(results)

    print("\nTesting Completed!")


if __name__ == "__main__":
    main()
