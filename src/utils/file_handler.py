"""File handling utilities for CSV and Excel files."""

from typing import List
import pandas as pd
import io
import re


def is_url_like(value: str) -> bool:
    """
    Check if a string looks like a URL.

    Args:
        value: String to check

    Returns:
        True if value looks like a URL
    """
    if not isinstance(value, str):
        return False

    # Simple URL pattern matching
    url_pattern = r'^https?://'
    return bool(re.match(url_pattern, value.strip(), re.IGNORECASE))


def extract_urls_from_csv(file) -> List[str]:
    """
    Extract URLs from a CSV file.

    Args:
        file: Uploaded file object (from Streamlit)

    Returns:
        List of URL strings found in the file
    """
    urls = []

    try:
        # Read CSV with pandas
        df = pd.read_csv(file)

        # Search all columns for URL-like content
        for column in df.columns:
            for value in df[column].dropna():
                if is_url_like(str(value)):
                    urls.append(str(value).strip())

        # If no URLs found in any column, try reading first column as plain text
        if not urls:
            file.seek(0)
            df = pd.read_csv(file, header=None)
            for value in df[0].dropna():
                if is_url_like(str(value)):
                    urls.append(str(value).strip())

    except Exception as e:
        raise ValueError(f"Error parsing CSV file: {str(e)}")

    return urls


def extract_urls_from_excel(file) -> List[str]:
    """
    Extract URLs from an Excel file.

    Args:
        file: Uploaded file object (from Streamlit)

    Returns:
        List of URL strings found in the file
    """
    urls = []

    try:
        # Read all sheets from Excel
        excel_file = pd.ExcelFile(file)

        # Iterate through all sheets
        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(excel_file, sheet_name=sheet_name)

            # Search all columns for URL-like content
            for column in df.columns:
                for value in df[column].dropna():
                    if is_url_like(str(value)):
                        urls.append(str(value).strip())

        # If no URLs found, try reading first sheet's first column as plain text
        if not urls:
            file.seek(0)
            df = pd.read_excel(file, header=None)
            for value in df[0].dropna():
                if is_url_like(str(value)):
                    urls.append(str(value).strip())

    except Exception as e:
        raise ValueError(f"Error parsing Excel file: {str(e)}")

    return urls


def parse_file(uploaded_file) -> List[str]:
    """
    Parse an uploaded file and extract URLs.
    Auto-detects file type (CSV or Excel) from extension.

    Args:
        uploaded_file: Uploaded file object from Streamlit

    Returns:
        List of URL strings extracted from the file

    Raises:
        ValueError: If file type is unsupported or parsing fails
    """
    if uploaded_file is None:
        raise ValueError("No file provided")

    # Get file extension
    file_name = uploaded_file.name.lower()

    if file_name.endswith('.csv'):
        return extract_urls_from_csv(uploaded_file)
    elif file_name.endswith(('.xlsx', '.xls')):
        return extract_urls_from_excel(uploaded_file)
    else:
        raise ValueError(
            f"Unsupported file type: {file_name}. "
            "Please upload a CSV or Excel (.xlsx, .xls) file."
        )


def get_file_info(uploaded_file) -> dict:
    """
    Get information about an uploaded file.

    Args:
        uploaded_file: Uploaded file object from Streamlit

    Returns:
        Dictionary with file information
    """
    if uploaded_file is None:
        return {}

    return {
        'name': uploaded_file.name,
        'size': uploaded_file.size,
        'type': uploaded_file.type
    }
