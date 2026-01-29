# Claude Code Guidelines - Backlinks Profile Agent

## Project Overview

The Backlinks Profile Agent is a Streamlit-based Python application that fetches backlink data from DataForSEO API for multiple URLs and exports results in CSV/Excel formats.

## Architecture

### Tech Stack
- **Framework**: Streamlit
- **Language**: Python 3.9+
- **API**: DataForSEO Backlinks Summary API
- **Deployment**: Streamlit Cloud
- **No Database**: Direct fetch and export only

### Core Components

1. **app.py** - Main Streamlit application with UI/UX
2. **dataforseo_client.py** - API client with rate limiting and retry logic
3. **backlink_analyzer.py** - Business logic orchestration
4. **file_handler.py** - CSV/Excel parsing
5. **export_handler.py** - CSV/Excel generation
6. **validator.py** - URL validation and normalization
7. **settings.py** - Configuration constants

## Key Features

- Adaptive processing (sequential vs batch based on URL count)
- Real-time progress tracking
- Session state management (no reset on download)
- Comprehensive error handling
- Cost estimation before processing

## Development Guidelines

### Code Style
- Follow PEP 8 conventions
- Use type hints for all function signatures
- Document all functions with docstrings
- Keep functions focused and single-purpose

### Streamlit Patterns

#### Session State Management
```python
# Always initialize session state
if 'key' not in st.session_state:
    st.session_state.key = default_value

# Store results to persist across reruns
st.session_state.processed_data = results
```

#### Progress Updates
```python
def update_progress(current, total, message):
    progress_bar.progress(current / total)
    status_text.text(f"{message} ({current}/{total})")
```

### API Client Patterns

#### Rate Limiting
- Sequential: 0.03s delay between requests (2000/min)
- Batch: Semaphore(30) for max concurrent + token bucket rate limiter
- Retry logic: Exponential backoff (max 3 retries)

#### Error Handling
- Return `None` for failed requests
- Log errors with context
- Never raise exceptions that break the entire batch

### Configuration

All configuration in [settings.py](src/config/settings.py):
- API endpoints and timeouts
- Rate limits and concurrency settings
- Export filenames and formats
- Validation rules

**Never hardcode** configuration values in other modules.

## Testing

### Manual Testing Checklist

Before deploying changes:

1. **File Upload**
   - Test with valid CSV (5 URLs)
   - Test with valid Excel (5 URLs)
   - Test with invalid file type
   - Test with empty file

2. **Validation**
   - Test with invalid URLs (should filter)
   - Test with duplicates (should remove)
   - Test cost estimation accuracy

3. **Processing**
   - Test sequential mode (<2000 URLs)
   - Test batch mode (≥2000 URLs)
   - Test error handling (invalid API credentials)

4. **Export**
   - Download CSV and verify format
   - Download Excel and verify both sheets
   - Verify app doesn't reset after download

### Test Data

Create test files with:
- 3 valid URLs
- 1 invalid URL (bad format)
- 1 duplicate URL
- Expected output: 3 processed URLs

## Common Tasks

### Adding New Metrics

1. Update `_extract_metrics()` in [backlink_analyzer.py](src/services/backlink_analyzer.py)
2. Update export formatters in [export_handler.py](src/utils/export_handler.py)
3. Update column definitions in both CSV and Excel generators

### Modifying Rate Limits

1. Update constants in [settings.py](src/config/settings.py)
2. Adjust `REQUEST_DELAY` for sequential mode
3. Adjust `MAX_CONCURRENT_REQUESTS` for batch mode
4. Test with small batch first

### Adding New Validation Rules

1. Add validation logic to [validator.py](src/utils/validator.py)
2. Update `validate_url_format()` or create new function
3. Update UI to display new validation results
4. Add to test checklist

## Deployment

### Streamlit Cloud Setup

1. **Secrets Configuration** (in Streamlit Cloud dashboard):
   ```toml
   [dataforseo]
   username = "actual_username"
   password = "actual_password"
   cost_per_request = 0.001
   ```

2. **Environment**:
   - Python version: 3.9+
   - No additional system dependencies needed

3. **Build Command**: Automatic from requirements.txt

### Local Development

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
2. Fill in actual credentials
3. Run: `streamlit run app.py`
4. Test on `http://localhost:8501`

## Troubleshooting

### Common Issues

**"Module not found" errors**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

**"No secrets found"**
- Create `.streamlit/secrets.toml` locally
- Or configure in Streamlit Cloud dashboard

**"Rate limit exceeded"**
- Check DataForSEO account status
- Verify rate limit settings
- Retry with exponential backoff (built-in)

**"App resets on download"**
- Verify session state is used correctly
- Check download button doesn't trigger form submission

## Security Considerations

1. **API Credentials**
   - Never commit `.streamlit/secrets.toml`
   - Always use `st.secrets` to access credentials
   - No hardcoded credentials anywhere

2. **Input Validation**
   - Validate all URLs before API calls
   - Sanitize file inputs
   - Check file size limits (200MB in config)

3. **Error Messages**
   - Don't expose API credentials in errors
   - Sanitize error messages shown to users
   - Log full errors server-side only

## Performance Optimization

### Current Optimizations
- Automatic mode selection (sequential vs batch)
- Concurrent requests with semaphore
- Progress updates batched (every 10 requests)
- Pandas for efficient data handling

### Future Optimizations (if needed)
- Implement caching for repeated URLs
- Compress API responses
- Stream large Excel files
- Add request pooling

## Monitoring

### Key Metrics to Watch

1. **API Usage**
   - Requests per day
   - Cost per request
   - Error rate

2. **App Performance**
   - Processing time per URL
   - Memory usage for large batches
   - UI responsiveness

3. **User Experience**
   - File upload success rate
   - Export download success rate
   - Average session duration

## Future Enhancements

Potential features (out of current scope):

1. **Data Persistence**
   - Store results in Supabase
   - Historical tracking
   - Trend analysis

2. **Additional Endpoints**
   - Referring domains list
   - Anchor text analysis
   - Link quality scoring

3. **Scheduling**
   - Automated runs via n8n
   - Email notifications
   - Scheduled reports

4. **Visualization**
   - Charts and graphs
   - Comparative analysis
   - Dashboard view

## Contributing

When making changes:

1. **Test locally first**
2. **Update documentation** if adding features
3. **Follow code style guidelines**
4. **Test edge cases** (empty files, errors, large batches)
5. **Commit with descriptive messages**
6. **Deploy to staging** (if available) before production

## Support

For questions or issues:
- Check [README.md](README.md) first
- Review error logs in Streamlit Cloud dashboard
- Test with DataForSEO API documentation
- Create GitHub issue with full context

---

**Remember**: This app prioritizes reliability and user experience over advanced features. Keep it simple, robust, and user-friendly.
