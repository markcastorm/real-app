import os
import uuid
from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from PIL import Image
import json
from models.database import db
from models.property import Property
from models.profile import ManagerDetail

class ImageController:
    
    # Configuration
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB
    MAX_IMAGE_WIDTH = 2000
    MAX_IMAGE_HEIGHT = 2000
    UPLOAD_FOLDER = 'uploads/properties'
    
    @staticmethod
    def allowed_file(filename):
        """Check if file extension is allowed"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in ImageController.ALLOWED_EXTENSIONS
    
    @staticmethod
    def create_upload_directory():
        """Create upload directory if it doesn't exist"""
        upload_path = os.path.join(current_app.root_path, 'static', ImageController.UPLOAD_FOLDER)
        if not os.path.exists(upload_path):
            os.makedirs(upload_path)
        return upload_path
    
    @staticmethod
    def optimize_image(image_path, max_width=MAX_IMAGE_WIDTH, max_height=MAX_IMAGE_HEIGHT, quality=85):
        """Optimize image size and quality"""
        try:
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode in ('RGBA', 'LA', 'P'):
                    img = img.convert('RGB')
                
                # Resize if too large
                img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
                
                # Save optimized image
                img.save(image_path, 'JPEG', quality=quality, optimize=True)
                
        except Exception as e:
            print(f"Error optimizing image: {str(e)}")
    
    @staticmethod
    @jwt_required()
    def upload_property_images():
        """Upload images for a property"""
        try:
            current_user_id = get_jwt_identity()
            property_id = request.form.get('property_id')
            
            if not property_id:
                return jsonify({"message": "Property ID is required"}), 400
            
            # Verify property exists and belongs to current manager
            property = Property.query.filter_by(id=property_id).first()
            if not property:
                return jsonify({"message": "Property not found"}), 404
            
            # Verify manager ownership
            manager = ManagerDetail.query.filter_by(user_id=current_user_id).first()
            if not manager or property.manager_id != manager.id:
                return jsonify({"message": "Access denied"}), 403
            
            # Check if files are present
            if 'images' not in request.files:
                return jsonify({"message": "No images provided"}), 400
            
            files = request.files.getlist('images')
            if not files or all(file.filename == '' for file in files):
                return jsonify({"message": "No images selected"}), 400
            
            # Create upload directory
            upload_path = ImageController.create_upload_directory()
            
            uploaded_images = []
            existing_images = json.loads(property.images) if property.images else []
            
            for file in files:
                if file and ImageController.allowed_file(file.filename):
                    # Check file size
                    file.seek(0, 2)  # Seek to end
                    file_size = file.tell()
                    file.seek(0)  # Reset to beginning
                    
                    if file_size > ImageController.MAX_FILE_SIZE:
                        return jsonify({"message": f"File {file.filename} is too large. Maximum size is 16MB"}), 400
                    
                    # Generate unique filename
                    file_extension = file.filename.rsplit('.', 1)[1].lower()
                    unique_filename = f"{uuid.uuid4().hex}.{file_extension}"
                    
                    # Save file
                    file_path = os.path.join(upload_path, unique_filename)
                    file.save(file_path)
                    
                    # Optimize image
                    ImageController.optimize_image(file_path)
                    
                    # Generate URL
                    image_url = f"/static/{ImageController.UPLOAD_FOLDER}/{unique_filename}"
                    uploaded_images.append(image_url)
            
            if not uploaded_images:
                return jsonify({"message": "No valid images were uploaded"}), 400
            
            # Update property with new images
            all_images = existing_images + uploaded_images
            property.images = json.dumps(all_images)
            db.session.commit()
            
            return jsonify({
                "message": f"Successfully uploaded {len(uploaded_images)} images",
                "uploaded_images": uploaded_images,
                "total_images": len(all_images)
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error uploading images: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def delete_property_image():
        """Delete a specific image from a property"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            property_id = data.get('property_id')
            image_url = data.get('image_url')
            
            if not property_id or not image_url:
                return jsonify({"message": "Property ID and image URL are required"}), 400
            
            # Verify property exists and belongs to current manager
            property = Property.query.filter_by(id=property_id).first()
            if not property:
                return jsonify({"message": "Property not found"}), 404
            
            # Verify manager ownership
            manager = ManagerDetail.query.filter_by(user_id=current_user_id).first()
            if not manager or property.manager_id != manager.id:
                return jsonify({"message": "Access denied"}), 403
            
            # Get current images
            current_images = json.loads(property.images) if property.images else []
            
            if image_url not in current_images:
                return jsonify({"message": "Image not found"}), 404
            
            # Remove image from list
            current_images.remove(image_url)
            property.images = json.dumps(current_images)
            
            # Delete physical file
            try:
                # Extract filename from URL
                filename = image_url.split('/')[-1]
                file_path = os.path.join(current_app.root_path, 'static', ImageController.UPLOAD_FOLDER, filename)
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                print(f"Error deleting physical file: {str(e)}")
            
            db.session.commit()
            
            return jsonify({
                "message": "Image deleted successfully",
                "remaining_images": len(current_images)
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error deleting image: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def reorder_property_images():
        """Reorder images for a property"""
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            property_id = data.get('property_id')
            image_order = data.get('image_order')  # List of image URLs in desired order
            
            if not property_id or not isinstance(image_order, list):
                return jsonify({"message": "Property ID and image order array are required"}), 400
            
            # Verify property exists and belongs to current manager
            property = Property.query.filter_by(id=property_id).first()
            if not property:
                return jsonify({"message": "Property not found"}), 404
            
            # Verify manager ownership
            manager = ManagerDetail.query.filter_by(user_id=current_user_id).first()
            if not manager or property.manager_id != manager.id:
                return jsonify({"message": "Access denied"}), 403
            
            # Get current images
            current_images = json.loads(property.images) if property.images else []
            
            # Validate that all images in the order exist
            if set(image_order) != set(current_images):
                return jsonify({"message": "Image order must contain all existing images"}), 400
            
            # Update property with new order
            property.images = json.dumps(image_order)
            db.session.commit()
            
            return jsonify({
                "message": "Images reordered successfully",
                "image_order": image_order
            }), 200
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"message": f"Error reordering images: {str(e)}"}), 500
    
    @staticmethod
    @jwt_required()
    def get_property_images(property_id):
        """Get all images for a property"""
        try:
            current_user_id = get_jwt_identity()
            
            # Verify property exists and belongs to current manager
            property = Property.query.filter_by(id=property_id).first()
            if not property:
                return jsonify({"message": "Property not found"}), 404
            
            # Verify manager ownership
            manager = ManagerDetail.query.filter_by(user_id=current_user_id).first()
            if not manager or property.manager_id != manager.id:
                return jsonify({"message": "Access denied"}), 403
            
            # Get images
            images = json.loads(property.images) if property.images else []
            
            return jsonify({
                "property_id": property_id,
                "images": images,
                "total_images": len(images)
            }), 200
            
        except Exception as e:
            return jsonify({"message": f"Error fetching images: {str(e)}"}), 500