# 🔗 Backlinks Profile Agent

A Streamlit-based Python application that fetches backlink data from DataForSEO API for multiple URLs and exports the results in CSV and Excel formats.

## 🎯 Features

- **File Upload**: Support for CSV and Excel files (.csv, .xlsx, .xls)
- **URL Validation**: Automatic validation, normalization, and duplicate removal
- **Cost Estimation**: Preview estimated API costs before processing
- **Smart Processing**:
  - Sequential mode for small batches (<2000 URLs)
  - Batch mode with concurrency for large batches (≥2000 URLs)
- **Real-time Progress**: Live progress bar with status updates
- **Error Handling**: Skip-and-continue approach with detailed error reporting
- **Dual Export**: Download results in both CSV and Excel formats
- **No Reset on Download**: Results persist after export

## 📊 Metrics Collected

### Core Metrics
- Total referring domains
- Total backlinks
- Dofollow backlinks count
- Nofollow backlinks count
- Referring pages

### Domain Authority Metrics
- Domain rank
- Trust flow / Citation flow equivalents
- Spam score (if available)
- Domain rating

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- DataForSEO API credentials ([Get API key](https://dataforseo.com/))
- Streamlit Cloud account (for deployment)

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/SEOptimize-LLC/Backlink-Data-Fetcher.git
   cd Backlink-Data-Fetcher
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure secrets**
   - Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
   - Add your DataForSEO credentials:
     ```toml
     [dataforseo]
     username = "your_username"
     password = "your_password"
     cost_per_request = 0.001
     ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

6. **Open your browser** to `http://localhost:8501`

## ☁️ Deployment to Streamlit Cloud

1. **Push code to GitHub** (already configured in this repo)

2. **Go to [Streamlit Cloud](https://streamlit.io/cloud)**

3. **Create a new app**
   - Repository: `SEOptimize-LLC/Backlink-Data-Fetcher`
   - Branch: `main`
   - Main file: `app.py`

4. **Configure secrets** in App Settings → Secrets:
   ```toml
   [dataforseo]
   username = "your_actual_username"
   password = "your_actual_password"
   cost_per_request = 0.001
   ```

5. **Deploy** and your app will be live!

## 📝 Usage Instructions

### 1. Prepare Your Input File

Create a CSV or Excel file with URLs. Example:

**CSV format:**
```csv
URL
https://example.com
https://another-site.com
https://third-website.com
```

**Excel format:**
| URL |
|-----|
| https://example.com |
| https://another-site.com |

### 2. Upload and Validate

- Upload your file using the file uploader
- Review validation results (valid/invalid/duplicates)
- Preview the first 5 URLs to be processed

### 3. Check Cost Estimate

- View the estimated API cost before processing
- Cost is calculated as: `number_of_urls × cost_per_request`

### 4. Start Processing

- Click "Start Processing" button
- Monitor real-time progress with the progress bar
- Wait for processing to complete

### 5. Download Results

- Download CSV for quick viewing in Excel/Google Sheets
- Download Excel for detailed report with errors sheet

## 🏗️ Project Structure

```
backlinks-profile-agent/
├── app.py                          # Main Streamlit application
├── src/
│   ├── api/
│   │   └── dataforseo_client.py    # DataForSEO API client
│   ├── services/
│   │   └── backlink_analyzer.py    # Business logic
│   ├── utils/
│   │   ├── file_handler.py         # File parsing
│   │   ├── export_handler.py       # Export generation
│   │   └── validator.py            # URL validation
│   └── config/
│       └── settings.py             # Configuration
├── .streamlit/
│   ├── config.toml                 # UI configuration
│   └── secrets.toml.example        # Secrets template
├── requirements.txt                # Dependencies
└── README.md                       # This file
```

## ⚙️ Configuration

### Rate Limits

The application respects DataForSEO API rate limits:
- **Rate limit**: 2000 requests per minute
- **Concurrent requests**: Max 30 simultaneous

Configuration in `src/config/settings.py`:
```python
RATE_LIMIT_PER_MINUTE = 2000
MAX_CONCURRENT_REQUESTS = 30
BATCH_THRESHOLD = 2000
```

### Processing Modes

**Sequential Mode** (< 2000 URLs):
- Processes one URL at a time
- Simple and reliable
- 0.03s delay between requests

**Batch Mode** (≥ 2000 URLs):
- Processes up to 30 URLs concurrently
- Faster for large batches
- Automatic rate limiting

## 🔒 Security

- ✅ API credentials stored in `.streamlit/secrets.toml` (not committed)
- ✅ Input validation to prevent malformed URLs
- ✅ Rate limiting to protect your API account
- ✅ No sensitive data logged or exposed

## 🐛 Troubleshooting

### Common Issues

**1. "Error loading API credentials"**
- Ensure `.streamlit/secrets.toml` exists and has correct format
- Check that username and password are correct

**2. "No URLs found in file"**
- Verify your file has URLs in any column
- Ensure URLs start with `http://` or `https://`

**3. "Rate limit exceeded"**
- The app automatically retries with exponential backoff
- If persistent, reduce batch size or wait before retrying

**4. "Processing taking too long"**
- Large batches (>1000 URLs) can take several minutes
- Check your internet connection
- Verify DataForSEO API status

### Error Reporting

All errors are:
1. Displayed in the UI (top 5 errors shown)
2. Included in the Excel export ("Errors" sheet)
3. Logged with timestamps for debugging

## 📈 API Cost Management

DataForSEO charges per API request. Manage costs by:

1. **Remove duplicates**: Automatic deduplication
2. **Validate URLs**: Invalid URLs filtered before API calls
3. **Preview costs**: See estimate before processing
4. **Batch wisely**: Process related URLs together

## 🤝 Contributing

This is an internal SEOptimize LLC tool. For feature requests or bug reports:

1. Create an issue in the GitHub repository
2. Provide detailed description and steps to reproduce
3. Include sample data (anonymized)

## 📄 License

Internal use only - SEOptimize LLC

## 🔗 Related Resources

- [DataForSEO API Documentation](https://docs.dataforseo.com/v3/backlinks/summary/live/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Backlinks API Pricing](https://dataforseo.com/apis/backlinks-api)

## 📞 Support

For support or questions:
- **Email**: support@seoptimize.com
- **GitHub Issues**: [Create an issue](https://github.com/SEOptimize-LLC/Backlink-Data-Fetcher/issues)

---

**Built with ❤️ by SEOptimize LLC**
