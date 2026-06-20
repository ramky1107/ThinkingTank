import os
import re
from pathlib import Path
from typing import Optional, Dict

DEFAULT_ENV_PATH = Path("D:/Personal/Code/githubRepo/ThinkingTank/.env")

def load_env_file(filepath: Path) -> Dict[str, str]:
    """Manually parse a .env file and return a dictionary of keys/values."""
    creds = {}
    if not filepath.exists():
        return creds
    
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                # Skip comments and empty lines
                if not line or line.startswith("#"):
                    continue
                # Match KEY=VALUE (optionally quoted)
                match = re.match(r"^([^=]+)=(.*)$", line)
                if match:
                    key = match.group(1).strip()
                    val = match.group(2).strip()
                    # Strip quotes if present
                    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                        val = val[1:-1]
                    creds[key] = val
    except Exception as e:
        # Fail silently or log if necessary, but don't crash initialization
        pass
    return creds

def get_twitter_credentials(env_path: Optional[str] = None) -> Dict[str, str]:
    """
    Resolves the .env file path and retrieves Twitter API credentials.
    Priority order:
    1. Direct argument `env_path`
    2. Environment variable `TWITTER_ENV_PATH`
    3. Default workspace path (D:/Personal/Code/githubRepo/ThinkingTank/.env)
    4. Local directory .env file (.env in the current working directory)
    """
    resolved_path = None
    
    # 1. Check if path is passed in directly
    if env_path:
        resolved_path = Path(env_path)
    
    # 2. Check environment variable
    if not resolved_path or not resolved_path.exists():
        env_var_path = os.getenv("TWITTER_ENV_PATH")
        if env_var_path:
            resolved_path = Path(env_var_path)
            
    # 3. Check default workspace path
    if not resolved_path or not resolved_path.exists():
        resolved_path = DEFAULT_ENV_PATH
        
    # 4. Check local current working directory
    if not resolved_path or not resolved_path.exists():
        resolved_path = Path(".env")
        
    # Load credentials from file if it exists
    creds = {}
    if resolved_path and resolved_path.exists():
        creds = load_env_file(resolved_path)
        
    # Fallback to system environment variables if any are already set
    keys = [
        "TWITTER_BEARER_TOKEN",
        "TWITTER_API_KEY",
        "TWITTER_API_SECRET",
        "TWITTER_ACCESS_TOKEN",
        "TWITTER_ACCESS_TOKEN_SECRET"
    ]
    
    for key in keys:
        # File takes precedence, otherwise use system env
        if key not in creds:
            env_val = os.getenv(key)
            if env_val:
                creds[key] = env_val
                
    return creds
