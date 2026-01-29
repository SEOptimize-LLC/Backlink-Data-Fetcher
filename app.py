"""
Backlinks Profile Agent - Main Streamlit Application

A tool to fetch backlink data from DataForSEO API for multiple URLs
and export the results in CSV and Excel formats.
"""

import streamlit as st
from datetime import datetime

# Lazy imports - only load heavy libraries when needed
from src.config.settings import (
    CSV_FILENAME,
    EXCEL_FILENAME,
    MAX_PREVIEW_URLS
)

# Page configuration
st.set_page_config(
    page_title="Backlinks Profile Agent",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF4B4B;
        margin-bottom: 1rem;
    }
    .stat-box {
        padding: 1rem;
        background-color: #F0F2F6;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = None
if 'errors' not in st.session_state:
    st.session_state.errors = None
if 'validation_results' not in st.session_state:
    st.session_state.validation_results = None


@st.cache_resource
def load_api_credentials():
    """Load DataForSEO API credentials from Streamlit secrets."""
    try:
        username = st.secrets["dataforseo"]["username"]
        password = st.secrets["dataforseo"]["password"]
        cost_per_request = st.secrets["dataforseo"].get("cost_per_request", 0.001)
        return username, password, cost_per_request
    except Exception as e:
        st.error(f"Error loading API credentials from secrets: {str(e)}")
        st.info("Please configure your DataForSEO credentials in Streamlit Cloud settings or local secrets.toml")
        st.stop()


def get_file_handler():
    """Lazy load file handler module."""
    from src.utils.file_handler import parse_file, get_file_info
    return parse_file, get_file_info


def get_validator():
    """Lazy load validator module."""
    from src.utils.validator import (
        validate_and_clean_urls,
        estimate_api_cost,
        get_url_preview
    )
    return validate_and_clean_urls, estimate_api_cost, get_url_preview


def get_export_handler():
    """Lazy load export handler module."""
    from src.utils.export_handler import (
        generate_csv,
        generate_excel,
        format_data_for_export,
        format_errors_for_export,
        generate_summary_text
    )
    return generate_csv, generate_excel, format_data_for_export, format_errors_for_export, generate_summary_text


def get_api_components():
    """Lazy load API client and analyzer."""
    from src.api.dataforseo_client import DataForSEOClient
    from src.services.backlink_analyzer import BacklinkAnalyzer
    return DataForSEOClient, BacklinkAnalyzer


def main():
    """Main application function."""

    # Header
    st.markdown('<div class="main-header">🔗 Backlinks Profile Agent</div>', unsafe_allow_html=True)
    st.markdown("Fetch backlink data for multiple URLs using DataForSEO API")

    # Sidebar
    with st.sidebar:
        st.header("📋 Instructions")
        st.markdown("""
        1. Upload a CSV or Excel file with URLs
        2. Review validation results
        3. Check estimated cost
        4. Start processing
        5. Download the results

        **File Format:**
        - CSV or Excel (.xlsx, .xls)
        - URLs can be in any column
        - One URL per row
        """)

        st.divider()

        st.header("ℹ️ About")
        st.markdown("""
        This tool fetches backlink metrics including:
        - Referring domains
        - Total backlinks
        - Dofollow/Nofollow split
        - Domain rank
        - And more...
        """)

    # Load API credentials
    username, password, cost_per_request = load_api_credentials()

    # Main content
    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("📁 Upload File")
        uploaded_file = st.file_uploader(
            "Upload CSV or Excel file with URLs",
            type=['csv', 'xlsx', 'xls'],
            help="Upload a file containing URLs to analyze"
        )

    with col2:
        if uploaded_file:
            parse_file, get_file_info = get_file_handler()
            file_info = get_file_info(uploaded_file)
            st.metric("File Name", file_info['name'])
            st.metric("File Size", f"{file_info['size'] / 1024:.2f} KB")

    # Process uploaded file
    if uploaded_file:
        st.divider()

        # Lazy load file handler and validator
        parse_file, _ = get_file_handler()
        validate_and_clean_urls, estimate_api_cost, get_url_preview = get_validator()

        # Parse file
        try:
            with st.spinner("Parsing file..."):
                urls = parse_file(uploaded_file)

            if not urls:
                st.error("No URLs found in the uploaded file. Please check your file format.")
                st.stop()

            # Validate URLs
            with st.spinner("Validating URLs..."):
                validation = validate_and_clean_urls(urls)
                st.session_state.validation_results = validation

            # Display validation results
            st.header("✅ Validation Results")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total URLs", validation['stats']['total'])
            with col2:
                st.metric("Valid URLs", validation['stats']['valid'],
                         delta=None if validation['stats']['valid'] == validation['stats']['total'] else "✓")
            with col3:
                st.metric("Invalid URLs", validation['stats']['invalid'],
                         delta=None if validation['stats']['invalid'] == 0 else "✗")
            with col4:
                st.metric("Duplicates Removed", validation['stats']['duplicates'])

            # Show invalid URLs if any
            if validation['invalid_urls']:
                with st.expander(f"⚠️ View {len(validation['invalid_urls'])} Invalid URLs"):
                    for item in validation['invalid_urls']:
                        st.text(f"❌ {item['url']} - {item['reason']}")

            # Preview URLs
            if validation['valid_urls']:
                st.subheader("🔍 URL Preview")
                preview_urls = get_url_preview(validation['valid_urls'], MAX_PREVIEW_URLS)

                for i, url in enumerate(preview_urls, 1):
                    st.text(f"{i}. {url}")

                if len(validation['valid_urls']) > MAX_PREVIEW_URLS:
                    st.info(f"... and {len(validation['valid_urls']) - MAX_PREVIEW_URLS} more URLs")

                # Cost estimation
                st.subheader("💰 Cost Estimation")
                cost_estimate = estimate_api_cost(
                    len(validation['valid_urls']),
                    cost_per_request
                )

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("URLs to Process", cost_estimate['url_count'])
                with col2:
                    st.metric("Cost per Request", f"${cost_estimate['cost_per_request']:.4f}")
                with col3:
                    st.metric("Estimated Total Cost", f"${cost_estimate['total_cost']:.4f}")

                # Processing section
                st.divider()
                st.header("🚀 Processing")

                # Lazy load API components only when needed
                DataForSEOClient, BacklinkAnalyzer = get_api_components()

                # Initialize API client and analyzer
                api_client = DataForSEOClient(username, password)
                analyzer = BacklinkAnalyzer(api_client)

                # Show processing mode
                processing_info = analyzer.estimate_processing_time(len(validation['valid_urls']))
                st.info(f"**Processing Mode:** {processing_info['mode'].title()} | "
                       f"**Estimated Time:** ~{processing_info['estimated_time']}")

                # Start processing button
                if st.button("🔄 Start Processing", type="primary", use_container_width=True):
                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    def update_progress(current, total, message):
                        """Update progress bar and status text."""
                        progress = current / total
                        progress_bar.progress(progress)
                        status_text.text(f"{message} ({current}/{total})")

                    # Process URLs
                    with st.spinner("Processing URLs..."):
                        results, errors = analyzer.process_urls(
                            validation['valid_urls'],
                            update_progress
                        )

                    # Store results in session state
                    st.session_state.processed_data = results
                    st.session_state.errors = errors

                    # Clear progress indicators
                    progress_bar.empty()
                    status_text.empty()

                    # Show success message
                    st.success(f"✅ Processing complete! {len(results)} successful, {len(errors)} failed")

        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
            st.stop()

    # Display results and export options
    if st.session_state.processed_data is not None:
        st.divider()
        st.header("📊 Results")

        # Lazy load export handler
        generate_csv, generate_excel, format_data_for_export, format_errors_for_export, generate_summary_text = get_export_handler()

        # Summary
        results = st.session_state.processed_data
        errors = st.session_state.errors

        summary = generate_summary_text(results, errors)
        st.markdown(summary)

        # Show errors if any
        if errors:
            with st.expander(f"❌ View {len(errors)} Errors"):
                for error in errors[:10]:  # Show first 10
                    st.text(f"• {error['url']}: {error['error']}")
                if len(errors) > 10:
                    st.info(f"... and {len(errors) - 10} more errors (see Excel export)")

        # Export section
        st.subheader("📥 Download Results")

        col1, col2 = st.columns(2)

        # Format data for export
        formatted_data = format_data_for_export(results)
        formatted_errors = format_errors_for_export(errors)

        with col1:
            # CSV export
            csv_data = generate_csv(formatted_data)
            st.download_button(
                label="📄 Download CSV",
                data=csv_data,
                file_name=f"{CSV_FILENAME.replace('.csv', '')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )

        with col2:
            # Excel export
            excel_data = generate_excel(formatted_data, formatted_errors)
            st.download_button(
                label="📊 Download Excel",
                data=excel_data,
                file_name=f"{EXCEL_FILENAME.replace('.xlsx', '')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        # Reset button
        if st.button("🔄 Process New File", type="secondary", use_container_width=True):
            st.session_state.processed_data = None
            st.session_state.errors = None
            st.session_state.validation_results = None
            st.rerun()


if __name__ == "__main__":
    main()
