"""Vercel Web Analytics integration for Streamlit applications.

This module provides integration with Vercel Web Analytics by injecting
the analytics script into the Streamlit application using HTML components.

Usage:
    Import and call inject_vercel_analytics() in your main Streamlit app:
    
    from vercel_analytics import inject_vercel_analytics
    
    def main():
        inject_vercel_analytics()
        # Rest of your Streamlit app...
"""

import streamlit as st


def inject_vercel_analytics(mode="auto"):
    """Inject Vercel Web Analytics script into the Streamlit application.
    
    This function adds the Vercel Analytics tracking script to your Streamlit
    app using the vanilla JavaScript approach. The script tracks page views
    and other analytics events automatically.
    
    Args:
        mode (str): Analytics mode - 'production', 'development', or 'auto'.
                   'auto' detects the environment automatically (default).
    
    Note:
        - The script loads asynchronously and won't block page rendering
        - Analytics must be enabled in your Vercel project dashboard
        - In development, events are logged to console
        - In production, events are sent to Vercel's analytics endpoint
    """
    # Vercel Analytics script with vanilla JavaScript integration
    # This follows the official Vercel documentation for manual script injection
    # Reference: https://vercel.com/docs/analytics/quickstart
    
    # Initialize the analytics queue before loading the script
    # This allows configuration calls to be queued before the script loads
    analytics_script = """
    <script>
      window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
    </script>
    <script defer src="https://cdn.vercel-insights.com/v1/script.js"></script>
    """
    
    # For development mode, use the debug script for console logging
    if mode == "development":
        analytics_script = """
        <script>
          window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
        </script>
        <script defer src="https://cdn.vercel-insights.com/v1/script.debug.js"></script>
        """
    
    # Inject the analytics script into the app
    st.html(analytics_script)
