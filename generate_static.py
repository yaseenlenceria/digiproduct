#!/usr/bin/env python3
"""
Static site generator for Digiproductprotector
Converts Flask templates to static HTML for Netlify deployment
"""

import os
import shutil
from flask import Flask
from app import create_app

def generate_static_site():
    """Generate static HTML files from Flask templates"""
    
    # Create Flask app
    app = create_app()
    
    # Create static output directory
    static_dir = 'static'
    if os.path.exists(static_dir):
        shutil.rmtree(static_dir)
    os.makedirs(static_dir, exist_ok=True)
    
    # Copy static assets
    if os.path.exists('static'):
        for item in os.listdir('static'):
            if item != 'static':  # Don't copy to itself
                src = os.path.join('static', item)
                dst = os.path.join(static_dir, item)
                if os.path.isfile(src):
                    shutil.copy2(src, dst)
                elif os.path.isdir(src):
                    shutil.copytree(src, dst)
    
    with app.app_context():
        with app.test_client() as client:
            
            # Generate main landing page
            response = client.get('/')
            if response.status_code == 200:
                with open(os.path.join(static_dir, 'index.html'), 'w', encoding='utf-8') as f:
                    # Clean up the HTML and make it static-friendly
                    html = response.get_data(as_text=True)
                    
                    # Replace Flask URLs with static paths
                    html = html.replace('{{ url_for(', '').replace(') }}', '')
                    html = html.replace("url_for('auth.register')", '#contact')
                    html = html.replace("url_for('auth.login')", '#contact')
                    html = html.replace("url_for('main.dashboard')", '#contact')
                    html = html.replace("url_for('main.upload')", '#contact')
                    html = html.replace("url_for('static', filename='", '')
                    
                    # Add contact form functionality
                    html = html.replace('href="#contact"', 'href="mailto:hello@digiproductprotector.com"')
                    
                    f.write(html)
                print("✅ Generated index.html")
            
            # Generate robots.txt
            with open(os.path.join(static_dir, 'robots.txt'), 'w') as f:
                f.write("""User-agent: *
Allow: /

Sitemap: https://digiproductprotector.com/sitemap.xml""")
            print("✅ Generated robots.txt")
            
            # Generate sitemap.xml
            with open(os.path.join(static_dir, 'sitemap.xml'), 'w') as f:
                f.write("""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://digiproductprotector.com/</loc>
    <lastmod>2025-01-11</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://digiproductprotector.com/#features</loc>
    <lastmod>2025-01-11</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://digiproductprotector.com/#contact</loc>
    <lastmod>2025-01-11</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.7</priority>
  </url>
</urlset>""")
            print("✅ Generated sitemap.xml")
            
            # Create _redirects file for Netlify
            with open(os.path.join(static_dir, '_redirects'), 'w') as f:
                f.write("/*    /index.html   200\n")
            print("✅ Generated _redirects")
    
    print(f"🚀 Static site generated successfully in '{static_dir}' directory!")
    print("📁 Files created:")
    for root, dirs, files in os.walk(static_dir):
        for file in files:
            print(f"   - {os.path.relpath(os.path.join(root, file), static_dir)}")

if __name__ == '__main__':
    generate_static_site()