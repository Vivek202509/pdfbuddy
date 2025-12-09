# PDFBuddy - Hostinger Deployment Guide

## Prerequisites
- Hostinger hosting account with Python support
- FTP/SFTP client (FileZilla recommended)
- Your Hostinger login credentials

## Step-by-Step Deployment Instructions

### 1. Prepare Your Hostinger Account

1. **Login to Hostinger Control Panel (hPanel)**
   - Go to https://hpanel.hostinger.com
   - Login with your credentials

2. **Access File Manager or Setup FTP**
   - Option A: Use hPanel File Manager (Web-based)
   - Option B: Setup FTP access in hPanel → Advanced → FTP Accounts

### 2. Setup Python Application

1. **In hPanel, go to Advanced → Setup Python App**
   - Python version: 3.9 or higher
   - Application root: `/public_html` (or your domain folder)
   - Application URL: Your domain (e.g., pdfbuddy.com)
   - Application startup file: `passenger_wsgi.py`
   - Application entry point: `application`

2. **Create Virtual Environment**
   - The system will automatically create a virtual environment
   - Note the path shown (usually `/home/username/virtualenv/...`)

### 3. Upload Files

Upload the following files to your Hostinger public_html directory:

**Core Application Files:**
- `app.py`
- `pdf_tools.py`
- `database.py`
- `passenger_wsgi.py`
- `.htaccess`
- `requirements.txt`

**Folders:**
- `templates/` (all HTML files)
- `static/` (CSS, JS files)
- `uploads/` (create empty folder)
- `processed/` (create empty folder)

**Using FileZilla or FTP Client:**
```
Host: ftp.yourdomain.com
Username: your-ftp-username
Password: your-ftp-password
Port: 21
```

**Using hPanel File Manager:**
- Click "Upload Files" and select all files
- Create folders manually if needed

### 4. Install Python Dependencies

1. **Access SSH Terminal**
   - In hPanel → Advanced → SSH Access
   - Enable SSH if not already enabled
   - Use SSH client (PuTTY for Windows, Terminal for Mac/Linux)

2. **Connect via SSH:**
```bash
ssh username@yourdomain.com
```

3. **Navigate to your directory:**
```bash
cd public_html
```

4. **Install dependencies:**
```bash
source /home/username/virtualenv/market/3.9/bin/activate
pip install -r requirements.txt
```

### 5. Configure Application

1. **Update app.py for production:**
   - Change `debug=True` to `debug=False`
   - Update `SECRET_KEY` to a strong random key
   - Set proper file paths

2. **Create necessary folders with write permissions:**
```bash
mkdir -p uploads processed
chmod 755 uploads processed
```

3. **Initialize Database:**
```bash
source /home/username/virtualenv/market/3.9/bin/activate
python -c "from database import Database; db = Database(); db.init_db()"
```

### 6. Set File Permissions

```bash
chmod 644 *.py
chmod 644 .htaccess
chmod 755 uploads
chmod 755 processed
chmod 644 pdfbuddy.db
```

### 7. Restart Python Application

1. **In hPanel → Setup Python App**
   - Find your application
   - Click "Restart"

2. **Or via SSH:**
```bash
touch tmp/restart.txt
```

### 8. Test Your Application

1. Visit your domain: `https://yourdomain.com`
2. Test file upload functionality
3. Test PDF conversion tools
4. Verify pricing page and UPI payment QR codes

## Important Configuration Changes

### Update app.py for Production

```python
# Change this line:
app.config['SECRET_KEY'] = secrets.token_hex(32)

# To a fixed secret key:
app.config['SECRET_KEY'] = 'your-very-long-secret-key-here-min-32-chars'
```

### Update File Paths

```python
# Ensure absolute paths for production
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
PROCESSED_FOLDER = os.path.join(os.path.dirname(__file__), 'processed')
```

### Database Path

```python
# In database.py, use absolute path:
db_path = os.path.join(os.path.dirname(__file__), 'pdfbuddy.db')
```

