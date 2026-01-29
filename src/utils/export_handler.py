"""Export utilities for generating CSV and Excel reports."""

from typing import List, Dict
import pandas as pd
import io
from datetime import datetime

from src.config.settings import (
    EXCEL_SHEET_DATA,
    EXCEL_SHEET_ERRORS
)


def generate_csv(data: List[Dict]) -> bytes:
    """
    Generate a CSV file from backlink data.

    Args:
        data: List of dictionaries containing backlink metrics

    Returns:
        CSV file content as bytes
    """
    if not data:
        # Return empty CSV with headers
        df = pd.DataFrame(columns=[
            'URL',
            'Referring Domains',
            'Total Backlinks',
            'Dofollow Backlinks',
            'Nofollow Backlinks',
            'Referring Pages',
            'Domain Rank',
            'Timestamp'
        ])
    else:
        df = pd.DataFrame(data)

    # Convert to CSV
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)

    return csv_buffer.getvalue().encode('utf-8')


def generate_excel(data: List[Dict], errors: List[Dict]) -> bytes:
    """
    Generate an Excel file with multiple sheets (data and errors).

    Args:
        data: List of dictionaries containing backlink metrics
        errors: List of dictionaries containing error information

    Returns:
        Excel file content as bytes
    """
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Sheet 1: Backlinks Summary
        if data:
            df_data = pd.DataFrame(data)
        else:
            df_data = pd.DataFrame(columns=[
                'URL',
                'Referring Domains',
                'Total Backlinks',
                'Dofollow Backlinks',
                'Nofollow Backlinks',
                'Referring Pages',
                'Domain Rank',
                'Timestamp'
            ])

        df_data.to_excel(writer, sheet_name=EXCEL_SHEET_DATA, index=False)

        # Auto-adjust column widths for data sheet
        worksheet_data = writer.sheets[EXCEL_SHEET_DATA]
        for idx, col in enumerate(df_data.columns):
            max_length = max(
                df_data[col].astype(str).apply(len).max(),
                len(col)
            ) + 2
            worksheet_data.column_dimensions[chr(65 + idx)].width = min(max_length, 50)

        # Sheet 2: Errors
        if errors:
            df_errors = pd.DataFrame(errors)
        else:
            df_errors = pd.DataFrame(columns=['URL', 'Error', 'Timestamp'])

        df_errors.to_excel(writer, sheet_name=EXCEL_SHEET_ERRORS, index=False)

        # Auto-adjust column widths for errors sheet
        worksheet_errors = writer.sheets[EXCEL_SHEET_ERRORS]
        for idx, col in enumerate(df_errors.columns):
            max_length = max(
                df_errors[col].astype(str).apply(len).max() if len(df_errors) > 0 else 0,
                len(col)
            ) + 2
            worksheet_errors.column_dimensions[chr(65 + idx)].width = min(max_length, 50)

    output.seek(0)
    return output.getvalue()


def format_data_for_export(results: List[Dict]) -> List[Dict]:
    """
    Format raw API results for export.

    Args:
        results: List of raw result dictionaries

    Returns:
        List of formatted dictionaries ready for export
    """
    formatted = []

    for result in results:
        formatted.append({
            'URL': result.get('url', ''),
            'Referring Domains': result.get('referring_domains', 0),
            'Total Backlinks': result.get('total_backlinks', 0),
            'Dofollow Backlinks': result.get('dofollow_backlinks', 0),
            'Nofollow Backlinks': result.get('nofollow_backlinks', 0),
            'Referring Pages': result.get('referring_pages', 0),
            'Domain Rank': result.get('domain_rank', 'N/A'),
            'Timestamp': result.get('timestamp', datetime.now().isoformat())
        })

    return formatted


def format_errors_for_export(errors: List[Dict]) -> List[Dict]:
    """
    Format error data for export.

    Args:
        errors: List of error dictionaries

    Returns:
        List of formatted error dictionaries
    """
    formatted = []

    for error in errors:
        formatted.append({
            'URL': error.get('url', ''),
            'Error': error.get('error', 'Unknown error'),
            'Timestamp': error.get('timestamp', datetime.now().isoformat())
        })

    return formatted


def generate_summary_text(results: List[Dict], errors: List[Dict]) -> str:
    """
    Generate a text summary of the processing results.

    Args:
        results: List of successful results
        errors: List of errors

    Returns:
        Formatted summary text
    """
    total_processed = len(results) + len(errors)
    success_rate = (len(results) / total_processed * 100) if total_processed > 0 else 0

    summary = f"""
## Processing Summary

**Total URLs Processed:** {total_processed}
**Successful:** {len(results)} ({success_rate:.1f}%)
**Failed:** {len(errors)} ({100 - success_rate:.1f}%)

---

### Top Metrics
"""

    if results:
        # Sort by referring domains
        sorted_results = sorted(
            results,
            key=lambda x: x.get('referring_domains', 0),
            reverse=True
        )[:5]

        summary += "\n**Top 5 by Referring Domains:**\n"
        for i, result in enumerate(sorted_results, 1):
            summary += f"{i}. {result.get('url', 'N/A')} - {result.get('referring_domains', 0)} domains\n"

    return summary
