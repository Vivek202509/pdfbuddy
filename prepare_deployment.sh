#!/bin/bash

# PDFBuddy - Quick Deployment Script for Hostinger
# This script helps prepare files for upload

echo "======================================"
echo "PDFBuddy - Hostinger Deployment Prep"
echo "======================================"
echo ""

# Create deployment folder
DEPLOY_DIR="hostinger_deploy"
echo "Creating deployment folder: $DEPLOY_DIR"
mkdir -p $DEPLOY_DIR

# Copy application files
echo "Copying application files..."
cp app.py $DEPLOY_DIR/
cp pdf_tools.py $DEPLOY_DIR/
cp database.py $DEPLOY_DIR/
cp passenger_wsgi.py $DEPLOY_DIR/
cp .htaccess $DEPLOY_DIR/
cp requirements.txt $DEPLOY_DIR/
cp runtime.txt $DEPLOY_DIR/

# Copy templates folder
echo "Copying templates..."
cp -r templates $DEPLOY_DIR/

# Copy static folder
echo "Copying static files..."
cp -r static $DEPLOY_DIR/

# Create empty folders
echo "Creating upload folders..."
mkdir -p $DEPLOY_DIR/uploads
mkdir -p $DEPLOY_DIR/processed

# Create README for upload instructions
cat > $DEPLOY_DIR/UPLOAD_INSTRUCTIONS.txt << 'EOF'
HOSTINGER UPLOAD INSTRUCTIONS
==============================

1. LOGIN TO HOSTINGER
   - Go to https://hpanel.hostinger.com
   - Login with your credentials

2. ACCESS FILE MANAGER
   - Click on "File Manager" in hPanel
   - Navigate to public_html folder

3. UPLOAD FILES
   Upload ALL files from this folder to public_html:
   - app.py
   - pdf_tools.py
   - database.py
   - passenger_wsgi.py
   - .htaccess
   - requirements.txt
   - runtime.txt
   - templates/ (entire folder)
   - static/ (entire folder)
   - uploads/ (empty folder)
   - processed/ (empty folder)

4. SETUP PYTHON APP
   - In hPanel, go to: Advanced → Setup Python App
   - Python version: 3.9+
   - Application root: /public_html
   - Application startup file: passenger_wsgi.py
   - Application entry point: application
   - Click "Setup"

5. INSTALL DEPENDENCIES
   - Access SSH (Advanced → SSH Access)
   - Run: cd public_html
   - Activate virtualenv: source ~/virtualenv/market/3.9/bin/activate
   - Run: pip install -r requirements.txt

6. SET PERMISSIONS
   chmod 755 uploads
   chmod 755 processed
   chmod 644 *.py
   chmod 644 .htaccess

7. RESTART APPLICATION
   - In Setup Python App, click "Restart"
   - Or touch tmp/restart.txt via SSH

8. TEST YOUR SITE
   Visit your domain and test all features!

For detailed instructions, see DEPLOYMENT_GUIDE.md
EOF

echo ""
echo "======================================"
echo "Deployment files ready!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Zip the '$DEPLOY_DIR' folder"
echo "2. Upload to Hostinger via File Manager"
echo "3. Follow instructions in UPLOAD_INSTRUCTIONS.txt"
echo ""
echo "See DEPLOYMENT_GUIDE.md for detailed steps"