## Troubleshooting

### Application Not Loading
- Check Python version compatibility
- Verify passenger_wsgi.py path
- Check error logs in hPanel → Advanced → Error Logs

### 500 Internal Server Error
- Check file permissions (644 for files, 755 for folders)
- Verify all dependencies are installed
- Check Python error logs

### File Upload Issues
- Ensure uploads folder has write permissions (755)
- Check PHP upload_max_filesize and post_max_size limits
- Increase limits in hPanel → Advanced → PHP Configuration

### Database Errors
- Ensure pdfbuddy.db has write permissions (644)
- Initialize database properly
- Check folder permissions

## Performance Optimization

1. **Enable Caching:**
   - Add to .htaccess:
```apache
<IfModule mod_expires.c>
    ExpiresActive On
    ExpiresByType image/jpg "access plus 1 year"
    ExpiresByType image/jpeg "access plus 1 year"
    ExpiresByType image/png "access plus 1 year"
    ExpiresByType text/css "access plus 1 month"
    ExpiresByType application/javascript "access plus 1 month"
</IfModule>
```

2. **Enable GZIP Compression:**
```apache
<IfModule mod_deflate.c>
    AddOutputFilterByType DEFLATE text/html text/plain text/xml text/css text/javascript application/javascript
</IfModule>
```

3. **Set Upload Limits:**
   - In hPanel → PHP Configuration
   - Set upload_max_filesize: 100M
   - Set post_max_size: 100M
   - Set max_execution_time: 300

## Security Checklist

- [ ] Change SECRET_KEY to strong random value
- [ ] Set debug=False in production
- [ ] Enable HTTPS (SSL certificate in hPanel)
- [ ] Set proper file permissions
- [ ] Enable firewall rules
- [ ] Regular database backups
- [ ] Monitor error logs regularly

## Backup Instructions

**Automated Backup Script:**
```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="backups"
mkdir -p $BACKUP_DIR

# Backup database
cp pdfbuddy.db $BACKUP_DIR/pdfbuddy_$DATE.db

# Backup uploaded files
tar -czf $BACKUP_DIR/uploads_$DATE.tar.gz uploads/

# Keep only last 7 days
find $BACKUP_DIR -name "*.db" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

## Support

For Hostinger-specific issues:
- Hostinger Knowledge Base: https://support.hostinger.com
- Live Chat Support: Available 24/7
- Submit Ticket: Through hPanel

For Application Issues:
- Check error logs in hPanel
- Review Python application logs
- Contact technical support

## Post-Deployment

1. **Setup Custom Domain (if needed)**
   - Point domain nameservers to Hostinger
   - Add domain in hPanel → Domains

2. **Setup Email Accounts**
   - Create support@yourdomain.com
   - Update email in pricing page

3. **Enable SSL Certificate**
   - In hPanel → SSL → Manage SSL
   - Install free Let's Encrypt certificate

4. **Setup Monitoring**
   - Use Hostinger's website monitoring
   - Setup uptime monitoring (UptimeRobot, Pingdom)

5. **Configure Cloudflare (Optional)**
   - Add site to Cloudflare
   - Enable CDN and security features
   - Update nameservers

## Quick Commands Reference

```bash
# Activate virtual environment
source /home/username/virtualenv/market/3.9/bin/activate

# Restart application
touch tmp/restart.txt

# View error logs
tail -f /home/username/logs/error.log

# Check disk usage
du -sh *

# Database backup
cp pdfbuddy.db pdfbuddy_backup_$(date +%Y%m%d).db
```

## Production Environment Variables

Create a `.env` file (optional):
```env
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
DATABASE_PATH=/home/username/public_html/pdfbuddy.db
UPLOAD_FOLDER=/home/username/public_html/uploads
PROCESSED_FOLDER=/home/username/public_html/processed
```

---

**Your PDFBuddy application is now ready for deployment on Hostinger!**

For any issues during deployment, refer to the troubleshooting section or contact Hostinger support.
