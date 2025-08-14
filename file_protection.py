import os
import logging
import subprocess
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
        file_type: Type of file ('pdf', 'image', 'video')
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
        else:
            logging.error(f"Unsupported file type: {file_type}")
            return False
    except Exception as e:
        logging.error(f"Error protecting file: {e}")
        return False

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
