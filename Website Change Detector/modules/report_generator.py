import csv

from html import escape
from pathlib import Path


def generate_reports(changes, report_dir):

    report_dir = Path(report_dir)

    report_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    csv_path = report_dir / "change_report.csv"

    html_path = report_dir / "change_report.html"

    # Generate CSV report

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Website",
            "URL",
            "Detected At",
            "Important",
            "Old Content",
            "New Content"
        ])

        for change in changes:

            writer.writerow([
                change["website"],
                change["url"],
                change["detected_at"],
                change["important"],
                " | ".join(change["old_content"]),
                " | ".join(change["new_content"])
            ])

    # Generate HTML report

    rows = []

    for change in changes:

        old_content = escape(
            "\n".join(change["old_content"])
        )

        new_content = escape(
            "\n".join(change["new_content"])
        )

        website = escape(change["website"])

        url = escape(change["url"], quote=True)

        detected_at = escape(change["detected_at"])

        important = "Yes" if change["important"] else "No"

        rows.append(f"""
        <tr>
            <td>{website}</td>

            <td>
                <a href="{url}">{url}</a>
            </td>

            <td>{detected_at}</td>

            <td>{important}</td>

            <td><pre>{old_content}</pre></td>

            <td><pre>{new_content}</pre></td>
        </tr>
        """)

    html_content = f"""
    <!DOCTYPE html>

    <html>

    <head>

        <title>Website Change Report</title>

        <style>

            body {{
                font-family: Arial;
                margin: 30px;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
            }}

            th, td {{
                border: 1px solid #cccccc;
                padding: 10px;
                text-align: left;
                vertical-align: top;
            }}

            th {{
                background-color: #eeeeee;
            }}

            pre {{
                white-space: pre-wrap;
                overflow-wrap: anywhere;
            }}

        </style>

    </head>

    <body>

        <h1>Website Change Detector Report</h1>

        <h3>Total Changes: {len(changes)}</h3>

        <table>

            <tr>
                <th>Website</th>
                <th>URL</th>
                <th>Detected At</th>
                <th>Important</th>
                <th>Old Content</th>
                <th>New Content</th>
            </tr>

            {''.join(rows)}

        </table>

    </body>

    </html>
    """

    with open(
        html_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(html_content)

    print("CSV report generated.")
    print("HTML report generated.")