"""
Port Detector - Dynamically detects the current Streamlit port
Used for OAuth redirect URIs to support multiple ports
"""
import streamlit as st
import os


def get_current_port():
    """
    Get the current Streamlit server port.
    Returns the port number or 8501 as default.
    """
    try:
        # Try to get from Streamlit config
        from streamlit.web.server import Server
        from streamlit import config
        
        # Check if server is running
        if hasattr(Server, '_singleton') and Server._singleton:
            port = Server._singleton._port
            if port:
                return port
        
        # Try from config
        port = config.get_option('server.port')
        if port:
            return port
            
    except Exception:
        pass
    
    # Try from environment variable (set by smart_start.py)
    try:
        port = os.getenv('STREAMLIT_SERVER_PORT')
        if port:
            return int(port)
    except Exception:
        pass
    
    # Try from session state (set by app.py)
    try:
        if 'server_port' in st.session_state:
            return st.session_state['server_port']
    except Exception:
        pass
    
    # Default fallback
    return 8501


def get_redirect_uri():
    """
    Get the OAuth redirect URI for the current port.
    Returns: http://localhost:{port}
    """
    port = get_current_port()
    return f"http://localhost:{port}"


def get_all_redirect_uris():
    """
    Get all possible redirect URIs for OAuth configuration.
    Returns list of URIs for ports 8501-8510.
    """
    return [f"http://localhost:{port}" for port in range(8501, 8511)]
