import os
import logging
import subprocess
import zipfile
import json
import shutil
from PIL import Image, ImageDraw, ImageFont
from PyPDF2 import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO

def protect_file(input_path, output_path, file_type, buyer_name, buyer_email):
    """
    Protect a file by adding watermarks or metadata based on file type.
    
    Args:
        input_path: Path to the original file
        output_path: Path where protected file will be saved
        file_type: Type of file ('pdf', 'image', 'video', 'archive', 'ebook', 'audio', 'software', 'document')
        buyer_name: Name of the buyer
        buyer_email: Email of the buyer
    
    Returns:
        bool: True if protection was successful, False otherwise
    """
    try:
        if file_type == 'pdf':
            return protect_pdf(input_path, output_path, buyer_name, buyer_email)
        elif file_type == 'image':
            return protect_image(input_path, output_path, buyer_name, buyer_email)
        elif file_type == 'video':
            return protect_video(input_path, output_path, buyer_name, buyer_email)
        elif file_type == 'archive':
            return protect_archive(input_path, output_path, buyer_name, buyer_email)
        elif file_type == 'ebook':
            return protect_ebook(input_path, output_path, buyer_name, buyer_email)
        elif file_type == 'audio':
            return protect_audio(input_path, output_path, buyer_name, buyer_email)
        elif file_type == 'software':
            return protect_software(input_path, output_path, buyer_name, buyer_email)
        elif file_type == 'document':
            return protect_document(input_path, output_path, buyer_name, buyer_email)
        else:
            # For unsupported file types, add license metadata file
            return protect_generic(input_path, output_path, buyer_name, buyer_email)
    except Exception as e:
        logging.error(f"Error protecting file: {e}")
        return False

def get_file_type(filename):
    """Determine file type based on extension."""
    ext = filename.lower().split('.')[-1]
    
    # Image files
    if ext in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp', 'svg']:
        return 'image'
    
    # Video files
    elif ext in ['mp4', 'avi', 'mov', 'mkv', 'wmv', 'flv', 'webm', 'm4v', '3gp']:
        return 'video'
    
    # Audio files
    elif ext in ['mp3', 'wav', 'flac', 'aac', 'ogg', 'm4a', 'wma']:
        return 'audio'
    
    # Archive files
    elif ext in ['zip', 'rar', '7z', 'tar', 'gz', 'bz2', 'xz']:
        return 'archive'
    
    # eBook files
    elif ext in ['epub', 'mobi', 'azw', 'azw3', 'fb2']:
        return 'ebook'
    
    # PDF files
    elif ext == 'pdf':
        return 'pdf'
    
    # Document files
    elif ext in ['doc', 'docx', 'txt', 'rtf', 'odt']:
        return 'document'
    
    # Software/executable files
    elif ext in ['exe', 'msi', 'dmg', 'pkg', 'deb', 'rpm', 'app']:
        return 'software'
    
    # Default to generic protection
    else:
        return 'generic'

def protect_pdf(input_path, output_path, buyer_name, buyer_email):
    """Add footer watermark to PDF file."""
    try:
        # Create watermark text
        watermark_text = f"Licensed to: {buyer_name} ({buyer_email})"
        
        # Create a watermark PDF
        packet = BytesIO()
        can = canvas.Canvas(packet, pagesize=letter)
        can.setFont("Helvetica", 10)
        can.setFillColorRGB(0.5, 0.5, 0.5)  # Gray color
        can.drawString(50, 30, watermark_text)  # Bottom left position
        can.save()
        
        # Move to the beginning of the StringIO buffer
        packet.seek(0)
        watermark_pdf = PdfReader(packet)
        watermark_page = watermark_pdf.pages[0]
        
        # Read the existing PDF
        existing_pdf = PdfReader(input_path)
        output_pdf = PdfWriter()
        
        # Add watermark to each page
        for page in existing_pdf.pages:
            page.merge_page(watermark_page)
            output_pdf.add_page(page)
        
        # Add metadata
        output_pdf.add_metadata({
            '/Title': f'Licensed to {buyer_name}',
            '/Subject': f'Licensed content for {buyer_email}',
            '/Creator': 'License Lock Protection System'
        })
        
        # Write the output PDF
        with open(output_path, 'wb') as output_file:
            output_pdf.write(output_file)
        
        logging.info(f"PDF protected successfully: {output_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error protecting PDF: {e}")
        return False

