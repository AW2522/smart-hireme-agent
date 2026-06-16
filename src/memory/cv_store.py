_cv_data = None

def save_cv(cv_dict):
    """Saves a CV dictionary to in-memory store."""
    global _cv_data
    _cv_data = cv_dict

def get_cv():
    """Retrieves the CV dictionary from in-memory store."""
    global _cv_data
    return _cv_data

def clear_cv():
    """Clears the CV from in-memory store."""
    global _cv_data
    _cv_data = None

def is_cv_loaded():
    """Returns True if a CV is currently loaded, False otherwise."""
    global _cv_data
    return _cv_data is not None
