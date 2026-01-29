"""Configuration settings for Backlinks Profile Agent."""

# DataForSEO API Configuration
DATAFORSEO_API_ENDPOINT = "https://api.dataforseo.com/v3/backlinks/summary/live"
DATAFORSEO_API_TIMEOUT = 30  # seconds

# Rate Limiting
RATE_LIMIT_PER_MINUTE = 2000
MAX_CONCURRENT_REQUESTS = 30
BATCH_THRESHOLD = 2000  # Switch to batch mode at this URL count

# Request Configuration
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds (will be multiplied for exponential backoff)
REQUEST_DELAY = 0.03  # seconds between sequential requests (2000/min = 0.03s)

# Cost Estimation (update with actual DataForSEO pricing)
DEFAULT_COST_PER_REQUEST = 0.001  # Default cost in USD

# Export Configuration
CSV_FILENAME = "backlinks_report.csv"
EXCEL_FILENAME = "backlinks_report.xlsx"
EXCEL_SHEET_DATA = "Backlinks Summary"
EXCEL_SHEET_ERRORS = "Errors"

# UI Configuration
MAX_PREVIEW_URLS = 5  # Number of URLs to preview before processing
PROGRESS_UPDATE_FREQUENCY = 10  # Update progress every N requests in batch mode

# Validation
URL_SCHEMES = ["http", "https"]
MAX_URL_LENGTH = 2048