def protect_image(input_path, output_path, buyer_name, buyer_email):
    """Add watermark to image file."""
    try:
        # Open the image
        image = Image.open(input_path)
        
        # Convert to RGBA if necessary
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        
        # Create a transparent overlay
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Watermark text
        watermark_text = f"Licensed to: {buyer_name}\n{buyer_email}"
        
        # Try to use a default font, fallback to PIL default if not available
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
            except:
                font = ImageFont.load_default()
        
        # Calculate text size and position
        bbox = draw.textbbox((0, 0), watermark_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Position watermark in bottom-right corner
        x = image.width - text_width - 20
        y = image.height - text_height - 20
        
        # Draw text with semi-transparent background
        margin = 10
        draw.rectangle([x-margin, y-margin, x+text_width+margin, y+text_height+margin], 
                      fill=(0, 0, 0, 128))
        draw.multiline_text((x, y), watermark_text, font=font, fill=(255, 255, 255, 200))
        
        # Composite the overlay onto the original image
        watermarked = Image.alpha_composite(image, overlay)
        
        # Convert back to RGB if the original was RGB
        if Image.open(input_path).mode == 'RGB':
            watermarked = watermarked.convert('RGB')
        
        # Save the watermarked image
        watermarked.save(output_path, quality=95, optimize=True)
        
        logging.info(f"Image protected successfully: {output_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error protecting image: {e}")
        return False

def protect_video(input_path, output_path, buyer_name, buyer_email):
    """Add watermark to video file using ffmpeg."""
    try:
        # Check if ffmpeg is available
        try:
            subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            logging.error("ffmpeg is not installed or not available in PATH")
            return False
        
        # Watermark text
        watermark_text = f"Licensed to: {buyer_name} ({buyer_email})"
        
        # ffmpeg command to add text watermark
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-vf', f"drawtext=text='{watermark_text}':fontcolor=white:fontsize=24:box=1:boxcolor=black@0.5:boxborderw=5:x=10:y=h-th-10",
            '-codec:a', 'copy',
            '-y',  # Overwrite output file
            output_path
        ]
        
        # Run ffmpeg command
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logging.error(f"ffmpeg error: {result.stderr}")
            return False
        
        logging.info(f"Video protected successfully: {output_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error protecting video: {e}")
        return False

def protect_archive(input_path, output_path, buyer_name, buyer_email):
    """Protect archive files by adding license file to the archive."""
    try:
        # Create license information file
        license_info = {
            "license_type": "Digital Product License",
            "licensed_to": buyer_name,
            "buyer_email": buyer_email,
            "protection_system": "License Lock",
            "notice": "This digital product is licensed exclusively to the named buyer. Redistribution is prohibited."
        }
        
        # Copy the original file
        shutil.copy2(input_path, output_path)
        
        # Add license file to the archive
        if input_path.lower().endswith('.zip'):
            with zipfile.ZipFile(output_path, 'a') as zipf:
                license_data = json.dumps(license_info, indent=2)
                zipf.writestr('LICENSE.txt', license_data)
                zipf.writestr('BUYER_INFO.txt', f"Licensed to: {buyer_name}\nEmail: {buyer_email}")
        else:
            # For other archive formats, create companion license file
            license_file = output_path + '.LICENSE.txt'
            with open(license_file, 'w') as f:
                f.write(f"Digital Product License\n")
                f.write(f"========================\n\n")
                f.write(f"Licensed to: {buyer_name}\n")
                f.write(f"Email: {buyer_email}\n")
                f.write(f"Protected by: License Lock\n\n")
                f.write(f"This digital product is licensed exclusively to the named buyer.\n")
                f.write(f"Redistribution is prohibited.\n")
        
        logging.info(f"Archive protected successfully: {output_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error protecting archive: {e}")
        return False

def protect_ebook(input_path, output_path, buyer_name, buyer_email):
    """Protect eBook files by adding metadata and companion license file."""
    try:
        # Copy the original file
        shutil.copy2(input_path, output_path)
        
        # Create companion license file
        license_file = output_path.replace('.epub', '.LICENSE.txt').replace('.mobi', '.LICENSE.txt')
        with open(license_file, 'w') as f:
            f.write(f"eBook License Information\n")
            f.write(f"========================\n\n")
            f.write(f"Licensed to: {buyer_name}\n")
            f.write(f"Email: {buyer_email}\n")
            f.write(f"Protected by: License Lock\n\n")
            f.write(f"This eBook is licensed exclusively to the named buyer.\n")
            f.write(f"Redistribution or sharing is prohibited.\n")
        
        logging.info(f"eBook protected successfully: {output_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error protecting eBook: {e}")
        return False

