
import pandas as pd
from pathlib import Path
from datetime import datetime
from html import escape


def generate_report(results):

    project_folder = Path(__file__).parent

    report_folder = project_folder / "reports"

    report_folder.mkdir(exist_ok=True)

    # Convert results into DataFrame
    df = pd.DataFrame(results)

    # Generate CSV report
    csv_path = report_folder / "test_results.csv"

    df.to_csv(csv_path, index=False)

    # Generate JSON report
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

    success_rate = (
        round((passed / total) * 100, 2)
        if total > 0 else 0
    )

    execution_time = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    # Create HTML table rows
    table_rows = ""

    for result in results:

        status = result["status"]

        if status == "PASS":
            status_class = "pass"
        else:
            status_class = "fail"

        screenshot = result.get("screenshot", "")

        if screenshot:

            screenshot_html = f"""
                <a href="{escape(screenshot)}" target="_blank">
                    <img src="{escape(screenshot)}"
                         class="screenshot"
                         alt="Failed test screenshot">
                </a>
            """

        else:

            screenshot_html = "Not required"

        table_rows += f"""
        <tr>
            <td>{escape(str(result['test_id']))}</td>

            <td>{escape(str(result['test_name']))}</td>

            <td>{escape(str(result['expected_result']))}</td>

            <td>{escape(str(result['actual_result']))}</td>

            <td>{escape(str(result['submission_prevented']))}</td>

            <td>
                <span class="badge {status_class}">
                    {escape(status)}
                </span>
            </td>

            <td>{screenshot_html}</td>
        </tr>
        """

    # HTML report content
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">

    <head>

        <meta charset="UTF-8">

        <title>Automated Form Validation Test Report</title>

        <style>

            body {{
                font-family: Arial, sans-serif;
                background: #f4f6f9;
                padding: 25px;
            }}

            .container {{
                max-width: 1400px;
                margin: auto;
            }}

            h1 {{
                text-align: center;
                color: #243447;
            }}

            .date {{
                text-align: center;
                color: #666;
            }}

            .summary {{
                display: flex;
                gap: 15px;
                margin: 30px 0;
                flex-wrap: wrap;
            }}

            .card {{
                background: white;
                padding: 20px;
                flex: 1;
                min-width: 150px;
                text-align: center;
                border-radius: 8px;
                box-shadow: 0 2px 6px #ddd;
            }}

            .card h2 {{
                margin: 5px;
                font-size: 30px;
            }}

            .total {{
                color: #2563eb;
            }}

            .passed {{
                color: #16a34a;
            }}

            .failed {{
                color: #dc2626;
            }}

            .rate {{
                color: #7c3aed;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                background: white;
                margin-top: 20px;
            }}

            th, td {{
                border: 1px solid #ddd;
                padding: 12px;
                text-align: center;
            }}

            th {{
                background: #243447;
                color: white;
            }}

            tr:nth-child(even) {{
                background: #f2f5f8;
            }}

            .badge {{
                padding: 6px 12px;
                border-radius: 5px;
                color: white;
                font-weight: bold;
            }}

            .pass {{
                background: #16a34a;
            }}

            .fail {{
                background: #dc2626;
            }}

            .screenshot {{
                width: 150px;
                border-radius: 5px;
                cursor: pointer;
            }}

            footer {{
                text-align: center;
                margin-top: 30px;
                color: #777;
            }}

        </style>

    </head>

    <body>

    <div class="container">

        <h1>Automated Form Validation Test Report</h1>

        <p class="date">
            Execution Date: {execution_time}
        </p>

        <div class="summary">

            <div class="card">
                <h2 class="total">{total}</h2>
                <p>Total Test Cases</p>
            </div>

            <div class="card">
                <h2 class="passed">{passed}</h2>
                <p>Passed Tests</p>
            </div>

            <div class="card">
                <h2 class="failed">{failed}</h2>
                <p>Failed Tests</p>
            </div>

            <div class="card">
                <h2 class="rate">{success_rate}%</h2>
                <p>Success Rate</p>
            </div>

        </div>

        <h2>Test Execution Details</h2>

        <table>

            <thead>

                <tr>
                    <th>Test ID</th>
                    <th>Test Name</th>
                    <th>Expected Result</th>
                    <th>Actual Result</th>
                    <th>Submission Prevented</th>
                    <th>Status</th>
                    <th>Screenshot</th>
                </tr>

            </thead>

            <tbody>

                {table_rows}

            </tbody>

        </table>

        <footer>
            Automated Form Validation Tester |
            Generated using Python and Playwright
        </footer>

    </div>

    </body>

    </html>
    """

    # Save HTML report
    html_path = report_folder / "test_report.html"

    with open(html_path, "w", encoding="utf-8") as file:

        file.write(html_content)

    # Console summary
    print("\n" + "=" * 45)

    print("       TEST EXECUTION SUMMARY")

    print("=" * 45)

    print("Total Test Cases :", total)

    print("Passed           :", passed)

    print("Failed           :", failed)

    print("Success Rate     :", success_rate, "%")

    print("=" * 45)

    print("\nReports Generated:")

    print("CSV  :", csv_path)

    print("JSON :", json_path)

    print("HTML :", html_path)
