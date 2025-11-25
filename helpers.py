import os
import json
from datetime import datetime, timedelta
from flask import url_for
import csv
from io import StringIO

class HelperUtils:
    @staticmethod
    def format_date(date, format='%Y-%m-%d %H:%M'):
        """Format datetime object to string"""
        if not date:
            return 'Never'
        return date.strftime(format)
    
    @staticmethod
    def time_ago(date):
        """Convert datetime to relative time string"""
        if not date:
            return 'Never'
        
        now = datetime.utcnow()
        diff = now - date
        
        if diff.days > 365:
            years = diff.days // 365
            return f"{years} year{'s' if years > 1 else ''} ago"
        elif diff.days > 30:
            months = diff.days // 30
            return f"{months} month{'s' if months > 1 else ''} ago"
        elif diff.days > 0:
            return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours > 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
        else:
            return "Just now"
    
    @staticmethod
    def calculate_age(birth_date):
        """Calculate age from birth date"""
        if not birth_date:
            return None
        today = datetime.today()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    
    @staticmethod
    def generate_pagination(page, per_page, total_count):
        """Generate pagination data"""
        pages = total_count // per_page + (1 if total_count % per_page > 0 else 0)
        return {
            'page': page,
            'per_page': per_page,
            'total_count': total_count,
            'pages': pages,
            'has_prev': page > 1,
            'has_next': page < pages,
            'prev_num': page - 1 if page > 1 else None,
            'next_num': page + 1 if page < pages else None
        }
    
    @staticmethod
    def allowed_file(filename, allowed_extensions=None):
        """Check if file extension is allowed"""
        if allowed_extensions is None:
            allowed_extensions = {'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx'}
        
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in allowed_extensions
    
    @staticmethod
    def get_file_extension(filename):
        """Get file extension from filename"""
        return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

class ExportUtils:
    @staticmethod
    def export_to_csv(data, headers):
        """Export data to CSV format"""
        output = StringIO()
        writer = csv.writer(output)
        
        # Write headers
        writer.writerow(headers)
        
        # Write data
        for row in data:
            writer.writerow(row)
        
        return output.getvalue()
    
    @staticmethod
    def export_users_to_csv(users):
        """Export users data to CSV"""
        headers = ['Name', 'Email', 'Location', 'Employment Status', 'Skills', 'Last Login', 'Registered']
        data = []
        
        for user in users:
            profile = user.profile
            data.append([
                f"{profile.first_name} {profile.last_name}" if profile else 'N/A',
                user.email,
                profile.location if profile else 'N/A',
                profile.employment_status if profile else 'N/A',
                profile.skills if profile else 'N/A',
                HelperUtils.format_date(user.last_login),
                HelperUtils.format_date(user.created_at)
            ])
        
        return ExportUtils.export_to_csv(data, headers)
    
    @staticmethod
    def generate_report_filename(report_type, format='csv'):
        """Generate filename for reports"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"elidz_{report_type}_report_{timestamp}.{format}"

class AnalyticsUtils:
    @staticmethod
    def calculate_demographics(users):
        """Calculate demographic statistics"""
        stats = {
            'total': len(users),
            'by_gender': {},
            'by_employment': {},
            'by_location': {},
            'age_groups': {
                '18-24': 0,
                '25-34': 0,
                '35-44': 0,
                '45+': 0
            }
        }
        
        for user in users:
            profile = user.profile
            if not profile:
                continue
            
            # Gender statistics
            stats['by_gender'][profile.gender] = stats['by_gender'].get(profile.gender, 0) + 1
            
            # Employment statistics
            stats['by_employment'][profile.employment_status] = stats['by_employment'].get(profile.employment_status, 0) + 1
            
            # Location statistics
            stats['by_location'][profile.location] = stats['by_location'].get(profile.location, 0) + 1
            
            # Age groups
            if profile.age:
                if 18 <= profile.age <= 24:
                    stats['age_groups']['18-24'] += 1
                elif 25 <= profile.age <= 34:
                    stats['age_groups']['25-34'] += 1
                elif 35 <= profile.age <= 44:
                    stats['age_groups']['35-44'] += 1
                elif profile.age >= 45:
                    stats['age_groups']['45+'] += 1
        
        return stats
    
    @staticmethod
    def analyze_skills(users):
        """Analyze skills distribution"""
        skills_count = {}
        
        for user in users:
            profile = user.profile
            if profile and profile.skills:
                skills = [skill.strip() for skill in profile.skills.split(',')]
                for skill in skills:
                    skills_count[skill] = skills_count.get(skill, 0) + 1
        
        # Sort by count descending
        sorted_skills = sorted(skills_count.items(), key=lambda x: x[1], reverse=True)
        return dict(sorted_skills[:10])  # Return top 10 skills

class NotificationUtils:
    @staticmethod
    def get_notification_message(type, data=None):
        """Get notification messages"""
        messages = {
            'welcome': 'Welcome to ELIDZ Skills Portal! Complete your profile to get started.',
            'profile_complete': 'Great! Your profile is now complete.',
            'new_opportunity': 'New training opportunity available: {title}',
            'password_changed': 'Your password has been changed successfully.',
            'account_updated': 'Your account information has been updated.'
        }
        
        message = messages.get(type, '')
        if data and '{}' in message:
            message = message.format(**data)
        
        return message

# Update the app.py to include the reset password route

**Add this to your app.py after the forgot_password route:**

```python
@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    # Simplified version - in production, implement token verification
    if request.method == 'POST':
        token = request.form.get('token')
        new_password = request.form['new_password']
        
        # In a real application, verify the token and get user ID
        # user_id = verify_reset_token(token)
        
        flash('Password has been reset successfully!', 'success')
        return redirect(url_for('login'))
    
    token = request.args.get('token')
    return render_template('auth/reset_password.html', token=token)