def protect_audio(input_path, output_path, buyer_name, buyer_email):
    """Protect audio files by adding metadata and companion license file."""
    try:
        # Copy the original file
        shutil.copy2(input_path, output_path)
        
        # Try to add metadata using ffmpeg if available
        try:
            subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
            
            # Add metadata to audio file
            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-metadata', f'title=Licensed to {buyer_name}',
                '-metadata', f'comment=Licensed to {buyer_email} via License Lock',
                '-metadata', f'copyright=Licensed to {buyer_name}',
                '-codec', 'copy',
                '-y',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logging.warning(f"Could not add metadata to audio file: {result.stderr}")
        except:
            logging.warning("ffmpeg not available, skipping audio metadata")
        
        # Create companion license file
        license_file = output_path + '.LICENSE.txt'
        with open(license_file, 'w') as f:
            f.write(f"Audio License Information\n")
            f.write(f"========================\n\n")
            f.write(f"Licensed to: {buyer_name}\n")
            f.write(f"Email: {buyer_email}\n")
            f.write(f"Protected by: License Lock\n\n")
            f.write(f"This audio content is licensed exclusively to the named buyer.\n")
            f.write(f"Redistribution or sharing is prohibited.\n")
        
        logging.info(f"Audio protected successfully: {output_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error protecting audio: {e}")
        return False

def protect_software(input_path, output_path, buyer_name, buyer_email):
    """Protect software files by creating license wrapper."""
    try:
        # Copy the original file
        shutil.copy2(input_path, output_path)
        
        # Create comprehensive license file
        license_file = output_path + '.LICENSE.txt'
        with open(license_file, 'w') as f:
            f.write(f"SOFTWARE LICENSE AGREEMENT\n")
            f.write(f"=========================\n\n")
            f.write(f"Licensed to: {buyer_name}\n")
            f.write(f"Email: {buyer_email}\n")
            f.write(f"Protected by: License Lock\n\n")
            f.write(f"SOFTWARE LICENSE TERMS:\n")
            f.write(f"1. This software is licensed exclusively to the named buyer.\n")
            f.write(f"2. The license is non-transferable and non-exclusive.\n")
            f.write(f"3. Redistribution, resale, or sharing is strictly prohibited.\n")
            f.write(f"4. Reverse engineering or modification is not permitted.\n")
            f.write(f"5. The license is valid for personal/business use only.\n\n")
            f.write(f"By using this software, you agree to these terms.\n")
        
        # Create readme file with installation instructions
        readme_file = output_path + '.README.txt'
        with open(readme_file, 'w') as f:
            f.write(f"IMPORTANT: READ BEFORE INSTALLATION\n")
            f.write(f"===================================\n\n")
            f.write(f"This software is licensed to: {buyer_name}\n")
            f.write(f"License contact: {buyer_email}\n\n")
            f.write(f"Please read the accompanying LICENSE.txt file before installation.\n")
            f.write(f"Installation of this software constitutes acceptance of the license terms.\n")
        
        logging.info(f"Software protected successfully: {output_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error protecting software: {e}")
        return False

def protect_document(input_path, output_path, buyer_name, buyer_email):
    """Protect document files by adding license information."""
    try:
        # Copy the original file
        shutil.copy2(input_path, output_path)
        
        # Create companion license file
        license_file = output_path + '.LICENSE.txt'
        with open(license_file, 'w') as f:
            f.write(f"Document License Information\n")
            f.write(f"===========================\n\n")
            f.write(f"Licensed to: {buyer_name}\n")
            f.write(f"Email: {buyer_email}\n")
            f.write(f"Protected by: License Lock\n\n")
            f.write(f"This document is licensed exclusively to the named buyer.\n")
            f.write(f"Redistribution or unauthorized copying is prohibited.\n")
        
        logging.info(f"Document protected successfully: {output_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error protecting document: {e}")
        return False

def protect_generic(input_path, output_path, buyer_name, buyer_email):
    """Generic protection for unsupported file types."""
    try:
        # Copy the original file
        shutil.copy2(input_path, output_path)
        
        # Create companion license file
        license_file = output_path + '.LICENSE.txt'
        with open(license_file, 'w') as f:
            f.write(f"Digital Product License\n")
            f.write(f"======================\n\n")
            f.write(f"Licensed to: {buyer_name}\n")
            f.write(f"Email: {buyer_email}\n")
            f.write(f"Protected by: License Lock\n\n")
            f.write(f"This digital product is licensed exclusively to the named buyer.\n")
            f.write(f"Redistribution is prohibited.\n")
        
        logging.info(f"File protected with generic protection: {output_path}")
        return True
        
    except Exception as e:
        logging.error(f"Error applying generic protection: {e}")
        return False
