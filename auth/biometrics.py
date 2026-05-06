# In-memory dictionary linking username -> password (hashed/plain for simplicity in this demo)
# and username -> voter_data
voter_credentials = {}

def register_voter(username: str, password: str):
    """
    Registers a new voter with a username and password.
    """
    if not username or not password:
        raise ValueError("Username and password are required.")
    
    if username in voter_credentials:
        raise ValueError(f"User '{username}' is already registered.")
        
    voter_credentials[username] = password
    return True

def authenticate_voter(username: str, password: str):
    """
    Authenticates a voter using their username and password.
    """
    if username not in voter_credentials:
        raise ValueError("User not found.")
        
    if voter_credentials[username] != password:
        raise ValueError("Invalid password.")
        
    return True
