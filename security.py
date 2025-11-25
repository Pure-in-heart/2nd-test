import re
import hashlib
import secrets
from datetime import datetime, timedelta
from flask import request, current_app
import jwt

class SecurityUtils:
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_password_strength(password):
        """Validate password strength"""
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        
        if not re.search(r'[0-9]', password):
            return False, "Password must contain at least one number"
        
        if not re.search(r'[^A-Za-z0-9]', password):
            return False, "Password must contain at least one special character"
        
        return True, "Password is strong"
    
    @staticmethod
    def generate_reset_token(user_id, expiration=3600):
        """Generate password reset token"""
        payload = {
            'user_id': user_id,
            'exp': datetime.utcnow() + timedelta(seconds=expiration)
        }
        return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
    
    @staticmethod
    def verify_reset_token(token):
        """Verify password reset token"""
        try:
            payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            return payload['user_id']
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    @staticmethod
    def generate_api_key():
        """Generate secure API key"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def sanitize_filename(filename):
        """Sanitize filename to prevent path traversal attacks"""
        # Remove directory path
        filename = os.path.basename(filename)
        # Replace spaces and special characters
        filename = re.sub(r'[^\w\.-]', '_', filename)
        return filename
    
    @staticmethod
    def is_safe_redirect(target):
        """Check if redirect URL is safe"""
        from urllib.parse import urlparse
        if not target:
            return False
        
        # Parse the target URL
        ref_url = urlparse(request.host_url)
        test_url = urlparse(target)
        
        # Check if same network location
        return test_url.scheme in ('http', 'https') and \
               ref_url.netloc == test_url.netloc
    
    @staticmethod
    def rate_limit_key():
        """Generate key for rate limiting"""
        return f"{request.remote_addr}:{request.endpoint}"

class InputValidator:
    @staticmethod
    def validate_user_input(data, field_rules):
        """
        Validate user input against field rules
        
        Args:
            data: Dictionary of form data
            field_rules: Dictionary of validation rules per field
        
        Returns:
            tuple: (is_valid, errors)
        """
        errors = {}
        
        for field, rules in field_rules.items():
            value = data.get(field, '').strip()
            
            # Required field check
            if rules.get('required') and not value:
                errors[field] = f"{field.replace('_', ' ').title()} is required"
                continue
            
            # Skip further validation if field is empty and not required
            if not value:
                continue
            
            # Type validation
            if rules.get('type') == 'email' and not SecurityUtils.validate_email(value):
                errors[field] = "Please enter a valid email address"
            
            elif rules.get('type') == 'integer':
                try:
                    int(value)
                except ValueError:
                    errors[field] = "Please enter a valid number"
            
            # Length validation
            if 'min_length' in rules and len(value) < rules['min_length']:
                errors[field] = f"Must be at least {rules['min_length']} characters long"
            
            if 'max_length' in rules and len(value) > rules['max_length']:
                errors[field] = f"Must be no more than {rules['max_length']} characters long"
            
            # Pattern validation
            if 'pattern' in rules and not re.match(rules['pattern'], value):
                errors[field] = rules.get('pattern_message', 'Invalid format')
        
        return len(errors) == 0, errors

# Example field rules for user registration
USER_REGISTRATION_RULES = {
    'email': {
        'required': True,
        'type': 'email',
        'max_length': 120
    },
    'password': {
        'required': True,
        'min_length': 8,
        'max_length': 128
    },
    'first_name': {
        'required': True,
        'min_length': 2,
        'max_length': 100,
        'pattern': r'^[A-Za-z\s\-]+$',
        'pattern_message': 'Name can only contain letters, spaces, and hyphens'
    },
    'last_name': {
        'required': True,
        'min_length': 2,
        'max_length': 100,
        'pattern': r'^[A-Za-z\s\-]+$',
        'pattern_message': 'Name can only contain letters, spaces, and hyphens'
    }
}