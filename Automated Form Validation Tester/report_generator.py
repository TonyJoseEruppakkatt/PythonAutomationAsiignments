
import pandas as pd
from pathlib import Path


def generate_report(results):

    # Create reports folder
    report_folder = Path(__file__).parent / "reports"

    report_folder.mkdir(exist_ok=True)

    # Convert results into DataFrame
    df = pd.DataFrame(results)

    # Save CSV report
    csv_path = report_folder / "test_results.csv"

    df.to_csv(csv_path, index=False)

    # Save JSON report
    json_path = report_folder / "test_results.json"

    df.to_json(
        json_path,
        orient="records",
        indent=4
    )

    # Calculate summary
    total = len(results)

    passed = sum(
        1 for result in results
        if result["status"] == "PASS"
    )

    failed = total - passed

    print("\n" + "=" * 45)
    print("          TEST EXECUTION SUMMARY")
    print("=" * 45)

    print("Total Test Cases :", total)
    print("Passed           :", passed)
    print("Failed           :", failed)

    if total > 0:
        print("Success Rate     :", round(passed / total * 100, 2), "%")

    print("=" * 45)

    print("\nReports Generated:")
    print(csv_path)
    print(json_path)
